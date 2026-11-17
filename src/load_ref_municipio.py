"""Carrega o CSV de referência municipal do projeto em sihsus.ref_municipio."""

from __future__ import annotations

import argparse
import csv
import getpass
import os
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


RAIZ_PROJETO = Path(__file__).resolve().parent.parent
CSV_MUNICIPIOS = RAIZ_PROJETO / "staging/reference/ref_municipio.csv"
TAMANHO_LOTE = 1000
COLUNAS = (
    "cod_municipio_datasus", "cod_uf_ibge", "uf", "nome_uf",
    "reg_geo_intermediaria", "nome_reg_geo_intermediaria", "reg_geo_imediata",
    "nome_reg_geo_imediata", "municipio", "cod_municipio_completo_ibge",
    "nome_municipio", "categoria_localidade_sede", "subcategoria_localidade_sede",
    "cod_localidade_sede", "nome_localidade_sede", "latitude_sede", "longitude_sede",
    "ano_referencia", "arquivo_fonte",
)


def adicionar_argumentos_mysql(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3333, help="Porta do MySQL (padrão: 3333)")
    parser.add_argument("--user", required=True, help="Usuário do MySQL")


def conectar_mysql(args: argparse.Namespace):
    import mysql.connector

    senha = os.getenv("MYSQL_PASSWORD")
    if senha is None:
        senha = getpass.getpass("Senha do MySQL: ")
    return mysql.connector.connect(
        host=args.host,
        port=args.port,
        user=args.user,
        password=senha,
        database="sihsus",
        charset="utf8mb4",
        sql_mode="STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE",
        connection_timeout=10,
    )


def sql_inserir(tabela: str, colunas: tuple[str, ...]) -> str:
    campos = ", ".join(f"`{coluna.lower()}`" for coluna in colunas)
    marcadores = ", ".join(["%s"] * len(colunas))
    return f"INSERT INTO `{tabela}` ({campos}) VALUES ({marcadores})"


def ler_municipios(caminho: Path) -> list[tuple]:
    dados = []
    codigos_vistos = set()
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, strict=True)
        cabecalho = leitor.fieldnames or []
        if len(cabecalho) != len(COLUNAS) or set(cabecalho) != set(COLUNAS):
            raise ValueError("Cabeçalho incompatível com ref_municipio.")
        for linha in leitor:
            local = f"{caminho.name}:{leitor.line_num}"
            if None in linha or any(valor is None for valor in linha.values()):
                raise ValueError(f"{local} tem quantidade incorreta de campos.")
            linha = {coluna: linha[coluna].strip() for coluna in COLUNAS}
            subcategoria = "subcategoria_localidade_sede"
            if any(not valor for coluna, valor in linha.items() if coluna != subcategoria):
                raise ValueError(f"{local} tem campo municipal obrigatório vazio.")
            codigo = linha["cod_municipio_datasus"]
            ibge = linha["cod_municipio_completo_ibge"]
            if (
                len(ibge) != 7 or not ibge.isascii() or not ibge.isdigit()
                or codigo != ibge[:6] or linha["cod_uf_ibge"] != ibge[:2]
                or linha["municipio"] != ibge[2:]
            ):
                raise ValueError(f"{local} tem códigos municipais ou de UF incompatíveis.")
            if codigo in codigos_vistos:
                raise ValueError(f"{local} repete o código municipal {codigo}.")
            codigos_vistos.add(codigo)

            for coluna, limite in (("latitude_sede", 90), ("longitude_sede", 180)):
                try:
                    coordenada = Decimal(linha[coluna])
                except InvalidOperation as erro:
                    raise ValueError(f"{local} tem {coluna} inválida.") from erro
                if (
                    not coordenada.is_finite() or abs(coordenada) > limite
                    or coordenada != coordenada.quantize(Decimal("0.0001"))
                ):
                    raise ValueError(f"{local} tem {coluna} fora do intervalo ou da precisão.")
                linha[coluna] = coordenada

            ano = linha["ano_referencia"]
            if not (len(ano) == 4 and ano.isascii() and ano.isdigit() and 1901 <= int(ano) <= 2155):
                raise ValueError(f"{local} tem ano de referência inválido.")
            linha["ano_referencia"] = int(ano)
            linha[subcategoria] = linha[subcategoria] or None
            dados.append(tuple(linha[coluna] for coluna in COLUNAS))
    if not dados:
        raise ValueError(f"{caminho} não contém municípios.")
    return dados


def carregar_municipios(cursor, caminho: Path = CSV_MUNICIPIOS) -> int:
    dados = ler_municipios(caminho)
    atualizar = ", ".join(f"`{coluna}` = novo.`{coluna}`" for coluna in COLUNAS[1:])
    inserir = f"{sql_inserir('ref_municipio', COLUNAS)} AS novo ON DUPLICATE KEY UPDATE {atualizar}"
    for inicio in range(0, len(dados), TAMANHO_LOTE):
        cursor.executemany(inserir, dados[inicio:inicio + TAMANHO_LOTE])
    return len(dados)


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    adicionar_argumentos_mysql(parser)
    parser.add_argument("--csv", type=Path, default=CSV_MUNICIPIOS, help="Caminho do CSV municipal")
    return parser


def main() -> int:
    args = criar_parser().parse_args()

    try:
        from mysql.connector import Error
    except ImportError:
        print("Instale as dependências com python -m pip install -r requirements.txt.", file=sys.stderr)
        return 1

    try:
        with conectar_mysql(args) as conexao:
            with conexao.cursor() as cursor:
                total = carregar_municipios(cursor, args.csv)
            conexao.commit()
    except (csv.Error, Error, OSError, ValueError) as erro:
        print(f"[ERRO] sihsus.ref_municipio | {erro}", file=sys.stderr)
        return 1

    print(f"[OK] sihsus.ref_municipio | {total} município(s) do CSV processado(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
