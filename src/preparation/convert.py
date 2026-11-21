"""Exporta arquivos RD ou SP para CSV UTF-8 em fluxo, um registro de cada vez.

Se houver um DBF atualizado, ele tem preferência sobre o DBC correspondente.
Ao converter um DBC diretamente, o DBF intermediário é apagado após a exportação.
Os valores são mantidos como texto para preservar códigos e zeros à esquerda.
"""

from __future__ import annotations

import argparse
import codecs
import csv
import sys
import tempfile
from pathlib import Path

from ..paths import PASTA_STAGING
from .dbf import ler_cabecalho_dbf, valores_do_registro
from .files import arquivo_atualizado, listar_arquivos


def selecionar_entradas(pasta_dbc: Path, pasta_dbf: Path) -> list[tuple[Path, Path]]:
    """Reutiliza DBFs atualizados e inclui arquivos sem par na outra pasta."""
    entradas: dict[str, tuple[Path, Path]] = {}

    for origem, relativo in listar_arquivos(pasta_dbf, ".dbf"):
        chave = relativo.with_suffix("").as_posix().casefold()
        entradas[chave] = (origem, relativo)

    for origem, relativo in listar_arquivos(pasta_dbc, ".dbc"):
        chave = relativo.with_suffix("").as_posix().casefold()
        dbf = entradas.get(chave)
        if dbf is None or dbf[0].stat().st_mtime_ns < origem.stat().st_mtime_ns:
            entradas[chave] = (origem, relativo)

    return [entradas[chave] for chave in sorted(entradas)]


def exportar_dbf(
    arquivo_dbf: Path,
    destino_csv: Path,
    encoding: str,
    separador: str,
    colunas_minusculas: bool,
) -> tuple[int, int]:
    """Exporta um DBF para CSV em fluxo, criando o arquivo final atomicamente."""
    destino_csv.parent.mkdir(parents=True, exist_ok=True)
    temporario = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="",
        dir=destino_csv.parent, prefix=f".{destino_csv.stem}_", suffix=".tmp",
        delete=False,
    )
    caminho_temporario = Path(temporario.name)
    try:
        with temporario as saida, arquivo_dbf.open("rb") as origem:
            campos, quantidade, inicio_registros, tamanho_registro = ler_cabecalho_dbf(origem)
            tamanho_minimo = inicio_registros + quantidade * tamanho_registro
            if arquivo_dbf.stat().st_size < tamanho_minimo:
                raise ValueError("DBF truncado: tamanho menor do que o declarado")
            origem.seek(inicio_registros)

            escritor = csv.writer(saida, delimiter=separador, lineterminator="\n")
            escritor.writerow([campo.nome.lower() if colunas_minusculas else campo.nome for campo in campos])
            excluidos = 0
            for indice in range(1, quantidade + 1):
                registro = origem.read(tamanho_registro)
                if len(registro) != tamanho_registro:
                    raise ValueError(f"Registro DBF {indice} incompleto")
                if registro.startswith(b"*"):
                    excluidos += 1
                    continue
                if not registro.startswith(b" "):
                    raise ValueError(f"Marcador invalido no registro DBF {indice}")
                escritor.writerow(valores_do_registro(registro, campos, encoding))

        # Só substitui o CSV após gravar todos os registros e fechar o arquivo.
        caminho_temporario.replace(destino_csv)
        return quantidade - excluidos, excluidos
    finally:
        caminho_temporario.unlink(missing_ok=True)


def converter_arquivo(
    origem: Path,
    destino: Path,
    encoding: str,
    separador: str,
    colunas_minusculas: bool,
    pasta_temporaria: Path | None,
) -> tuple[int, int]:
    """Converte um DBF existente ou extrai um DBC para uma pasta temporária."""
    if origem.suffix.casefold() == ".dbf":
        return exportar_dbf(origem, destino, encoding, separador, colunas_minusculas)

    try:
        import datasus_dbc
    except ImportError as erro:
        raise RuntimeError(
            "Dependencia ausente: instale com 'pip install datasus-dbc'"
        ) from erro

    with tempfile.TemporaryDirectory(prefix="datasus_convert_", dir=pasta_temporaria) as pasta:
        dbf_intermediario = Path(pasta) / f"{origem.stem}.dbf"
        datasus_dbc.decompress(str(origem), str(dbf_intermediario))
        if not dbf_intermediario.is_file():
            raise RuntimeError("A descompactacao DBC nao gerou o DBF esperado")
        return exportar_dbf(
            dbf_intermediario, destino, encoding, separador, colunas_minusculas
        )


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Converte arquivos DATASUS DBC/DBF para CSV, um arquivo de cada vez."
    )
    parser.add_argument("--dbc-dir", type=Path, default=PASTA_STAGING / "dbc", help="Pasta dos DBCs de entrada")
    parser.add_argument("--dbf-dir", type=Path, default=PASTA_STAGING / "dbf", help="Pasta dos DBFs de entrada")
    parser.add_argument("--csv-dir", type=Path, default=PASTA_STAGING / "csv", help="Pasta de destino dos CSVs")
    parser.add_argument(
        "--encoding", default="latin-1",
        help="Codificação do DBF, com latin-1 por padrão e cp1252 como alternativa",
    )
    parser.add_argument(
        "--delimiter", default=",", help="Separador do CSV, com vírgula por padrão"
    )
    parser.add_argument(
        "--lowercase-columns", action="store_true",
        help="Exporta os nomes dos campos em minúsculas",
    )
    parser.add_argument(
        "--overwrite", action="store_true",
        help="Recria os CSVs mesmo quando já estão atualizados",
    )
    parser.add_argument(
        "--temp-dir", type=Path, default=None,
        help="Pasta dos DBFs temporários, com a pasta temporária do sistema como padrão",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Seleciona as entradas e exporta apenas as saídas que precisam ser geradas."""
    parser = criar_parser()
    argumentos = parser.parse_args(argv)

    try:
        codecs.lookup(argumentos.encoding)
    except LookupError:
        parser.error(f"Codificacao desconhecida: {argumentos.encoding}")
    if len(argumentos.delimiter) != 1 or argumentos.delimiter in {'"', "\r", "\n", "\0"}:
        parser.error("O separador deve ser um unico caractere valido para CSV")
    if argumentos.temp_dir is not None and not argumentos.temp_dir.is_dir():
        parser.error("--temp-dir precisa apontar para uma pasta existente")

    entradas = selecionar_entradas(argumentos.dbc_dir, argumentos.dbf_dir)
    if not entradas:
        print(
            f"Nenhum arquivo .dbc ou .dbf encontrado em "
            f"{argumentos.dbc_dir} / {argumentos.dbf_dir}", file=sys.stderr
        )
        return 1

    sucessos = erros = ignorados = 0
    linhas_total = 0
    print(f"Encontrados {len(entradas)} arquivos para avaliar. CSV: {argumentos.csv_dir}")

    for origem, relativo in entradas:
        destino = argumentos.csv_dir / relativo.with_suffix(".csv")
        if not argumentos.overwrite and arquivo_atualizado(origem, destino):
            print(f"[PULADO] {destino} (ja atualizado)")
            ignorados += 1
            continue
        try:
            linhas, excluidos = converter_arquivo(
                origem, destino, argumentos.encoding, argumentos.delimiter,
                argumentos.lowercase_columns, argumentos.temp_dir
            )
            linhas_total += linhas
            sucessos += 1
            obs = f" ({excluidos} registros DBF excluidos)" if excluidos else ""
            print(f"[OK] {origem.name} -> {destino} | {linhas} linhas{obs}", flush=True)
        except Exception as erro:
            erros += 1
            print(f"[ERRO] {origem}: {erro}", file=sys.stderr, flush=True)

    print(
        f"Resumo: {sucessos} convertido(s), {ignorados} pulado(s), "
        f"{erros} erro(s), {linhas_total} linhas exportadas."
    )
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
