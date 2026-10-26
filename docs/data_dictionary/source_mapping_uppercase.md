481 total até o M
# Tabela 1 – Layout dos arquivos RD*.dbf

| SEQ | NOME DO CAMPO | TIPO E TAM      | Descrição/Observações                                                                                                  | TABELA                   |
| --: | ------------- | --------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------ |
|   1 | UF_ZI         | char(6)         | Município Gestor.                                                                                                      | Hospital??               |
|   2 | ANO_CMPT      | char(4)         | Ano de processamento da AIH, no formato aaaa.                                                                          | AIH                      |
|   3 | MES_CMPT      | char(2)         | Mês de processamento da AIH, no formato mm.                                                                            | AIH                      |
|   4 | ESPEC         | char(2)         | Especialidade do Leito                                                                                                 | Internacao               |
|   5 | CGC_HOSP      | char(14)        | CNPJ do Estabelecimento.                                                                                               | Estabalecimento          |
|   6 | N_AIH         | char(13)        | Número da AIH.                                                                                                         | AIH                      |
|   7 | IDENT         | char(1)         | Identificação do tipo da AIH.                                                                                          | AIH                      |
|   8 | CEP           | char(8)         | CEP do paciente.                                                                                                       | Paciente                 |
|   9 | MUNIC_RES     | char(6)         | Município de Residência do Paciente                                                                                    | Paciente                 |
|  10 | NASC          | char(8)         | Data de nascimento do paciente (aaaammdd).                                                                             | Paciente                 |
|  11 | SEXO          | char(1)         | Sexo do paciente.                                                                                                      | Paciente                 |
|  12 | UTI_MES_IN    | numeric(2)      | Zerado                                                                                                                 | UTI                      |
|  13 | UTI_MES_AN    | numeric(2)      | Zerado                                                                                                                 | UTI                      |
|  14 | UTI_MES_AL    | numeric(2)      | Zerado                                                                                                                 | UTI                      |
|  15 | UTI_MES_TO    | numeric(3)      | Quantidade de dias de UTI no mês.                                                                                      | UTI                      |
|  16 | MARCA_UTI     | char(2)         | Indica qual o tipo de UTI utilizada pelo paciente.                                                                     | UTI                      |
|  17 | UTI_INT_IN    | numeric(2)      | Zerado                                                                                                                 | UTI                      |
|  18 | UTI_INT_AN    | numeric(2)      | Zerado                                                                                                                 | UTI                      |
|  19 | UTI_INT_AL    | numeric(2)      | Zerado                                                                                                                 | UTI                      |
|  20 | UTI_INT_TO    | numeric(3)      | Quantidade de diárias em unidade intermediaria.                                                                        | UTI                      |
|  21 | DIAR_ACOM     | numeric(3)      | Quantidade de diárias de acompanhante.                                                                                 | Acompanhante             |
|  22 | QT_DIARIAS    | numeric(3)      | Quantidade de diárias.                                                                                                 | Internacao ???           |
|  23 | PROC_SOLIC    | char(10)        | Procedimento solicitado.                                                                                               | Procedimentos            |
|  24 | PROC_REA      | char(10)        | Procedimento realizado.                                                                                                | Procedimentos            |
|  25 | VAL_SH        | numeric(13,2)   | Valor de serviços hospitalares.                                                                                        | Servicos                 |
|  26 | VAL_SP        | numeric(13,2)   | Valor de serviços profissionais.                                                                                       | Servicos                 |
|  27 | VAL_SADT      | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  28 | VAL_RN        | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  29 | VAL_ACOMP     | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  30 | VAL_ORTP      | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  31 | VAL_SANGUE    | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  32 | VAL_SADTSR    | numeric(11,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  33 | VAL_TRANSP    | numeric(13,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  34 | VAL_OBSANG    | numeric(11,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  35 | VAL_PED1AC    | numeric(11,2)   | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  36 | VAL_TOT       | numeric(14,2)   | Valor total da AIH.                                                                                                    | AIH                      |
|  37 | VAL_UTI       | numeric(8,2)    | Valor de UTI.                                                                                                          | UTI                      |
|  38 | US_TOT        | numeric(10,2)   | Valor total, em dólar.                                                                                                 | OBS. 2                   |
|  39 | DT_INTER      | char(8)         | Data de internação no formato aaammdd.                                                                                 | Internacao               |
|  40 | DT_SAIDA      | char(8)         | Data de saída, no formato aaaammdd.                                                                                    | Internacao               |
|  41 | DIAG_PRINC    | char(4)         | Código do diagnóstico principal (CID10).                                                                               | Diagnostico              |
|  42 | DIAG_SECUN    | char(4)         | Código do diagnostico secundário (CID10). Preenchido com zeros a partir de 201501.                                     | Diagnostico              |
|  43 | COBRANCA      | char(2)         | Motivo de Saída/Permanência da internação                                                                              | Internacao               |
|  44 | NATUREZA      | char(2)         | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza.          | Hospital                 |
|  45 | NAT_JUR       | char(4)         | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA                           | Hospital                 |
|  46 | GESTAO        | char(1)         | Indica o tipo de gestão do hospital.                                                                                   | Hospital                 |
|  47 | RUBRICA       | numeric(5)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  48 | IND_VDRL      | char(1)         | Indica exame VDRL.                                                                                                     | Internacao               |
|  49 | MUNIC_MOV     | char(6)         | Município do Estabelecimento.                                                                                          | Estabelecimento          |
|  50 | COD_IDADE     | char(1)         | Unidade de medida da idade.                                                                                            | Paciente                 |
|  51 | IDADE         | numeric(2)      | Idade.                                                                                                                 | Paciente                 |
|  52 | DIAS_PERM     | numeric(5)      | Dias de Permanência.                                                                                                   | Internacao               |
|  53 | MORTE         | numeric(1)      | Indica Óbito                                                                                                           | Internacao               |
|  54 | NACIONAL      | char(2)         | Código da nacionalidade do paciente.                                                                                   | Paciente                 |
|  55 | NUM_PROC      | char(4)         | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  56 | CAR_INT       | char(2)         | Caráter da internação.                                                                                                 | Internação               |
|  57 | TOT_PT_SP     | numeric(6)      | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  58 | CPF_AUT       | char(11)        | Zerado                                                                                                                 | 🟥 OBS. 1                |
|  59 | HOMONIMO      | char(1)         | Indicador se o paciente da AIH é homônimo do paciente de outra AIH.                                                    | AIH                      |
|  60 | NUM_FILHOS    | numeric(2)      | Número de filhos do paciente.                                                                                          | Paciente                 |
|  61 | INSTRU        | char(1)         | Grau de instrução do paciente.                                                                                         | Paciente                 |
|  62 | CID_NOTIF     | char(4)         | CID de Notificação.                                                                                                    | Internacao               |
|  63 | CONTRACEP1    | char(2)         | Tipo de contraceptivo utilizado.                                                                                       | Internacao               |
|  64 | CONTRACEP2    | char(2)         | Segundo tipo de contraceptivo utilizado.                                                                               | Internacao               |
|  65 | GESTRISCO     | char(1)         | Indicador se é gestante de risco.                                                                                      | Internacao               |
|  66 | INSC_PN       | char(12)        | Número da gestante no pré-natal.                                                                                       | Internacao               |
|  67 | SEQ_AIH5      | char(3)         | Sequencial de longa permanência (AIH tipo 5).                                                                          | AIH                      |
|  68 | CBOR          | char(3)         | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO.                                           | Paciente                 |
|  69 | CNAER         | char(3)         | Código de acidente de trabalho.                                                                                        |                          |
|  70 | VINCPREV      | char(1)         | Vínculo com a Previdência.                                                                                             | Paciente                 |
|  71 | GESTOR_COD    | char(3)         | Motivo de autorização da AIH pelo Gestor.                                                                              | AIH                      |
|  72 | GESTOR_TP     | char(1)         | Tipo de gestor.                                                                                                        | Gestor                   |
|  73 | GESTOR_CPF    | char(11)        | Número do CPF do Gestor.                                                                                               | Gestor                   |
|  74 | GESTOR_DT     | char(8)         | Data da autorização dada pelo Gestor (aaaammdd).                                                                       | AIH                      |
|  75 | CNES          | char(7)         | Código CNES do hospital.                                                                                               | Estabelecimento          |
|  76 | CNPJ_MANT     | char(14)        | CNPJ da mantenedora.                                                                                                   | Estabelecimento          |
|  77 | INFEHOSP      | char(1)         | Status de infecção hospitalar.                                                                                         | Internacao               |
|  78 | CID_ASSO      | char(4)         | CID causa.                                                                                                             | Diagnostico              |
|  79 | CID_MORTE     | char(4)         | CID da morte. (CID causa do óbito)                                                                                     | Obito                    |
|  80 | COMPLEX       | char(2)         | Complexidade.                                                                                                          | Procedimentos?RD2008     |
|  81 | FINANC        | char(2)         | Tipo de financiamento.                                                                                                 | Procedimentos?RD2008<br> |
|  82 | FAEC_TP       | char(6)         | Subtipo de financiamento FAEC.                                                                                         | Procedimentos?RD2008<br> |
|  83 | REGCT         | char(4)         | Regra contratual.                                                                                                      | AIH                      |
|  84 | RACA_COR      | char(4)         | Raça/Cor do paciente.                                                                                                  | Paciente                 |
|  85 | ETNIA         | char(4)         | Etnia do paciente, se raça cor for indígena.                                                                           | Paciente                 |
|  86 | SEQUENCIA     | numeric(9)      | Sequencial da AIH na remessa.                                                                                          | 🟥                       |
|  87 | REMESSA       | char(21)        | Número da remessa.                                                                                                     | 🟥                       |
|  88 | AUD_JUST      | char (50)       | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde.                               | AIH                      |
|  89 | SIS_JUST      | char (50)       | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde.                       | AIH                      |
|  90 | VAL_SH_FED    | numeric (10, 2) | Valor do complemento federal de serviços hospitalares. Está incluído no valor total da AIH.                            | Servicos                 |
|  91 | VAL_SP_FED    | numeric (10, 2) | Valor do complemento federal de serviços profissionais. Está incluído no valor total da AIH.                           | Servicos                 |
|  92 | VAL_SH_GES    | numeric (10, 2) | Valor do complemento do gestor (estadual ou municipal) de serviços hospitalares. Está incluído no valor total da AIH.  | Servicos                 |
|  93 | VAL_SP_GES    | numeric (10, 2) | Valor do complemento do gestor (estadual ou municipal) de serviços profissionais. Está incluído no valor total da AIH. | Servicos                 |
|  94 | VAL_UCI       | numeric (10, 2) | Valor de UCI.                                                                                                          | Servicos                 |
|  95 | MARCA_UCI     | char (2)        | Tipo de UCI utilizada pelo paciente.                                                                                   | Internação               |
|  96 | DIAGSEC1      | char (4)        | Diagnóstico secundário1.                                                                                               | Diagnostico              |
|  97 | DIAGSEC2      | char (4)        | Diagnóstico secundário 2.                                                                                              | Diagnostico              |
|  98 | DIAGSEC3      | char (4)        | Diagnóstico secundário 3.                                                                                              | Diagnostico              |
|  99 | DIAGSEC4      | char (4)        | Diagnóstico secundário 4.                                                                                              | Diagnostico              |
| 100 | DIAGSEC5      | char (4)        | Diagnóstico secundário 5.                                                                                              | Diagnostico              |
| 101 | DIAGSEC6      | char (4)        | Diagnóstico secundário 6.                                                                                              | Diagnostico              |
| 102 | DIAGSEC7      | char (4)        | Diagnóstico secundário 7.                                                                                              | Diagnostico              |
| 103 | DIAGSEC8      | char (4)        | Diagnóstico secundário 8.                                                                                              | Diagnostico              |
| 104 | DIAGSEC9      | char (4)        | Diagnóstico secundário 9.                                                                                              | Diagnostico              |
| 105 | TPDISEC1      | char(1)         | Tipo de diagnóstico secundário 1.                                                                                      | Diagnostico              |
| 107 | TPDISEC2      | char(1)         | Tipo de diagnóstico secundário 2.                                                                                      | Diagnostico              |
| 108 | TPDISEC3      | char(1)         | Tipo de diagnóstico secundário 3.                                                                                      | Diagnostico              |
| 109 | TPDISEC4      | char(1)         | Tipo de diagnóstico secundário 4.                                                                                      | Diagnostico              |
| 110 | TPDISEC5      | char(1)         | Tipo de diagnóstico secundário 5.                                                                                      | Diagnostico              |
| 111 | TPDISEC6      | char(1)         | Tipo de diagnóstico secundário 6.                                                                                      | Diagnostico              |
| 112 | TPDISEC7      | char(1)         | Tipo de diagnóstico secundário 7.                                                                                      | Diagnostico              |
| 113 | TPDISEC8      | char(1)         | Tipo de diagnóstico secundário 8.                                                                                      | Diagnostico              |
| 114 | TPDISEC9      | char(1)         | Tipo de diagnóstico secundário 9.                                                                                      | Diagnostico              |

# Tabela 2 – Layout dos arquivos SP*.dbf

| SEQ | NOME DO CAMPO | TIPO E TAM     | Descrição/Observações                                                                                                          |
| --: | ------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------ |
|   1 | SP_GESTOR     | char(6)        | Unidade de Federação + Código Município de Gestão ou UF0000 se o Estabelecimento Executante está sob Gestão Estadual.          |
|   2 | SP_UF         | char (2)       | Unidade da Federação.                                                                                                          |
|   3 | SP_AA         | char(4)        | Ano da internação.                                                                                                             |
|   4 | SP_MM         | char(2)        | Mês da internação.                                                                                                             |
|   5 | SP_CNES       | char(7)        | Código do CNES do Estabelecimento de Saúde executante da AIH.                                                                  |
|   6 | SP_NAIH       | char(13)       | Número da AIH.                                                                                                                 |
|   7 | SP_PROCREA    | char (10)      | Procedimento principal realizado na AIH.                                                                                       |
|   8 | SP_DTINTER    | char (8)       | Data da internação.                                                                                                            |
|   9 | SP_DTSAIDA    | char (8)       | Data de saída.                                                                                                                 |
|  10 | SP_NUM_PR     | char (8)       | Zerado                                                                                                                         |
|  11 | SP_TIPO       | char (2)       | Zerado                                                                                                                         |
|  12 | SP_CPFCGC     | char (14)      | CNES, CPF ou CNPJ do prestador do serviço do ato profissional.                                                                 |
|  13 | SP_ATOPROF    | char (10)      | Procedimento referente ao ato profissional.                                                                                    |
|  14 | SP_TP_ATO     | char (2)       | Zerado.                                                                                                                        |
|  15 | SP_QTD_ATO    | numeric (4)    | Quantidade de atos profissionais.                                                                                              |
|  16 | SP_PTSP       | char (6)       | Quantidade de pontos.                                                                                                          |
|  17 | SP_NF         | char (8)       | Nota fiscal do material empregado quando órtese/prótese, quando não, o campo representa a data do ato.                         |
|  18 | SP_VALATO     | numeric (14,2) | Valor do ato profissional.                                                                                                     |
|  19 | SP_M_HOSP     | char (6)       | Município de localização do Estabelecimento Executante da AIH.                                                                 |
|  20 | SP_M_PAC      | char (6)       | Município de residência do paciente.                                                                                           |
|  21 | SP_DES_HOS    | char (1)       | Indica se a UF de residência do paciente é diferente da UF de localização do estabelecimento.                                  |
|  22 | SP_DES_PAC    | char (1)       | Indica se a UF de residência do paciente é diferente da UF de localização do estabelecimento.                                  |
|  23 | SP_COMPLEX    | char (2)       | Complexidade do ato profissional.                                                                                              |
|  24 | SP_FINANC     | char (2)       | Tipo de financiamento do ato profissional.                                                                                     |
|  25 | SP_CO_FAEC    | char (6)       | Tipo de financiamento (04-FAEC) + Subtipo de financiamento relacionado ao tipo de financiamento (04-FAEC) do ato profissional. |
|  26 | SP_PF_CBO     | char (6)       | Código de Ocupação Brasileira do Profissional que realizou o ato ou “00000” caso não tenha sido.                               |
|  27 | SP_PF_DOC     | char (15)      | Documento de pessoa jurídica.                                                                                                  |
|  28 | SP_PJ_DOC     | char (14)      | Documento de pessoa física.                                                                                                    |
|  29 | IN_TP_VAL     | char (1)       | Tipo de valor: 1 - SP /2 –SH.                                                                                                  |
|  30 | SEQUENCIA     | char (9)       | Código sequencial.                                                                                                             |
|  31 | REMESSA       | char (21)      | Nome da remessa.                                                                                                               |
|  32 | SERV_CLA      | char (6)       | Serviço/Classificação.                                                                                                         |
|  33 | SP_CIDPRI     | char (4)       | CID Principal.                                                                                                                 |
|  34 | SP_CIDSEC     | char (4)       | CID Secundário.                                                                                                                |
|  35 | SP_QT_PROC    | numeric(4)     | Quantidade de procedimentos realizados.                                                                                        |
|  36 | SP_U_AIH      | char(1)        | Indicador único da AIH. Contabiliza a AIH sem repetições.                                                                      |

# OBSERVAÇÕES
OBS. 1: Atributo sem descriação, "zerado", e nenhum valor na tabela (valor igual a zero).

OBS. 2: Valor não identificado pela documentação, aberto apenas para especulação
US_TOTAL: interpretado como valor total da AIH em dólar, mas irrelevante ao nível do trabalho.


86 SEQUENCIA: O atributo SEQUENCIA não é relevante para o escopo do projeto, pois possui natureza administrativa, sendo utilizado apenas para identificar a posição de uma AIH dentro de uma remessa de dados processada pelo SIH/SUS. Ele não contém informações clínicas, demográficas ou geográficas que contribuam diretamente para a análise das internações hospitalares e dos fluxos de pacientes entre municípios. Portanto, sua inclusão no modelo de dados não agrega valor aos objetivos analíticos do projeto.

87 REMESSA: A entidade Remessa não é relevante para o escopo do projeto, pois possui natureza administrativa, sendo utilizada apenas para identificar e controlar os lotes de AIHs enviados para processamento no SIH/SUS. Ela não contém informações clínicas, demográficas ou geográficas que contribuam diretamente para a análise das internações hospitalares e dos fluxos de pacientes entre municípios. Portanto, sua inclusão no modelo de dados não agrega valor aos objetivos analíticos do projeto. Não precisa estar presente do modelo analítico (banco de dados do projeto)