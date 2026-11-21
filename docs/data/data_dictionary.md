# Dicionário físico do SIH/SUS


## `sihsus_staging`

### `stg_arquivos`

Uma linha por arquivo RD com carga bruta concluída.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `arquivo_origem` | `CHAR(8)` | Não | Nome do CSV | Nome RD sem extensão, no padrão RDUFAAMM. |
| `total_linhas` | `INT UNSIGNED` | Não | Contagem do carregador | Número de linhas de dados confirmadas na carga. |
| `carregado_em` | `TIMESTAMP` | Não | Relógio do MySQL | Data e hora da carga no banco. |
| `nome_csv` | `VARCHAR(12)` | Sim | Nome do arquivo importado | Nome com extensão do CSV. Pode ser NULL em cargas antigas. |
| `tipo` | `CHAR(2)` | Sim | Nome do arquivo | Tipo DATASUS extraído do nome. O staging aceita `RD`. |
| `uf` | `CHAR(2)` | Sim | Nome do arquivo | UF extraída do nome do CSV. |
| `ano_arquivo` | `SMALLINT UNSIGNED` | Sim | Nome do arquivo | Ano completo do arquivo, de 2000 a 2099. |
| `mes_arquivo` | `TINYINT UNSIGNED` | Sim | Nome do arquivo | Mês do arquivo, de 1 a 12. |
| `tamanho_csv` | `BIGINT UNSIGNED` | Sim | Arquivo lido pelo carregador | Tamanho do CSV em bytes. |
| `sha256_csv` | `CHAR(64)` | Sim | Bytes do CSV | Identificador SHA-256 em 64 caracteres hexadecimais. |

- Chave primária em `arquivo_origem`.
- Consistência de `ano_arquivo` e `mes_arquivo` validada por `ck_stg_arquivos_metadados_periodo`; `tipo` é validado por `ck_stg_arquivos_metadados_tipo`.

### `stg_rd`

Uma linha por registro ativo do RD, com seus valores de entrada em texto.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `UF_ZI` | `VARCHAR(6)` | Não | `RD.UF_ZI` | Código do gestor, que também pode representar uma UF. |
| `ANO_CMPT` | `VARCHAR(4)` | Não | `RD.ANO_CMPT` | Ano de processamento da AIH, no formato aaaa. |
| `MES_CMPT` | `VARCHAR(2)` | Não | `RD.MES_CMPT` | Mês de processamento da AIH, no formato mm. |
| `ESPEC` | `VARCHAR(2)` | Não | `RD.ESPEC` | Especialidade do Leito. |
| `CGC_HOSP` | `VARCHAR(14)` | Não | `RD.CGC_HOSP` | CNPJ do Estabelecimento. |
| `N_AIH` | `VARCHAR(13)` | Não | `RD.N_AIH` | Número da AIH. |
| `IDENT` | `VARCHAR(1)` | Não | `RD.IDENT` | Identificação do tipo da AIH. |
| `CEP` | `VARCHAR(8)` | Não | `RD.CEP` | CEP do paciente. |
| `MUNIC_RES` | `VARCHAR(6)` | Não | `RD.MUNIC_RES` | Município de Residência do Paciente. |
| `NASC` | `VARCHAR(8)` | Não | `RD.NASC` | Data de nascimento do paciente (aaaammdd). |
| `SEXO` | `VARCHAR(1)` | Não | `RD.SEXO` | Sexo do paciente. |
| `UTI_MES_TO` | `VARCHAR(3)` | Não | `RD.UTI_MES_TO` | Total de diárias de UTI informado no RD. |
| `MARCA_UTI` | `VARCHAR(2)` | Não | `RD.MARCA_UTI` | Indica qual o tipo de UTI utilizada pelo paciente. |
| `UTI_INT_TO` | `VARCHAR(3)` | Não | `RD.UTI_INT_TO` | Total de diárias em unidade intermediária informado no RD. |
| `DIAR_ACOM` | `VARCHAR(3)` | Não | `RD.DIAR_ACOM` | Quantidade de diárias de acompanhante. |
| `QT_DIARIAS` | `VARCHAR(3)` | Não | `RD.QT_DIARIAS` | Quantidade de diárias. |
| `PROC_SOLIC` | `VARCHAR(10)` | Não | `RD.PROC_SOLIC` | Procedimento solicitado. |
| `PROC_REA` | `VARCHAR(10)` | Não | `RD.PROC_REA` | Procedimento realizado. |
| `VAL_SH` | `VARCHAR(13)` | Não | `RD.VAL_SH` | Valor de serviços hospitalares. |
| `VAL_SP` | `VARCHAR(13)` | Não | `RD.VAL_SP` | Valor de serviços profissionais. |
| `VAL_TOT` | `VARCHAR(14)` | Não | `RD.VAL_TOT` | Valor total da AIH. |
| `VAL_UTI` | `VARCHAR(8)` | Não | `RD.VAL_UTI` | Valor de UTI. |
| `US_TOT` | `VARCHAR(10)` | Não | `RD.US_TOT` | Valor total em dólares, conforme a origem. |
| `DT_INTER` | `VARCHAR(8)` | Não | `RD.DT_INTER` | Data de internação no formato aaammdd. |
| `DT_SAIDA` | `VARCHAR(8)` | Não | `RD.DT_SAIDA` | Data de saída, no formato aaaammdd. |
| `DIAG_PRINC` | `VARCHAR(4)` | Não | `RD.DIAG_PRINC` | Código do diagnóstico principal (CID10). |
| `COBRANCA` | `VARCHAR(2)` | Não | `RD.COBRANCA` | Motivo de Saída/Permanência da internação. |
| `NATUREZA` | `VARCHAR(2)` | Não | `RD.NATUREZA` | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. |
| `NAT_JUR` | `VARCHAR(4)` | Não | `RD.NAT_JUR` | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA. |
| `GESTAO` | `VARCHAR(1)` | Não | `RD.GESTAO` | Indica o tipo de gestão do hospital. |
| `IND_VDRL` | `VARCHAR(1)` | Não | `RD.IND_VDRL` | Indica exame VDRL. |
| `MUNIC_MOV` | `VARCHAR(6)` | Não | `RD.MUNIC_MOV` | Município do Estabelecimento. |
| `COD_IDADE` | `VARCHAR(1)` | Não | `RD.COD_IDADE` | Unidade de medida da idade. |
| `IDADE` | `VARCHAR(2)` | Não | `RD.IDADE` | Idade. |
| `DIAS_PERM` | `VARCHAR(5)` | Não | `RD.DIAS_PERM` | Dias de Permanência. |
| `MORTE` | `VARCHAR(1)` | Não | `RD.MORTE` | Indica Óbito. |
| `NACIONAL` | `VARCHAR(3)` | Não | `RD.NACIONAL` | Código da nacionalidade do paciente. |
| `CAR_INT` | `VARCHAR(2)` | Não | `RD.CAR_INT` | Caráter da internação. |
| `HOMONIMO` | `VARCHAR(1)` | Não | `RD.HOMONIMO` | Indicador se o paciente da AIH é homônimo do paciente de outra AIH. |
| `NUM_FILHOS` | `VARCHAR(2)` | Não | `RD.NUM_FILHOS` | Número de filhos do paciente. |
| `INSTRU` | `VARCHAR(1)` | Não | `RD.INSTRU` | Grau de instrução do paciente. |
| `CID_NOTIF` | `VARCHAR(4)` | Não | `RD.CID_NOTIF` | CID de Notificação. |
| `CONTRACEP1` | `VARCHAR(2)` | Não | `RD.CONTRACEP1` | Tipo de contraceptivo utilizado. |
| `CONTRACEP2` | `VARCHAR(2)` | Não | `RD.CONTRACEP2` | Segundo tipo de contraceptivo utilizado. |
| `GESTRISCO` | `VARCHAR(1)` | Não | `RD.GESTRISCO` | Indicador se é gestante de risco. |
| `INSC_PN` | `VARCHAR(12)` | Não | `RD.INSC_PN` | Número da gestante no pré-natal. |
| `SEQ_AIH5` | `VARCHAR(3)` | Não | `RD.SEQ_AIH5` | Sequencial de longa permanência (AIH tipo 5). |
| `CBOR` | `VARCHAR(6)` | Não | `RD.CBOR` | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO. |
| `CNAER` | `VARCHAR(3)` | Não | `RD.CNAER` | Código de acidente de trabalho. |
| `VINCPREV` | `VARCHAR(1)` | Não | `RD.VINCPREV` | Vínculo com a Previdência. |
| `GESTOR_COD` | `VARCHAR(5)` | Não | `RD.GESTOR_COD` | Motivo de autorização da AIH pelo Gestor. |
| `GESTOR_TP` | `VARCHAR(1)` | Não | `RD.GESTOR_TP` | Tipo de gestor. |
| `GESTOR_CPF` | `VARCHAR(15)` | Não | `RD.GESTOR_CPF` | Número do CPF do Gestor. |
| `GESTOR_DT` | `VARCHAR(8)` | Não | `RD.GESTOR_DT` | Data da autorização dada pelo Gestor (aaaammdd). |
| `CNES` | `VARCHAR(7)` | Não | `RD.CNES` | Código CNES do hospital. |
| `CNPJ_MANT` | `VARCHAR(14)` | Não | `RD.CNPJ_MANT` | CNPJ da mantenedora. |
| `INFEHOSP` | `VARCHAR(1)` | Não | `RD.INFEHOSP` | Status de infecção hospitalar. |
| `CID_ASSO` | `VARCHAR(4)` | Não | `RD.CID_ASSO` | CID associado informado no RD. |
| `CID_MORTE` | `VARCHAR(4)` | Não | `RD.CID_MORTE` | CID da morte. (CID causa do óbito). |
| `COMPLEX` | `VARCHAR(2)` | Não | `RD.COMPLEX` | Complexidade. |
| `FINANC` | `VARCHAR(2)` | Não | `RD.FINANC` | Tipo de financiamento. |
| `FAEC_TP` | `VARCHAR(6)` | Não | `RD.FAEC_TP` | Subtipo de financiamento FAEC. |
| `REGCT` | `VARCHAR(4)` | Não | `RD.REGCT` | Regra contratual. |
| `RACA_COR` | `VARCHAR(2)` | Não | `RD.RACA_COR` | Raça/Cor do paciente. |
| `ETNIA` | `VARCHAR(4)` | Não | `RD.ETNIA` | Etnia do paciente, se raça cor for indígena. |
| `AUD_JUST` | `VARCHAR(50)` | Não | `RD.AUD_JUST` | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde. |
| `SIS_JUST` | `VARCHAR(50)` | Não | `RD.SIS_JUST` | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde. |
| `VAL_SH_FED` | `VARCHAR(10)` | Não | `RD.VAL_SH_FED` | Valor do complemento federal de serviços hospitalares. Está incluído no valor total da AIH. |
| `VAL_SP_FED` | `VARCHAR(10)` | Não | `RD.VAL_SP_FED` | Valor do complemento federal de serviços profissionais. Está incluído no valor total da AIH. |
| `VAL_SH_GES` | `VARCHAR(10)` | Não | `RD.VAL_SH_GES` | Valor do complemento do gestor (estadual ou municipal) de serviços hospitalares. Está incluído no valor total da AIH. |
| `VAL_SP_GES` | `VARCHAR(10)` | Não | `RD.VAL_SP_GES` | Valor do complemento do gestor (estadual ou municipal) de serviços profissionais. Está incluído no valor total da AIH. |
| `VAL_UCI` | `VARCHAR(10)` | Não | `RD.VAL_UCI` | Valor de UCI. |
| `MARCA_UCI` | `VARCHAR(2)` | Não | `RD.MARCA_UCI` | Tipo de UCI utilizada pelo paciente. |
| `DIAGSEC1` | `VARCHAR(4)` | Não | `RD.DIAGSEC1` | Diagnóstico secundário1. |
| `DIAGSEC2` | `VARCHAR(4)` | Não | `RD.DIAGSEC2` | Diagnóstico secundário 2. |
| `DIAGSEC3` | `VARCHAR(4)` | Não | `RD.DIAGSEC3` | Diagnóstico secundário 3. |
| `DIAGSEC4` | `VARCHAR(4)` | Não | `RD.DIAGSEC4` | Diagnóstico secundário 4. |
| `DIAGSEC5` | `VARCHAR(4)` | Não | `RD.DIAGSEC5` | Diagnóstico secundário 5. |
| `DIAGSEC6` | `VARCHAR(4)` | Não | `RD.DIAGSEC6` | Diagnóstico secundário 6. |
| `DIAGSEC7` | `VARCHAR(4)` | Não | `RD.DIAGSEC7` | Diagnóstico secundário 7. |
| `DIAGSEC8` | `VARCHAR(4)` | Não | `RD.DIAGSEC8` | Diagnóstico secundário 8. |
| `DIAGSEC9` | `VARCHAR(4)` | Não | `RD.DIAGSEC9` | Diagnóstico secundário 9. |
| `TPDISEC1` | `VARCHAR(1)` | Não | `RD.TPDISEC1` | Tipo de diagnóstico secundário 1. |
| `TPDISEC2` | `VARCHAR(1)` | Não | `RD.TPDISEC2` | Tipo de diagnóstico secundário 2. |
| `TPDISEC3` | `VARCHAR(1)` | Não | `RD.TPDISEC3` | Tipo de diagnóstico secundário 3. |
| `TPDISEC4` | `VARCHAR(1)` | Não | `RD.TPDISEC4` | Tipo de diagnóstico secundário 4. |
| `TPDISEC5` | `VARCHAR(1)` | Não | `RD.TPDISEC5` | Tipo de diagnóstico secundário 5. |
| `TPDISEC6` | `VARCHAR(1)` | Não | `RD.TPDISEC6` | Tipo de diagnóstico secundário 6. |
| `TPDISEC7` | `VARCHAR(1)` | Não | `RD.TPDISEC7` | Tipo de diagnóstico secundário 7. |
| `TPDISEC8` | `VARCHAR(1)` | Não | `RD.TPDISEC8` | Tipo de diagnóstico secundário 8. |
| `TPDISEC9` | `VARCHAR(1)` | Não | `RD.TPDISEC9` | Tipo de diagnóstico secundário 9. |
| `FONTE_ORC` | `VARCHAR(2)` | Sim | `RD.FONTE_ORC` | Fonte orçamentária registrada no layout recente. |
| `stg_id` | `BIGINT UNSIGNED` | Não | CSV produzido de um DBC/DBF do DATASUS | Identificador técnico do registro no staging. |
| `arquivo_origem` | `CHAR(8)` | Não | Proveniência atribuída na carga bruta | Nome de origem no formato RDUFAAMM, sem extensão. |
| `linha_origem` | `INT UNSIGNED` | Não | Proveniência atribuída na carga bruta | Posição entre os registros de dados do CSV, iniciada em 1. |

- Chave primária em `stg_id`.
- Chave alternativa em `arquivo_origem`, `linha_origem`.
- FK de `arquivo_origem` para `stg_arquivos` em `arquivo_origem`.

## `sihsus`

### `ref_municipio`

Uma linha por município ou unidade equivalente, com nome, UF, regiões e sede.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `cod_municipio_datasus` | `CHAR(6)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | Código de MUNIC_RES e MUNIC_MOV, sem dígito verificador. |
| `cod_uf_ibge` | `CHAR(2)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | CD_UF do KML. |
| `uf` | `CHAR(2)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | SIGLA_UF da sede municipal. |
| `nome_uf` | `VARCHAR(19)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | NM_UF do KML. |
| `reg_geo_intermediaria` | `CHAR(4)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | CD_RGINT do KML. |
| `nome_reg_geo_intermediaria` | `VARCHAR(45)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | NM_RGINT do KML. |
| `reg_geo_imediata` | `CHAR(6)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | CD_RGI do KML. |
| `nome_reg_geo_imediata` | `VARCHAR(64)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | NM_RGI do KML. |
| `municipio` | `CHAR(5)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | Cinco últimos dígitos de CD_MUN, incluindo o verificador. |
| `cod_municipio_completo_ibge` | `CHAR(7)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | CD_MUN completo. |
| `nome_municipio` | `VARCHAR(45)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | NM_MUN do KML. |
| `categoria_localidade_sede` | `VARCHAR(45)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | CT_LOCALIDADE da sede. |
| `subcategoria_localidade_sede` | `VARCHAR(20)` | Sim | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | SCT_LOCALIDADE da sede. |
| `cod_localidade_sede` | `VARCHAR(12)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | CD_LOCALIDADE da sede. |
| `nome_localidade_sede` | `VARCHAR(45)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | NM_LOCALIDADE da sede. |
| `latitude_sede` | `DECIMAL(6,4)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | LAT_LOCALIDADE da sede, em graus. |
| `longitude_sede` | `DECIMAL(7,4)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | LONG_LOCALIDADE da sede, em graus. |
| `ano_referencia` | `YEAR` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | Ano indicado no nome do KML. |
| `arquivo_fonte` | `VARCHAR(255)` | Não | CSV municipal do projeto, derivado dos KMLs de localidades do IBGE | Caminho relativo do KML de origem. |

- Chave primária em `cod_municipio_datasus`.
- Chave alternativa em `cod_municipio_completo_ibge`.
- Domínio ou consistência garantidos por `ck_ref_municipio_datasus_ibge` no DDL.
- Domínio ou consistência garantidos por `ck_ref_municipio_uf_ibge` no DDL.
- Domínio ou consistência garantidos por `ck_ref_municipio_parcela_ibge` no DDL.
- Domínio ou consistência garantidos por `ck_ref_municipio_latitude` no DDL.
- Domínio ou consistência garantidos por `ck_ref_municipio_longitude` no DDL.

### `ref_populacao_municipio`

Uma estimativa oficial por município e ano, com referência a 1º de julho.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `codigo_ibge` | `CHAR(7)` | Não | Código de UF e parcela municipal do ODS | Código IBGE completo do município. |
| `ano` | `SMALLINT UNSIGNED` | Não | Título da aba Municípios | Ano de referência da estimativa anual. |
| `populacao` | `INT UNSIGNED` | Não | CSV de estimativas anuais do IBGE | Número estimado de residentes. |
| `arquivo_fonte` | `VARCHAR(255)` | Não | CSV de estimativas anuais do IBGE | Nome da publicação oficial de origem. |

- Chave primária em `codigo_ibge`, `ano`.
- FK de `codigo_ibge` para `ref_municipio` em `cod_municipio_completo_ibge`.
- Domínio ou consistência garantidos por `ck_ref_populacao_valores` no DDL.

### `ref_dominio_rd`

Uma descrição por campo e código catalogado do RD.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `campo` | `VARCHAR(12)` | Não | Mapeamento do carregador | Nome do campo RD que usa o catálogo. |
| `codigo` | `VARCHAR(10)` | Não | Campo de código do DBF ou CNV | Código textual usado no campo do RD. |
| `descricao` | `VARCHAR(150)` | Sim | Campo textual do DBF ou CNV | Descrição ou nome encontrado para o código. |
| `arquivo_fonte` | `VARCHAR(80)` | Não | Membro do ZIP | Caminho do catálogo dentro do TAB_SIH. |

- Chave primária em `campo`, `codigo`.

### `competencia`

Um par ano e mês de processamento da AIH.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `ano_cmpt` | `CHAR(4)` | Não | `RD.ANO_CMPT` | Ano da competência de processamento. |
| `mes_cmpt` | `CHAR(2)` | Não | `RD.MES_CMPT` | Mês da competência de processamento. |

- Chave primária em `ano_cmpt`, `mes_cmpt`.
- Domínio ou consistência garantidos por `ck_competencia_ano` no DDL.
- Domínio ou consistência garantidos por `ck_competencia_mes` no DDL.

### `ref_cid`

Uma linha por código encontrado no catálogo de CID-10.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `cd_cod` | `CHAR(4)` | Não | TAB_SIH/DBF/S_CID.DBF | Código do catálogo S_CID.DBF. |
| `opc` | `CHAR(1)` | Sim | TAB_SIH/DBF/S_CID.DBF | Indicador de opção do código. |
| `cat` | `CHAR(1)` | Sim | TAB_SIH/DBF/S_CID.DBF | Indicador de categoria do diagnóstico. |
| `subcat` | `CHAR(1)` | Sim | TAB_SIH/DBF/S_CID.DBF | Indicador de subcategoria do diagnóstico. |
| `cd_descr` | `VARCHAR(50)` | Sim | TAB_SIH/DBF/S_CID.DBF | Descrição textual do diagnóstico CID-10. |
| `restrsexo` | `CHAR(1)` | Sim | TAB_SIH/DBF/S_CID.DBF | Indicador de restrição do diagnóstico por sexo. |
| `campos_rad` | `CHAR(3)` | Sim | TAB_SIH/DBF/S_CID.DBF | Informação complementar relacionada aos campos de radioterapia. |
| `estadio` | `CHAR(1)` | Sim | TAB_SIH/DBF/S_CID.DBF | Indicador de estadiamento. |
| `repete_rad` | `CHAR(1)` | Sim | TAB_SIH/DBF/S_CID.DBF | Indicador relacionado à repetição de informações de radioterapia. |

- Chave primária em `cd_cod`.

### `ref_procedimentos`

Uma linha por código de procedimento no catálogo do SIH.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `ip_cod` | `CHAR(10)` | Não | TAB_SIH/DBF/TB_SIGTAW.dbf | Código de identificação do procedimento no SIGTAP. |
| `ip_dscr` | `VARCHAR(150)` | Não | TAB_SIH/DBF/TB_SIGTAW.dbf | Descrição textual do procedimento. |

- Chave primária em `ip_cod`.

### `gestor`

Um perfil por combinação de identificador, código territorial e tipo de gestor.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_gestor` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do perfil de gestor. |
| `gestor_cpf` | `CHAR(15)` | Não | `RD.GESTOR_CPF` | Identificador informado no RD. Zeros indicam ausência de identificação. |
| `uf_zi` | `CHAR(6)` | Não | `RD.UF_ZI` | Código de gestão do RD, que também pode representar uma UF. |
| `gestor_tp` | `CHAR(1)` | Não | `RD.GESTOR_TP` | Tipo de gestor. |

- Chave primária em `id_gestor`.
- Chave alternativa em `gestor_cpf`, `uf_zi`, `gestor_tp`.

### `estabelecimento`

Um perfil por combinação dos atributos do estabelecimento registrados no RD.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_estabelecimento` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do perfil de estabelecimento. |
| `cnes` | `CHAR(7)` | Não | `RD.CNES` | Código CNES do hospital. |
| `cgc_hosp` | `CHAR(14)` | Não | `RD.CGC_HOSP` | CNPJ do estabelecimento. |
| `munic_mov_rd` | `CHAR(6)` | Não | `RD.MUNIC_MOV` | Código do município de atendimento informado no RD. |
| `munic_mov` | `CHAR(6)` | Sim | `RD.MUNIC_MOV` e catálogo municipal | Município de atendimento validado no catálogo. |
| `natureza` | `CHAR(2)` | Não | `RD.NATUREZA` | Classificação histórica de natureza jurídica. |
| `nat_jur` | `CHAR(4)` | Não | `RD.NAT_JUR` | Natureza jurídica conforme CONCLA. |
| `gestao` | `CHAR(1)` | Não | `RD.GESTAO` | Tipo de gestão do hospital. |
| `cnpj_mant` | `CHAR(14)` | Não | `RD.CNPJ_MANT` | CNPJ da mantenedora. |

- Chave primária em `id_estabelecimento`.
- Chave alternativa em `cnes`, `cgc_hosp`, `munic_mov_rd`, `natureza`, `nat_jur`, `gestao`, `cnpj_mant`.
- FK de `munic_mov` para `ref_municipio` em `cod_municipio_datasus`.
- Domínio ou consistência garantidos por `ck_estabelecimento_munic_mov` no DDL.

### `paciente`

Um perfil demográfico por ocorrência RD. Uma mesma pessoa pode estar em vários perfis.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_paciente` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do perfil demográfico da ocorrência. |
| `cep` | `CHAR(8)` | Sim | `RD.CEP` | CEP do paciente. |
| `munic_res` | `CHAR(6)` | Sim | `RD.MUNIC_RES` | Município de Residência do Paciente |
| `nasc` | `DATE` | Sim | `RD.NASC` | Data de nascimento, convertida de `AAAAMMDD`. |
| `sexo` | `CHAR(1)` | Sim | `RD.SEXO` | Sexo do paciente. |
| `idade` | `DECIMAL(2,0)` | Sim | `RD.IDADE` | Idade. |
| `nacional` | `CHAR(3)` | Sim | `RD.NACIONAL` | Código da nacionalidade do paciente conforme a largura física observada. |
| `num_filhos` | `DECIMAL(2,0)` | Sim | `RD.NUM_FILHOS` | Número de filhos do paciente. |
| `instru` | `CHAR(1)` | Sim | `RD.INSTRU` | Grau de instrução do paciente. |
| `cbor` | `CHAR(6)` | Sim | `RD.CBOR` | Ocupação conforme a CBO. |
| `cnaer` | `CHAR(3)` | Sim | `RD.CNAER` | Atividade econômica informada no RD. |
| `vincprev` | `CHAR(1)` | Sim | `RD.VINCPREV` | Vínculo com a Previdência. |
| `raca_cor` | `CHAR(2)` | Sim | `RD.RACA_COR` | Raça/Cor do paciente. |
| `etnia` | `CHAR(4)` | Sim | `RD.ETNIA` | Etnia do paciente, se raça cor for indígena. |
| `cod_idade` | `CHAR(1)` | Sim | `RD.COD_IDADE` | Unidade de medida da idade. |

- Chave primária em `id_paciente`.
- FK de `munic_res` para `ref_municipio` em `cod_municipio_datasus`.
- Domínio ou consistência garantidos por `ck_paciente_sexo` no DDL.
- Domínio ou consistência garantidos por `ck_paciente_cod_idade` no DDL.
- Domínio ou consistência garantidos por `ck_paciente_quantidades` no DDL.

### `servicos`

Um registro de valores de serviços por ocorrência de AIH.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_servicos` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador dos serviços da ocorrência. |
| `val_sh` | `DECIMAL(13,2)` | Sim | `RD.VAL_SH` | Valor dos serviços hospitalares. |
| `val_sp` | `DECIMAL(13,2)` | Sim | `RD.VAL_SP` | Valor dos serviços profissionais. |
| `val_sh_fed` | `DECIMAL(10,2)` | Sim | `RD.VAL_SH_FED` | Complemento federal de serviços hospitalares. |
| `val_sp_fed` | `DECIMAL(10,2)` | Sim | `RD.VAL_SP_FED` | Complemento federal de serviços profissionais. |
| `val_sh_ges` | `DECIMAL(10,2)` | Sim | `RD.VAL_SH_GES` | Complemento do gestor de serviços hospitalares. |
| `val_sp_ges` | `DECIMAL(10,2)` | Sim | `RD.VAL_SP_GES` | Complemento do gestor de serviços profissionais. |

- Chave primária em `id_servicos`.

### `aih`

Uma ocorrência de AIH por arquivo e linha, com suporte a números de AIH repetidos.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_aih` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | A carga usa o stg_id da ocorrência RD. |
| `arquivo_origem` | `CHAR(8)` | Não | Proveniência atribuída na carga bruta | Nome de origem no formato RDUFAAMM, sem extensão. |
| `linha_origem` | `INT UNSIGNED` | Não | Proveniência atribuída na carga bruta | O primeiro registro de dados do arquivo é a linha 1. |
| `ano_cmpt` | `CHAR(4)` | Sim | `RD.ANO_CMPT` | Ano de processamento da AIH, no formato aaaa. |
| `mes_cmpt` | `CHAR(2)` | Sim | `RD.MES_CMPT` | Mês de processamento da AIH, no formato mm. |
| `n_aih` | `CHAR(13)` | Não | `RD.N_AIH` | Número da AIH. Pode repetir entre ocorrências. |
| `ident` | `CHAR(1)` | Sim | `RD.IDENT` | Tipo da AIH conforme o RD. |
| `val_tot` | `DECIMAL(14,2)` | Sim | `RD.VAL_TOT` | Valor total da AIH. |
| `us_tot` | `DECIMAL(10,2)` | Sim | `RD.US_TOT` | Valor total em dólares, conforme a origem. |
| `homonimo` | `CHAR(1)` | Sim | `RD.HOMONIMO` | Indicador se o paciente da AIH é homônimo do paciente de outra AIH. |
| `seq_aih5` | `CHAR(3)` | Sim | `RD.SEQ_AIH5` | Sequencial da AIH de longa permanência. |
| `gestor_cod` | `CHAR(5)` | Sim | `RD.GESTOR_COD` | Motivo da autorização pelo gestor. |
| `gestor_dt` | `DATE` | Sim | `RD.GESTOR_DT` | Data da autorização pelo gestor. |
| `regct` | `CHAR(4)` | Sim | `RD.REGCT` | Regra contratual. |
| `aud_just` | `VARCHAR(50)` | Sim | `RD.AUD_JUST` | Justificativa informada pelo auditor. |
| `sis_just` | `VARCHAR(50)` | Sim | `RD.SIS_JUST` | Justificativa informada pelo estabelecimento. |
| `fonte_orc` | `CHAR(2)` | Sim | `RD.FONTE_ORC` | Fonte orçamentária. NULL quando ausente no layout RD. |
| `id_servicos` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador dos serviços da ocorrência. |
| `id_gestor` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do perfil de gestor. |
| `pendencias_rd` | `JSON` | Sim | Carga e integridade do modelo | Valores originais e motivos de campos que não puderam ser convertidos ou vinculados. |

- Chave primária em `id_aih`.
- Chave alternativa em `arquivo_origem`, `linha_origem`.
- Chave alternativa em `id_servicos`.
- FK de `ano_cmpt`, `mes_cmpt` para `competencia` em `ano_cmpt`, `mes_cmpt`.
- FK de `id_servicos` para `servicos` em `id_servicos`.
- FK de `id_gestor` para `gestor` em `id_gestor`.
- Domínio ou consistência garantidos por `ck_aih_competencia` no DDL.
- Domínio ou consistência garantidos por `ck_aih_ident` no DDL.
- Domínio ou consistência garantidos por `ck_aih_linha` no DDL.

### `internacao`

Um evento observado em cada ocorrência de AIH.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_internacao` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador da ocorrência de internação. |
| `espec` | `CHAR(2)` | Sim | `RD.ESPEC` | Especialidade do Leito |
| `diar_acom` | `DECIMAL(3,0)` | Sim | `RD.DIAR_ACOM` | Quantidade de diárias de acompanhante. |
| `qt_diarias` | `DECIMAL(3,0)` | Sim | `RD.QT_DIARIAS` | Quantidade de diárias. |
| `dt_inter` | `DATE` | Sim | `RD.DT_INTER` | Data da internação. |
| `dt_saida` | `DATE` | Sim | `RD.DT_SAIDA` | Data de saída. |
| `cobranca` | `CHAR(2)` | Sim | `RD.COBRANCA` | Motivo de saída ou permanência. |
| `ind_vdrl` | `CHAR(1)` | Sim | `RD.IND_VDRL` | Indica exame VDRL. |
| `dias_perm` | `DECIMAL(5,0)` | Sim | `RD.DIAS_PERM` | Dias de Permanência. |
| `morte` | `DECIMAL(1,0)` | Sim | `RD.MORTE` | Indicador de óbito. |
| `car_int` | `CHAR(2)` | Sim | `RD.CAR_INT` | Caráter da internação. |
| `cid_notif` | `CHAR(4)` | Sim | `RD.CID_NOTIF` | CID de Notificação. |
| `contracep1` | `CHAR(2)` | Sim | `RD.CONTRACEP1` | Tipo de contraceptivo utilizado. |
| `contracep2` | `CHAR(2)` | Sim | `RD.CONTRACEP2` | Segundo tipo de contraceptivo utilizado. |
| `gestrisco` | `CHAR(1)` | Sim | `RD.GESTRISCO` | Indicador se é gestante de risco. |
| `insc_pn` | `CHAR(12)` | Sim | `RD.INSC_PN` | Número da gestante no pré-natal. |
| `infehosp` | `CHAR(1)` | Sim | `RD.INFEHOSP` | Status de infecção hospitalar. |
| `cid_morte` | `CHAR(4)` | Sim | `RD.CID_MORTE` | CID da morte. (CID causa do óbito) |
| `val_uci` | `DECIMAL(10,2)` | Sim | `RD.VAL_UCI` | Valor financeiro da Unidade de Cuidados Intermediários. |
| `marca_uci` | `CHAR(2)` | Sim | `RD.MARCA_UCI` | Tipo de UCI utilizada pelo paciente. |
| `id_estabelecimento` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do perfil de estabelecimento. |
| `id_paciente` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do perfil demográfico da ocorrência. |
| `id_aih` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador da ocorrência de AIH. |

- Chave primária em `id_internacao`.
- Chave alternativa em `id_aih`.
- Chave alternativa em `id_paciente`.
- FK de `id_estabelecimento` para `estabelecimento` em `id_estabelecimento`.
- FK de `id_paciente` para `paciente` em `id_paciente`.
- FK de `id_aih` para `aih` em `id_aih`.
- FK de `cid_notif` para `ref_cid` em `cd_cod`.
- FK de `cid_morte` para `ref_cid` em `cd_cod`.
- Domínio ou consistência garantidos por `ck_internacao_morte` no DDL.
- Domínio ou consistência garantidos por `ck_internacao_quantidades` no DDL.

### `procedimentos`

Um registro por ocorrência, com os procedimentos solicitado e realizado.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_procedimentos` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador dos procedimentos da ocorrência. |
| `proc_solic` | `CHAR(10)` | Sim | `RD.PROC_SOLIC` | Procedimento solicitado. |
| `proc_rea` | `CHAR(10)` | Sim | `RD.PROC_REA` | Procedimento realizado. |
| `complex` | `CHAR(2)` | Sim | `RD.COMPLEX` | Complexidade. |
| `financ` | `CHAR(2)` | Sim | `RD.FINANC` | Tipo de financiamento. |
| `faec_tp` | `CHAR(6)` | Sim | `RD.FAEC_TP` | Subtipo de financiamento FAEC. |
| `id_internacao` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador da ocorrência de internação. |

- Chave primária em `id_procedimentos`.
- Chave alternativa em `id_internacao`.
- FK de `id_internacao` para `internacao` em `id_internacao`.
- FK de `proc_solic` para `ref_procedimentos` em `ip_cod`.
- FK de `proc_rea` para `ref_procedimentos` em `ip_cod`.

### `uti`

Um registro por ocorrência, com o total e as parcelas de UTI e unidade intermediária.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_uti` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador do registro de UTI da ocorrência. |
| `uti_mes_to` | `DECIMAL(3,0)` | Sim | `RD.UTI_MES_TO` | Total de dias de UTI. |
| `marca_uti` | `CHAR(2)` | Sim | `RD.MARCA_UTI` | Tipo de UTI. |
| `uti_int_to` | `DECIMAL(3,0)` | Sim | `RD.UTI_INT_TO` | Total de diárias em unidade intermediária. |
| `val_uti` | `DECIMAL(8,2)` | Sim | `RD.VAL_UTI` | Valor de UTI. |
| `id_internacao` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador da ocorrência de internação. |

- Chave primária em `id_uti`.
- Chave alternativa em `id_internacao`.
- FK de `id_internacao` para `internacao` em `id_internacao`.
- Domínio ou consistência garantidos por `ck_uti_quantidades` no DDL.

### `diagnostico`

Uma linha por internação e posição de diagnóstico validada.

| Campo | Tipo MySQL | Aceita NULL | Origem | Descrição |
| --- | --- | --- | --- | --- |
| `id_diagnostico` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador da linha de diagnóstico. |
| `cd_cod` | `CHAR(4)` | Não | `DIAG_PRINC`, `CID_ASSO` ou `DIAGSEC1–9` | Código CID validado para a posição informada. |
| `tpdisec` | `CHAR(1)` | Sim | `TPDISEC1–9` | Classificação secundária. 0 indica ausência, 1 condição preexistente e 2 condição adquirida. |
| `tipo_diagnostico` | `VARCHAR(10)` | Não | Campo RD de origem | Nome da coluna RD que forneceu o diagnóstico. O sufixo preserva a posição. |
| `id_internacao` | `BIGINT UNSIGNED` | Não | Carga e integridade do modelo | Identificador da ocorrência de internação. |

- Chave primária em `id_diagnostico`.
- Chave alternativa em `id_internacao`, `tipo_diagnostico`.
- FK de `id_internacao` para `internacao` em `id_internacao`.
- FK de `cd_cod` para `ref_cid` em `cd_cod`.
- Domínio ou consistência garantidos por `ck_diagnostico_papel` no DDL.
- Domínio ou consistência garantidos por `ck_diagnostico_tpdisec` no DDL.

## Visões de análise

| Visão | Origem e regra |
| --- | --- |
| `vw_municipio_regiao` | Projeta códigos, nome, UF, região imediata e coordenadas de `ref_municipio`. Deriva a grande região do primeiro dígito de `cod_uf_ibge`. |
| `vw_internacao_deslocamento` | Uma linha por `internacao` com origem, destino, CNES, competência, procedência, permanência e óbito. `situacao` vale `LOCAL`, `DESLOCADA` ou `INDETERMINADA`. |

Uma descrição ausente em `ref_dominio_rd` produz `NULL` em um `LEFT JOIN`. Os códigos categóricos continuam nos campos do RD e nas tabelas que os recebem.
A origem de uma AIH pode ser recuperada em `sihsus_staging.stg_rd` por `arquivo_origem` e `linha_origem`, com o `stg_id` espelhado em `id_aih`.
