"""Carrega o CSV de referência municipal do projeto em sihsus.ref_municipio."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from ..database.mysql import adicionar_argumentos_mysql, conectar_mysql, inserir_lotes, sql_inserir
from ..paths import PASTA_STAGING


CSV_MUNICIPIOS = PASTA_STAGING / "reference/municipality_reference.csv"
COLUNAS = (
    "cod_municipio_datasus", "cod_uf_ibge", "uf", "nome_uf",
    "reg_geo_intermediaria", "nome_reg_geo_intermediaria", "reg_geo_imediata",
    "nome_reg_geo_imediata", "municipio", "cod_municipio_completo_ibge",
    "nome_municipio", "categoria_localidade_sede", "subcategoria_localidade_sede",
    "cod_localidade_sede", "nome_localidade_sede", "latitude_sede", "longitude_sede",
    "ano_referencia", "arquivo_fonte",
)
SUBCATEGORIA_SEDE = "subcategoria_localidade_sede"
PRECISAO_COORDENADAS = Decimal("0.0001")


def _ler_coordenada(valor: str, limite: int, coluna: str, local: str) -> Decimal:
    """Verifica se a coordenada cabe na coluna SQL sem arredondamento."""
    try:
        coordenada = Decimal(valor)
    except InvalidOperation as erro:
        raise ValueError(f"{local} tem {coluna} inválida.") from erro
    if (
        not coordenada.is_finite()
        or abs(coordenada) > limite
        or coordenada != coordenada.quantize(PRECISAO_COORDENADAS)
    ):
        raise ValueError(f"{local} tem {coluna} fora do intervalo ou da precisão.")
    return coordenada


def ler_municipios(caminho: Path) -> list[tuple]:
    """Valida o CSV inteiro e devolve os registros na ordem do INSERT.

    As colunas do CSV podem vir em outra ordem. A subcategoria da sede é o único
    campo opcional e vira NULL quando está vazia.
    """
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
            if any(not valor for coluna, valor in linha.items() if coluna != SUBCATEGORIA_SEDE):
                raise ValueError(f"{local} tem campo municipal obrigatório vazio.")
            codigo = linha["cod_municipio_datasus"]
            ibge = linha["cod_municipio_completo_ibge"]
            # O RD usa seis dígitos. O sétimo é o verificador do código IBGE.
            if (
                not re.fullmatch(r"[0-9]{7}", ibge)
                or codigo != ibge[:6]
                or linha["cod_uf_ibge"] != ibge[:2]
                or linha["municipio"] != ibge[2:]
            ):
                raise ValueError(f"{local} tem códigos municipais ou de UF incompatíveis.")
            if codigo in codigos_vistos:
                raise ValueError(f"{local} repete o código municipal {codigo}.")
            codigos_vistos.add(codigo)

            for coluna, limite in (("latitude_sede", 90), ("longitude_sede", 180)):
                linha[coluna] = _ler_coordenada(linha[coluna], limite, coluna, local)

            ano = linha["ano_referencia"]
            if not re.fullmatch(r"[0-9]{4}", ano) or not 1901 <= int(ano) <= 2155:
                raise ValueError(f"{local} tem ano de referência inválido.")
            linha["ano_referencia"] = int(ano)
            linha[SUBCATEGORIA_SEDE] = linha[SUBCATEGORIA_SEDE] or None
            dados.append(tuple(linha[coluna] for coluna in COLUNAS))
    if not dados:
        raise ValueError(f"{caminho} não contém municípios.")
    return dados


def carregar_municipios(cursor, caminho: Path = CSV_MUNICIPIOS) -> int:
    """Atualiza os municípios pela chave DATASUS e mantém a transação do chamador."""
    dados = ler_municipios(caminho)
    atualizar = ", ".join(f"`{coluna}` = novo.`{coluna}`" for coluna in COLUNAS[1:])
    inserir = sql_inserir("ref_municipio", COLUNAS)
    inserir_lotes(cursor, f"{inserir} AS novo ON DUPLICATE KEY UPDATE {atualizar}", dados)
    return len(dados)


def criar_parser() -> argparse.ArgumentParser:
    """Define as opções usadas no terminal."""
    parser = argparse.ArgumentParser(description=__doc__)
    adicionar_argumentos_mysql(parser)
    parser.add_argument("--csv", type=Path, default=CSV_MUNICIPIOS, help="Caminho do CSV municipal")
    return parser


def main() -> int:
    """Carrega o catálogo municipal em uma única transação."""
    args = criar_parser().parse_args()
    if not 1 <= args.port <= 65535:
        print("[ERRO] --port deve estar entre 1 e 65535.", file=sys.stderr)
        return 1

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

