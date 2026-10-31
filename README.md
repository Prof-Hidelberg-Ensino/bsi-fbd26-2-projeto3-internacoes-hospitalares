# Sumário
[Introdução](#introdução)  
[1 Organização do Projeto](#1-organização-do-projeto)  
 [1.1 Fluxo do Trabalho](#11-fluxo-do-trabalho)  
 [1.2 Divisão de responsabilidades das etapas](#12-divisão-de-responsabilidades-das-etapas)  
 [1.3 Relatório de reuniões](#13-relatório-de-reuniões)  
  [1.3.1 Reunião (07/09/2026)](#131-reunião-07092026)  
 [1.4 Apresentações por slide do projeto](#14-apresentações-por-slide-do-projeto)  
[2 Dados Brutos](#2-dados-brutos)  
 [2.1 Forma de obtenção](#21-forma-de-obtenção)  
  [2.1.1 Código utilizados para baixar e analisar os dados](#211-código-utilizados-para-baixar-e-analisar-os-dados)  
[3 Análise preliminar](#3-análise-preliminar)  
 [3.1 Dicionário de dados](#31-dicionário-de-dados)  
 [3.2 Problemas nos dados](#32-problemas-nos-dados)  
 [3.3 Entidades](#33-entidades)  
[3 Tema](#3-tema)  
 [3.1 Subtema principal](#31-subtema-principal)  
   [3.1.1 Ideia central](#311-ideia-central)  
   [3.1.2 Perguntas](#312-perguntas)  
 [3.2 Outros subtemas](#32-outros-subtemas)  
  [3.2.1 Perfil epidemiológico das internações no Brasil](#321-perfil-epidemiológico-das-internações-no-brasil)  
   [3.2.1.1 Ideia central](#3211-ideia-central)  
   [3.2.1.2 Perguntas](#3212-perguntas)  
  [3.2.2 Taxa e Perfil de Mortalidade Intra-Hospitalar](#322-taxa-e-perfil-de-mortalidade-intra-hospitalar)  
[4 Requisitos](#4-requisitos)  
 [4.1 Escopo do Projeto](#41-escopo-do-projeto)  
 [4.2 Requisitos Funcionais (Perguntas de Negócio)](#42-requisitos-funcionais-perguntas-de-negócio)  
 [4.3 Requisitos Não Funcionais (Integridade e Qualidade)](#43-requisitos-não-funcionais-integridade-e-qualidade)  
[5 Ferramentas](#5-ferramentas)  

--- 

# Introdução
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Este projeto, desenvolvido na disciplina de Fundamentos de Banco de Dados — ofertada pela *Universidade Federal Rural de Pernambuco – Unidade Acadêmica de Serra Talhada* (UFRPE/UAST) e ministrada pelo *Prof. Me. Hidelberg “**Berg**” Oliveira Albuquerque* — tem como objetivo desenvolver um banco de dados relacional a partir dos dados de internações hospitalares disponibilizados pelo DATASUS, por meio do SIH/SUS. A proposta abrange a obtenção, análise, organização e normalização dos dados, garantindo sua rastreabilidade e integridade. Como foco principal, será analisado o fluxo de deslocamento de pacientes entre municípios para realização de internações hospitalares.

# 1 Organização do Projeto
## 1.1 Fluxo do Trabalho
O fluxo de trabalho da equipe foi estruturado para garantir a rastreabilidade e a automação do ciclo de desenvolvimento, permitindo que a carga de dados seja executada **N vezes** sem perda de integridade. As etapas executadas foram:

1. **Estudo de Domínio e Fonte:** Análise da "Visão Geral" do projeto para compreensão do sistema **SIHSUS** (Sistema de Informações Hospitalares do SUS) e identificação do servidor FTP do **DATASUS** como fonte primária.
2. **Organização Interna:** Planejamento e divisão de papéis em duplas, separando as frentes de captura técnica, documentação de metadados (Dicionário de Dados) e análise de requisitos funcionais.
3. **Ingestão Automatizada de Dados (Staging):** Desenvolvimento e execução do script **download.py**[5][6]. O código realiza a conexão via protocolo FTP com o servidor `ftp.datasus.gov.br`, automatizando a captura de arquivos brutos em formato `.dbc` e armazenando-os na área de **STAGING** para preservar a proveniência dos dados.
4. **Processamento e Conversão:** Implementação do script **decompress.py** para realizar a descompactação dos arquivos `.dbc` para o formato `.dbf`, tornando os dados legíveis para análise exploratória e futura integração.
5. **Metadados e Análise Preliminar:** Criação dos arquivos `data_dic.md` e `data_dic.csv` para traduzir atributos codificados (ex: `RACA_COR`, `DIAG_PRINC`) e identificação das entidades fundamentais para o banco: **AIH, Paciente, Estabelecimento, Internação e Diagnóstico**.
6. **Modelagem e Definição Estratégica:** Início do projeto conceitual/lógico no MySQL Workbench (**bd\_sih\_workbench.mwb**) e realização de brainstorming para a escolha do subtema definitivo: **"Fluxo de deslocamento hospitalar entre municípios"**

## 1.2 Divisão de responsabilidades das etapas
> #### 1.2.1 Documentação Entregável da Fase 01:
> - Fluxo do trabalho executado (`BRUNA` + `ÍAM`)
> - Relatório resumido com as reuniões (`RYAN` + `ERIKE`)
> - Códigos utilizados para baixar e analisar os dados (`ERIKE`)
> - Cópia dos dados baixados, originais e organizados. (`ERIKE`)
> - Cópia do slide em PDF (`RYAN` + `??)`
> #### 1.2.2 Fluxo do Projeto
> - Identificação e descrição da fonte (`ERIKE`)
> - Análise preliminar dos arquivos/endpoints (`ERIKE`)
> - Dicionário inicial dos dados (`ERIKE`, `RYAN`)
> #### 1.2.3 Análise preliminar
> - Problemas encontrados nos dados (`ERIKE`)
> - Identificação preliminar de entidades (`ERIKE`, `RYAN`)
> #### 1.2.4 Definição de subtema (`TODOS`)
> - Elencar três possíveis subtemas de projeto
> - Escolher um e apresentar justificativa para escolha
> - Apresentar possíveis perguntas que o banco deverá ser capaz de responder

## 1.3 Relatório de reuniões
### 1.3.1 Reunião (07/09/2026)
1. Análise geral do projeto
    - O que está sendo cobrado na primeira entrega?
2. Apresentação da forma de obtenção dos dados
    - Como foi feito o download dos arquivos brutos
3. Divisão de responsabilidades
4. Apresentação de subtemas, brainstorming de ideias

## 1.4 Apresentações por slide do projeto
Fase 1: https://youtu.be/efw-yxMpr7k <br>
Fase 2: https://youtu.be/dQSCDlHe-gc?is=07dBUv8y39f3re3f

# 2 Dados Brutos
- Os arquivos originais estão na pasta `/staging/dbc`
	- Arquivos originais em formato `.dbc`
- Arquivos descompactados estão na pasta `/staging/dbf`
	- Arquivos descompactados utilizando para o formato `.dbf` utilizando [código Python](src/decompress.py).
- O formato original tem como sufixo `.dbc`; trata-se de uma compactação do `.dbf`, o formato original trabalhado pelo programa oficial do DATASUS, o TabWin.
- Uma possível conversão pode ser realizada de `.dbf` $\rightarrow$ `.csv` a depender de necessidade futura na integração com o banco de dados.
- Os arquivos possuem nomes padronizados
	- Ex.: `RDAC2601.dbc`, visto que:
		- `RD`: dado reduzido, pode ser SP contendo dados de serviços hospitalares;
		- `AC`: UF do estado, pode ser PB, PE, etc;
		- `26`: Ano do exercício;
		- `01`: mês do exercício.
  - A estrutura do arquivo, por variáveis, fica:
    - {`TIPO`}{`UF DO ESTADO`}{`ANO (2 ÚLTIMOS DÍGITOS)`}{`MÊS (ZERO A ESQUERDA VÁLIDO)`}
      - TIPO: `RD` ou `SP`.
      - UF DO ESTADO: `AC`, `AL`, `AM`, `AP`, `BA`, `CE`, `DF`, `ES`, `GO`, `MA`, `MG`, `MS`, `MT`, `PA`,`PB`,`PE`,`PI`,`PR`,`RJ`,`RN`,`RO`,`RR`,`RS`,`SC`,`SE`,`SP`,`TO`.
      - ANO: `99`,`01`,`25`,`26`...
      - MÊS: `01`,`02`,`03`,`04`,`05`,`06`,`07`,`08`, `09`, `10`,`11`,`12`.
### 2.1 Forma de obtenção
- Os arquivos são obtidos no formato original através da conexão FTP no endereço `ftp://ftp.datasus.gov.br`.
- Para realizar o download automatizado dos arquivos, foi utilizado a linguagem Python.
#### 2.1.1 Código utilizados para baixar e analisar os dados
- O código principal para download encontra-se em [src/download.py](src/download.py)
	- [Link do ChatGPT, chat de auxílio na criação do código](https://chatgpt.com/share/6a9d5da0-f318-83e9-9f12-776229f03286)
- O código para descompactação está em [src/decompress.py](src/decompress.py)
  - Para usar o código, é necessário instalar o pacote [datasus_dbc](https://github.com/mymatsubara/datasus-dbc-py/blob/main/datasus_dbc.pyi), para isso, execute:
    - `pip install -r requirements.txt`
    - Onde, [requirements.txt](requirements.txt) representa as dependências do Python.

# 3 Análise preliminar
![Diagrama do banco](database/model/bd_sih_workbench.svg)
### 3.1 Dicionário de dados
- O dicionário de dados está localizado em [docs/data_dictionary.md](docs/data_dictionary/data_dictionary.md).
### 3.2 Problemas nos dados
1. Um dos problemas encontrados nos dados, e é o mais crítico, é a existência de campos com códigos.
   - Ex.: `RACA_COR` pode ser (`1`, `2`, `3`...)
   - Com muita pesquisa, foi visto que para todos os códigos existe um arquivo `.cnv` de referência ou algum `.dbf`, com os possíveis códigos para o campo e sua descrição;
     	- No exemplo anterior, o `.cnv` em questão está em `docs/doc_datasus/TAB_SIH/CNV/RACACOR.cnv`.
2. Campos vazios na tabela, sem documentação.
	- É o caso de `VAL_SADT` e outros campos.
	- Não possuem descrições encontradas até o momento.
### 3.3 Entidades
- Inicialmente, foram identificados entidades que, com certeza, pertencem ao banco de dados:
	- `AIH`, `Paciente`, `Internacao`, `Estabelecimento`, `Diagnostico`
- Em outra análise, foram discutidas poucas variáveis ainda não claras o suficiente para torná-la fixa, são elas:
	- `Competencia`, `ref_Municipio`, `Procedimentos`
- Para uma visualização breve do desenvolvimento do diagrama de entidades (ER), verifique:
  - [bd_sih_workbench.mwb](database/model/bd_sih_workbench.mwb)
  - O diagrama EER utilizando o MySQL Community Edition.
  - Ou acesse: [Diagrama EER em .svg](database/model/bd_sih_workbench.svg)
- Para uma visualização das tabelas documentadas, acesse o [dicionário de dados](docs/data_dictionary/data_dictionary.md).
 
  
# 3 Tema
## 3.1 Subtema principal
### Fluxo de deslocamento hospitalar entre municípios
> para onde e por que os pacientes se deslocam para serem internados.
- Município de residência x município de internação
- Concentração de destino, distância percorrida, tipo de diagnóstico associado ao deslocamento
#### 3.1.1 Ideia central
Investigar **para onde e por que a população se desloca para ser internada**, e o que isso revela sobre a distribuição da estrutura hospitalar no território.
#### 3.1.2 Perguntas
- Quais municípios concentram o maior volume de pacientes vindos de fora?
- Existe um padrão de "hub" hospitalar, onde poucos municípios atendem uma região inteira?
- O deslocamento ocorre mais entre municípios pequenos e vizinhos maiores, ou também entre municípios de porte similar?
- Que tipos de diagnóstico mais motivam deslocamento, indicando ausência de especialidade local?
- Pacientes que se deslocam têm tempo de permanência ou taxa de óbito diferente dos atendidos localmente?
- Esse padrão de deslocamento varia por região do país?
- O deslocamento mudou ao longo do tempo — é crescente, estável ou sazonal?
- Existe relação entre o porte populacional do município de origem e a distância/frequência de deslocamento?
### 3.2 Outros subtemas
#### 3.2.1 Perfil epidemiológico das internações no Brasil
> perfil epidemiológico + diferenças regionais + evolução temporal.
- Causas das internações;
- Doenças divididas por região;
- Grupos sociais mais afetados por determinadas doenças.
##### 3.2.1.1 Ideia central
- Uma análise epidemológica abrangente sobre as internações em todo o território brasileiro; afim de responder o maior número de perguntas.
- Investigar **por que a população brasileira é internada** e como isso varia territorial e demograficamente.
##### 3.2.1.2 Perguntas
- Quais são as principais causas de internação no Brasil?
- Os principais diagnósticos variam entre estados?
- Existem diferenças entre homens e mulheres?
- Quais doenças predominam entre idosos?
- Quais diagnósticos têm maior mortalidade hospitalar?
- Como o perfil mudou ao longo dos anos?
- Existem padrões sazonais?
- Algumas doenças são particularmente importantes em determinadas regiões?
- Qual a relação de perfil sociodemográfico (idade, sexo, região de moradia) com as doenças?
#### 3.2.2 Taxa e Perfil de Mortalidade Intra-Hospitalar:
Mapeamento da taxa de óbitos hospitalares por grupo de causas (CID-10), faixa etária e tipo de estabelecimento para identificar determinantes do indicador.
- Através desses dados podemos definir quantos pacientes recebem atendimento no hospital e quando morrem. Qual essa proporção?
- Será que de que a cada 10 homens que recebem atendimento 1 dessa faixa morre dentro do hospital?
- E outra coisa, qual perfil dessas pessoas? são mulheres? crianças? homens?
- O que incide dentro desses hospitais que causam isso?

# 4 Requisitos
O levantamento de requisitos foi fundamentado na Análise de Documentos técnicos do DATASUS (Informes Técnicos e Manuais TabWin) e nas definições estratégicas da equipe. O objetivo é assegurar que a estrutura do banco de dados suporte a transição dos dados brutos para informações normalizadas e seguras.

### 4.1 Escopo do Projeto
O banco de dados contemplará o processamento e a carga dos registros de internações hospitalares (SIHSUS), focando especificamente nos arquivos do tipo **RD (Reduzidos)**.

* **Foco Analítico:** O projeto prioriza o cruzamento entre o município de residência do paciente (`MUNIC_RES`) e o município de internação (`MUNIC_MOV`), permitindo o mapeamento de fluxos migratórios para saúde.
* **Integração de Domínios:** O escopo inclui a carga de tabelas de referência indispensáveis para a tradução de códigos técnicos, como CID-10 (diagnósticos), SIGTAP (procedimentos), CBO (ocupações) e CNES (estabelecimentos).
* **Ciclo de Dados:** O projeto abrange desde a ingestão na área de STAGING (preservando os arquivos originais) até a Normalização dos dados em um modelo relacional robusto.

### 4.2 Requisitos Funcionais (Perguntas de Negócio)
Para atender ao subtema de **Fluxo de Deslocamento Hospitalar**, a estrutura do SGBD deve ser modelada para responder, via consultas SQL, às seguintes perguntas fundamentais:

1. Quais municípios concentram o maior volume de pacientes vindos de fora?
2. Existe um padrão de "hub" hospitalar, onde poucos municípios atendem uma região inteira?
3. O deslocamento ocorre mais entre municípios pequenos e vizinhos maiores, ou também entre municípios de porte similar?
4. Que tipos de diagnóstico mais motivam deslocamento, indicando ausência de especialidade local?
5. Pacientes que se deslocam têm tempo de permanência ou taxa de óbito diferente dos atendidos localmente?
6. Esse padrão de deslocamento varia por região do país?
7. O deslocamento mudou ao longo do tempo — é crescente, estável ou sazonal?
8. Existe relação entre o porte populacional do município de origem e a distância/frequência de deslocamento?

### 4.3 Requisitos Não Funcionais (Integridade e Qualidade)
Para garantir a confiabilidade do banco de dados em um cenário de dados reais, o SGBD deve cumprir os seguintes critérios:

* **Repetibilidade:** O processo de ETL (Extração, Transformação e Carga) deve permitir que os dados sejam recarregados N vezes sem perda de consistência.
* **Proveniência:** Cada registro deve ser rastreável até sua fonte original, utilizando metadados de controle como data de carga e identificação do arquivo fonte.
* **Integridade Referencial:** A modelagem deve garantir, via chaves estrangeiras (FKs), a consistência entre as internações e suas respectivas tabelas de domínio (pacientes, diagnósticos e estabelecimentos).
* **Tratamento de Dados:** A estrutura deve prever o gerenciamento de campos codificados e o tratamento de registros vazios ou inconsistentes identificados na análise preliminar.


# 5 Ferramentas
- Dbeaver
  - Administração do Banco de Dados
- MySQL Workbench
	- Diagrama ER com Forward Engineering
    - O MySQL Workbench pode ficar responsável principalmente pela modelagem visual: criar tabelas, relacionamentos, PK/FK e depois usar Forward Engineering para gerar/criar o esquema SQL.
- TabWin
  - Utilizado para analisar os dados
