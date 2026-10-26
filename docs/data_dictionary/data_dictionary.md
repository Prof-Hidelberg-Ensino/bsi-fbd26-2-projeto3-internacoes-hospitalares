# Critérios de organização
- Todos os nomes de entidades e atributos estão em letras minúsculas.
- Em cada entidade, os atributos estão em ordem crescente de `seq_rd`, isto é, na ordem em que aparecem na tabela  de origem.
- `ordem` é apenas a posição de apresentação dentro da tabela agrupada; `seq_rd` conserva o número sequencial informado no arquivo em [docs/data_dictionary/source_mapping.md](docs/data_dictionary/source_mapping.md).
# Resumo

| tabela / grupo               | descrição                                                             |
| :--------------------------- | :-------------------------------------------------------------------- |
| `gestor`                     | entidade indicada no mapeamento                                       |
| `aih`                        | Identificação, processamento, autorização e valores da AIH.           |
| `internacao`                 | Dados relativos ao evento de internação.                              |
| `estabelecimento`            | Identificação, localização e natureza do estabelecimento.             |
| `paciente`                   | Características declaradas do paciente na AIH.                        |
| `uti`                        | Uso e valores de UTI e unidades intermediárias conforme o mapeamento. |
| `acompanhante`               | Diárias de acompanhante.                                              |
| `procedimentos`              | Procedimentos solicitado e realizado.                                 |
| `servicos`                   | Componentes dos valores de serviços e de UCI.                         |
| `diagnostico`                | Códigos CID e seus tipos conforme os campos de origem.                |
| `obito`                      | Causa do óbito registrada.                                            |
| `procedimentos_a_validar`    | grupo de revisão / fora do modelo principal                           |
| `sem_mapeamento`             | grupo de revisão / fora do modelo principal                           |
| `campos_zerados`             | grupo de revisão / fora do modelo principal                           |
| `sem_confirmacao`            | grupo de revisão / fora do modelo principal                           |
| `administrativo_fora_escopo` | grupo de revisão / fora do modelo principal                           |


# Entidades mapeadas
## municipio
utilizar br_municip.cnv

MUNIC_RES
MUNIC_MOV

se br_municip.cnv for igual a br_municgestor.cnv, então municipio também terá

> br_municgestor.cnv possui todos os de br_municip.cnv, com excessão de 

UF_ZI

|     | atributo | tipo        | descrição                                            |
| --- | -------- | ----------- | ---------------------------------------------------- |
|     | id       | char(6)     | Código do município, interpretado por br_municip.cnv |
|     | nome     | varchar(45) | Nome do município                                    |
|     | uf       | char(2)     | unidade federativa do município                      |


## 1. `gestor` 

| seq_rd | atributo     | tipo_dbf   | descrição                | CHAVE |
| -----: | :----------- | :--------- | :----------------------- | :---- |
|      1 | `uf_zi`      | `char(6)`  | Município Gestor.        |       |
|     72 | `gestor_tp`  | `char(1)`  | Tipo de gestor.          |       |
|     73 | `gestor_cpf` | `char(11)` | Número do CPF do Gestor. | PK    |

## 2. `aih`

Identificação, processamento, autorização e valores da AIH.

| seq_rd | atributo     | tipo_dbf        | descrição                                                                                        |
| -----: | :----------- | :-------------- | :----------------------------------------------------------------------------------------------- |
|      2 | `ano_cmpt`   | `char(4)`       | Ano de processamento da AIH, no formato aaaa.                                                    |
|      3 | `mes_cmpt`   | `char(2)`       | Mês de processamento da AIH, no formato mm.                                                      |
|      6 | `n_aih`      | `char(13)`      | Número da AIH.                                                                                   |
|      7 | `ident`      | `char(1)`       | Identificação do tipo da AIH.                                                                    |
|     36 | `val_tot`    | `numeric(14,2)` | Valor total da AIH.                                                                              |
|     59 | `homonimo`   | `char(1)`       | Indicador se o paciente da AIH é homônimo do paciente de outra AIH.                              |
|     67 | `seq_aih5`   | `char(3)`       | Sequencial de longa permanência (AIH tipo 5).                                                    |
|     71 | `gestor_cod` | `char(3)`       | Motivo de autorização da AIH pelo Gestor.                                                        |
|     74 | `gestor_dt`  | `char(8)`       | Data da autorização dada pelo Gestor (aaaammdd).                                                 |
|     83 | `regct`      | `char(4)`       | Regra contratual.                                                                                |
|     88 | `aud_just`   | `char(50)`      | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde.         |
|     89 | `sis_just`   | `char(50)`      | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde. |

## 3. `internacao`

Dados relativos ao evento de internação.

| seq_rd | atributo     | tipo_dbf     | descrição                                 |
| -----: | :----------- | :----------- | :---------------------------------------- |
|      4 | `espec`      | `char(2)`    | Especialidade do Leito                    |
|     21 | `diar_acom`  | `numeric(3)` | Quantidade de diárias de acompanhante.    |
|     22 | `qt_diarias` | `numeric(3)` | Quantidade de diárias.                    |
|     39 | `dt_inter`   | `char(8)`    | Data de internação no formato aaammdd.    |
|     40 | `dt_saida`   | `char(8)`    | Data de saída, no formato aaaammdd.       |
|     43 | `cobranca`   | `char(2)`    | Motivo de Saída/Permanência da internação |
|     48 | `ind_vdrl`   | `char(1)`    | Indica exame VDRL.                        |
|     52 | `dias_perm`  | `numeric(5)` | Dias de Permanência.                      |
|     53 | `morte`      | `numeric(1)` | Indica Óbito                              |
|     56 | `car_int`    | `char(2)`    | Caráter da internação.                    |
|     62 | `cid_notif`  | `char(4)`    | CID de Notificação.                       |
|     63 | `contracep1` | `char(2)`    | Tipo de contraceptivo utilizado.          |
|     64 | `contracep2` | `char(2)`    | Segundo tipo de contraceptivo utilizado.  |
|     65 | `gestrisco`  | `char(1)`    | Indicador se é gestante de risco.         |
|     66 | `insc_pn`    | `char(12)`   | Número da gestante no pré-natal.          |
|     77 | `infehosp`   | `char(1)`    | Status de infecção hospitalar.            |
|     95 | `marca_uci`  | `char(2)`    | Tipo de UCI utilizada pelo paciente.      |

## 4. `estabelecimento`

Identificação, localização e natureza do estabelecimento.

| seq_rd | atributo    | tipo_dbf   | descrição                                                                                                     |           |
| -----: | :---------- | :--------- | :------------------------------------------------------------------------------------------------------------ | :-------- |
|      5 | `cgc_hosp`  | `char(14)` | CNPJ do Estabelecimento.                                                                                      |           |
|     44 | `natureza`  | `char(2)`  | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. |           |
|     45 | `nat_jur`   | `char(4)`  | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA                  |           |
|     46 | `gestao`    | `char(1)`  | Indica o tipo de gestão do hospital.                                                                          |           |
|     49 | `munic_mov` | `char(6)`  | Município do Estabelecimento.                                                                                 | municipio |
|     75 | `cnes`      | `char(7)`  | Código CNES do hospital.                                                                                      |           |
|     76 | `cnpj_mant` | `char(14)` | CNPJ da mantenedora.                                                                                          |           |

## 5. `paciente`

Características declaradas do paciente na AIH.

| seq_rd | atributo     | tipo_dbf     | descrição                                                                    |           |
| -----: | :----------- | :----------- | :--------------------------------------------------------------------------- | :-------- |
|      8 | `cep`        | `char(8)`    | CEP do paciente.                                                             |           |
|      9 | `munic_res`  | `char(6)`    | Município de Residência do Paciente                                          | municipio |
|     10 | `nasc`       | `char(8)`    | Data de nascimento do paciente (aaaammdd).                                   |           |
|     11 | `sexo`       | `char(1)`    | Sexo do paciente.                                                            |           |
|     50 | `cod_idade`  | `char(1)`    | Unidade de medida da idade.                                                  |           |
|     51 | `idade`      | `numeric(2)` | Idade.                                                                       |           |
|     54 | `nacional`   | `char(2)`    | Código da nacionalidade do paciente.                                         |           |
|     60 | `num_filhos` | `numeric(2)` | Número de filhos do paciente.                                                |           |
|     61 | `instru`     | `char(1)`    | Grau de instrução do paciente.                                               |           |
|     68 | `cbor`       | `char(3)`    | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO. |           |
|     70 | `vincprev`   | `char(1)`    | Vínculo com a Previdência.                                                   |           |
|     84 | `raca_cor`   | `char(4)`    | Raça/Cor do paciente.                                                        |           |
|     85 | `etnia`      | `char(4)`    | Etnia do paciente, se raça cor for indígena.                                 |           |

## 6. `uti`

Uso e valores de UTI e unidades intermediárias conforme o mapeamento.

| seq_rd | atributo     | tipo_dbf       | descrição                                          |
| -----: | :----------- | :------------- | :------------------------------------------------- |
|     12 | `uti_mes_in` | `numeric(2)`   | Zerado                                             |
|     13 | `uti_mes_an` | `numeric(2)`   | Zerado                                             |
|     14 | `uti_mes_al` | `numeric(2)`   | Zerado                                             |
|     15 | `uti_mes_to` | `numeric(3)`   | Quantidade de dias de UTI no mês.                  |
|     16 | `marca_uti`  | `char(2)`      | Indica qual o tipo de UTI utilizada pelo paciente. |
|     17 | `uti_int_in` | `numeric(2)`   | Zerado                                             |
|     18 | `uti_int_an` | `numeric(2)`   | Zerado                                             |
|     19 | `uti_int_al` | `numeric(2)`   | Zerado                                             |
|     20 | `uti_int_to` | `numeric(3)`   | Quantidade de diárias em unidade intermediaria.    |
|     37 | `val_uti`    | `numeric(8,2)` | Valor de UTI.                                      |


## 8. `procedimentos`

Procedimentos solicitado e realizado.

| seq_rd | atributo     | tipo_dbf   | descrição                |
| -----: | :----------- | :--------- | :----------------------- |
|     23 | `proc_solic` | `char(10)` | Procedimento solicitado. |
|     24 | `proc_rea`   | `char(10)` | Procedimento realizado.  |

## 9. `servicos`
## 10. `diagnostico`

Códigos CID e seus tipos conforme os campos de origem.

| seq_rd | atributo     | tipo_dbf  | descrição                                                                          |
| -----: | :----------- | :-------- | :--------------------------------------------------------------------------------- |
|     41 | `diag_princ` | `char(4)` | Código do diagnóstico principal (CID10).                                           |
|     42 | `diag_secun` | `char(4)` | Código do diagnostico secundário (CID10). Preenchido com zeros a partir de 201501. |
|     78 | `cid_asso`   | `char(4)` | CID causa.                                                                         |
|     96 | `diagsec1`   | `char(4)` | Diagnóstico secundário1.                                                           |
|     97 | `diagsec2`   | `char(4)` | Diagnóstico secundário 2.                                                          |
|     98 | `diagsec3`   | `char(4)` | Diagnóstico secundário 3.                                                          |
|     99 | `diagsec4`   | `char(4)` | Diagnóstico secundário 4.                                                          |
|    100 | `diagsec5`   | `char(4)` | Diagnóstico secundário 5.                                                          |
|    101 | `diagsec6`   | `char(4)` | Diagnóstico secundário 6.                                                          |
|    102 | `diagsec7`   | `char(4)` | Diagnóstico secundário 7.                                                          |
|    103 | `diagsec8`   | `char(4)` | Diagnóstico secundário 8.                                                          |
|    104 | `diagsec9`   | `char(4)` | Diagnóstico secundário 9.                                                          |
|    105 | `tpdisec1`   | `char(1)` | Tipo de diagnóstico secundário 1.                                                  |
|    107 | `tpdisec2`   | `char(1)` | Tipo de diagnóstico secundário 2.                                                  |
|    108 | `tpdisec3`   | `char(1)` | Tipo de diagnóstico secundário 3.                                                  |
|    109 | `tpdisec4`   | `char(1)` | Tipo de diagnóstico secundário 4.                                                  |
|    110 | `tpdisec5`   | `char(1)` | Tipo de diagnóstico secundário 5.                                                  |
|    111 | `tpdisec6`   | `char(1)` | Tipo de diagnóstico secundário 6.                                                  |
|    112 | `tpdisec7`   | `char(1)` | Tipo de diagnóstico secundário 7.                                                  |
|    113 | `tpdisec8`   | `char(1)` | Tipo de diagnóstico secundário 8.                                                  |
|    114 | `tpdisec9`   | `char(1)` | Tipo de diagnóstico secundário 9.                                                  |

## 11. `obito`

Causa do óbito registrada.

| seq_rd | atributo    | tipo_dbf  | descrição                          |
| -----: | :---------- | :-------- | :--------------------------------- |
|     79 | `cid_morte` | `char(4)` | CID da morte. (CID causa do óbito) |
