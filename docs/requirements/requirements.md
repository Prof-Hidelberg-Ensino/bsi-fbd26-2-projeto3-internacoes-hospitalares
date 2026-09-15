Requisitos do Banco de Dados — Fluxo de Deslocamento Hospitalar

Objetivo

O banco de dados deverá apoiar a análise do fluxo de pacientes entre municípios, permitindo identificar polos e hubs hospitalares, padrões territoriais de deslocamento, motivações clínicas, diferenças nos desfechos e tendências ao longo do tempo.

Requisitos funcionais

RF01 — Identificação da origem e do destino

O sistema deverá identificar o município de residência do paciente e o município onde ocorreu o atendimento ou a internação hospitalar.

RF02 — Classificação do atendimento

O sistema deverá classificar cada atendimento como:

realizado no próprio município de residência;

realizado em outro município;

sem informação suficiente para classificação.

RF03 — Cálculo do fluxo de pacientes

O sistema deverá calcular a quantidade de pacientes deslocados entre cada município de origem e município de destino.

RF04 — Identificação de polos hospitalares

O sistema deverá identificar e classificar os municípios que recebem o maior número e a maior proporção de pacientes provenientes de outros municípios.

RF05 — Identificação de hubs regionais

O sistema deverá identificar municípios que concentram atendimentos provenientes de vários municípios, permitindo analisar a existência de hubs hospitalares regionais.

RF06 — Análise da dependência municipal

O sistema deverá calcular a proporção de moradores de cada município que precisaram receber atendimento hospitalar fora do município de residência.

RF07 — Análise do porte dos municípios

O sistema deverá permitir comparar os fluxos de deslocamento de acordo com o porte populacional dos municípios de origem e destino.

RF08 — Classificação por porte populacional

O sistema deverá classificar os municípios em faixas de porte populacional, como pequeno, médio ou grande, conforme os critérios definidos pela pesquisa.

RF09 — Análise de proximidade territorial

O sistema deverá permitir analisar se os deslocamentos ocorrem entre municípios vizinhos ou entre municípios territorialmente mais distantes.

RF10 — Registro da distância do deslocamento

O sistema deverá armazenar ou calcular a distância aproximada entre o município de residência e o município do atendimento.

RF11 — Identificação da motivação clínica

O sistema deverá relacionar cada deslocamento ao diagnóstico principal do atendimento, representado pelo respectivo código CID-10.

RF12 — Agrupamento de diagnósticos

O sistema deverá permitir agrupar os diagnósticos por código, categoria e capítulo da CID-10.

RF13 — Diagnósticos associados ao deslocamento

O sistema deverá identificar os diagnósticos e grupos da CID-10 que apresentam maior quantidade ou proporção de atendimentos realizados fora do município de residência.

RF14 — Comparação do tempo de permanência

O sistema deverá calcular e comparar o tempo médio e mediano de permanência hospitalar entre pacientes deslocados e pacientes atendidos no próprio município.

RF15 — Comparação da taxa de óbito

O sistema deverá calcular e comparar a taxa de óbito entre pacientes deslocados e pacientes atendidos no município de residência.

RF16 — Análise estatística dos desfechos

O sistema deverá fornecer os dados necessários para verificar se as diferenças de tempo de permanência e taxa de óbito entre os grupos são estatisticamente significativas.

RF17 — Análise temporal dos deslocamentos

O sistema deverá permitir consultar a evolução dos fluxos hospitalares por mês, trimestre, semestre e ano.

RF18 — Identificação de tendências

O sistema deverá permitir classificar a evolução do fluxo hospitalar como crescente, decrescente ou estável durante o período analisado.

RF19 — Identificação de sazonalidade

O sistema deverá permitir identificar períodos do ano nos quais determinados fluxos ou diagnósticos apresentam aumento recorrente.

RF20 — Aplicação de filtros

O sistema deverá permitir filtrar as análises por período, município de origem, município de destino, sexo, faixa etária, diagnóstico CID-10 e desfecho do atendimento.

RF21 — Geração de indicadores

O sistema deverá gerar indicadores sobre volume de deslocamentos, municípios atendidos, municípios de destino, tempo de permanência, taxa de óbito e diagnósticos predominantes.

RF22 — Consulta das rotas mais frequentes

O sistema deverá apresentar os pares de municípios de origem e destino com maior fluxo de pacientes.

RF23 — Geração de rankings

O sistema deverá gerar rankings dos principais municípios receptores, principais municípios emissores e principais diagnósticos associados ao deslocamento.

RF24 — Exportação dos resultados

O sistema deverá permitir a exportação dos resultados das consultas e dos indicadores em formato CSV ou equivalente.

Requisitos não funcionais

RNF01 — Integridade dos dados

O banco de dados deverá garantir a consistência dos relacionamentos entre atendimentos, municípios, diagnósticos, internações e desfechos.

RNF02 — Identificação padronizada dos municípios

Os municípios deverão ser identificados preferencialmente pelo código oficial do IBGE, evitando ambiguidades provocadas por nomes iguais ou grafias diferentes.

RNF03 — Padronização dos diagnósticos

Os diagnósticos deverão utilizar códigos válidos e padronizados conforme a classificação CID-10.

RNF04 — Qualidade dos dados

O sistema deverá identificar registros incompletos, duplicados, inválidos ou inconsistentes antes da realização das análises.

RNF05 — Tratamento de dados ausentes

Os valores ausentes deverão ser identificados e tratados sem serem automaticamente interpretados como zero ou ausência de deslocamento.

RNF06 — Desempenho

As consultas analíticas mais frequentes deverão ser executadas em tempo aceitável, mesmo diante de grandes volumes de registros hospitalares.

RNF07 — Indexação

O banco de dados deverá utilizar índices nos campos mais consultados, especialmente município de origem, município de destino, data do atendimento, CID-10 e desfecho.

RNF08 — Escalabilidade

A estrutura deverá permitir a inclusão de novos períodos, municípios e registros hospitalares sem exigir a reformulação completa do banco de dados.

RNF09 — Segurança

O acesso ao banco de dados deverá ser controlado por autenticação e diferentes níveis de permissão.

RNF10 — Privacidade

Os dados pessoais e de saúde deverão ser anonimizados ou pseudonimizados, evitando a identificação direta dos pacientes.

RNF11 — Conformidade legal

O tratamento dos dados deverá respeitar a Lei Geral de Proteção de Dados Pessoais (LGPD), considerando que informações de saúde são dados pessoais sensíveis.

RNF12 — Rastreabilidade

O sistema deverá registrar a origem dos dados, o período de referência e as transformações realizadas durante a importação e o tratamento.

RNF13 — Reprodutibilidade

As consultas e os critérios utilizados para gerar indicadores deverão ser documentados, permitindo que as análises sejam repetidas.

RNF14 — Compatibilidade

O banco de dados deverá permitir integração com ferramentas de análise estatística e visualização, como Python, R, Power BI ou equivalentes.

RNF15 — Manutenibilidade

A estrutura do banco, suas tabelas, seus atributos, suas restrições e seus relacionamentos deverão possuir documentação clara e nomenclatura padronizada.

RNF16 — Backup e recuperação

O sistema deverá permitir a realização periódica de backups e a recuperação dos dados em caso de falha.

RNF17 — Precisão temporal

As datas de admissão, alta e óbito deverão utilizar formato padronizado, possibilitando calcular corretamente o tempo de permanência e as tendências temporais.

RNF18 — Auditabilidade

As alterações realizadas nos dados utilizados pela pesquisa deverão ser registradas, contendo, quando aplicável, a data, o responsável e o tipo de modificação.

Relação entre perguntas de pesquisa e requisitos

Pergunta de pesquisa

Requisitos relacionados

Quais municípios concentram pacientes vindos de fora?

RF01 a RF04, RF21 e RF23

Existem hubs que atendem uma região inteira?

RF03, RF05, RF06 e RF22

Qual é a dinâmica territorial dos deslocamentos?

RF07 a RF10

Quais diagnósticos motivam os deslocamentos?

RF11 a RF13

Qual é o impacto no tempo de permanência e nos óbitos?

RF14 a RF16

Como o fluxo evoluiu ao longo do tempo?

RF17 a RF19

Observação metodológica

O banco de dados poderá demonstrar quais diagnósticos estão mais associados ao deslocamento hospitalar. Entretanto, essa associação, isoladamente, não comprova a ausência de especialidades no município de origem. Para sustentar essa conclusão, será necessário combinar os dados de internação com informações sobre estabelecimentos, leitos, profissionais e serviços de saúde disponíveis em cada município.