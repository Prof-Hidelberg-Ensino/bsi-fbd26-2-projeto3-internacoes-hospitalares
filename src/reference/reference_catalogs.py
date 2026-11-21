"""Inicializa no MySQL os catálogos usados para interpretar os códigos do RD.

Os catálogos do DATASUS vêm dos arquivos DBF e CNV do TAB_SIH. A geografia e
as estimativas de população vêm dos CSVs de referência do IBGE.
"""

from __future__ import annotations

import re
from contextlib import contextmanager
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from ..database.mysql import inserir_lotes, sql_inserir
from ..paths import RAIZ_PROJETO
from ..preparation.dbf import ler_cabecalho_dbf, valores_do_registro
from .load_municipality_reference import carregar_municipios
from .prepare_population_reference import COLUNAS as CAMPOS_POPULACAO, CSV_POPULACAO, ler_csv


PASTA_DBF = RAIZ_PROJETO / "docs/official_sources/TAB_SIH/DBF"
TAB_SIH_ZIP = RAIZ_PROJETO / "docs/official_sources/TAB_SIH.zip"
CAMPOS_CID = (
    "cd_cod", "opc", "cat", "subcat", "cd_descr", "restrsexo", "campos_rad", "estadio", "repete_rad",
)
DOMINIOS_CNV = {
    "RACA_COR": "RACACOR.CNV",
    "CAR_INT": "CARATEND.CNV",
    "COBRANCA": "SAIDAPERM.CNV",
    "SEXO": "SEXO.CNV",
    "IDENT": "IDENT.CNV",
    "MORTE": "MORTES.CNV",
}
DOMINIOS_DBF = (
    ("CBOR", "CBO.dbf", ("cbo", "ds_cbo")),
    ("CNES", "TCNESBR.dbf", ("cnes", "nomefant")),
)


@contextmanager
def abrir_catalogo(pasta_dbf: Path, caminho_zip: Path, membro: str):
    """Usa o catálogo extraído quando presente ou lê o arquivo direto do ZIP."""
    pasta, nome = membro.split("/")
    pasta_extraida = pasta_dbf if pasta == "DBF" else pasta_dbf.parent / pasta
    caminho = pasta_extraida / nome
    if caminho.is_file():
        with caminho.open("rb") as arquivo:
            yield arquivo
        return
    try:
        with ZipFile(caminho_zip) as pacote:
            nomes = {item.casefold(): item for item in pacote.namelist()}
            nome_no_zip = nomes.get(membro.casefold())
            if nome_no_zip is None:
                raise ValueError(f"{membro} ausente em {caminho_zip.name}.")
            with pacote.open(nome_no_zip) as arquivo:
                yield arquivo
    except (FileNotFoundError, BadZipFile) as erro:
        raise ValueError(f"Catálogo indisponível: confira {caminho} e {caminho_zip}.") from erro


def ler_dbf(arquivo, nome: str, colunas: tuple[str, ...]) -> list[tuple]:
    """Lê apenas os campos selecionados dos registros ativos do catálogo."""
    campos, quantidade, inicio, tamanho = ler_cabecalho_dbf(arquivo)
    por_nome = {campo.nome.lower(): campo for campo in campos}
    if set(colunas) - por_nome.keys():
        raise ValueError(f"Campos esperados ausentes em {nome}.")
    campos_selecionados = [por_nome[coluna] for coluna in colunas]
    arquivo.seek(inicio)
    dados = []
    for indice in range(1, quantidade + 1):
        registro = arquivo.read(tamanho)
        if len(registro) != tamanho or registro[:1] not in (b" ", b"*"):
            raise ValueError(f"Registro {indice} incompleto ou inválido em {nome}.")
        if registro.startswith(b"*"):
            continue  # Registro excluído no DBF.
        valores = valores_do_registro(registro, campos_selecionados, "latin-1")
        dados.append(tuple(valor.strip() or None for valor in valores))
    if not dados:
        raise ValueError(f"{nome} não contém registros de referência.")
    return dados


def ler_cnv(arquivo, nome: str) -> dict[str, str]:
    """Lê descrições do CNV, dando prioridade aos códigos listados individualmente."""
    cabecalho, *linhas = arquivo.read().decode("latin-1").splitlines()
    largura = int(cabecalho.split()[1])
    faixas = {}
    exatos = {}
    for linha in linhas:
        if not linha.strip():
            continue
        item = re.fullmatch(r"\s*[0-9]+\s+(.+?)\s+([0-9,-]+)\s*", linha)
        if item is None:
            raise ValueError(f"Código CNV inválido em {nome}.")
        descricao, codigos = item.groups()
        for codigo in codigos.split(","):
            if "-" in codigo:
                inicio, fim = map(int, codigo.split("-"))
                for numero in range(inicio, fim + 1):
                    faixas.setdefault(str(numero).zfill(largura), descricao)
            else:
                exatos[codigo.zfill(largura)] = descricao
    return {**faixas, **exatos}


def carregar_dominios(cursor, pasta_dbf: Path, caminho_zip: Path) -> None:
    """Inicializa as descrições oficiais para os códigos que o modelo preserva."""
    cursor.execute("SELECT 1 FROM ref_dominio_rd LIMIT 1")
    if cursor.fetchone() is not None:
        return
    dados = []
    for campo, nome in DOMINIOS_CNV.items():
        membro = f"CNV/{nome}"
        with abrir_catalogo(pasta_dbf, caminho_zip, membro) as arquivo:
            descricoes = ler_cnv(arquivo, membro)
        dados.extend((campo, codigo, descricao, membro) for codigo, descricao in descricoes.items())

    for campo, nome, colunas in DOMINIOS_DBF:
        membro = f"DBF/{nome}"
        with abrir_catalogo(pasta_dbf, caminho_zip, membro) as arquivo:
            registros = ler_dbf(arquivo, membro, colunas)
        dados.extend((campo, codigo, descricao, membro) for codigo, descricao in registros)
    inserir = sql_inserir("ref_dominio_rd", ("campo", "codigo", "descricao", "arquivo_fonte"))
    inserir_lotes(cursor, inserir, dados)


def carregar_populacao(cursor, caminho: Path) -> None:
    """Insere estimativas novas e atualiza as existentes pela chave município/ano."""
    dados = ler_csv(caminho)
    inserir = sql_inserir("ref_populacao_municipio", CAMPOS_POPULACAO)
    atualizar = " AS novo ON DUPLICATE KEY UPDATE populacao = novo.populacao, arquivo_fonte = novo.arquivo_fonte"
    inserir_lotes(cursor, inserir + atualizar, dados)


def carregar_referencias(
    cursor, pasta_dbf: Path, caminho_zip: Path, csv_populacao: Path,
) -> tuple[set[str], ...]:
    """Carrega as referências e devolve os conjuntos de municípios, CIDs e procedimentos.

    Esses conjuntos permitem conferir as chaves do RD antes de cada INSERT.
    O chamador confirma a mesma transação para todos os catálogos.
    """
    referencias = []
    for tabela, colunas, membro in (
        ("ref_municipio", ("cod_municipio_datasus",), None),
        ("ref_cid", CAMPOS_CID, "DBF/S_CID.DBF"),
        ("ref_procedimentos", ("ip_cod", "ip_dscr"), "DBF/TB_SIGTAW.dbf"),
    ):
        consultar = f"SELECT `{colunas[0]}` FROM `{tabela}`"
        cursor.execute(consultar)
        codigos = {codigo for (codigo,) in cursor.fetchall()}
        if not codigos:
            if membro is None:
                carregar_municipios(cursor)
            else:
                with abrir_catalogo(pasta_dbf, caminho_zip, membro) as arquivo:
                    dados = ler_dbf(arquivo, membro, colunas)
                inserir_lotes(cursor, sql_inserir(tabela, colunas), dados)
            cursor.execute(consultar)
            codigos = {codigo for (codigo,) in cursor.fetchall()}
        referencias.append(codigos)
    carregar_dominios(cursor, pasta_dbf, caminho_zip)
    carregar_populacao(cursor, csv_populacao)
    return tuple(referencias)
