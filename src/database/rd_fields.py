"""Mapeamento dos campos RD e validações para a carga relacional.

O staging guarda o texto de origem. Na carga relacional, valores fora dos
domínios esperados podem virar NULL e ser anotados em aih.pendencias_rd.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation


# Campos do layout de origem descartados antes da inserção no staging.
CAMPOS_RD_EXCLUIDOS = frozenset({
    "UTI_MES_IN", "UTI_MES_AN", "UTI_MES_AL", "UTI_INT_IN", "UTI_INT_AN", "UTI_INT_AL",
    "VAL_SADT", "VAL_RN", "VAL_ACOMP", "VAL_ORTP", "VAL_SANGUE", "VAL_SADTSR",
    "VAL_TRANSP", "VAL_OBSANG", "VAL_PED1AC", "DIAG_SECUN", "RUBRICA", "NUM_PROC",
    "TOT_PT_SP", "CPF_AUT", "SEQUENCIA", "REMESSA",
})

CAMPOS_GESTOR = ("GESTOR_CPF", "UF_ZI", "GESTOR_TP")
CAMPOS_ESTABELECIMENTO = (
    "CNES", "CGC_HOSP", "MUNIC_MOV_RD", "NATUREZA", "NAT_JUR", "GESTAO", "CNPJ_MANT",
)
# Cada par identifica um CID da linha RD e, quando aplicável, a classificação.
DIAGNOSTICOS = (
    ("DIAG_PRINC", None), ("CID_ASSO", None),
    *((f"DIAGSEC{i}", f"TPDISEC{i}") for i in range(1, 10)),
)
# A ordem do mapeamento também é a ordem de inserção das tabelas com FKs.
CAMPOS_TABELAS = {
    "paciente": (
        "id_paciente", "CEP", "MUNIC_RES", "NASC", "SEXO", "IDADE", "NACIONAL", "NUM_FILHOS",
        "INSTRU", "CBOR", "CNAER", "VINCPREV", "RACA_COR", "ETNIA", "COD_IDADE",
    ),
    "servicos": (
        "id_servicos", "VAL_SH", "VAL_SP", "VAL_SH_FED", "VAL_SP_FED", "VAL_SH_GES", "VAL_SP_GES",
    ),
    "aih": (
        "id_aih", "arquivo_origem", "linha_origem", "ANO_CMPT", "MES_CMPT", "N_AIH", "IDENT",
        "VAL_TOT", "US_TOT", "HOMONIMO", "SEQ_AIH5", "GESTOR_COD", "GESTOR_DT", "REGCT",
        "AUD_JUST", "SIS_JUST", "FONTE_ORC",
        "id_servicos", "id_gestor", "pendencias_rd",
    ),
    "internacao": (
        "id_internacao", "ESPEC", "DIAR_ACOM", "QT_DIARIAS", "DT_INTER", "DT_SAIDA", "COBRANCA",
        "IND_VDRL", "DIAS_PERM", "MORTE", "CAR_INT", "CID_NOTIF", "CONTRACEP1", "CONTRACEP2",
        "GESTRISCO", "INSC_PN", "INFEHOSP", "CID_MORTE", "VAL_UCI", "MARCA_UCI",
        "id_estabelecimento", "id_paciente", "id_aih",
    ),
    "procedimentos": (
        "id_procedimentos", "PROC_SOLIC", "PROC_REA", "COMPLEX", "FINANC", "FAEC_TP",
        "id_internacao",
    ),
    "uti": (
        "id_uti", "UTI_MES_TO", "MARCA_UTI", "UTI_INT_TO", "VAL_UTI", "id_internacao",
    ),
}
# Os nomes em maiúsculas preservam o vínculo explícito com os campos do RD.
COLUNAS_STAGING = (
    {c for campos in CAMPOS_TABELAS.values() for c in campos if c.isupper()}
    | set(CAMPOS_GESTOR)
    | (set(CAMPOS_ESTABELECIMENTO) - {"MUNIC_MOV_RD"})
    | {c for par in DIAGNOSTICOS for c in par if c is not None}
    | {"MUNIC_MOV", "stg_id", "arquivo_origem", "linha_origem"}
)

# Limites superiores exclusivos, coerentes com a precisão do DDL e com MORTE 0/1.
LIMITES_INTEIROS = {
    "IDADE": 100, "NUM_FILHOS": 100, "DIAR_ACOM": 1000, "QT_DIARIAS": 1000,
    "DIAS_PERM": 100000, "MORTE": 2, "UTI_MES_TO": 1000, "UTI_INT_TO": 1000,
}
LIMITES_MONETARIOS = {
    "VAL_SH": 10**11, "VAL_SP": 10**11,
    **dict.fromkeys(("VAL_SH_FED", "VAL_SP_FED", "VAL_SH_GES", "VAL_SP_GES", "VAL_UCI", "US_TOT"), 10**8),
    "VAL_TOT": 10**12, "VAL_UTI": 10**6,
}
CENTAVOS = Decimal("0.01")
MESES = {f"{mes:02d}" for mes in range(1, 13)}
DOMINIOS = {
    "SEXO": {"1", "3"}, "COD_IDADE": {"0", "2", "3", "4", "5"}, "IDENT": {"1", "5"},
}


def registrar_pendencia(pendencias: dict, campo: str, bruto: str, motivo: str) -> None:
    pendencias[campo] = {"valor": bruto, "motivo": motivo}


def converter_data(campo: str, bruto: str, pendencias: dict) -> date | None:
    """Converte AAAAMMDD e registra datas inválidas com o texto original."""
    valor = bruto.strip()
    if not valor:
        return None
    if len(valor) == 8 and valor.isascii() and valor.isdigit() and valor[:4] >= "1000":
        try:
            return date(int(valor[:4]), int(valor[4:6]), int(valor[6:]))
        except ValueError:
            pass
    registrar_pendencia(pendencias, campo, bruto, "data RD fora do calendário ou do formato AAAAMMDD")
    return None


def resolver_codigo(
    campo: str, bruto: str, codigos: set[str], pendencias: dict, *, cid: bool = False,
) -> str | None:
    """Valida o código no catálogo e trata espaços e zeros como marcadores de ausência."""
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
    """Aplica os tipos do modelo sem arredondar ou preencher valores ausentes."""
    for campo in ("NASC", "DT_INTER", "DT_SAIDA", "GESTOR_DT"):
        registro[campo] = converter_data(campo, registro[campo], pendencias)

    for campo, limite in LIMITES_INTEIROS.items():
        bruto = registro[campo]
        registro[campo] = None
        if not bruto.strip():
            continue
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
        if not bruto.strip():
            continue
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
