# Introdução
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Este projeto, desenvolvido na disciplina de Fundamentos de Banco de Dados — ofertada pela *Universidade Federal Rural de Pernambuco – Unidade Acadêmica de Serra Talhada* (UFRPE/UAST) e ministrada pelo *Prof. Me. Hidelberg “**Berg**” Oliveira Albuquerque* — tem como objetivo desenvolver um banco de dados relacional a partir dos dados de internações hospitalares disponibilizados pelo DATASUS, por meio do SIH/SUS. A proposta abrange a obtenção, análise, organização e normalização dos dados, garantindo sua rastreabilidade e integridade. Como foco principal, será analisado o fluxo de deslocamento de pacientes entre municípios para realização de internações hospitalares.

# 1 Instalação
## Carga do staging no MySQL

1. Abra e execute [sihsus_staging.sql](database/sql/sihsus_staging.sql) no MySQL Workbench ou no DBeaver. O arquivo cria o banco `sihsus_staging` e as duas tabelas necessárias.
2. A partir da raiz do projeto, instale as dependências e rode a carga. Substitua `SEU_USUARIO` pelo usuário do MySQL. O script solicita a senha ou lê a variável de ambiente `MYSQL_PASSWORD`, se definida.

   ```powershell
   python -m pip install -r requirements.txt
   python src/load_staging.py --user SEU_USUARIO
   ```

O script lê os CSVs em `staging/csv` e suas subpastas. Por padrão, conecta a `127.0.0.1:3333`. Use `--host`, `--port` ou `--csv-dir` para apontar a outro servidor ou diretório.

Em `stg_rd`, os campos RD seguem a ordem do CSV. As últimas colunas são `stg_id`, `arquivo_origem` (nome sem extensão, como `RDAC2501`) e `linha_origem` (primeiro registro de dados = 1). O registro em `stg_arquivos` indica que a carga do arquivo foi concluída. Ao rodar de novo, arquivos com o mesmo nome são pulados, inclusive se o CSV tiver sido regenerado. Se ocorrer um erro durante a carga, a transação do arquivo é revertida e ele pode ser importado novamente após a correção.

## Conversão do staging para o SIHSUS

1. No mesmo servidor MySQL (8.0.19 ou superior), execute [sihsus.sql](database/sql/sihsus.sql) para instalar o esquema de destino. Em instalações com o DDL antigo, `CREATE TABLE IF NOT EXISTS` mantém a estrutura existente. Use uma instalação limpa ou migre as tabelas existentes antes da carga.
2. Após carregar `sihsus_staging`, execute o script com um usuário que tenha leitura no staging e leitura e escrita em `sihsus`.

   ```powershell
   python src/load_sihsus.py --user SEU_USUARIO --port 3333
   ```

Quando as tabelas de referência estão vazias, o script importa `staging/reference/ref_municipio.csv` e os catálogos `S_CID.DBF` e `TB_SIGTAW.dbf` de `docs/official_sources/TAB_SIH/DBF`. Use `--dbf-dir` se os catálogos estiverem em outra pasta. Para carregar ou atualizar apenas os municípios, execute [ref_municipio.sql](database/sql/ref_municipio.sql) e rode `python src/load_ref_municipio.py --user SEU_USUARIO --port 3333`.

A carga usa `stg_id` como identificador das entidades 1:1 da ocorrência e registra arquivo e linha na AIH. Várias linhas RD podem ter o mesmo `N_AIH`. A AIH aponta para o perfil de gestor da ocorrência por `id_gestor`, e a internação aponta para o perfil de estabelecimento por `id_estabelecimento`. Cada lote é gravado em uma transação. Ao repetir o comando, a carga retoma pelas origens que ainda faltam.

Os 114 campos do layout RD têm destino na carga. Datas e valores convertidos usam `DATE` e decimais exatos. Sentinelas de ausência de CID, procedimento e município entram como `NULL` ou como diagnóstico ausente. Campos que não puderam ser convertidos ou vinculados, como um CID incompleto, mantêm valor bruto e motivo em `aih.pendencias_rd`. A ocorrência e os demais campos ainda são carregados.



# 2 Descrição dos dados brutos
- Os arquivos originais estão na pasta `/staging/dbc`
	- Arquivos originais em formato `.dbc`
- Arquivos descompactados estão na pasta `/staging/dbf`
	- Arquivos descompactados utilizando para o formato `.dbf` utilizando [código Python](src/decompress.py).
- O formato original tem como sufixo `.dbc`; trata-se de uma compactação do `.dbf`, o formato original trabalhado pelo programa oficial do DATASUS, o TabWin.
- Uma conversão de `.dbf` $\rightarrow$ `.csv` é realizado e fundamental para o funcionamento do banco de dados, para isso, executa-se o código em Python [convert.py](src/convert.py)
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

# 3 Análise dos dados
![Exportação histórica do diagrama do banco](database/model/bd_sih_workbench.svg)

### 3.1 Dicionário de dados
- [Dicionário de dados do projeto](docs/data_dictionary/data_dictionary.md).
### 3.2 Problemas nos dados
1. Campos codificados precisam de um domínio de referência. Por exemplo, os códigos de `RACA_COR` como `01`, `02` e `03` são interpretados pelo arquivo `CNV/RACACOR.cnv` do [pacote TAB_SIH](docs/official_sources/TAB_SIH.zip).
2. Alguns campos estão vazios ou zerados nos arquivos coletados. `VAL_SADT` e `DIAG_SECUN` são exemplos de campos zerados. O inventário da auditoria registra a origem e as contagens de vazios e zeros por campo.
	- Para verificar se em todos os arquivos esse campo é realmente zerado, utiliza-se o código [check_empty_fields.py](src/check_empty_fields.py).
3. A relação `paciente` $\rightarrow$ `internacao` é de `1:1`, pois não é possível exibir um histórico do paciente, relacionar ele com outras várias internações.
### 3.3 Entidades
- Para uma visualização breve do desenvolvimento do diagrama de entidades (ER), verifique:
  - [bd_sih_workbench.mwb](database/model/bd_sih_workbench.mwb)
  - O diagrama EER utilizando o MySQL Community Edition.
  - [Exportação histórica do EER em SVG](database/model/bd_sih_workbench.svg).
- Para uma visualização das tabelas documentadas, acesse o [dicionário de dados](docs/data_dictionary/data_dictionary.md).
 
  
# 3 Subtema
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

# 4 Requisitos
O levantamento de requisitos foi fundamentado na Análise de Documentos técnicos do DATASUS (Informes Técnicos e Manuais TabWin) e nas definições estratégicas da equipe. O objetivo é assegurar que a estrutura do banco de dados suporte a transição dos dados brutos para informações normalizadas e seguras. Acesse em: [requirements.md](docs/requirements/requirements.md).

# 5 Ferramentas
- Dbeaver
	- Administração do Banco de Dados
- MySQL Workbench
	- Diagrama ER com Forward Engineering
    - O MySQL Workbench pode ficar responsável principalmente pela modelagem visual: criar tabelas, relacionamentos, PK/FK e depois usar Forward Engineering para gerar/criar o esquema SQL.
- TabWin
	- Utilizado para analisar os dados


# 1 Organização do Projeto
## 1.4 Apresentações por slide do projeto
Fase 1: https://youtu.be/efw-yxMpr7k  
Fase 2: https://youtu.be/dQSCDlHe-gc?is=07dBUv8y39f3re3f