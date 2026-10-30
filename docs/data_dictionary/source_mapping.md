# Layout dos arquivos RD*.dbf
| SEQ | NOME DO CAMPO | TIPO E TAM.     | Descrição                                                                                                              | TABELA                   |
| --: | ------------- | --------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------ |
|   1 | uf_zi         | char(6)         | Município Gestor.                                                                                                      | gestor                   |
|   2 | ano_cmpt      | char(4)         | Ano de processamento da AIH, no formato aaaa.                                                                          | aih                      |
|   3 | mes_cmpt      | char(2)         | Mês de processamento da AIH, no formato mm.                                                                            | aih                      |
|   4 | espec         | char(2)         | Especialidade do Leito                                                                                                 | internacao               |
|   5 | cgc_hosp      | char(14)        | CNPJ do Estabelecimento.                                                                                               | estabalecimento          |
|   6 | n_aih         | char(13)        | Número da AIH.                                                                                                         | aih                      |
|   7 | ident         | char(1)         | Identificação do tipo da AIH.                                                                                          | aih                      |
|   8 | cep           | char(8)         | CEP do paciente.                                                                                                       | paciente                 |
|   9 | munic_res     | char(6)         | Município de Residência do Paciente                                                                                    | paciente                 |
|  10 | nasc          | char(8)         | Data de nascimento do paciente (aaaammdd).                                                                             | paciente                 |
|  11 | sexo          | char(1)         | Sexo do paciente.                                                                                                      | paciente                 |
|  12 | uti_mes_in    | numeric(2)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  13 | uti_mes_an    | numeric(2)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  14 | uti_mes_al    | numeric(2)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  15 | uti_mes_to    | numeric(3)      | Quantidade de dias de UTI no mês.                                                                                      | uti                      |
|  16 | marca_uti     | char(2)         | Indica qual o tipo de UTI utilizada pelo paciente.                                                                     | uti                      |
|  17 | uti_int_in    | numeric(2)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  18 | uti_int_an    | numeric(2)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  19 | uti_int_al    | numeric(2)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  20 | uti_int_to    | numeric(3)      | Quantidade de diárias em unidade intermediaria.                                                                        | uti                      |
|  21 | diar_acom     | numeric(3)      | Quantidade de diárias de acompanhante.                                                                                 | acompanhante             |
|  22 | qt_diarias    | numeric(3)      | Quantidade de diárias.                                                                                                 | internacao               |
|  23 | proc_solic    | char(10)        | Procedimento solicitado.                                                                                               | procedimentos            |
|  24 | proc_rea      | char(10)        | Procedimento realizado.                                                                                                | procedimentos            |
|  25 | val_sh        | numeric(13,2)   | Valor de serviços hospitalares.                                                                                        | servicos                 |
|  26 | val_sp        | numeric(13,2)   | Valor de serviços profissionais.                                                                                       | servicos                 |
|  27 | val_sadt      | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  28 | val_rn        | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  29 | val_acomp     | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  30 | val_ortp      | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  31 | val_sangue    | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  32 | val_sadtsr    | numeric(11,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  33 | val_transp    | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  34 | val_obsang    | numeric(11,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  35 | val_ped1ac    | numeric(11,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  36 | val_tot       | numeric(14,2)   | Valor total da AIH.                                                                                                    | aih                      |
|  37 | val_uti       | numeric(8,2)    | Valor de UTI.                                                                                                          | uti                      |
|  38 | us_tot        | numeric(10,2)   | Valor total, em dólar.                                                                                                 | OBS. 2                   |
|  39 | dt_inter      | char(8)         | Data de internação no formato aaammdd.                                                                                 | internacao               |
|  40 | dt_saida      | char(8)         | Data de saída, no formato aaaammdd.                                                                                    | internacao               |
|  41 | diag_princ    | char(4)         | Código do diagnóstico principal (CID10).                                                                               | diagnostico              |
|  42 | diag_secun    | char(4)         | Código do diagnostico secundário (CID10). Preenchido com zeros a partir de 201501.                                     | diagnostico              |
|  43 | cobranca      | char(2)         | Motivo de Saída/Permanência da internação                                                                              | internacao               |
|  44 | natureza      | char(2)         | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza.          | estabelecimento          |
|  45 | nat_jur       | char(4)         | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA                           | estabalecimento          |
|  46 | gestao        | char(1)         | Indica o tipo de gestão do hospital.                                                                                   | estabalecimento          |
|  47 | rubrica       | numeric(5)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  48 | ind_vdrl      | char(1)         | Indica exame VDRL.                                                                                                     | internacao               |
|  49 | munic_mov     | char(6)         | Município do Estabelecimento.                                                                                          | estabelecimento          |
|  50 | cod_idade     | char(1)         | Unidade de medida da idade.                                                                                            | paciente                 |
|  51 | idade         | numeric(2)      | Idade.                                                                                                                 | paciente                 |
|  52 | dias_perm     | numeric(5)      | Dias de Permanência.                                                                                                   | internacao               |
|  53 | morte         | numeric(1)      | Indica Óbito                                                                                                           | internacao               |
|  54 | nacional      | char(2)         | Código da nacionalidade do paciente.                                                                                   | paciente                 |
|  55 | num_proc      | char(4)         | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  56 | car_int       | char(2)         | Caráter da internação.                                                                                                 | internacao               |
|  57 | tot_pt_sp     | numeric(6)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  58 | cpf_aut       | char(11)        | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  59 | homonimo      | char(1)         | Indicador se o paciente da AIH é homônimo do paciente de outra AIH.                                                    | aih                      |
|  60 | num_filhos    | numeric(2)      | Número de filhos do paciente.                                                                                          | paciente                 |
|  61 | instru        | char(1)         | Grau de instrução do paciente.                                                                                         | paciente                 |
|  62 | cid_notif     | char(4)         | CID de Notificação.                                                                                                    | internacao               |
|  63 | contracep1    | char(2)         | Tipo de contraceptivo utilizado.                                                                                       | internacao               |
|  64 | contracep2    | char(2)         | Segundo tipo de contraceptivo utilizado.                                                                               | internacao               |
|  65 | gestrisco     | char(1)         | Indicador se é gestante de risco.                                                                                      | internacao               |
|  66 | insc_pn       | char(12)        | Número da gestante no pré-natal.                                                                                       | internacao               |
|  67 | seq_aih5      | char(3)         | Sequencial de longa permanência (AIH tipo 5).                                                                          | aih                      |
|  68 | cbor          | char(3)         | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO.                                           | paciente                 |
|  69 | cnaer         | char(3)         | Código de acidente de trabalho.                                                                                        |                          |
|  70 | vincprev      | char(1)         | Vínculo com a Previdência.                                                                                             | paciente                 |
|  71 | gestor_cod    | char(3)         | Motivo de autorização da AIH pelo Gestor.                                                                              | aih                      |
|  72 | gestor_tp     | char(1)         | Tipo de gestor.                                                                                                        | gestor                   |
|  73 | gestor_cpf    | char(11)        | Número do CPF do Gestor.                                                                                               | gestor                   |
|  74 | gestor_dt     | char(8)         | Data da autorização dada pelo Gestor (aaaammdd).                                                                       | aih                      |
|  75 | cnes          | char(7)         | Código CNES do hospital.                                                                                               | estabelecimento          |
|  76 | cnpj_mant     | char(14)        | CNPJ da mantenedora.                                                                                                   | estabelecimento          |
|  77 | infehosp      | char(1)         | Status de infecção hospitalar.                                                                                         | internacao               |
|  78 | cid_asso      | char(4)         | CID causa.                                                                                                             | diagnostico              |
|  79 | cid_morte     | char(4)         | CID da morte. (CID causa do óbito)                                                                                     | obito                    |
|  80 | complex       | char(2)         | Complexidade.                                                                                                          | procedimentos     |
|  81 | financ        | char(2)         | Tipo de financiamento.                                                                                                 | procedimentos |
|  82 | faec_tp       | char(6)         | Subtipo de financiamento FAEC.                                                                                         | procedimentos |
|  83 | regct         | char(4)         | Regra contratual.                                                                                                      | aih                      |
|  84 | raca_cor      | char(4)         | Raça/Cor do paciente.                                                                                                  | paciente                 |
|  85 | etnia         | char(4)         | Etnia do paciente, se raça cor for indígena.                                                                           | paciente                 |
|  86 | sequencia     | numeric(9)      | Sequencial da AIH na remessa.                                                                                          | 🟥                       |
|  87 | remessa       | char(21)        | Número da remessa.                                                                                                     | 🟥                       |
|  88 | aud_just      | char (50)       | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde.                               | aih                      |
|  89 | sis_just      | char (50)       | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde.                       | aih                      |
|  90 | val_sh_fed    | numeric (10, 2) | Valor do complemento federal de serviços hospitalares. Está incluído no valor total da AIH.                            | servicos                 |
|  91 | val_sp_fed    | numeric (10, 2) | Valor do complemento federal de serviços profissionais. Está incluído no valor total da AIH.                           | servicos                 |
|  92 | val_sh_ges    | numeric (10, 2) | Valor do complemento do gestor (estadual ou municipal) de serviços hospitalares. Está incluído no valor total da AIH.  | servicos                 |
|  93 | val_sp_ges    | numeric (10, 2) | Valor do complemento do gestor (estadual ou municipal) de serviços profissionais. Está incluído no valor total da AIH. | servicos                 |
|  94 | val_uci       | numeric (10, 2) | Valor de UCI.                                                                                                          | servicos                 |
|  95 | marca_uci     | char (2)        | Tipo de UCI utilizada pelo paciente.                                                                                   | internacao               |
|  96 | diagsec1      | char (4)        | Diagnóstico secundário1.                                                                                               | diagnostico              |
|  97 | diagsec2      | char (4)        | Diagnóstico secundário 2.                                                                                              | diagnostico              |
|  98 | diagsec3      | char (4)        | Diagnóstico secundário 3.                                                                                              | diagnostico              |
|  99 | diagsec4      | char (4)        | Diagnóstico secundário 4.                                                                                              | diagnostico              |
| 100 | diagsec5      | char (4)        | Diagnóstico secundário 5.                                                                                              | diagnostico              |
| 101 | diagsec6      | char (4)        | Diagnóstico secundário 6.                                                                                              | diagnostico              |
| 102 | diagsec7      | char (4)        | Diagnóstico secundário 7.                                                                                              | diagnostico              |
| 103 | diagsec8      | char (4)        | Diagnóstico secundário 8.                                                                                              | diagnostico              |
| 104 | diagsec9      | char (4)        | Diagnóstico secundário 9.                                                                                              | diagnostico              |
| 105 | tpdisec1      | char(1)         | Tipo de diagnóstico secundário 1.                                                                                      | diagnostico              |
| 107 | tpdisec2      | char(1)         | Tipo de diagnóstico secundário 2.                                                                                      | diagnostico              |
| 108 | tpdisec3      | char(1)         | Tipo de diagnóstico secundário 3.                                                                                      | diagnostico              |
| 109 | tpdisec4      | char(1)         | Tipo de diagnóstico secundário 4.                                                                                      | diagnostico              |
| 110 | tpdisec5      | char(1)         | Tipo de diagnóstico secundário 5.                                                                                      | diagnostico              |
| 111 | tpdisec6      | char(1)         | Tipo de diagnóstico secundário 6.                                                                                      | diagnostico              |
| 112 | tpdisec7      | char(1)         | Tipo de diagnóstico secundário 7.                                                                                      | diagnostico              |
| 113 | tpdisec8      | char(1)         | Tipo de diagnóstico secundário 8.                                                                                      | diagnostico              |
| 114 | tpdisec9      | char(1)         | Tipo de diagnóstico secundário 9.                                                                                      | diagnostico              |

# OBSERVAÇÕES
OBS. 1: Atributo sem descriação, "zerado", e nenhum valor na tabela (valor igual a zero).

OBS. 2: Valor não identificado pela documentação, aberto apenas para especulação
us_total: interpretado como valor total da AIH em dólar, mas irrelevante ao nível do trabalho.


86 `sequencia`: O atributo sequencia não é relevante para o escopo do projeto, pois possui natureza administrativa, sendo utilizado apenas para identificar a posição de uma AIH dentro de uma remessa de dados processada pelo SIH/SUS. Ele não contém informações clínicas, demográficas ou geográficas que contribuam diretamente para a análise das internações hospitalares e dos fluxos de pacientes entre municípios. Portanto, sua inclusão no modelo de dados não agrega valor aos objetivos analíticos do projeto.

87 `remessa`: A entidade remessa não é relevante para o escopo do projeto, pois possui natureza administrativa, sendo utilizada apenas para identificar e controlar os lotes de AIHs enviados para processamento no SIH/SUS. Ela não contém informações clínicas, demográficas ou geográficas que contribuam diretamente para a análise das internações hospitalares e dos fluxos de pacientes entre municípios. Portanto, sua inclusão no modelo de dados não agrega valor aos objetivos analíticos do projeto. Não precisa estar presente do modelo analítico (banco de dados do projeto)