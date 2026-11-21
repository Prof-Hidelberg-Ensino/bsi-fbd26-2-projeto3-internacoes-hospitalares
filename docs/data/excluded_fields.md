# Justificativas para os campos excluídos

Este documento registra a decisão de excluir campos do layout RD antes da criação das tabelas do projeto.

Os arquivos RD continuam sendo aceitos com o cabeçalho completo de origem. Durante a carga, os campos documentados aqui são filtrados e não são inseridos no staging. Por isso, eles também não possuem coluna no esquema analítico SIH/SUS.

## Critérios adotados

- Campos documentados como zerados não armazenam uma medida observável no recorte do projeto. Persisti-los criaria colunas sem variação e sem uso analítico.
- DIAG_SECUN deixou de representar diagnóstico secundário utilizável ao ser preenchido com zeros desde janeiro de 2015. Os diagnósticos secundários utilizáveis são preservados em DIAGSEC1 a DIAGSEC9.
- Campos de remessa descrevem o processamento administrativo do arquivo. Eles não alteram a identificação da internação nem as análises de fluxo entre município de residência e de atendimento.

## Campos excluídos

| Posição | Campo RD | Justificativa |
| ---: | --- | --- |
| 12 | UTI_MES_IN | Campo de detalhamento da quantidade de diárias de UTI na competência de internação. Está zerado no layout de referência, portanto não acrescenta informação além do total preservado em UTI_MES_TO. |
| 13 | UTI_MES_AN | Campo de detalhamento da quantidade de diárias de UTI em competência anterior. Está zerado e não contribui para os totais de UTI analisados. |
| 14 | UTI_MES_AL | Campo de detalhamento da quantidade de diárias de UTI na competência de alta. Está zerado e não contribui para os totais de UTI analisados. |
| 17 | UTI_INT_IN | Campo de detalhamento de diárias em unidade intermediária na competência de internação. Está zerado, enquanto o total relevante permanece em UTI_INT_TO. |
| 18 | UTI_INT_AN | Campo de detalhamento de diárias em unidade intermediária em competência anterior. Está zerado e não fornece medida utilizável. |
| 19 | UTI_INT_AL | Campo de detalhamento de diárias em unidade intermediária na competência de alta. Está zerado e não fornece medida utilizável. |
| 27 | VAL_SADT | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 28 | VAL_RN | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 29 | VAL_ACOMP | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 30 | VAL_ORTP | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 31 | VAL_SANGUE | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 32 | VAL_SADTSR | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 33 | VAL_TRANSP | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 34 | VAL_OBSANG | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 35 | VAL_PED1AC | Campo de valor documentado como zerado. Não representa uma despesa observável no recorte. |
| 42 | DIAG_SECUN | Diagnóstico secundário legado. O campo é preenchido com zeros desde janeiro de 2015, logo não identifica um CID válido no período analisado. |
| 47 | RUBRICA | Campo histórico documentado como zerado. Não discrimina a internação nem oferece informação financeira ou clínica. |
| 55 | NUM_PROC | Campo histórico documentado como zerado. Os procedimentos úteis permanecem em PROC_SOLIC e PROC_REA. |
| 57 | TOT_PT_SP | Campo histórico documentado como zerado. Não fornece medida de serviços profissionais utilizável. |
| 58 | CPF_AUT | Campo histórico documentado como zerado. Não identifica um autorizador utilizável e não é necessário para as análises do projeto. |
| 86 | SEQUENCIA | Identifica a posição administrativa da AIH dentro de uma remessa. Não caracteriza paciente, internação, estabelecimento ou deslocamento municipal. |
| 87 | REMESSA | Identifica o lote administrativo enviado para processamento. Não altera a ocorrência da AIH nem as análises de internação e fluxo municipal. |

## Consequência no modelo

Os totais UTI_MES_TO e UTI_INT_TO, os valores analíticos VAL_SH, VAL_SP, VAL_TOT e VAL_UTI, além dos diagnósticos secundários DIAGSEC1 a DIAGSEC9, continuam disponíveis. A exclusão remove apenas os campos listados nesta página.
