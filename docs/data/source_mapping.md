# Mapeamento do layout RD

A tabela segue a ordem dos 114 campos do layout nos arquivos originais e atuais do DATASUS no momento do projeto.

As conversões e chaves do destino estão no [dicionário físico](data_dictionary.md). As justificativas detalhadas para cada campo marcado com 🟥 estão em [campos excluídos](excluded_fields.md).

| Posição | Campo RD | Tipo no staging | Conteúdo | Destino em `sihsus` |
| ---: | --- | --- | --- | --- |
| 1 | `UF_ZI` | `VARCHAR(6)` | Código do gestor, que também pode representar uma UF. | `gestor.uf_zi` |
| 2 | `ANO_CMPT` | `VARCHAR(4)` | Ano de processamento da AIH, no formato aaaa. | `aih.ano_cmpt` e `competencia.ano_cmpt` |
| 3 | `MES_CMPT` | `VARCHAR(2)` | Mês de processamento da AIH, no formato mm. | `aih.mes_cmpt` e `competencia.mes_cmpt` |
| 4 | `ESPEC` | `VARCHAR(2)` | Especialidade do Leito. | `internacao.espec` |
| 5 | `CGC_HOSP` | `VARCHAR(14)` | CNPJ do Estabelecimento. | `estabelecimento.cgc_hosp` |
| 6 | `N_AIH` | `VARCHAR(13)` | Número da AIH. | `aih.n_aih` |
| 7 | `IDENT` | `VARCHAR(1)` | Identificação do tipo da AIH. | `aih.ident` |
| 8 | `CEP` | `VARCHAR(8)` | CEP do paciente. | `paciente.cep` |
| 9 | `MUNIC_RES` | `VARCHAR(6)` | Município de Residência do Paciente. | `paciente.munic_res` |
| 10 | `NASC` | `VARCHAR(8)` | Data de nascimento do paciente (aaaammdd). | `paciente.nasc` |
| 11 | `SEXO` | `VARCHAR(1)` | Sexo do paciente. | `paciente.sexo` |
| 12 | `UTI_MES_IN` | — | Detalhamento histórico de diárias de UTI, zerado. | 🟥 Excluído |
| 13 | `UTI_MES_AN` | — | Detalhamento histórico de diárias de UTI, zerado. | 🟥 Excluído |
| 14 | `UTI_MES_AL` | — | Detalhamento histórico de diárias de UTI, zerado. | 🟥 Excluído |
| 15 | `UTI_MES_TO` | `VARCHAR(3)` | Total de diárias de UTI informado no RD. | `uti.uti_mes_to` |
| 16 | `MARCA_UTI` | `VARCHAR(2)` | Indica qual o tipo de UTI utilizada pelo paciente. | `uti.marca_uti` |
| 17 | `UTI_INT_IN` | — | Detalhamento histórico de diárias em unidade intermediária, zerado. | 🟥 Excluído |
| 18 | `UTI_INT_AN` | — | Detalhamento histórico de diárias em unidade intermediária, zerado. | 🟥 Excluído |
| 19 | `UTI_INT_AL` | — | Detalhamento histórico de diárias em unidade intermediária, zerado. | 🟥 Excluído |
| 20 | `UTI_INT_TO` | `VARCHAR(3)` | Total de diárias em unidade intermediária informado no RD. | `uti.uti_int_to` |
| 21 | `DIAR_ACOM` | `VARCHAR(3)` | Quantidade de diárias de acompanhante. | `internacao.diar_acom` |
| 22 | `QT_DIARIAS` | `VARCHAR(3)` | Quantidade de diárias. | `internacao.qt_diarias` |
| 23 | `PROC_SOLIC` | `VARCHAR(10)` | Procedimento solicitado. | `procedimentos.proc_solic` |
| 24 | `PROC_REA` | `VARCHAR(10)` | Procedimento realizado. | `procedimentos.proc_rea` |
| 25 | `VAL_SH` | `VARCHAR(13)` | Valor de serviços hospitalares. | `servicos.val_sh` |
| 26 | `VAL_SP` | `VARCHAR(13)` | Valor de serviços profissionais. | `servicos.val_sp` |
| 27 | `VAL_SADT` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 28 | `VAL_RN` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 29 | `VAL_ACOMP` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 30 | `VAL_ORTP` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 31 | `VAL_SANGUE` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 32 | `VAL_SADTSR` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 33 | `VAL_TRANSP` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 34 | `VAL_OBSANG` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 35 | `VAL_PED1AC` | — | Campo histórico de valores, zerado. | 🟥 Excluído |
| 36 | `VAL_TOT` | `VARCHAR(14)` | Valor total da AIH. | `aih.val_tot` |
| 37 | `VAL_UTI` | `VARCHAR(8)` | Valor de UTI. | `uti.val_uti` |
| 38 | `US_TOT` | `VARCHAR(10)` | Valor total em dólares, conforme a origem. | `aih.us_tot` |
| 39 | `DT_INTER` | `VARCHAR(8)` | Data de internação no formato aaammdd. | `internacao.dt_inter` |
| 40 | `DT_SAIDA` | `VARCHAR(8)` | Data de saída, no formato aaaammdd. | `internacao.dt_saida` |
| 41 | `DIAG_PRINC` | `VARCHAR(4)` | Código do diagnóstico principal (CID10). | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 42 | `DIAG_SECUN` | — | Campo legado do diagnóstico secundário, preenchido com zeros desde janeiro de 2015. | 🟥 Excluído |
| 43 | `COBRANCA` | `VARCHAR(2)` | Motivo de Saída/Permanência da internação. | `internacao.cobranca` |
| 44 | `NATUREZA` | `VARCHAR(2)` | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. | `estabelecimento.natureza` |
| 45 | `NAT_JUR` | `VARCHAR(4)` | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA. | `estabelecimento.nat_jur` |
| 46 | `GESTAO` | `VARCHAR(1)` | Indica o tipo de gestão do hospital. | `estabelecimento.gestao` |
| 47 | `RUBRICA` | — | Campo histórico zerado. | 🟥 Excluído |
| 48 | `IND_VDRL` | `VARCHAR(1)` | Indica exame VDRL. | `internacao.ind_vdrl` |
| 49 | `MUNIC_MOV` | `VARCHAR(6)` | Município do Estabelecimento. | `estabelecimento.munic_mov_rd` e `estabelecimento.munic_mov` |
| 50 | `COD_IDADE` | `VARCHAR(1)` | Unidade de medida da idade. | `paciente.cod_idade` |
| 51 | `IDADE` | `VARCHAR(2)` | Idade. | `paciente.idade` |
| 52 | `DIAS_PERM` | `VARCHAR(5)` | Dias de Permanência. | `internacao.dias_perm` |
| 53 | `MORTE` | `VARCHAR(1)` | Indica Óbito. | `internacao.morte` |
| 54 | `NACIONAL` | `VARCHAR(3)` | Código da nacionalidade do paciente. | `paciente.nacional` |
| 55 | `NUM_PROC` | — | Campo histórico zerado. | 🟥 Excluído |
| 56 | `CAR_INT` | `VARCHAR(2)` | Caráter da internação. | `internacao.car_int` |
| 57 | `TOT_PT_SP` | — | Campo histórico zerado. | 🟥 Excluído |
| 58 | `CPF_AUT` | — | Campo histórico zerado. | 🟥 Excluído |
| 59 | `HOMONIMO` | `VARCHAR(1)` | Indicador se o paciente da AIH é homônimo do paciente de outra AIH. | `aih.homonimo` |
| 60 | `NUM_FILHOS` | `VARCHAR(2)` | Número de filhos do paciente. | `paciente.num_filhos` |
| 61 | `INSTRU` | `VARCHAR(1)` | Grau de instrução do paciente. | `paciente.instru` |
| 62 | `CID_NOTIF` | `VARCHAR(4)` | CID de Notificação. | `internacao.cid_notif` |
| 63 | `CONTRACEP1` | `VARCHAR(2)` | Tipo de contraceptivo utilizado. | `internacao.contracep1` |
| 64 | `CONTRACEP2` | `VARCHAR(2)` | Segundo tipo de contraceptivo utilizado. | `internacao.contracep2` |
| 65 | `GESTRISCO` | `VARCHAR(1)` | Indicador se é gestante de risco. | `internacao.gestrisco` |
| 66 | `INSC_PN` | `VARCHAR(12)` | Número da gestante no pré-natal. | `internacao.insc_pn` |
| 67 | `SEQ_AIH5` | `VARCHAR(3)` | Sequencial de longa permanência (AIH tipo 5). | `aih.seq_aih5` |
| 68 | `CBOR` | `VARCHAR(6)` | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO. | `paciente.cbor` |
| 69 | `CNAER` | `VARCHAR(3)` | Código de acidente de trabalho. | `paciente.cnaer` |
| 70 | `VINCPREV` | `VARCHAR(1)` | Vínculo com a Previdência. | `paciente.vincprev` |
| 71 | `GESTOR_COD` | `VARCHAR(5)` | Motivo de autorização da AIH pelo Gestor. | `aih.gestor_cod` |
| 72 | `GESTOR_TP` | `VARCHAR(1)` | Tipo de gestor. | `gestor.gestor_tp` |
| 73 | `GESTOR_CPF` | `VARCHAR(15)` | Número do CPF do Gestor. | `gestor.gestor_cpf` |
| 74 | `GESTOR_DT` | `VARCHAR(8)` | Data da autorização dada pelo Gestor (aaaammdd). | `aih.gestor_dt` |
| 75 | `CNES` | `VARCHAR(7)` | Código CNES do hospital. | `estabelecimento.cnes` |
| 76 | `CNPJ_MANT` | `VARCHAR(14)` | CNPJ da mantenedora. | `estabelecimento.cnpj_mant` |
| 77 | `INFEHOSP` | `VARCHAR(1)` | Status de infecção hospitalar. | `internacao.infehosp` |
| 78 | `CID_ASSO` | `VARCHAR(4)` | CID associado informado no RD. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 79 | `CID_MORTE` | `VARCHAR(4)` | CID da morte. (CID causa do óbito). | `internacao.cid_morte` |
| 80 | `COMPLEX` | `VARCHAR(2)` | Complexidade. | `procedimentos.complex` |
| 81 | `FINANC` | `VARCHAR(2)` | Tipo de financiamento. | `procedimentos.financ` |
| 82 | `FAEC_TP` | `VARCHAR(6)` | Subtipo de financiamento FAEC. | `procedimentos.faec_tp` |
| 83 | `REGCT` | `VARCHAR(4)` | Regra contratual. | `aih.regct` |
| 84 | `RACA_COR` | `VARCHAR(2)` | Raça/Cor do paciente. | `paciente.raca_cor` |
| 85 | `ETNIA` | `VARCHAR(4)` | Etnia do paciente, se raça cor for indígena. | `paciente.etnia` |
| 86 | `SEQUENCIA` | — | Posição da AIH no lote de processamento. Campo administrativo fora do escopo analítico. | 🟥 Excluído |
| 87 | `REMESSA` | — | Identificador do lote de processamento. Campo administrativo fora do escopo analítico. | 🟥 Excluído |
| 88 | `AUD_JUST` | `VARCHAR(50)` | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde. | `aih.aud_just` |
| 89 | `SIS_JUST` | `VARCHAR(50)` | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde. | `aih.sis_just` |
| 90 | `VAL_SH_FED` | `VARCHAR(10)` | Valor do complemento federal de serviços hospitalares. Está incluído no valor total da AIH. | `servicos.val_sh_fed` |
| 91 | `VAL_SP_FED` | `VARCHAR(10)` | Valor do complemento federal de serviços profissionais. Está incluído no valor total da AIH. | `servicos.val_sp_fed` |
| 92 | `VAL_SH_GES` | `VARCHAR(10)` | Valor do complemento do gestor (estadual ou municipal) de serviços hospitalares. Está incluído no valor total da AIH. | `servicos.val_sh_ges` |
| 93 | `VAL_SP_GES` | `VARCHAR(10)` | Valor do complemento do gestor (estadual ou municipal) de serviços profissionais. Está incluído no valor total da AIH. | `servicos.val_sp_ges` |
| 94 | `VAL_UCI` | `VARCHAR(10)` | Valor de UCI. | `internacao.val_uci` |
| 95 | `MARCA_UCI` | `VARCHAR(2)` | Tipo de UCI utilizada pelo paciente. | `internacao.marca_uci` |
| 96 | `DIAGSEC1` | `VARCHAR(4)` | Diagnóstico secundário1. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 97 | `DIAGSEC2` | `VARCHAR(4)` | Diagnóstico secundário 2. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 98 | `DIAGSEC3` | `VARCHAR(4)` | Diagnóstico secundário 3. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 99 | `DIAGSEC4` | `VARCHAR(4)` | Diagnóstico secundário 4. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 100 | `DIAGSEC5` | `VARCHAR(4)` | Diagnóstico secundário 5. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 101 | `DIAGSEC6` | `VARCHAR(4)` | Diagnóstico secundário 6. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 102 | `DIAGSEC7` | `VARCHAR(4)` | Diagnóstico secundário 7. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 103 | `DIAGSEC8` | `VARCHAR(4)` | Diagnóstico secundário 8. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 104 | `DIAGSEC9` | `VARCHAR(4)` | Diagnóstico secundário 9. | `diagnostico.cd_cod` e `diagnostico.tipo_diagnostico` |
| 105 | `TPDISEC1` | `VARCHAR(1)` | Tipo de diagnóstico secundário 1. | `diagnostico.tpdisec` |
| 106 | `TPDISEC2` | `VARCHAR(1)` | Tipo de diagnóstico secundário 2. | `diagnostico.tpdisec` |
| 107 | `TPDISEC3` | `VARCHAR(1)` | Tipo de diagnóstico secundário 3. | `diagnostico.tpdisec` |
| 108 | `TPDISEC4` | `VARCHAR(1)` | Tipo de diagnóstico secundário 4. | `diagnostico.tpdisec` |
| 109 | `TPDISEC5` | `VARCHAR(1)` | Tipo de diagnóstico secundário 5. | `diagnostico.tpdisec` |
| 110 | `TPDISEC6` | `VARCHAR(1)` | Tipo de diagnóstico secundário 6. | `diagnostico.tpdisec` |
| 111 | `TPDISEC7` | `VARCHAR(1)` | Tipo de diagnóstico secundário 7. | `diagnostico.tpdisec` |
| 112 | `TPDISEC8` | `VARCHAR(1)` | Tipo de diagnóstico secundário 8. | `diagnostico.tpdisec` |
| 113 | `TPDISEC9` | `VARCHAR(1)` | Tipo de diagnóstico secundário 9. | `diagnostico.tpdisec` |
| 114 | `FONTE_ORC` | `VARCHAR(2)` | Fonte orçamentária registrada no layout recente. | `aih.fonte_orc` |
