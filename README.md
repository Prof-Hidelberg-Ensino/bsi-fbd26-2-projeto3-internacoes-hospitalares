## 1.0 Fluxo do Trabalho
O fluxo de trabalho da equipe foi estruturado para garantir a rastreabilidade e a automação do ciclo de desenvolvimento, permitindo que a carga de dados seja executada **N vezes** sem perda de integridade. As etapas executadas foram:

1. **Estudo de Domínio e Fonte:** Análise da "Visão Geral" do projeto para compreensão do sistema **SIHSUS** (Sistema de Informações Hospitalares do SUS) e identificação do servidor FTP do **DATASUS** como fonte primária.
2. **Organização Interna:** Planejamento e divisão de papéis em duplas, separando as frentes de captura técnica, documentação de metadados (Dicionário de Dados) e análise de requisitos funcionais.
3. **Ingestão Automatizada de Dados (Staging):** Desenvolvimento e execução do script **download.py**. O código realiza a conexão via protocolo FTP com o servidor `ftp.datasus.gov.br`, automatizando a captura de arquivos brutos em formato `.dbc` e armazenando-os na área de **STAGING** para preservar a proveniência dos dados.
4. **Processamento e Conversão:** Implementação do script **decompress.py** para realizar a descompactação dos arquivos `.dbc` para o formato `.dbf`, tornando os dados legíveis para análise exploratória e futura integração.
5. **Metadados e Análise Preliminar:** Criação dos arquivos `data_dic.md` e `data_dic.csv` para traduzir atributos codificados (ex: `RACA_COR`, `DIAG_PRINC`) e identificação das entidades fundamentais para o banco: **AIH, Paciente, Estabelecimento, Internação e Diagnóstico**.
6. **Modelagem e Definição Estratégica:** Início do projeto conceitual/lógico no MySQL Workbench (**bd\_sih\_workbench.mwb**) e realização de brainstorming para a escolha do subtema definitivo: **"Fluxo de deslocamento hospitalar entre municípios"**

## 2.0 Divisão de responsabilidades das etapas
### 2.1 Documentação Entregável da Fase 01:
- Fluxo do trabalho executado (BRUNA + ÍAM)
- Relatório resumido com as reuniões (RYAN + ERIKE)
- Códigos utilizados para baixar e analisar os dados (Erike)
- Cópia dos dados baixados, originais e organizados. (Erike)
- Cópia do slide em PDF (RYAN + ??)

### 2.2 Fluxo do Projeto
- Identificação e descrição da fonte (**Erike**)
- Análise preliminar dos arquivos/endpoints (**Erike**)
- Dicionário inicial dos dados (**ERIKE, RYAN**)
#### 2.2.1 Análise preliminar
- Problemas encontrados nos dados **(ERIKE)**
- Identificação preliminar de entidades **(ERIKE, RYAN)**
#### 2.2.2 Definição de subtema **(GERAL)**
- Elencar três possíveis subtemas de projeto
- Escolher um e apresentar justificativa para escolha
- Apresentar possíveis perguntas que o banco deverá ser capaz de responder

## 3.0 Relatório de reuniões
### 3.1 Reunião (07/09/2026)
1. Análise geral do projeto
    - O que está sendo cobrado na primeira entrega?
2. Apresentação da forma de obtenção dos dados
    - Como foi feito o download dos arquivos brutos
3. Divisão de responsabilidades
4. Apresentação de subtemas, brainstorming de ideias

## 4.0 Código utilizados para baixar e analisar os dados
- O código principal para download encontra-se em [src/download.py](../src/download.py)
	- [Link do ChatGPT, chat de auxílio na criação do código](https://chatgpt.com/share/6a9d5da0-f318-83e9-9f12-776229f03286)
- O código para descompactação está em [src/decompress.py](../src/decompress.py)

## 5.0 Cópia dos dados baixados, originais e organizados
- Os arquivos originais estão na pasta `/staging/dbc`
	- Arquivos originais em formato `.dbc`
- Arquivos descompactados estão na pasta `staging/dbf`
	- Arquivos descompactados utilizando para o formato `.dbf` utilizando [código Python](../src/decompress.py).
 
## 6.0 Dicionário de dados
- O dicionário de dados está localizado em [docs/data_dic.md](data_dictionary/data_dic.md).

## 7.0 Cópia do slide em PDF

# Fluxo do Projeto
## 8.0 Forma de obtenção: API, CSV, JSON etc.
- Os arquivos são obtidos no formato original através da conexão FTP no endereço `ftp://ftp.datasus.gov.br`.
- O formato original tem como sufixo `.dbc`; trata-se de uma compactação do ` .dbf`, o formato visualizado por programas oficial do DATASUS. Uma possível conversão pode ser realizada de `.dbf` $\rightarrow$ `.csv` a depender de necessidade futura na integração com o banco de dados.
- Os arquivos possuem nomes padronizados
	- Ex.: `RDAC2601.dbc`, visto que:
		- `RD`: dado reduzido, pode ser SP contendo dados de serviços hospitalares;
		- `AC`: UF do estado, pode ser PB, PE, etc;
		- `26`: Ano do exercício;
		- `01`: mês do exercício.
- O código para obtenção desses arquivos foi feito em Python e está em:
	- [src/download.py](../src/download.py)

## 9.0 Análise preliminar
### 9.1 Problemas nos dados
- Um dos problemas encontrados nos dados, e é o mais crítico, é a existência de campos com códigos.
- Ex.: `RACA_COR` pode ser (`1`, `2`, `3`...)
- Com muita pesquisa, foi visto que para todos os códigos existe um arquivo `.cnv` de referência ou algum `.dbf`, com os possíveis códigos para o campo e sua descrição;
	- No exemplo anterior, o `.cnv` em questão está em `docs/doc_datasus/TAB_SIH/CNV/RACACOR.cnv`.
### 9.2 Entidades
- Inicialmente, foram identificados entidades que, com certeza, pertencem ao banco de dados:
	- AIH, Paciente, Internacao, Estabelecimento, Diagnostico
- Em outra análise, foram discutidas poucas variáveis ainda não claras o suficiente para torná-la fixa, são elas:
	- Competencia, ref_Municipio, Procedimentos
- Para uma visualização breve do desenvolvimento do diagrama de entidades (ER), virifique:
	[bd_sih_workbench.mwb](../database/model/bd_sih_workbench.mwb)

## 10.0 Definição de subtema
### 10.1 Fluxo de deslocamento hospitalar entre municípios
**para onde e por que os pacientes se deslocam para serem internados**.
- Município de residência x município de internação
- Concentração de destino, distância percorrida, tipo de diagnóstico associado ao deslocamento
#### 10.1.1 Ideia central
Investigar **para onde e por que a população se desloca para ser internada**, e o que isso revela sobre a distribuição da estrutura hospitalar no território.
#### 10.1.2 Perguntas
- Quais municípios concentram o maior volume de pacientes vindos de fora?
- Existe um padrão de "hub" hospitalar, onde poucos municípios atendem uma região inteira?
- O deslocamento ocorre mais entre municípios pequenos e vizinhos maiores, ou também entre municípios de porte similar?
- Que tipos de diagnóstico mais motivam deslocamento, indicando ausência de especialidade local?
- Pacientes que se deslocam têm tempo de permanência ou taxa de óbito diferente dos atendidos localmente?
- Esse padrão de deslocamento varia por região do país?
- O deslocamento mudou ao longo do tempo — é crescente, estável ou sazonal?
- Existe relação entre o porte populacional do município de origem e a distância/frequência de deslocamento?
### 10.2 Outros subtemas
#### 10.2.1 Perfil epidemiológico das internações no Brasil
**perfil epidemiológico + diferenças regionais + evolução temporal**.
- Causas das internações;
- Doenças divididas por região;
- Grupos sociais mais afetados por determinadas doenças.
##### 10.2.1.1 Ideia central
- Uma análise epidemológica abrangente sobre as internações em todo o território brasileiro; afim de responder o maior número de perguntas.
- Investigar **por que a população brasileira é internada** e como isso varia territorial e demograficamente.
##### 10.2.1.2 Perguntas
- Quais são as principais causas de internação no Brasil?
- Os principais diagnósticos variam entre estados?
- Existem diferenças entre homens e mulheres?
- Quais doenças predominam entre idosos?
- Quais diagnósticos têm maior mortalidade hospitalar?
- Como o perfil mudou ao longo dos anos?
- Existem padrões sazonais?
- Algumas doenças são particularmente importantes em determinadas regiões?
- Qual a relação de perfil sociodemográfico (idade, sexo, região de moradia) com as doenças?
#### 10.2.2 Taxa e Perfil de Mortalidade Intra-Hospitalar:
Mapeamento da taxa de óbitos hospitalares por grupo de causas (CID-10), faixa etária e tipo de estabelecimento para identificar determinantes do indicador.
- Através desses dados podemos definir quantos pacientes recebem atendimento no hospital e quando morrem. Qual essa proporção?
- Será que de que a cada 10 homens que recebem atendimento 1 dessa faixa morre dentro do hospital?
- E outra coisa, qual perfil dessas pessoas? são mulheres? crianças? homens?
- O que incide dentro desses hospitais que causam isso?

---

## 11.0 Requisitos

Com base na exploração da fonte e na decisão estratégica do grupo, o projeto seguirá as seguintes diretrizes:

### 11.1 Escopo do Projeto

O banco de dados contemplará os registros de internações do sistema SIHSUS (arquivos tipo RD), focando especificamente nos atributos que permitem o cruzamento entre o **município de residência** do paciente (`MUNIC_RES`) e o **município de internação** (`MUNIC_MOV`). O escopo inclui a integração de tabelas de domínio para diagnósticos (**CID-10**), procedimentos (**SIGTAP**) e estabelecimentos (**CNES**).

### 11.2 Requisitos Funcionais (Perguntas de Negócio)

Para atender ao subtema de **Fluxo de Deslocamento Hospitalar**, o banco de dados deverá ser capaz de responder:

* **Identificação de Polos:** Quais municípios concentram o maior volume de pacientes vindos de fora?
* **Padrão de Rede (Hubs):** Existe um padrão de "hub" hospitalar, onde poucos municípios atendem uma região inteira?
* **Dinâmica Territorial:** O deslocamento ocorre majoritariamente entre municípios pequenos e vizinhos maiores, ou entre municípios de porte similar?
* **Motivação Clínica:** Que tipos de diagnóstico (CID-10) mais motivam o deslocamento, indicando possível ausência de especialidades locais?
* **Impacto no Desfecho:** Pacientes que se deslocam apresentam tempo de permanência ou taxa de óbito estatisticamente diferentes dos atendidos em seu próprio município?
* **Análise de Tendência:** Como esse fluxo de deslocamento evoluiu ao longo do tempo (crescente, estável ou sazonal)?
