"""Carrega as tabelas relacionais do SIH/SUS a partir do staging.

Carrega os catálogos primeiro e depois percorre os arquivos concluídos no
staging. Cada lote grava a AIH e seus vínculos juntos. A origem gravada na
AIH permite retomar a carga sem reinserir os lotes confirmados.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections.abc import Iterator
from pathlib import Path

from ..reference.reference_catalogs import CSV_POPULACAO, PASTA_DBF, TAB_SIH_ZIP, carregar_referencias
from .mysql import TAMANHO_LOTE, adicionar_argumentos_mysql, conectar_mysql, sql_inserir
from .rd_fields import (
    CAMPOS_ESTABELECIMENTO,
    CAMPOS_GESTOR,
    CAMPOS_TABELAS,
    COLUNAS_STAGING,
    DIAGNOSTICOS,
    MESES,
    converter_campos,
    registrar_pendencia,
    resolver_codigo,
)


INSERCOES = {tabela: sql_inserir(tabela, colunas) for tabela, colunas in CAMPOS_TABELAS.items()}
INSERIR_GESTOR = (
    sql_inserir("gestor", CAMPOS_GESTOR)
    + " ON DUPLICATE KEY UPDATE id_gestor = LAST_INSERT_ID(id_gestor)"
)
INSERIR_ESTABELECIMENTO = (
    sql_inserir("estabelecimento", (*CAMPOS_ESTABELECIMENTO, "MUNIC_MOV"))
    + " AS novo ON DUPLICATE KEY UPDATE id_estabelecimento = LAST_INSERT_ID(id_estabelecimento),"
    " munic_mov = novo.munic_mov"
)
INSERIR_DIAGNOSTICO = sql_inserir("diagnostico", ("cd_cod", "tpdisec", "tipo_diagnostico", "id_internacao"))
CONSULTAR_LOTE = """
    SELECT r.*
    FROM sihsus_staging.stg_rd AS r
    WHERE r.arquivo_origem = %s AND r.linha_origem > %s
      AND NOT EXISTS (
          SELECT 1 FROM aih AS a
          WHERE a.arquivo_origem = r.arquivo_origem AND a.linha_origem = r.linha_origem
      )
    ORDER BY r.linha_origem LIMIT %s
"""


def obter_id(cursor, cache: dict, inserir: str, chave: tuple, valores: tuple) -> int:
    """Reaproveita o identificador de um perfil quando a chave natural se repete."""
    if chave not in cache:
        cursor.execute(inserir, valores)
        cache[chave] = cursor.lastrowid
    return cache[chave]


def registrar_competencia(cursor, registro: dict, competencias: set, pendencias: dict) -> None:
    """Grava um período válido uma vez e registra períodos inválidos como pendência."""
    ano, mes = registro["ANO_CMPT"], registro["MES_CMPT"]
    if len(ano) == 4 and ano.isascii() and ano.isdigit() and ano != "0000" and mes in MESES:
        if (ano, mes) not in competencias:
            cursor.execute(
                "INSERT INTO competencia (ano_cmpt, mes_cmpt) VALUES (%s, %s)"
                " ON DUPLICATE KEY UPDATE mes_cmpt = mes_cmpt", (ano, mes),
            )
            competencias.add((ano, mes))
        return
    registrar_pendencia(pendencias, "ANO_CMPT", ano, "competência inválida")
    registrar_pendencia(pendencias, "MES_CMPT", mes, "competência inválida")
    registro.update(ANO_CMPT=None, MES_CMPT=None)


def gerar_diagnosticos(linha: dict, cids: set[str], pendencias: dict) -> Iterator[tuple]:
    """Gera os diagnósticos válidos na ordem dos campos RD e anota classificações inválidas."""
    for campo, campo_tp in DIAGNOSTICOS:
        codigo = resolver_codigo(campo, linha[campo], cids, pendencias, cid=True)
        tpdisec = linha[campo_tp].strip() if campo_tp else ""
        if tpdisec:
            if codigo is None and (tpdisec != "0" or campo in pendencias):
                registrar_pendencia(pendencias, campo_tp, linha[campo_tp], "sem CID validado no mesmo slot")
            elif tpdisec not in {"0", "1", "2"}:
                registrar_pendencia(pendencias, campo_tp, linha[campo_tp], "classificação fora do domínio")
                tpdisec = ""
        if codigo is not None:
            yield codigo, tpdisec or None, campo, linha["stg_id"]


def carregar_lote(cursor, linhas: list[dict], referencias, competencias, gestores, estabelecimentos) -> int:
    """Valida cada linha, separa seus campos por tabela e envia as inserções em lote."""
    municipios, cids, procedimentos = referencias
    lotes = {tabela: [] for tabela in CAMPOS_TABELAS}
    diagnosticos = []
    total_com_pendencias = 0
    for linha in linhas:
        stg_id = linha["stg_id"]
        registro = linha.copy()
        pendencias = {}
        converter_campos(registro, pendencias)
        registrar_competencia(cursor, registro, competencias, pendencias)

        gestor = tuple(linha[c].rstrip(" ") for c in CAMPOS_GESTOR)
        registro["id_gestor"] = obter_id(cursor, gestores, INSERIR_GESTOR, gestor, gestor)
        registro["MUNIC_MOV_RD"] = linha["MUNIC_MOV"]
        estabelecimento = tuple(registro[c].rstrip(" ") for c in CAMPOS_ESTABELECIMENTO)
        munic_mov = resolver_codigo("MUNIC_MOV", linha["MUNIC_MOV"], municipios, pendencias)
        registro["id_estabelecimento"] = obter_id(
            cursor, estabelecimentos, INSERIR_ESTABELECIMENTO, estabelecimento, (*estabelecimento, munic_mov),
        )

        registro["MUNIC_RES"] = resolver_codigo("MUNIC_RES", linha["MUNIC_RES"], municipios, pendencias)
        for campo in ("PROC_SOLIC", "PROC_REA"):
            registro[campo] = resolver_codigo(campo, linha[campo], procedimentos, pendencias)
        for campo in ("CID_NOTIF", "CID_MORTE"):
            registro[campo] = resolver_codigo(campo, linha[campo], cids, pendencias, cid=True)
        diagnosticos.extend(gerar_diagnosticos(linha, cids, pendencias))

        # A chave da linha RD permite inserir os vínculos 1:1 em lote sem inferir IDs do MySQL.
        registro.update(
            id_paciente=stg_id, id_servicos=stg_id, id_aih=stg_id, id_internacao=stg_id,
            id_procedimentos=stg_id, id_uti=stg_id, FONTE_ORC=linha.get("FONTE_ORC"),
            pendencias_rd=json.dumps(pendencias, ensure_ascii=False) if pendencias else None,
        )
        total_com_pendencias += bool(pendencias)
        for tabela, campos in CAMPOS_TABELAS.items():
            # Os campos textuais opcionais usam NULL quando o RD só traz espaços.
            lotes[tabela].append(tuple(
                None if campo != "N_AIH" and isinstance(registro[campo], str) and not registro[campo].strip()
                else registro[campo]
                for campo in campos
            ))

    for tabela, valores in lotes.items():
        cursor.executemany(INSERCOES[tabela], valores)
    if diagnosticos:
        cursor.executemany(INSERIR_DIAGNOSTICO, diagnosticos)
    return total_com_pendencias


def consultar_lotes(cursor, arquivo: str, tamanho_lote: int) -> Iterator[list[dict]]:
    """Percorre o arquivo pelo número da linha e lê apenas ocorrências ainda sem AIH."""
    ultima_linha = -1
    while True:
        cursor.execute(CONSULTAR_LOTE, (arquivo, ultima_linha, tamanho_lote))
        linhas = cursor.fetchall()
        if not linhas:
            return
        ultima_linha = linhas[-1]["linha_origem"]
        yield linhas


def carregar(
    conexao, pasta_dbf: Path, tamanho_lote: int,
    caminho_zip: Path = TAB_SIH_ZIP, csv_populacao: Path = CSV_POPULACAO,
) -> None:
    """Percorre origens concluídas e retoma a partir das linhas ainda sem AIH."""
    from mysql.connector import Error, errorcode

    with conexao.cursor() as destino, conexao.cursor(dictionary=True) as origem:
        destino.execute("SELECT GET_LOCK('sihsus.load_rd', 0)")
        if destino.fetchone()[0] != 1:
            raise ValueError("Outra carga do SIHSUS está em execução neste servidor.")
        # O lock da sessão é liberado ao fechar a conexão.
        destino.execute("SHOW COLUMNS FROM sihsus_staging.stg_rd")
        colunas = {coluna[0] for coluna in destino.fetchall()}
        inesperadas = colunas - COLUNAS_STAGING
        ausentes = COLUNAS_STAGING - colunas - {"FONTE_ORC"}
        if inesperadas or ausentes:
            raise ValueError(f"Layout RD incompatível. Sem mapeamento: {sorted(inesperadas)}. Ausentes: {sorted(ausentes)}.")
        try:
            destino.execute("SELECT arquivo_origem, linha_origem, id_gestor, pendencias_rd FROM aih LIMIT 0")
            destino.fetchall()
        except Error as erro:
            if erro.errno in (errorcode.ER_BAD_FIELD_ERROR, errorcode.ER_NO_SUCH_TABLE):
                raise ValueError("O destino precisa da estrutura atual de database/sql/sihsus.sql.") from erro
            raise
        destino.execute("SELECT arquivo_origem FROM sihsus_staging.stg_arquivos ORDER BY arquivo_origem")
        arquivos = [arquivo for (arquivo,) in destino.fetchall()]
        referencias = carregar_referencias(destino, pasta_dbf, caminho_zip, csv_populacao)
        conexao.commit()

        competencias = set()
        gestores = {}
        estabelecimentos = {}
        total = total_com_pendencias = 0
        for arquivo in arquivos:
            novas = 0
            for linhas in consultar_lotes(origem, arquivo, tamanho_lote):
                try:
                    pendentes = carregar_lote(destino, linhas, referencias, competencias, gestores, estabelecimentos)
                    conexao.commit()
                except (Error, ValueError) as erro:
                    conexao.rollback()
                    primeira_linha = linhas[0]["linha_origem"]
                    ultima_linha = linhas[-1]["linha_origem"]
                    raise ValueError(f"{arquivo}, linhas {primeira_linha}–{ultima_linha} | {erro}") from erro
                novas += len(linhas)
                total_com_pendencias += pendentes
            conexao.commit()
            total += novas
            print(f"[OK] {arquivo} | {novas} nova(s) ocorrência(s)", flush=True)
        print(f"[OK] {total} ocorrência(s) carregada(s), {total_com_pendencias} com pendências de campos.")


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    adicionar_argumentos_mysql(parser)
    parser.add_argument("--dbf-dir", type=Path, default=PASTA_DBF, help="Pasta opcional dos DBFs extraídos do TAB_SIH")
    parser.add_argument("--tab-sih-zip", type=Path, default=TAB_SIH_ZIP, help="ZIP dos catálogos TAB_SIH")
    parser.add_argument("--population-csv", type=Path, default=CSV_POPULACAO, help="CSV de estimativas municipais do IBGE")
    parser.add_argument("--batch-size", type=int, default=TAMANHO_LOTE, help="Linhas por transação (padrão: %(default)s)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = criar_parser()
    args = parser.parse_args(argv)
    if args.batch_size < 1:
        parser.error("--batch-size precisa ser positivo")
    if not 1 <= args.port <= 65535:
        parser.error("--port deve estar entre 1 e 65535")

    try:
        from mysql.connector import Error
    except ImportError:
        print("Instale as dependências com python -m pip install -r requirements.txt.", file=sys.stderr)
        return 1

    try:
        with conectar_mysql(args) as conexao:
            carregar(conexao, args.dbf_dir, args.batch_size, args.tab_sih_zip, args.population_csv)
    except (csv.Error, Error, OSError, ValueError) as erro:
        print(f"[ERRO] sihsus | {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
