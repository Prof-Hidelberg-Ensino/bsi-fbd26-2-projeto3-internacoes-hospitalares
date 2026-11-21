"""Gera o CSV de população municipal a partir das planilhas ODS oficiais do IBGE."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from ..paths import PASTA_STAGING


CSV_POPULACAO = PASTA_STAGING / "reference/municipality_population.csv"
COLUNAS = ("codigo_ibge", "ano", "populacao", "arquivo_fonte")
TABELA = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
VALOR = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}value"
LIMITE_POPULACAO = 2**32 - 1  # A tabela MySQL usa INT UNSIGNED.


def ler_ods(caminho: Path) -> list[tuple[str, int, int, str]]:
    """Extrai as estimativas da aba Municípios e lê o ano no título da aba."""
    # Um ODS é um ZIP. O XML guarda o valor numérico sem a formatação visual.
    with ZipFile(caminho) as arquivo:
        with arquivo.open("content.xml") as xml:
            documento = ElementTree.parse(xml)

    aba = next(
        (tabela for tabela in documento.iter(TABELA + "table")
         if tabela.get(TABELA + "name", "").casefold() == "municípios"),
        None,
    )
    if aba is None:
        raise ValueError(f"{caminho.name}: aba Municípios ausente.")
    titulo = next(aba.iter(TABELA + "table-row"), None)
    texto_titulo = "".join(titulo.itertext()) if titulo is not None else ""
    ano_titulo = re.search(r"\b(20[0-9]{2})\b", texto_titulo)
    if ano_titulo is None:
        raise ValueError(f"{caminho.name}: ano de referência ausente no título.")
    ano = int(ano_titulo[1])

    registros = []
    for linha in aba.iter(TABELA + "table-row"):
        celulas = linha.findall(TABELA + "table-cell")
        if len(celulas) < 5:
            continue
        uf, codigo_uf, codigo_municipio = ("".join(c.itertext()).strip() for c in celulas[:3])
        # O cabeçalho, as notas e os totais da publicação não têm sigla de UF.
        if not re.fullmatch(r"[A-Z]{2}", uf) or uf == "UF":
            continue
        populacao = celulas[4].get(VALOR, "")
        if (
            not re.fullmatch(r"[0-9]{2}", codigo_uf)
            or not re.fullmatch(r"[0-9]{5}", codigo_municipio)
            or not re.fullmatch(r"[0-9]+", populacao)
            or int(populacao) <= 0
        ):
            raise ValueError(f"{caminho.name}: linha inválida para {uf}/{codigo_municipio}.")
        # A concatenação preserva os zeros à esquerda da parte municipal.
        registros.append((codigo_uf + codigo_municipio, ano, int(populacao), caminho.name))
    if not registros:
        raise ValueError(f"{caminho.name}: nenhuma estimativa municipal encontrada.")
    return registros


def ler_csv(caminho: Path) -> list[tuple[str, int, int, str]]:
    """Valida as chaves e os limites da tabela de população antes da carga."""
    dados = []
    chaves = set()
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, strict=True)
        if tuple(leitor.fieldnames or ()) != COLUNAS:
            raise ValueError(f"Cabeçalho incompatível: {caminho}.")
        for linha in leitor:
            codigo, ano, populacao, fonte = (linha[campo] or "" for campo in COLUNAS)
            erro = f"Estimativa inválida ou repetida em {caminho.name}:{leitor.line_num}."
            if (
                None in linha
                or not re.fullmatch(r"[0-9]{7}", codigo)
                or not re.fullmatch(r"[0-9]{4}", ano)
                or not re.fullmatch(r"[0-9]{1,10}", populacao)
                or not 0 < len(fonte) <= 255
            ):
                raise ValueError(erro)
            ano = int(ano)
            populacao = int(populacao)
            chave = (codigo, ano)
            if not 1900 <= ano <= 2155 or not 0 < populacao <= LIMITE_POPULACAO or chave in chaves:
                raise ValueError(erro)
            chaves.add(chave)
            dados.append((codigo, ano, populacao, fonte))
    if not dados:
        raise ValueError(f"{caminho} não contém estimativas.")
    return dados


def gerar_csv(caminhos_ods: list[Path], destino: Path) -> int:
    """Envia as estimativas ordenadas a um CSV, com uma linha por município e ano."""
    registros = sorted(registro for caminho in caminhos_ods for registro in ler_ods(caminho))
    if len({(codigo, ano) for codigo, ano, _, _ in registros}) != len(registros):
        raise ValueError("Código municipal repetido no mesmo ano. Escolha uma publicação por ano.")

    # Só substitui o CSV existente depois de escrever a saída inteira.
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=destino.parent, suffix=".tmp", delete=False,
        ) as arquivo:
            temporario = Path(arquivo.name)
            escritor = csv.writer(arquivo, lineterminator="\n")
            escritor.writerow(COLUNAS)
            escritor.writerows(registros)
        temporario.replace(destino)
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)
    return len(registros)


def main() -> int:
    """Lê os caminhos informados no terminal e gera o catálogo de população."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ods", nargs="+", type=Path, help="Um ODS do IBGE por ano de referência")
    parser.add_argument("--saida", type=Path, default=CSV_POPULACAO, help="CSV de referência de destino")
    args = parser.parse_args()

    try:
        total = gerar_csv(args.ods, args.saida)
    except (OSError, BadZipFile, KeyError, ElementTree.ParseError, ValueError) as erro:
        parser.exit(1, f"[ERRO] {erro}\n")
    print(f"[OK] {total} estimativas em {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
