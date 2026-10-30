# Critérios de organização
- Todos os nomes de entidades e atributos estão em letras minúsculas.
- Em cada entidade, os atributos estão em ordem crescente de `seq_rd`, isto é, na ordem em que aparecem na tabela  de origem.

## Tabelas com prefixo `ref` 
As tabelas com prefixo `ref` (referência), são partes do banco de dados com dados completos que interpretam os códigos brutos de colunas, o banco de dados original utiliza arquivos `.cnv` e `.dbf` para realizar essas traduções. Portanto, esses arquivos serão a fonte de dados de tradução.

## Coluna `seq_rd`
Os dados originais são organizados em colunas, a `seq_rd` é a ordenação dessas colunas, um artifício para comparar e evitar erros com as colunas manipuladas do nosso mundo e as originais. Conserva o número sequencial informado no arquivo em [docs/data_dictionary/source_mapping.md](docs/data_dictionary/source_mapping.md).

# ENTIDADES MAPEADAS
## ref_municipio
> Referência: `br_municip.cnv`
> Substitui: `MUNIC_RES`, `MUNIC_MOV`

> se `br_municip.cnv` for igual a `br_municgestor.cnv`, então municipio também substituirá `uf_zi`
> `br_municgestor.cnv` é quase idêntico ao `br_municip.cnv`, cabe análise futura.


| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id` | `char(6)` | Código do município, interpretado por br_municip.cnv | PK; Referenciado por `paciente.munic_res`, `estabelecimento.munic_mov` | NOT NULL; PRIMARY KEY |
| | `nome` | `varchar(45)` | Nome do município |  |  |
| | `uf` | `char(2)` | Unidade federativa do município |  | NOT NULL; UNIQUE |



## `gestor` 


*Schema:* `sih_internacoes`. No arquivo `.mwb`, a tabela é nomeada `Gestor`. O campo `uf_zi` **não** tem FK para municípios.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| 1 | `uf_zi` | `char(6)` | Município Gestor. | — |  |
| 72 | `gestor_tp` | `char(1)` | Tipo de gestor. | — |  |
| 73 | `gestor_cpf` | `char(11)` | Número do CPF do Gestor. | PK; Referenciado por `aih.gestor_cpf` | NOT NULL; PRIMARY KEY; UNIQUE |

## `aih`

Identificação, processamento, autorização e valores da Autorização de Internação Hospitalar (AIH).

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| 2 | `ano_cmpt` | `char(4)` | Ano de processamento da AIH, no formato aaaa. | FK → `competencia.ano_cmpt` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 3 | `mes_cmpt` | `char(2)` | Mês de processamento da AIH, no formato mm. | FK → `competencia.mes_cmpt` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 6 | `n_aih` | `char(13)` | Número da AIH. | PK; Referenciado por `internacao.aih_n_aih` | NOT NULL; PRIMARY KEY |
| 7 | `ident` | `char(1)` | Identificação do tipo da AIH. |  | NOT NULL |
| 36 | `val_tot` | `numeric(14,2)` | Valor total da AIH. |  |  |
| 59 | `homonimo` | `char(1)` | Indicador se o paciente da AIH é homônimo do paciente de outra AIH. |  |  |
| 67 | `seq_aih5` | `char(3)` | Sequencial de longa permanência (AIH tipo 5). |  |  |
| 71 | `gestor_cod` | `char(3)` | Motivo de autorização da AIH pelo Gestor. |  |  |
| 74 | `gestor_dt` | `char(8)` | Data da autorização dada pelo Gestor (aaaammdd). |  |  |
| 83 | `regct` | `char(4)` | Regra contratual. |  |  |
| 88 | `aud_just` | `char(50)` | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde. |  |  |
| 89 | `sis_just` | `char(50)` | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde. |  |  |
| | `servicos_idservicos` | `int` | Identificador dos serviços associados à AIH. | FK → `servicos.idservicos` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| | `gestor_cpf` | `char(11)` | CPF do gestor relacionado à AIH. | FK → `gestor.gestor_cpf` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |

## `internacao`

Dados relativos ao evento de internação.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id` | `int` | Identificador interno da internação. | PK; Referenciado por `procedimentos.internacao_id` | NOT NULL; PRIMARY KEY; sem AUTO_INCREMENT |
| 4 | `espec` | `char(2)` | Especialidade do Leito |  |  |
| 21 | `diar_acom` | `numeric(3)` | Quantidade de diárias de acompanhante. |  |  |
| 22 | `qt_diarias` | `numeric(3)` | Quantidade de diárias. |  |  |
| 39 | `dt_inter` | `char(8)` | Data de internação no formato aaammdd. |  | NOT NULL |
| 40 | `dt_saida` | `char(8)` | Data de saída, no formato aaaammdd. |  |  |
| 43 | `cobranca` | `char(2)` | Motivo de Saída/Permanência da internação |  |  |
| 48 | `ind_vdrl` | `char(1)` | Indica exame VDRL. |  |  |
| 52 | `dias_perm` | `numeric(5)` | Dias de Permanência. |  |  |
| 53 | `morte` | `numeric(1)` | Indica Óbito |  |  |
| 56 | `car_int` | `char(2)` | Caráter da internação. |  |  |
| 62 | `cid_notif` | `char(4)` | CID de Notificação. |  |  |
| 63 | `contracep1` | `char(2)` | Tipo de contraceptivo utilizado. |  |  |
| 64 | `contracep2` | `char(2)` | Segundo tipo de contraceptivo utilizado. |  |  |
| 65 | `gestrisco` | `char(1)` | Indicador se é gestante de risco. |  |  |
| 66 | `insc_pn` | `char(12)` | Número da gestante no pré-natal. |  |  |
| 77 | `infehosp` | `char(1)` | Status de infecção hospitalar. |  |  |
| 79 | `cid_morte` | `char(4)` | CID da morte. (CID causa do óbito) |  |  |
| 94 | `val_uci` | `decimal(10,2)` | Valor financeiro da Unidade de Cuidados Intermediários. |  |  |
| 95 | `marca_uci` | `char(2)` | Tipo de UCI utilizada pelo paciente. |  |  |
| | `aih_n_aih` | `char(13)` | Número da AIH associada à internação. | FK → `aih.n_aih` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| | `paciente_id` | `int` | Registro de paciente associado à internação. | FK → `paciente.id` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| | `estabelecimento_cnes` | `char(7)` | Código CNES do estabelecimento associado à internação. | FK → `estabelecimento.cnes` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| | `diagnostico_iddiagnostico` | `decimal(3)` | Identificador do registro de diagnósticos da internação. | FK → `diagnostico.iddiagnostico` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |

## `estabelecimento`

Identificação, localização e natureza do estabelecimento.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| 5 | `cgc_hosp` | `char(14)` | CNPJ do Estabelecimento. |  |  |
| 44 | `natureza` | `char(2)` | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. |  |  |
| 45 | `nat_jur` | `char(4)` | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA |  |  |
| 46 | `gestao` | `char(1)` | Indica o tipo de gestão do hospital. |  |  |
| 49 | `munic_mov` | `char(6)` | Município do Estabelecimento. | FK → `ref_municipio.id` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 75 | `cnes` | `char(7)` | Código CNES do hospital. | PK; Referenciado por `internacao.estabelecimento_cnes`, `uti.estabelecimento_cnes` | NOT NULL; PRIMARY KEY |
| 76 | `cnpj_mant` | `char(14)` | CNPJ da mantenedora. |  |  |

## `paciente`

Características declaradas do paciente na AIH.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id` | `int` | Identificador interno do registro de paciente. | PK; Referenciado por `internacao.paciente_id` | NOT NULL; PRIMARY KEY; sem AUTO_INCREMENT |
| 8 | `cep` | `char(8)` | CEP do paciente. |  |  |
| 9 | `munic_res` | `char(6)` | Município de Residência do Paciente | FK → `ref_municipio.id` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 10 | `nasc` | `char(8)` | Data de nascimento do paciente (aaaammdd). |  |  |
| 11 | `sexo` | `char(1)` | Sexo do paciente. |  |  |
| 50 | `cod_idade` | `char(1)` | Unidade de medida da idade. |  |  |
| 51 | `idade` | `numeric(2)` | Idade. |  |  |
| 54 | `nacional` | `char(2)` | Código da nacionalidade do paciente. |  |  |
| 60 | `num_filhos` | `numeric(2)` | Número de filhos do paciente. |  |  |
| 61 | `instru` | `char(1)` | Grau de instrução do paciente. |  |  |
| 68 | `cbor` | `char(3)` | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO. |  |  |
| 70 | `vincprev` | `char(1)` | Vínculo com a Previdência. |  |  |
| 84 | `raca_cor` | `char(4)` | Raça/Cor do paciente. |  |  |
| 85 | `etnia` | `char(4)` | Etnia do paciente, se raça cor for indígena. |  |  |

## `uti`

Uso e valores de UTI e unidades intermediárias conforme o mapeamento.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `iduti` | `int` | Identificador interno do registro de UTI. | PK | NOT NULL; PRIMARY KEY; sem AUTO_INCREMENT |
| 15 | `uti_mes_to` | `numeric(3)` | Quantidade de dias de UTI no mês. |  |  |
| 16 | `marca_uti` | `char(2)` | Indica qual o tipo de UTI utilizada pelo paciente. |  |  |
| 19 | `uti_int_al` | `numeric(2)` | Zerado |  |  |
| 20 | `uti_int_to` | `numeric(3)` | Quantidade de diárias em unidade intermediaria. |  |  |
| 37 | `val_uti` | `numeric(8,2)` | Valor de UTI. |  |  |
| | `estabelecimento_cnes` | `char(7)` | CNES do estabelecimento associado ao registro de UTI. | FK → `estabelecimento.cnes` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |

## `procedimentos`

Procedimentos solicitado e realizado.
Os procedimentos são referenciados no arquivo `TB_SIGTAW.dbf`

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `idprocedimentos` | `int` | Identificador interno do registro de procedimentos. | PK | NOT NULL; PRIMARY KEY; sem AUTO_INCREMENT |
| 23 | `proc_solic` | `char(10)` | Procedimento solicitado. | FK → `ref_procedimentos.ip_cod` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 24 | `proc_rea` | `char(10)` | Procedimento realizado. | FK → `ref_procedimentos.ip_cod` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 80| `complex` | `char(2)` | Classificação de complexidade do procedimento (campo presente no modelo). |  |  |
| 81| `financ` | `char(2)` | Classificação de financiamento (campo presente no modelo). |  |  |
| 82| `faec_tp` | `char(6)` | Tipo FAEC (campo presente no modelo). |  |  |
| | `internacao_id` | `int` | Internação associada aos procedimentos. | FK → `internacao.id` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |

## `servicos`

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id_servicos` | `int` | Identificador único do registro de serviços. | PK; Referenciado por `aih.servicos_idservicos`; nome no `.mwb`: `idServicos` | NOT NULL; PRIMARY KEY; sem AUTO_INCREMENT |
| 25 | `val_sh` | `numeric(13,2)` | Valor dos serviços hospitalares. |  |  |
| 26 | `val_sp` | `decimal(13,2)` | Valor dos serviços profissionais. |  |  |
| 90 | `val_sh_fed` | `decimal(10,2)` | Valor do complemento federal dos serviços hospitalares. |  |  |
| 91 | `val_sp_fed` | `decimal(10,2)` | Valor do complemento federal dos serviços profissionais. |  |  |
| 92 | `val_sh_ges` | `decimal(10,2)` | Valor do complemento do gestor estadual ou municipal dos serviços hospitalares. |  |  |
| 93 | `val_sp_ges` | `decimal(10,2)` | Valor do complemento do gestor estadual ou municipal dos serviços profissionais. |  |  |



## `diagnostico`

Códigos CID e seus tipos conforme os campos de origem.


| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `iddiagnostico` | `int` | Identificador interno do registro de diagnóstico. | PK; Referenciado por `internacao.diagnostico_iddiagnostico` | NOT NULL; PRIMARY KEY; UNIQUE; sem AUTO_INCREMENT |
| 41 | `diag_princ` | `char(4)` | Código do diagnóstico principal (CID10). |  |  |
| 42 | `diag_secun` | `char(4)` | Código do diagnostico secundário (CID10). Preenchido com zeros a partir de 201501. |  |  |
| 78 | `cid_asso` | `char(4)` | CID causa. |  |  |
| 96 | `diagsec1` | `char(4)` | Diagnóstico secundário1. |  |  |
| 97 | `diagsec2` | `char(4)` | Diagnóstico secundário 2. |  |  |
| 98 | `diagsec3` | `char(4)` | Diagnóstico secundário 3. |  |  |
| 99 | `diagsec4` | `char(4)` | Diagnóstico secundário 4. |  |  |
| 100 | `diagsec5` | `char(4)` | Diagnóstico secundário 5. |  |  |
| 101 | `diagsec6` | `char(4)` | Diagnóstico secundário 6. |  |  |
| 102 | `diagsec7` | `char(4)` | Diagnóstico secundário 7. |  |  |
| 103 | `diagsec8` | `char(4)` | Diagnóstico secundário 8. |  |  |
| 104 | `diagsec9` | `char(4)` | Diagnóstico secundário 9. |  |  |
| 105 | `tpdisec1` | `char(1)` | Tipo de diagnóstico secundário 1. |  |  |
| 107 | `tpdisec2` | `char(1)` | Tipo de diagnóstico secundário 2. |  |  |
| 108 | `tpdisec3` | `char(1)` | Tipo de diagnóstico secundário 3. |  |  |
| 109 | `tpdisec4` | `char(1)` | Tipo de diagnóstico secundário 4. |  |  |
| 110 | `tpdisec5` | `char(1)` | Tipo de diagnóstico secundário 5. |  |  |
| 111 | `tpdisec6` | `char(1)` | Tipo de diagnóstico secundário 6. |  |  |
| 112 | `tpdisec7` | `char(1)` | Tipo de diagnóstico secundário 7. |  |  |
| 113 | `tpdisec8` | `char(1)` | Tipo de diagnóstico secundário 8. |  |  |
| 114 | `tpdisec9` | `char(1)` | Tipo de diagnóstico secundário 9. |  |  |

## `competencia`
| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `ano_cmpt` | `char(4)` | Ano da competência de processamento. | PK; Referenciado por `aih.ano_cmpt` | NOT NULL; PRIMARY KEY |
| | `mes_cmpt` | `char(2)` | Mês da competência de processamento. | PK; Referenciado por `aih.mes_cmpt` | NOT NULL; PRIMARY KEY |

## `ref_procedimentos`
| Atributo | Tipo | Descrição | Relacionamento | Restrições |
|---|---|---|---|---|
| `ip_cod` | `char(10)` | Código de identificação do procedimento no SIGTAP. | `procedimentos.proc_solic`, `procedimentos.proc_rea` | PK, UNIQUE, NOT NULL |
| `ip_dscr` | `varchar(45)` | Descrição textual do procedimento. | | NOT NULL |


# RELACIONAMENTOS
| tabela de origem | atributo(s) FK | tabela de destino | atributo(s) referenciado(s) |
| --- | --- | --- | --- |
| `aih` | `ano_cmpt`, `mes_cmpt` | `competencia` | `ano_cmpt`, `mes_cmpt` |
| `aih` | `servicos_idservicos` | `servicos` | `idservicos` |
| `aih` | `gestor_cpf` | `gestor` | `gestor_cpf` |
| `internacao` | `aih_n_aih` | `aih` | `n_aih` |
| `internacao` | `paciente_id` | `paciente` | `id` |
| `internacao` | `estabelecimento_cnes` | `estabelecimento` | `cnes` |
| `internacao` | `diagnostico_iddiagnostico` | `diagnostico` | `iddiagnostico` |
| `estabelecimento` | `munic_mov` | `ref_municipio` | `id` |
| `paciente` | `munic_res` | `ref_municipio` | `id` |
| `uti` | `estabelecimento_cnes` | `estabelecimento` | `cnes` |
| `procedimentos` | `internacao_id` | `internacao` | `id` |
| `procedimentos` | `proc_solic` | `ref_procedimentos` | `ip_cod` |
| `procedimentos` | `proc_rea` | `ref_procedimentos` | `ip_cod` |
