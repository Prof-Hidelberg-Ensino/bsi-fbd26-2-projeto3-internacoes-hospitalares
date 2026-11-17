"""Converte as linhas de sihsus_staging.stg_rd para as tabelas de sihsus."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from convert import converter_valor, ler_cabecalho_dbf
from load_ref_municipio import (
    RAIZ_PROJETO,
    adicionar_argumentos_mysql,
    carregar_municipios,
    conectar_mysql,
    sql_inserir,
)


PASTA_DBF = RAIZ_PROJETO / "docs/official_sources/TAB_SIH/DBF"
CAMPOS_GESTOR = ("GESTOR_CPF", "UF_ZI", "GESTOR_TP")
CAMPOS_ESTABELECIMENTO = (
    "CNES", "CGC_HOSP", "MUNIC_MOV_RD", "NATUREZA", "NAT_JUR", "GESTAO", "CNPJ_MANT",
)
CAMPOS_CID = (
    "cd_cod", "opc", "cat", "subcat", "cd_descr", "restrsexo", "campos_rad", "estadio", "repete_rad",
)
DIAGNOSTICOS = (
    ("DIAG_PRINC", None), ("DIAG_SECUN", None), ("CID_ASSO", None),
    *((f"DIAGSEC{i}", f"TPDISEC{i}") for i in range(1, 10)),
)
CAMPOS_TABELAS = {
    "paciente": (
        "id_paciente", "CEP", "MUNIC_RES", "NASC", "SEXO", "IDADE", "NACIONAL", "NUM_FILHOS",
        "INSTRU", "CBOR", "CNAER", "VINCPREV", "RACA_COR", "ETNIA", "COD_IDADE",
    ),
    "servicos": (
        "id_servicos", "VAL_SH", "VAL_SP", "VAL_SH_FED", "VAL_SP_FED", "VAL_SH_GES", "VAL_SP_GES",
        "VAL_SADT", "VAL_RN", "VAL_ACOMP", "VAL_ORTP", "VAL_SANGUE", "VAL_SADTSR", "VAL_TRANSP",
        "VAL_OBSANG", "VAL_PED1AC", "TOT_PT_SP",
    ),
    "aih": (
        "id_aih", "arquivo_origem", "linha_origem", "ANO_CMPT", "MES_CMPT", "N_AIH", "IDENT",
        "VAL_TOT", "US_TOT", "HOMONIMO", "SEQ_AIH5", "GESTOR_COD", "GESTOR_DT", "REGCT",
        "AUD_JUST", "SIS_JUST", "RUBRICA", "CPF_AUT", "SEQUENCIA", "REMESSA", "FONTE_ORC",
        "id_servicos", "id_gestor", "pendencias_rd",
    ),
    "internacao": (
        "id_internacao", "ESPEC", "DIAR_ACOM", "QT_DIARIAS", "DT_INTER", "DT_SAIDA", "COBRANCA",
        "IND_VDRL", "DIAS_PERM", "MORTE", "CAR_INT", "CID_NOTIF", "CONTRACEP1", "CONTRACEP2",
        "GESTRISCO", "INSC_PN", "INFEHOSP", "CID_MORTE", "VAL_UCI", "MARCA_UCI",
        "id_estabelecimento", "id_paciente", "id_aih",
    ),
    "procedimentos": (
        "id_procedimentos", "PROC_SOLIC", "PROC_REA", "NUM_PROC", "COMPLEX", "FINANC", "FAEC_TP",
        "id_internacao",
    ),
    "uti": (
        "id_uti", "UTI_MES_IN", "UTI_MES_AN", "UTI_MES_AL", "UTI_MES_TO", "MARCA_UTI",
        "UTI_INT_IN", "UTI_INT_AN", "UTI_INT_AL", "UTI_INT_TO", "VAL_UTI", "id_internacao",
    ),
}
COLUNAS_STAGING = (
    {c for campos in CAMPOS_TABELAS.values() for c in campos if c.isupper()}
    | set(CAMPOS_GESTOR)
    | (set(CAMPOS_ESTABELECIMENTO) - {"MUNIC_MOV_RD"})
    | {c for par in DIAGNOSTICOS for c in par if c is not None}
    | {"MUNIC_MOV", "stg_id", "arquivo_origem", "linha_origem"}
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
LIMITES_INTEIROS = {
    "IDADE": 100, "NUM_FILHOS": 100, "RUBRICA": 100000, "SEQUENCIA": 1000000000,
    "TOT_PT_SP": 1000000, "DIAR_ACOM": 1000, "QT_DIARIAS": 1000, "DIAS_PERM": 100000, "MORTE": 2,
    "UTI_MES_IN": 100, "UTI_MES_AN": 100, "UTI_MES_AL": 100, "UTI_MES_TO": 1000,
    "UTI_INT_IN": 100, "UTI_INT_AN": 100, "UTI_INT_AL": 100, "UTI_INT_TO": 1000,
}
LIMITES_MONETARIOS = {
    **dict.fromkeys(("VAL_SH", "VAL_SP", "VAL_SADT", "VAL_RN", "VAL_ACOMP", "VAL_ORTP", "VAL_SANGUE", "VAL_TRANSP"), 10**11),
    **dict.fromkeys(("VAL_SH_FED", "VAL_SP_FED", "VAL_SH_GES", "VAL_SP_GES", "VAL_UCI", "US_TOT"), 10**8),
    **dict.fromkeys(("VAL_SADTSR", "VAL_OBSANG", "VAL_PED1AC"), 10**9),
    "VAL_TOT": 10**12, "VAL_UTI": 10**6,
}
CENTAVOS = Decimal("0.01")
MESES = {f"{mes:02d}" for mes in range(1, 13)}
DOMINIOS = {
    "SEXO": {"1", "3"}, "COD_IDADE": {"0", "2", "3", "4", "5"}, "IDENT": {"1", "5"},
}


def ler_catalogo(caminho: Path, colunas: tuple[str, ...]) -> list[tuple]:
    with caminho.open("rb") as arquivo:
        campos, quantidade, inicio, tamanho = ler_cabecalho_dbf(arquivo)
        por_nome = {campo.nome.lower(): campo for campo in campos}
        if set(colunas) - por_nome.keys():
            raise ValueError(f"Campos esperados ausentes em {caminho.name}.")
        campos = [por_nome[coluna] for coluna in colunas]
        arquivo.seek(inicio)
        dados = []
        for indice in range(1, quantidade + 1):
            registro = arquivo.read(tamanho)
            if len(registro) != tamanho or registro[:1] not in (b" ", b"*"):
                raise ValueError(f"Registro {indice} incompleto ou inválido em {caminho.name}.")
            if registro[:1] == b" ":
                dados.append(tuple(
                    converter_valor(registro[c.inicio:c.inicio + c.tamanho], c.tipo, "latin-1").strip() or None
                    for c in campos
                ))
    if not dados:
        raise ValueError(f"{caminho} não contém registros de referência.")
    return dados


def carregar_referencias(cursor, pasta_dbf: Path) -> tuple[set[str], set[str], set[str]]:
    referencias = []
    for tabela, colunas, fonte in (
        ("ref_municipio", ("cod_municipio_datasus",), None),
        ("ref_cid", CAMPOS_CID, "S_CID.DBF"),
        ("ref_procedimentos", ("ip_cod", "ip_dscr"), "TB_SIGTAW.dbf"),
    ):
        chave = colunas[0]
        cursor.execute(f"SELECT `{chave}` FROM `{tabela}`")
        codigos = {codigo for (codigo,) in cursor.fetchall()}
        if not codigos:
            if fonte is None:
                carregar_municipios(cursor)
                cursor.execute(f"SELECT `{chave}` FROM `{tabela}`")
                codigos = {codigo for (codigo,) in cursor.fetchall()}
            else:
                dados = ler_catalogo(pasta_dbf / fonte, colunas)
                inserir = sql_inserir(tabela, colunas)
                for inicio in range(0, len(dados), 1000):
                    cursor.executemany(inserir, dados[inicio:inicio + 1000])
                codigos = {linha[0] for linha in dados}
        referencias.append(codigos)
    return tuple(referencias)


def registrar_pendencia(pendencias: dict, campo: str, bruto: str, motivo: str) -> None:
    pendencias[campo] = {"valor": bruto, "motivo": motivo}


def converter_data(campo: str, bruto: str, pendencias: dict) -> date | None:
    valor = bruto.strip()
    if not valor:
        return None
    try:
        if len(valor) == 8 and valor.isascii() and valor.isdigit() and valor[:4] >= "1000":
            return date(int(valor[:4]), int(valor[4:6]), int(valor[6:]))
    except ValueError:
        pass
    registrar_pendencia(pendencias, campo, bruto, "data RD fora do calendário ou do formato AAAAMMDD")
    return None


def resolver_codigo(campo: str, bruto: str, codigos: set[str], pendencias: dict, *, cid=False) -> str | None:
    codigo = bruto.strip()
    if not codigo.strip("0"):
        return None
    if cid and len(codigo) < 3:
        registrar_pendencia(pendencias, campo, bruto, "CID incompleto na origem")
    elif codigo in codigos:
        return codigo
    else:
        registrar_pendencia(pendencias, campo, bruto, "código ausente no catálogo de referência")
    return None


def converter_campos(registro: dict, pendencias: dict) -> None:
    for campo in ("NASC", "DT_INTER", "DT_SAIDA", "GESTOR_DT"):
        registro[campo] = converter_data(campo, registro[campo], pendencias)

    for campo, limite in LIMITES_INTEIROS.items():
        bruto = registro[campo]
        registro[campo] = None
        if bruto.strip():
            try:
                numero = int(bruto)
                if 0 <= numero < limite:
                    registro[campo] = numero
                    continue
            except ValueError:
                pass
            registrar_pendencia(pendencias, campo, bruto, "inteiro fora do domínio")

    for campo, limite in LIMITES_MONETARIOS.items():
        bruto = registro[campo]
        registro[campo] = None
        if bruto.strip():
            try:
                valor = Decimal(bruto)
                if valor.is_finite() and abs(valor) < limite and valor == valor.quantize(CENTAVOS):
                    registro[campo] = valor
                    continue
            except InvalidOperation:
                pass
            registrar_pendencia(pendencias, campo, bruto, "valor fora da precisão monetária")

    for campo, dominio in DOMINIOS.items():
        bruto = registro[campo]
        if bruto not in dominio:
            registro[campo] = None
            if bruto.strip():
                registrar_pendencia(pendencias, campo, bruto, "código fora do domínio")


def obter_id(cursor, cache: dict, inserir: str, chave: tuple, valores: tuple) -> int:
    if chave not in cache:
        cursor.execute(inserir, valores)
        cache[chave] = cursor.lastrowid
    return cache[chave]


def carregar_lote(cursor, linhas: list[dict], referencias, competencias, gestores, estabelecimentos) -> int:
    municipios, cids, procedimentos = referencias
    lotes = {tabela: [] for tabela in CAMPOS_TABELAS}
    diagnosticos = []
    total_com_pendencias = 0
    for linha in linhas:
        stg_id = linha["stg_id"]
        registro = linha.copy()
        pendencias = {}
        converter_campos(registro, pendencias)

        ano, mes = linha["ANO_CMPT"], linha["MES_CMPT"]
        if len(ano) == 4 and ano.isascii() and ano.isdigit() and ano != "0000" and mes in MESES:
            if (ano, mes) not in competencias:
                cursor.execute(
                    "INSERT INTO competencia (ano_cmpt, mes_cmpt) VALUES (%s, %s)"
                    " ON DUPLICATE KEY UPDATE mes_cmpt = mes_cmpt", (ano, mes),
                )
                competencias.add((ano, mes))
        else:
            registrar_pendencia(pendencias, "ANO_CMPT", ano, "competência inválida")
            registrar_pendencia(pendencias, "MES_CMPT", mes, "competência inválida")
            registro.update(ANO_CMPT=None, MES_CMPT=None)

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
                diagnosticos.append((codigo, tpdisec or None, campo, stg_id))

        # A chave da linha RD permite inserir os vínculos 1:1 em lote sem inferir IDs do MySQL.
        registro.update(
            id_paciente=stg_id, id_servicos=stg_id, id_aih=stg_id, id_internacao=stg_id,
            id_procedimentos=stg_id, id_uti=stg_id, FONTE_ORC=linha.get("FONTE_ORC"),
            pendencias_rd=json.dumps(pendencias, ensure_ascii=False) if pendencias else None,
        )
        total_com_pendencias += bool(pendencias)
        for tabela, campos in CAMPOS_TABELAS.items():
            lotes[tabela].append(tuple(registro[campo] for campo in campos))

    for tabela, valores in lotes.items():
        cursor.executemany(INSERCOES[tabela], valores)
    if diagnosticos:
        cursor.executemany(INSERIR_DIAGNOSTICO, diagnosticos)
    return total_com_pendencias


def carregar(conexao, pasta_dbf: Path, tamanho_lote: int) -> None:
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
        referencias = carregar_referencias(destino, pasta_dbf)
        conexao.commit()

        competencias = set()
        gestores = {}
        estabelecimentos = {}
        total = total_com_pendencias = 0
        for arquivo in arquivos:
            ultima_linha = -1
            novas = 0
            while True:
                origem.execute(
                    """
                    SELECT r.*
                    FROM sihsus_staging.stg_rd AS r
                    WHERE r.arquivo_origem = %s AND r.linha_origem > %s
                      AND NOT EXISTS (
                          SELECT 1 FROM aih AS a
                          WHERE a.arquivo_origem = r.arquivo_origem AND a.linha_origem = r.linha_origem
                      )
                    ORDER BY r.linha_origem LIMIT %s
                    """, (arquivo, ultima_linha, tamanho_lote),
                )
                linhas = origem.fetchall()
                if not linhas:
                    conexao.commit()
                    break
                ultima_linha = linhas[-1]["linha_origem"]
                try:
                    pendentes = carregar_lote(destino, linhas, referencias, competencias, gestores, estabelecimentos)
                    conexao.commit()
                except (Error, ValueError) as erro:
                    conexao.rollback()
                    primeira_linha = linhas[0]["linha_origem"]
                    raise ValueError(f"{arquivo}, linhas {primeira_linha}–{ultima_linha} | {erro}") from erro
                novas += len(linhas)
                total_com_pendencias += pendentes
            total += novas
            print(f"[OK] {arquivo} | {novas} nova(s) ocorrência(s)", flush=True)
        print(f"[OK] {total} ocorrência(s) carregada(s), {total_com_pendencias} com pendências de campos.")


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    adicionar_argumentos_mysql(parser)
    parser.add_argument("--dbf-dir", type=Path, default=PASTA_DBF, help="Pasta dos catálogos TAB_SIH")
    parser.add_argument("--batch-size", type=int, default=1000, help="Linhas por transação (padrão: 1000)")
    return parser


def main() -> int:
    parser = criar_parser()
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size precisa ser positivo")

    try:
        from mysql.connector import Error
    except ImportError:
        print("Instale as dependências com python -m pip install -r requirements.txt.", file=sys.stderr)
        return 1

    try:
        with conectar_mysql(args) as conexao:
            carregar(conexao, args.dbf_dir, args.batch_size)
    except (csv.Error, Error, OSError, ValueError) as erro:
        print(f"[ERRO] sihsus | {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
