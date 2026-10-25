# Relacionamentos
| Tabela origem | Campo | Tabela referenciada | Campo referenciado |
|---|---|---|---|
| `Obito` | `Internacao_id` | `Internacao` | `id` |
| `Internacao` | `AIH_N_AIH` | `AIH` | `N_AIH` |
| `Internacao` | `Paciente_id` | `Paciente` | `id` |
| `Internacao` | `Estabelecimento_CNES` | `Estabelecimento` | `CNES` |
| `AIH` | `Competencia_ANO_CMPT`, `Competencia_MES_CMPT` | `Competencia` | `ANO_CMPT`, `MES_CMPT` |
| `Acompanhante_has_Internacao` | `Acompanhante_idAcompanhante` | `Acompanhante` | `idAcompanhante` |
| `Acompanhante_has_Internacao` | `Internacao_id` | `Internacao` | `id` |
| `UTI` | `Estabelecimento_CNES` | `Estabelecimento` | `CNES` |


# Dicionário de Dados — SIH/SUS

## Internacao

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `id` | `INT` | PK | Identificador da internação. |
| `CAR_INT` | `CHAR(2)` |  | Caráter da internação. |
| `SEQ_AIH5` | `CHAR(3)` |  | Campo de sequência da AIH. A confirmar na documentação do DATASUS. |
| `MARCA_UCI` | `CHAR(2)` |  | Indicador relacionado à UCI. A confirmar na documentação do DATASUS. |
| `AIH_N_AIH` | `CHAR(13)` | FK | Referência à AIH da internação. |
| `Paciente_id` | `INT` | FK | Referência ao paciente associado à internação. |
| `Estabelecimento_CNES` | `CHAR(7)` | FK | Referência ao estabelecimento pelo código CNES. |
| `DI_INTER` | `CHAR(8)` |  | Data de internação. |
| `DT_SAIDA` | `CHAR(8)` |  | Data de saída da internação. |
| `DIAS_PERM` | `DECIMAL(5)` |  | Quantidade de dias de permanência. |
| `MORTE` | `DECIMAL(1)` |  | Indicador de ocorrência de morte. |

---

## AIH
Autorização de Internação Hospitalar (AIH) é o documento oficial do Sistema Único de Saúde (SUS) usado para registrar, autorizar e pagar as internações hospitalares na rede pública ou conveniada.

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `N_AIH` | `CHAR(13)` | PK | Número da Autorização de Internação Hospitalar (AIH). |
| `IDENT` | `CHAR(1)` |  | Identificação do tipo da AIH. |
| `VAL_TOT` | `DECIMAL(14,2)` |  | Valor total associado à AIH. |
| `Competencia_ANO_CMPT` | `CHAR(4)` | FK | Ano da competência da AIH. |
| `Competencia_MES_CMPT` | `CHAR(2)` | FK | Mês da competência da AIH. |

---

## Competencia

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `ANO_CMPT` | `CHAR(4)` | PK | Ano de competência/processamento. |
| `MES_CMPT` | `CHAR(2)` | PK | Mês de competência/processamento. |

> A chave primária da tabela é composta por `ANO_CMPT` + `MES_CMPT`.

---

## Acompanhante

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `idAcompanhante` | `INT` | PK | Identificador do registro de acompanhante. |
| `DIAR_ACOM` | `DECIMAL(3)` |  | Campo referente a diárias de acompanhante. A confirmar na documentação do DATASUS. |
| `QT_DIARIAS` | `DECIMAL(3)` |  | Quantidade de diárias. |

---

## Acompanhante_has_Internacao

Tabela associativa entre `Acompanhante` e `Internacao`.

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `Acompanhante_idAcompanhante` | `INT` | PK/FK | Referência a `Acompanhante.idAcompanhante`. |
| `Internacao_id` | `INT` | PK/FK | Referência a `Internacao.id`. |

> A chave primária é composta pelos dois campos.

---

## UTI

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `idUTI` | `INT` | PK | Identificador do registro de UTI. |
| `UTI_MES_IN` | `DECIMAL(2)` |  | Campo `UTI_MES_IN` da fonte. A confirmar na documentação do DATASUS. |
| `UTI_MES_AN` | `DECIMAL(2)` |  | Campo `UTI_MES_AN` da fonte. A confirmar na documentação do DATASUS. |
| `UTI_MES_AL` | `DECIMAL(2)` |  | Campo `UTI_MES_AL` da fonte. A confirmar na documentação do DATASUS. |
| `UTI_MES_TO` | `DECIMAL(3)` |  | Campo `UTI_MES_TO` da fonte. A confirmar na documentação do DATASUS. |
| `MARCA_UTI` | `CHAR(2)` |  | Indicador relacionado à utilização de UTI. A confirmar na documentação do DATASUS. |
| `UTI_INT_IN` | `DECIMAL(2)` |  | Campo `UTI_INT_IN` da fonte. A confirmar na documentação do DATASUS. |
| `UTI_INT_AN` | `DECIMAL(2)` |  | Campo `UTI_INT_AN` da fonte. A confirmar na documentação do DATASUS. |
| `UTI_INT_AL` | `DECIMAL(2)` |  | Campo `UTI_INT_AL` da fonte. A confirmar na documentação do DATASUS. |
| `UTI_INT_TO` | `DECIMAL(3)` |  | Campo `UTI_INT_TO` da fonte. A confirmar na documentação do DATASUS. |
| `VAL_UTI` | `DECIMAL(8,2)` |  | Valor relacionado à UTI. |
| `Estabelecimento_CNES` | `CHAR(7)` | FK | Referência ao estabelecimento pelo código CNES. |

---

## Estabelecimento

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `CGC_HOSP` | `VARCHAR(45)` |  | Identificador CGC/CNPJ do hospital conforme modelado. |
| `NATUREZA` | `CHAR(2)` |  | Código de natureza do estabelecimento. |
| `NAT_JUR` | `CHAR(4)` |  | Código de natureza jurídica. |
| `GESTAO` | `CHAR(1)` |  | Tipo/forma de gestão. |
| `MUNIC_MOV` | `CHAR(6)` |  | Código do município de movimento conforme modelado. |
| `CNES` | `CHAR(7)` | PK | Código CNES do estabelecimento. |
| `CNPJ_MANT` | `CHAR(14)` |  | CNPJ da entidade mantenedora. |

---

## Diagnostico

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `idDiagnostico` | `INT` | PK | Identificador do registro de diagnóstico. |
| `DIAG_PRINC` | `CHAR(4)` |  | Código do diagnóstico principal. |
| `DIAG_SECUN` | `CHAR(4)` |  | Código do diagnóstico secundário. |
| `CID_ASSO` | `VARCHAR(45)` |  | Código CID associado. |

---

## Paciente

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `id` | `INT` | PK | Identificador do paciente. |
| `CEP` | `CHAR(8)` |  | CEP do paciente. |
| `MUNIC_RES` | `CHAR(6)` |  | Código do município de residência. |
| `NASC` | `CHAR(8)` |  | Data de nascimento. |
| `SEXO` | `CHAR(1)` |  | Sexo do paciente. |
| `IDADE` | `DECIMAL(2)` |  | Idade do paciente. |
| `NACIONAL` | `CHAR(2)` |  | Código de nacionalidade. |
| `NUM_FILHOS` | `DECIMAL(2)` |  | Número de filhos. |
| `INSTRU` | `CHAR(1)` |  | Código de grau de instrução. |
| `CBOR` | `CHAR(3)` |  | Código relacionado à ocupação. A confirmar na documentação do DATASUS. |
| `CNAER` | `CHAR(3)` |  | Código relacionado à atividade econômica. A confirmar na documentação do DATASUS. |
| `VINCPREV` | `CHAR(1)` |  | Código de vínculo previdenciário. |
| `RACA_COR` | `CHAR(4)` |  | Código de raça/cor. |
| `ETNIA` | `CHAR(4)` |  | Código de etnia. |

---

## Procedimentos

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `idProcedimentos` | `INT` | PK | Identificador do registro de procedimentos. |
| `PROC_SOLIC` | `CHAR(10)` |  | Código do procedimento solicitado. |
| `PROC_REA` | `CHAR(10)` |  | Código do procedimento realizado. |
| `INFEHOSP` | `CHAR(1)` |  | Indicador relacionado à infecção hospitalar. A confirmar na documentação do DATASUS. |
| `COMPLEX` | `CHAR(2)` |  | Código de complexidade do procedimento. |
| `FINANC` | `CHAR(2)` |  | Código de financiamento. |
| `FAEC_TP` | `CHAR(6)` |  | Tipo/código FAEC. A confirmar na documentação do DATASUS. |
| `REGCT` | `CHAR(4)` |  | Campo `REGCT` da fonte. A confirmar na documentação do DATASUS. |

---

## Servicos

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `idServicos` | `INT` | PK | Identificador do registro de serviços. |
| `VAL_SH` | `DECIMAL(13,2)` |  | Valor de serviços hospitalares. |
| `VAL_SP` | `DECIMAL(13,2)` |  | Valor de serviços profissionais. |

---

## Obito

| Campo | Tipo | Chave | Descrição |
|---|---|---|---|
| `id` | `INT` | PK | Identificador do registro de óbito. |
| `CID_NOTIF` | `VARCHAR(45)` |  | Código CID relacionado à notificação. |
| `Internacao_id` | `INT` | FK | Referência à internação associada ao óbito. |
| `CONTRACEP1` | `CHAR(2)` |  | Campo `CONTRACEP1` da fonte. A confirmar na documentação do DATASUS. |
| `CONTRACEP2` | `CHAR(2)` |  | Campo `CONTRACEP2` da fonte. A confirmar na documentação do DATASUS. |
| `GESTRISCO` | `CHAR(1)` |  | Campo relacionado à gestação de risco. A confirmar na documentação do DATASUS. |
| `INSC_PN` | `CHAR(12)` |  | Campo `INSC_PN` da fonte. A confirmar na documentação do DATASUS. |
| `GESTOR_COD` | `CHAR(3)` |  | Código do gestor. |
| `CID_MORTE` | `VARCHAR(45)` |  | Código CID associado à causa da morte. |

---
