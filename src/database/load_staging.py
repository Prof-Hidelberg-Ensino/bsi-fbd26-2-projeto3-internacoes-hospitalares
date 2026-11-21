"""Importa arquivos RD de CSV ou DBC no staging MySQL.

As linhas e o registro em stg_arquivos são confirmados na mesma transação.
O nome de origem evita duplicações, e o hash detecta alterações no conteúdo.
"""

from __future__ import annotations

import argparse
import codecs
import csv
import re
import sys
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager, nullcontext
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from ..paths import PASTA_STAGING
from ..preparation.convert import exportar_dbf
from ..preparation.decompress import descompactar
from ..preparation.download import MESES, UF_TOTAL, calcular_hash
from ..preparation.files import listar_arquivos
from .mysql import TAMANHO_LOTE, adicionar_argumentos_mysql, conectar_mysql
from .rd_fields import CAMPOS_RD_EXCLUIDOS, COLUNAS_STAGING

BANCO = "sihsus_staging"
COLUNAS_EXTRAS = ["stg_id", "arquivo_origem", "linha_origem"]


def identificar_origem(caminho: Path) -> str:
    """Extrai e valida o identificador DATASUS usado no staging."""
    origem = caminho.stem.upper()
    if (not re.fullmatch(r"RD[A-Z]{2}[0-9]{4}", origem)
            or origem[2:4] not in UF_TOTAL or origem[6:8] not in MESES):
        raise ValueError(f"Nome de arquivo inválido. Use o padrão DATASUS RDUFAAMM{caminho.suffix.lower()}.")
    return origem


@contextmanager
def preparar_csv_dbc(
    caminho: Path, *, pasta_dbc: Path, pasta_dbf: Path | None,
    encoding: str, separador: str, biblioteca,
) -> Iterator[Path]:
    """Prepara a mesma representação CSV usada na carga e no hash de origem."""
    identificar_origem(caminho)
    destino_dbf = None
    if pasta_dbf is not None:
        destino_dbf = pasta_dbf / caminho.relative_to(pasta_dbc).with_suffix(".dbf")
        destino_dbf.parent.mkdir(parents=True, exist_ok=True)

    # Quando o DBF será guardado, use o mesmo volume para publicá-lo atomicamente.
    with TemporaryDirectory(
        prefix=".sihsus_staging_", dir=destino_dbf.parent if destino_dbf is not None else None,
    ) as pasta:
        dbf = Path(pasta) / caminho.with_suffix(".dbf").name
        csv_temporario = dbf.with_suffix(".csv")
        descompactar(caminho, dbf, biblioteca)
        exportar_dbf(dbf, csv_temporario, encoding, separador, colunas_minusculas=False)
        if destino_dbf is not None:
            dbf.replace(destino_dbf)
        else:
            dbf.unlink()
        yield csv_temporario


def reservar_origem(cursor, origem: str, caminho: Path) -> bool:
    """Reserva a origem para a transação ou confirma que ela já foi carregada."""
    from mysql.connector import IntegrityError, errorcode

    try:
        # A chave primária serializa cargas concorrentes do mesmo arquivo.
        cursor.execute("INSERT INTO stg_arquivos (arquivo_origem) VALUES (%s)", (origem,))
        return True
    except IntegrityError as erro:
        if erro.errno != errorcode.ER_DUP_ENTRY:
            raise

    cursor.execute(
        "SELECT tamanho_csv, sha256_csv FROM stg_arquivos WHERE arquivo_origem = %s", (origem,),
    )
    anterior = cursor.fetchone()
    # Dumps antigos podem ter origens concluídas sem tamanho ou hash.
    if anterior and anterior[0] is not None and (
        anterior[0] != caminho.stat().st_size or anterior[1] != calcular_hash(caminho)
    ):
        raise ValueError("Origem já carregada com outro conteúdo. Use um banco separado para a revisão.")
    return False


def inserir_linhas_csv(
    cursor, caminho: Path, origem: str, colunas_rd: list[str], inserir: str, separador: str,
) -> int:
    """Confere o cabeçalho, seleciona os campos do staging e grava as linhas em lotes."""
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo, delimiter=separador, strict=True)
        cabecalho = [campo.upper() for campo in next(leitor, [])]
        indices = [i for i, campo in enumerate(cabecalho) if campo not in CAMPOS_RD_EXCLUIDOS]
        colunas_retidas = [cabecalho[i] for i in indices]
        if len(set(cabecalho)) != len(cabecalho) or colunas_retidas not in (colunas_rd, colunas_rd[:-1]):
            raise ValueError("Cabeçalho fora do layout RD ou com campos fora de ordem.")

        # Os arquivos do layout anterior não trazem FONTE_ORC, a última coluna.
        complemento = (None,) if colunas_retidas == colunas_rd[:-1] else ()
        lote = []
        total_linhas = 0
        for total_linhas, campos in enumerate(leitor, start=1):
            if len(campos) != len(cabecalho):
                raise ValueError(
                    f"Registro {total_linhas} tem {len(campos)} campos. "
                    f"Esperados {len(cabecalho)}."
                )
            lote.append((*[campos[i] for i in indices], *complemento, origem, total_linhas))
            if len(lote) == TAMANHO_LOTE:
                cursor.executemany(inserir, lote)
                lote.clear()
        if lote:
            cursor.executemany(inserir, lote)
    return total_linhas


def carregar_arquivo(
    conexao, caminho: Path, colunas_rd: list[str], inserir: str, separador: str
) -> int | None:
    """Grava dados e metadados juntos. Retorna None para uma origem já concluída."""
    origem = identificar_origem(caminho)
    conexao.start_transaction()
    try:
        with conexao.cursor() as cursor:
            if not reservar_origem(cursor, origem, caminho):
                conexao.rollback()
                return None

            estado = caminho.stat()
            sha256 = calcular_hash(caminho)
            total_linhas = inserir_linhas_csv(cursor, caminho, origem, colunas_rd, inserir, separador)

            atual = caminho.stat()
            if (estado.st_ino, estado.st_size, estado.st_mtime_ns) != (
                atual.st_ino, atual.st_size, atual.st_mtime_ns
            ):
                raise ValueError("O CSV foi modificado durante a leitura. Execute a carga novamente.")
            cursor.execute(
                """
                UPDATE stg_arquivos
                SET nome_csv = %s, tipo = %s, uf = %s, ano_arquivo = %s,
                    mes_arquivo = %s, tamanho_csv = %s, sha256_csv = %s, total_linhas = %s
                WHERE arquivo_origem = %s
                """,
                (caminho.name, "RD", origem[2:4], 2000 + int(origem[4:6]),
                 int(origem[6:8]), estado.st_size, sha256, total_linhas, origem),
            )
        conexao.commit()
        return total_linhas
    except Exception:
        conexao.rollback()
        raise


def carregar_csvs(
    conexao, arquivos: list[Path], separador: str,
    *, preparar_csv: Callable[[Path], AbstractContextManager[Path]] = nullcontext,
) -> int:
    """Vincula o cabeçalho ao DDL e reporta cargas concluídas, repetidas ou inválidas."""
    from mysql.connector import Error

    with conexao.cursor() as cursor:
        cursor.execute("SHOW COLUMNS FROM stg_rd")
        colunas = [registro[0] for registro in cursor.fetchall()]
    if colunas[-4:] != ["FONTE_ORC", *COLUNAS_EXTRAS] or set(colunas) != COLUNAS_STAGING:
        raise ValueError("Layout da tabela stg_rd incompatível. Confira database/sql/sihsus_staging.sql.")
    colunas_rd = colunas[:-len(COLUNAS_EXTRAS)]

    colunas_insert = [*colunas_rd, "arquivo_origem", "linha_origem"]
    identificadores = ", ".join(
        "`" + coluna.replace("`", "``") + "`" for coluna in colunas_insert
    )
    marcadores = ", ".join(["%s"] * len(colunas_insert))
    inserir = f"INSERT INTO stg_rd ({identificadores}) VALUES ({marcadores})"
    conexao.commit()

    carregados = pulados = falhas = total_linhas = 0
    for caminho in arquivos:
        try:
            with preparar_csv(caminho) as csv_origem:
                linhas = carregar_arquivo(conexao, csv_origem, colunas_rd, inserir, separador)
        except (csv.Error, OSError, RuntimeError, ValueError, Error) as erro:
            print(f"[ERRO] {caminho} | {erro}", file=sys.stderr, flush=True)
            falhas += 1
            continue
        if linhas is None:
            print(f"[PULADO] {caminho.name} | já carregado", flush=True)
            pulados += 1
        else:
            print(f"[OK] {caminho.name} | {linhas} registro(s)", flush=True)
            carregados += 1
            total_linhas += linhas

    print(
        f"Carregados: {carregados} arquivo(s), {total_linhas} registro(s). "
        f"Pulados: {pulados}. Falhas: {falhas}."
    )
    return int(falhas > 0)


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=("csv", "dbc"), default="csv", help="Formato de entrada (padrão: csv)")
    parser.add_argument("--csv-dir", type=Path, default=PASTA_STAGING / "csv", help="Pasta dos CSVs RD")
    parser.add_argument("--dbc-dir", type=Path, default=PASTA_STAGING / "dbc", help="Pasta dos DBCs RD")
    parser.add_argument(
        "--keep-dbf", action="store_true",
        help="Guarda os DBFs descompactados com --source dbc (padrão: DBFs temporários)",
    )
    parser.add_argument("--dbf-dir", type=Path, default=PASTA_STAGING / "dbf", help="Destino dos DBFs com --keep-dbf")
    parser.add_argument("--encoding", default="latin-1", help="Codificação dos DBFs (padrão: latin-1)")
    parser.add_argument("--delimiter", default=",", help="Separador do CSV (padrão: vírgula)")
    adicionar_argumentos_mysql(parser)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = criar_parser()
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1 or args.delimiter in {'"', "\r", "\n", "\0"}:
        parser.error("--delimiter precisa ser um caractere válido para CSV")
    if not 1 <= args.port <= 65535:
        parser.error("--port deve estar entre 1 e 65535")
    if args.keep_dbf and args.source != "dbc":
        parser.error("--keep-dbf requer --source dbc")
    formato = args.source
    if formato == "dbc":
        try:
            codecs.lookup(args.encoding)
        except LookupError:
            parser.error(f"Codificação desconhecida: {args.encoding}")
    pasta = args.dbc_dir if formato == "dbc" else args.csv_dir
    if not pasta.is_dir():
        parser.error(f"Diretório inexistente: {pasta}")
    arquivos = [
        caminho for caminho, _ in listar_arquivos(pasta, f".{formato}")
        if caminho.stem.upper().startswith("RD")
    ]
    if not arquivos:
        parser.error(f"Nenhum {formato.upper()} RD encontrado em {pasta}")

    preparar_csv: Callable[[Path], AbstractContextManager[Path]] = nullcontext
    try:
        from mysql.connector import Error

        if formato == "dbc":
            import datasus_dbc

            preparar_csv = partial(
                preparar_csv_dbc, pasta_dbc=pasta,
                pasta_dbf=args.dbf_dir if args.keep_dbf else None,
                encoding=args.encoding, separador=args.delimiter, biblioteca=datasus_dbc,
            )
    except ImportError:
        print(
            "Instale as dependências com python -m pip install -r requirements.txt.",
            file=sys.stderr,
        )
        return 1

    try:
        with conectar_mysql(args, BANCO) as conexao:
            return carregar_csvs(conexao, arquivos, args.delimiter, preparar_csv=preparar_csv)
    except (Error, ValueError) as erro:
        print(f"[ERRO] {BANCO} | {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
