# Critérios de organização
- Todos os nomes de entidades e atributos estão em letras minúsculas.
- Em cada entidade, os atributos estão em ordem crescente de `seq_rd`, isto é, na ordem em que aparecem na tabela  de origem.

## Tabelas com prefixo `ref` 
As tabelas com prefixo `ref` (referência), são partes do banco de dados com dados completos que interpretam os códigos brutos de colunas, o banco de dados original utiliza arquivos `.cnv` e `.dbf` para realizar essas traduções. Portanto, esses arquivos serão a fonte de dados de tradução.

## Coluna `seq_rd`
Os dados originais são organizados em colunas, a `seq_rd` é a ordenação dessas colunas, um artifício para comparar e evitar erros com as colunas manipuladas do nosso mundo e as originais. Conserva o número sequencial informado no arquivo em [docs/data_dictionary/source_mapping.md](docs/data_dictionary/source_mapping.md).

# ENTIDADES MAPEADAS
## `ref_municipio`

Uma linha por município ou unidade equivalente. A referência é extraída dos KMLs de localidades do IBGE e os códigos DATASUS são conferidos com `br_municip.cnv`.

As colunas seguem a ordem de [ref_municipio.csv](../../staging/reference/ref_municipio.csv).

| atributo                       | tipo           | descrição                                                                             | relacionamento                                                                   | restrições                 |
| ------------------------------ | -------------- | ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | -------------------------- |
| `cod_municipio_datasus`        | `char(6)`      | Seis primeiros dígitos do código completo do IBGE.                                    | PK. Chave de referência para `paciente.munic_res` e `estabelecimento.munic_mov`. | NOT NULL, PRIMARY KEY      |
| `cod_uf_ibge`                  | `char(2)`      | Código IBGE da UF, correspondente aos dois primeiros dígitos do código completo.      |                                                                                  | NOT NULL                   |
| `uf`                           | `char(2)`      | Sigla da UF.                                                                          |                                                                                  | NOT NULL                   |
| `nome_uf`                      | `varchar(19)`  | Nome da UF.                                                                           |                                                                                  | NOT NULL                   |
| `reg_geo_intermediaria`        | `char(4)`      | Código da Região Geográfica Intermediária.                                            |                                                                                  | NOT NULL                   |
| `nome_reg_geo_intermediaria`   | `varchar(45)`  | Nome da Região Geográfica Intermediária.                                              |                                                                                  | NOT NULL                   |
| `reg_geo_imediata`             | `char(6)`      | Código da Região Geográfica Imediata.                                                 |                                                                                  | NOT NULL                   |
| `nome_reg_geo_imediata`        | `varchar(64)`  | Nome da Região Geográfica Imediata.                                                   |                                                                                  | NOT NULL                   |
| `municipio`                    | `char(5)`      | Cinco últimos dígitos do código completo do IBGE, incluindo o dígito verificador.     |                                                                                  | NOT NULL                   |
| `cod_municipio_completo_ibge`  | `char(7)`      | Código completo do município no IBGE, com dígito verificador.                         |                                                                                  | NOT NULL, UNIQUE           |
| `nome_municipio`               | `varchar(45)`  | Nome do município ou unidade equivalente.                                             |                                                                                  | NOT NULL                   |
| `categoria_localidade_sede`    | `varchar(45)`  | Categoria da localidade principal, como Cidade.                                       |                                                                                  | NOT NULL                   |
| `subcategoria_localidade_sede` | `varchar(20)`  | Subcategoria da localidade principal, como Sede Municipal ou Capital Federal.         |                                                                                  | Pode ficar vazia           |
| `cod_localidade_sede`          | `varchar(12)`  | Código da localidade principal, igual ao código completo do município nesta extração. |                                                                                  | NOT NULL                   |
| `nome_localidade_sede`         | `varchar(45)`  | Nome da localidade principal, igual ao nome do município nesta extração.              |                                                                                  | NOT NULL                   |
| `latitude_sede`                | `decimal(6,4)` | Latitude da localidade principal em graus decimais, extraída do atributo do KML.      |                                                                                  | NOT NULL, entre -90 e 90   |
| `longitude_sede`               | `decimal(7,4)` | Longitude da localidade principal em graus decimais, extraída do atributo do KML.     |                                                                                  | NOT NULL, entre -180 e 180 |
| `ano_referencia`               | `year`         | Ano de referência extraído do nome do arquivo KML.                                    |                                                                                  | NOT NULL                   |
| `arquivo_fonte`                | `varchar(255)` | Caminho do KML de origem relativo à pasta de entrada.                                 |                                                                                  | NOT NULL                   |

## `gestor` 

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| 1 | `uf_zi` | `char(6)` | Município Gestor. | — |  |
| 72 | `gestor_tp` | `char(1)` | Tipo de gestor. | — |  |
| 73 | `gestor_cpf` | `char(15)` | Identificador do gestor no layout RD (o campo de origem possui 15 posições). | PK; Referenciado por `aih.gestor_cpf` | NOT NULL; PRIMARY KEY |

## `aih`

Identificação, processamento, autorização e valores da Autorização de Internação Hospitalar (AIH).

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| 2 | `ano_cmpt` | `char(4)` | Ano de processamento da AIH, no formato aaaa. | FK → `competencia.ano_cmpt` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 3 | `mes_cmpt` | `char(2)` | Mês de processamento da AIH, no formato mm. | FK → `competencia.mes_cmpt` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| — | `id_aih` | `int` | Identificador interno da ocorrência de processamento da AIH. | PK; Referenciado por `internacao.id_aih` | NOT NULL; PRIMARY KEY; AUTO_INCREMENT |
| 6 | `n_aih` | `char(13)` | Número da AIH informado na fonte. Não é chave única do registro processado. |  | NOT NULL |
| 7 | `ident` | `char(1)` | Identificação do tipo da AIH. |  | NOT NULL |
| 36 | `val_tot` | `decimal(14,2)` | Valor total da AIH. |  | NULL; CHECK de valor não negativo |
| 59 | `homonimo` | `char(1)` | Indicador se o paciente da AIH é homônimo do paciente de outra AIH. |  |  |
| 67 | `seq_aih5` | `char(3)` | Sequencial de longa permanência (AIH tipo 5). |  |  |
| 71 | `gestor_cod` | `char(5)` | Código do gestor no layout físico atual. |  | NULL |
| 74 | `gestor_dt` | `date` | Data da autorização dada pelo gestor, convertida de `AAAAMMDD`. |  | NULL |
| 83 | `regct` | `char(4)` | Regra contratual. |  |  |
| 88 | `aud_just` | `char(50)` | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde. |  |  |
| 89 | `sis_just` | `char(50)` | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde. |  |  |
| | `id_servicos` | `int` | Identificador dos serviços associados à ocorrência de AIH. | FK → `servicos.id_servicos` | NOT NULL; FK; UNIQUE; ON DELETE/UPDATE NO ACTION |
| | `gestor_cpf` | `char(15)` | Identificador do gestor relacionado à AIH. | FK → `gestor.gestor_cpf` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |

## `internacao`

Dados relativos ao evento de internação.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id_internacao` | `int` | Identificador interno da internação. | PK; Referenciado por `diagnostico.id_internacao`, `procedimentos.id_internacao` e `uti.id_internacao` | NOT NULL; PRIMARY KEY; AUTO_INCREMENT |
| 4 | `espec` | `char(2)` | Especialidade do Leito |  |  |
| 21 | `diar_acom` | `decimal(3)` | Quantidade de diárias de acompanhante. |  | NULL |
| 22 | `qt_diarias` | `decimal(3)` | Quantidade de diárias. |  | NULL |
| 39 | `dt_inter` | `date` | Data de internação, convertida de `AAAAMMDD`. |  | NOT NULL |
| 40 | `dt_saida` | `date` | Data de saída, convertida de `AAAAMMDD`. |  | NULL |
| 43 | `cobranca` | `char(2)` | Motivo de Saída/Permanência da internação |  |  |
| 48 | `ind_vdrl` | `char(1)` | Indica exame VDRL. |  |  |
| 52 | `dias_perm` | `decimal(5)` | Dias de Permanência. |  | NULL |
| 53 | `morte` | `decimal(1)` | Indica Óbito. |  | NULL; CHECK em 0 ou 1 |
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
| | `id_aih` | `int` | Ocorrência de AIH associada à internação. | FK → `aih.id_aih` | NOT NULL; FK; UNIQUE; ON DELETE/UPDATE NO ACTION |
| | `id_paciente` | `int` | Registro demográfico associado à ocorrência. | FK → `paciente.id_paciente` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| | `cnes` | `char(7)` | Código CNES do estabelecimento associado à internação. | FK → `estabelecimento.cnes` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |

## `estabelecimento`

Identificação, localização e natureza do estabelecimento.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| 5 | `cgc_hosp` | `char(14)` | CNPJ do Estabelecimento. |  |  |
| 44 | `natureza` | `char(2)` | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. |  |  |
| 45 | `nat_jur` | `char(4)` | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA |  |  |
| 46 | `gestao` | `char(1)` | Indica o tipo de gestão do hospital. |  |  |
| 49 | `munic_mov` | `char(6)` | Município do Estabelecimento. | FK → `ref_municipio.cod_municipio_datasus` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 75 | `cnes` | `char(7)` | Código CNES do hospital. | PK; Referenciado por `internacao.cnes` | NOT NULL; PRIMARY KEY |
| 76 | `cnpj_mant` | `char(14)` | CNPJ da mantenedora. |  |  |

## `paciente`

Características declaradas do paciente na AIH.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id_paciente` | `int` | Identificador interno do registro demográfico da ocorrência. Não identifica uma pessoa deduplicada entre internações. | PK; Referenciado por `internacao.id_paciente` | NOT NULL; PRIMARY KEY; AUTO_INCREMENT |
| 8 | `cep` | `char(8)` | CEP do paciente. |  |  |
| 9 | `munic_res` | `char(6)` | Município de Residência do Paciente | FK → `ref_municipio.cod_municipio_datasus` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION |
| 10 | `nasc` | `date` | Data de nascimento, convertida de `AAAAMMDD`. |  | NULL |
| 11 | `sexo` | `char(1)` | Sexo do paciente. |  |  |
| 50 | `cod_idade` | `char(1)` | Unidade de medida da idade. |  |  |
| 51 | `idade` | `decimal(2)` | Idade. |  | NULL |
| 54 | `nacional` | `char(3)` | Código da nacionalidade do paciente conforme a largura física observada. |  | NULL |
| 60 | `num_filhos` | `decimal(2)` | Número de filhos do paciente. |  | NULL |
| 61 | `instru` | `char(1)` | Grau de instrução do paciente. |  |  |
| 68 | `cbor` | `char(6)` | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO. |  | NULL |
| 70 | `vincprev` | `char(1)` | Vínculo com a Previdência. |  |  |
| 84 | `raca_cor` | `char(4)` | Raça/Cor do paciente. |  |  |
| 85 | `etnia` | `char(4)` | Etnia do paciente, se raça cor for indígena. |  |  |

## `uti`

Uso e valores de UTI e unidades intermediárias conforme o mapeamento.

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id_uti` | `int` | Identificador interno do registro de UTI. | PK | NOT NULL; PRIMARY KEY; AUTO_INCREMENT |
| 15 | `uti_mes_to` | `decimal(3)` | Quantidade de dias de UTI no mês. |  | NULL |
| 16 | `marca_uti` | `char(2)` | Indica qual o tipo de UTI utilizada pelo paciente. |  |  |
| 20 | `uti_int_to` | `decimal(3)` | Quantidade de diárias em unidade intermediaria. |  | NULL |
| 37 | `val_uti` | `decimal(8,2)` | Valor de UTI. |  | NULL |
| | `id_internacao` | `int` | Internação que originou as diárias e o valor de UTI. | FK → `internacao.id_internacao` | NOT NULL; FK; UNIQUE; ON DELETE/UPDATE NO ACTION |

## `procedimentos`

Procedimentos solicitado e realizado.
Os procedimentos são referenciados no arquivo `TB_SIGTAW.dbf`

| seq_rd | atributo          | tipo       | descrição                                                                 | relacionamento                  | restrições                                |
| -----: | ----------------- | ---------- | ------------------------------------------------------------------------- | ------------------------------- | ----------------------------------------- |
|        | `id_procedimentos` | `int`      | Identificador interno do registro de procedimentos.                       | PK                              | NOT NULL; PRIMARY KEY; AUTO_INCREMENT |
|     23 | `proc_solic`      | `char(10)` | Procedimento solicitado.                                                  | FK → `ref_procedimentos.ip_cod` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION  |
|     24 | `proc_rea`        | `char(10)` | Procedimento realizado.                                                   | FK → `ref_procedimentos.ip_cod` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION  |
|     80 | `complex`         | `char(2)`  | Classificação de complexidade do procedimento (campo presente no modelo). |                                 |                                           |
|     81 | `financ`          | `char(2)`  | Classificação de financiamento (campo presente no modelo).                |                                 |                                           |
|     82 | `faec_tp`         | `char(6)`  | Tipo FAEC (campo presente no modelo).                                     |                                 |                                           |
|        | `id_internacao`   | `int`      | Internação associada aos procedimentos.                                   | FK → `internacao.id_internacao`            | NOT NULL; FK; ON DELETE/UPDATE NO ACTION  |

## `servicos`

| seq_rd | atributo | tipo | descrição | relacionamento | restrições |
| ---: | --- | --- | --- | --- | --- |
| | `id_servicos` | `int` | Identificador único do registro de serviços da ocorrência. | PK; Referenciado por `aih.id_servicos` | NOT NULL; PRIMARY KEY; AUTO_INCREMENT |
| 25 | `val_sh` | `decimal(13,2)` | Valor dos serviços hospitalares. |  | NULL |
| 26 | `val_sp` | `decimal(13,2)` | Valor dos serviços profissionais. |  |  |
| 90 | `val_sh_fed` | `decimal(10,2)` | Valor do complemento federal dos serviços hospitalares. |  |  |
| 91 | `val_sp_fed` | `decimal(10,2)` | Valor do complemento federal dos serviços profissionais. |  |  |
| 92 | `val_sh_ges` | `decimal(10,2)` | Valor do complemento do gestor estadual ou municipal dos serviços hospitalares. |  |  |
| 93 | `val_sp_ges` | `decimal(10,2)` | Valor do complemento do gestor estadual ou municipal dos serviços profissionais. |  |  |



## `diagnostico`

Códigos CID e seus tipos conforme os campos de origem.


| atributo           | tipo          | descrição                                                                                                                          | relacionamento                  | restrições                                 |
| ------------------ | ------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- | ------------------------------------------ |
| `id_diagnostico`   | `int`         | Identificador interno do registro de diagnóstico.                                                                                  | PK                              | NOT NULL; PRIMARY KEY; AUTO_INCREMENT      |
| `cd_cod`           | `char(4)`     | Código da CID-10                                                                                                                   | FK                              |                                            |
| `tpdisec`          | `char(1)`     | Classificação original de `TPDISEC`. Indica se a condição já existia antes da internação ou se foi adquirida durante a internação. |                                 |                                            |
| `tipo_diagnostico` | `varchar(10)` | Papel do diagnóstico no registro de origem.                                                                                        |                                 | NOT NULL; UNIQUE junto com `id_internacao` |
| `id_internacao`    | `int`         | Internação à qual o diagnóstico pertence.                                                                                          | FK → `internacao.id_internacao` | NOT NULL; FK; ON DELETE/UPDATE NO ACTION   |

## `ref_cid` 
Baseado no arquivo `S_CID.DBF`
Armazena os códigos da Classificação Internacional de Doenças, CID-10, suas descrições e informações complementares utilizadas na identificação e classificação dos diagnósticos das internações.

| campo        | tipo e tam.   | descrição                                                         |
| ------------ | ------------- | ----------------------------------------------------------------- |
| `cd_cod`     | `char(4)`     | Código identificador do diagnóstico CID-10.                       |
| `opc`        | `char(1)`     | Indicador de opção do código.                                     |
| `cat`        | `char(1)`     | Indicador de categoria do diagnóstico.                            |
| `subcat`     | `char(1)`     | Indicador de subcategoria do diagnóstico.                         |
| `cd_descr`   | `varchar(50)` | Descrição textual do diagnóstico CID-10.                          |
| `restrsexo`  | `char(1)`     | Indicador de restrição do diagnóstico por sexo.                   |
| `campos_rad` | `char(3)`     | Informação complementar relacionada aos campos de radioterapia.   |
| `estadio`    | `char(1)`     | Indicador de estadiamento.                                        |
| `repete_rad` | `char(1)`     | Indicador relacionado à repetição de informações de radioterapia. |

### Observações
Na tabela `diagnostico`, a relação `1:N` com internação abrange e descreve todas as realidades, substituindo os campos originais do código de CID em `cd_cod`:

|  41 | `diag_princ` | `char(4)` | Código do diagnóstico principal (CID10). |
| --: | ------------ | --------- | ---------------------------------------- |
|  78 | `cid_asso`   | `char(4)` | CID causa.                               |
|  96 | `diagsec1`   | `char(4)` | Diagnóstico secundário1.                 |
|  97 | `diagsec2`   | `char(4)` | Diagnóstico secundário 2.                |
|  98 | `diagsec3`   | `char(4)` | Diagnóstico secundário 3.                |
|  99 | `diagsec4`   | `char(4)` | Diagnóstico secundário 4.                |
| 100 | `diagsec5`   | `char(4)` | Diagnóstico secundário 5.                |
| 101 | `diagsec6`   | `char(4)` | Diagnóstico secundário 6.                |
| 102 | `diagsec7`   | `char(4)` | Diagnóstico secundário 7.                |
| 103 | `diagsec8`   | `char(4)` | Diagnóstico secundário 8.                |
| 104 | `diagsec9`   | `char(4)` | Diagnóstico secundário 9.                |

E, respectivamente, o tipo do diagnóstico secundário, se já era **preexistente** (`1`) ou se foi obtido durante a internação, ou seja, **adquirido** (`2`). Descrito em `TP_DIAGSEC.CNV`

|     |            |           |                                   |
| --: | ---------- | --------- | --------------------------------- |
| 105 | `tpdisec1` | `char(1)` | Tipo de diagnóstico secundário 1. |
| 107 | `tpdisec2` | `char(1)` | Tipo de diagnóstico secundário 2. |
| 108 | `tpdisec3` | `char(1)` | Tipo de diagnóstico secundário 3. |
| 109 | `tpdisec4` | `char(1)` | Tipo de diagnóstico secundário 4. |
| 110 | `tpdisec5` | `char(1)` | Tipo de diagnóstico secundário 5. |
| 111 | `tpdisec6` | `char(1)` | Tipo de diagnóstico secundário 6. |
| 112 | `tpdisec7` | `char(1)` | Tipo de diagnóstico secundário 7. |
| 113 | `tpdisec8` | `char(1)` | Tipo de diagnóstico secundário 8. |
| 114 | `tpdisec9` | `char(1)` | Tipo de diagnóstico secundário 9. |
###### `tipo_diagnostico`
Classifica a função do diagnóstico no contexto da internação, conforme o campo original do DATASUS. Os únicos valores aceitos devem fazer parte do escopo dos nomes identificadores dos seguintes campos originais: `DIAG_PRINC`, `DIAG_SECUN`, `DIAGSEC1`, `DIAGSEC2`, `DIAGSEC3`, `DIAGSEC4`, `DIAGSEC5`, `DIAGSEC6`, `DIAGSEC7`, `DIAGSEC8`, `DIAGSEC9`, `CID_ASSO`.	


## `competencia`
| atributo   | tipo      | descrição                            | relacionamento                      | restrições            |
| ---------- | --------- | ------------------------------------ | ----------------------------------- | --------------------- |
| `ano_cmpt` | `char(4)` | Ano da competência de processamento. | PK; Referenciado por `aih.ano_cmpt` | NOT NULL; PRIMARY KEY |
| `mes_cmpt` | `char(2)` | Mês da competência de processamento. | PK; Referenciado por `aih.mes_cmpt` | NOT NULL; PRIMARY KEY |

## `ref_procedimentos`
| Atributo  | Tipo          | Descrição                                          | Relacionamento                                       | Restrições           |
| --------- | ------------- | -------------------------------------------------- | ---------------------------------------------------- | -------------------- |
| `ip_cod`  | `char(10)`    | Código de identificação do procedimento no SIGTAP. | `procedimentos.proc_solic`, `procedimentos.proc_rea` | PK, NOT NULL |
| `ip_dscr` | `varchar(150)` | Descrição textual do procedimento.                 |                                                      | NOT NULL             |


# RELACIONAMENTOS

| tabela de origem | atributo(s) FK | tabela de destino | atributo(s) referenciado(s) | cardinalidade física |
| --- | --- | --- | --- | --- |
| `aih` | `ano_cmpt`, `mes_cmpt` | `competencia` | `ano_cmpt`, `mes_cmpt` | N:1 |
| `aih` | `id_servicos` | `servicos` | `id_servicos` | 1:1 (UNIQUE) |
| `aih` | `gestor_cpf` | `gestor` | `gestor_cpf` | N:1 |
| `internacao` | `id_aih` | `aih` | `id_aih` | 1:1 (UNIQUE) |
| `internacao` | `id_paciente` | `paciente` | `id_paciente` | N:1 |
| `internacao` | `cnes` | `estabelecimento` | `cnes` | N:1 |
| `diagnostico` | `id_internacao` | `internacao` | `id_internacao` | N:1 |
| `diagnostico` | `cd_cod` | `ref_cid` | `cd_cod` | N:1 |
| `estabelecimento` | `munic_mov` | `ref_municipio` | `cod_municipio_datasus` | N:1 |
| `paciente` | `munic_res` | `ref_municipio` | `cod_municipio_datasus` | N:1 |
| `uti` | `id_internacao` | `internacao` | `id_internacao` | 1:1 (UNIQUE) |
| `procedimentos` | `id_internacao` | `internacao` | `id_internacao` | N:1 |
| `procedimentos` | `proc_solic` | `ref_procedimentos` | `ip_cod` | N:1 |
| `procedimentos` | `proc_rea` | `ref_procedimentos` | `ip_cod` | N:1 |
