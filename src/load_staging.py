# Carrega os CSVs RD do SIH/SUS no staging MySQL.

from __future__ import annotations

import argparse
import csv
import getpass
import os
import re
import sys
from pathlib import Path


RAIZ_PROJETO = Path(__file__).resolve().parent.parent
BANCO = "sihsus_staging"
COLUNAS_EXTRAS = ["stg_id", "arquivo_origem", "linha_origem"]
TAMANHO_LOTE = 1000


def carregar_arquivo(
    conexao, caminho: Path, colunas_rd: list[str], inserir: str, separador: str
) -> int | None:
    """Retorna a quantidade carregada ou None se o arquivo já foi carregado."""
    from mysql.connector import IntegrityError, errorcode

    origem = caminho.stem.upper()
    if not re.fullmatch(r"RD[A-Z]{2}[0-9]{4}", origem):
        raise ValueError("Nome de arquivo inválido. Use o padrão DATASUS RDUFAAMM.csv.")

    conexao.start_transaction()
    try:
        with conexao.cursor() as cursor:
            try:
                # A PK serializa duas cargas concorrentes do mesmo arquivo.
                cursor.execute(
                    "INSERT INTO stg_arquivos (arquivo_origem) VALUES (%s)", (origem,)
                )
            except IntegrityError as erro:
                if erro.errno != errorcode.ER_DUP_ENTRY:
                    raise
                conexao.rollback()
                return None

            with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
                leitor = csv.reader(arquivo, delimiter=separador, strict=True)
                cabecalho = [campo.upper() for campo in next(leitor, [])]
                if cabecalho not in (colunas_rd, colunas_rd[:-1]):
                    raise ValueError("Cabeçalho fora do layout RD ou com campos fora de ordem.")

                complemento = (None,) if len(cabecalho) < len(colunas_rd) else ()
                lote = []
                total_linhas = 0
                for total_linhas, campos in enumerate(leitor, start=1):
                    if len(campos) != len(cabecalho):
                        raise ValueError(
                            f"Registro {total_linhas} tem {len(campos)} campos. "
                            f"Esperados {len(cabecalho)}."
                        )
                    lote.append((*campos, *complemento, origem, total_linhas))
                    if len(lote) == TAMANHO_LOTE:
                        cursor.executemany(inserir, lote)
                        lote.clear()
                if lote:
                    cursor.executemany(inserir, lote)

            cursor.execute(
                "UPDATE stg_arquivos SET total_linhas = %s WHERE arquivo_origem = %s",
                (total_linhas, origem),
            )
        conexao.commit()
        return total_linhas
    except Exception:
        conexao.rollback()
        raise


def carregar_csvs(conexao, arquivos: list[Path], separador: str) -> int:
    from mysql.connector import Error

    with conexao.cursor() as cursor:
        cursor.execute("SHOW COLUMNS FROM stg_rd")
        colunas = [registro[0] for registro in cursor.fetchall()]
    if colunas[-4:] != ["FONTE_ORC", *COLUNAS_EXTRAS]:
        raise ValueError("Layout da tabela stg_rd incompatível. Confira o DDL de staging.")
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
            linhas = carregar_arquivo(conexao, caminho, colunas_rd, inserir, separador)
        except (csv.Error, OSError, ValueError, Error) as erro:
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
    parser.add_argument("--csv-dir", type=Path, default=RAIZ_PROJETO / "staging/csv") # arquivos de origem
    parser.add_argument("--delimiter", default=",", help="Separador do CSV (padrão: vírgula)")
    parser.add_argument("--host", default="127.0.0.1") # localhost
    parser.add_argument("--port", default=3333, type=int) # porta do servidor
    parser.add_argument("--user", required=True, help="Usuário do MySQL") # usuário do banco de dados sihsus_admin
    return parser


def main() -> int:
    parser = criar_parser()
    args = parser.parse_args()
    if len(args.delimiter) != 1 or args.delimiter in {'"', "\r", "\n", "\0"}:
        parser.error("--delimiter precisa ser um caractere válido para CSV")
    if not args.csv_dir.is_dir():
        parser.error(f"Diretório inexistente: {args.csv_dir}")
    arquivos = sorted(
        (p for p in args.csv_dir.rglob("*") if p.is_file() and p.suffix.lower() == ".csv"),
        key=lambda p: p.as_posix().casefold(),
    )
    if not arquivos:
        parser.error(f"Nenhum CSV encontrado em {args.csv_dir}")

    try:
        import mysql.connector
    except ImportError:
        print(
            "Instale as dependências com python -m pip install -r requirements.txt.",
            file=sys.stderr,
        )
        return 1

    senha = os.getenv("MYSQL_PASSWORD")
    if senha is None:
        senha = getpass.getpass("Senha do MySQL: ")
    try:
        with mysql.connector.connect(
            host=args.host,
            port=args.port,
            user=args.user,
            password=senha,
            database=BANCO,
            charset="utf8mb4",
            sql_mode="STRICT_ALL_TABLES",
            connection_timeout=10,
        ) as conexao:
            return carregar_csvs(conexao, arquivos, args.delimiter)
    except (mysql.connector.Error, ValueError) as erro:
        print(f"[ERRO] {BANCO} | {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
