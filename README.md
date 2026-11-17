<div align="center">

# SIHSUS · Internações hospitalares

**Pipeline de dados e banco relacional para analisar deslocamentos de pacientes entre municípios brasileiros**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-8.0.19%2B-4479A1?logo=mysql&logoColor=white) ![DATASUS](https://img.shields.io/badge/Fonte-DATASUS%20SIH%2FSUS-00856A)

[Visão geral](#visão-geral) · [Interface gráfica](#interface-gráfica) · [Instalação](#instalação) · [Pipeline](#pipeline-de-dados) · [Banco](#banco-de-dados) · [Documentação](#documentação)

</div>

## Visão geral

Projeto da disciplina **Fundamentos de Banco de Dados** da **UFRPE/UAST**, ministrada pelo Prof. Me. Hidelberg Oliveira Albuquerque. O projeto obtém dados de internações do [SIH/SUS](https://datasus.saude.gov.br/transferencia-de-arquivos/), converte os arquivos originais, carrega um banco relacional e investiga o fluxo entre o município de residência e o da internação.

O recorte configurado em [`src/download.py`](src/download.py) cobre arquivos **RD** das 27 UFs para as competências de **2025 e 2026 disponíveis no servidor**.

```text
DATASUS (.dbc) → staging/dbc → staging/dbf (.dbf) → staging/csv (.csv)
                                                     ↓
                                    MySQL sihsus_staging → MySQL sihsus
```

> [!NOTE]
> O processamento completo exige tempo e espaço em disco. O download é opcional no instalador; arquivos `.dbc` já presentes em `staging/dbc` podem ser reutilizados.

## Interface gráfica

Abra o [aplicativo](src/app.py) na raiz do repositório. Se ainda precisar criar a `.venv` e instalar as dependências, execute as duas primeiras linhas do bloco do seu sistema.

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\app.py
```

**Linux (Bash)**

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python src/app.py
```

Se o Python da sua distribuição não incluir Tkinter, instale o pacote correspondente, como `python3-tk` no Debian ou Ubuntu.

Selecione uma operação no menu à esquerda. Os campos vêm preenchidos com os valores padrão. Você pode alterá-los ou clicar em **Restaurar padrões** para recuperar a configuração inicial da operação. Clique em **Executar** e acompanhe o andamento e os erros em **Saída da execução**.

Para as cargas MySQL, crie os esquemas conforme a [seção Banco de dados](#banco-de-dados). O formulário preenche o servidor com `127.0.0.1` e a porta com `3333`. Informe o usuário e, se necessário, a senha. Se o campo de senha ficar vazio, o aplicativo usa `MYSQL_PASSWORD` quando a variável estiver definida.

## Instalação

### Pré-requisitos

- **Python 3.10+**, com `venv` e `pip`.
- **Git** e **Git LFS** para baixar os arquivos `.dbc` versionados.
- **MySQL 8.0.19+** e o cliente `mysql` no `PATH` para usar a carga automatizada. Por padrão, os scripts conectam a `127.0.0.1:3333`.
- Espaço livre para arquivos DBC, DBF e CSV. Os DBFs permanentes podem ser dispensados com `--skip-decompress`.

### Instalação rápida — Windows (PowerShell)

```powershell
git lfs install
git clone https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto3-internacoes-hospitalares.git
cd bsi-fbd26-2-projeto3-internacoes-hospitalares
py -3 setup.py
```

### Instalação rápida — Linux (Bash)

```bash
git lfs install
git clone https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto3-internacoes-hospitalares.git
cd bsi-fbd26-2-projeto3-internacoes-hospitalares
python3 setup.py
```

O [`setup.py`](setup.py) cria `.venv`, instala [`requirements.txt`](requirements.txt), executa [`decompress.py`](src/decompress.py) e depois [`convert.py`](src/convert.py). Sem `--load-db`, ele prepara os CSVs e encerra. Para visualizar as etapas: `py -3 setup.py --dry-run` (Windows) ou `python3 setup.py --dry-run` (Linux).

### Guia de instalação avançado

<details>
<summary><strong>Windows — passo a passo manual</strong></summary>

No PowerShell, a partir da raiz do repositório:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\decompress.py
.\.venv\Scripts\python.exe src\convert.py
```

O executável da `.venv` pode ser chamado diretamente, sem alterar a política de execução do PowerShell. Para baixar os dados primeiro, execute `.\.venv\Scripts\python.exe src\download.py`.

</details>

<details>
<summary><strong>Linux — passo a passo manual</strong></summary>

No terminal, a partir da raiz do repositório:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python src/decompress.py
./.venv/bin/python src/convert.py
```

Se a criação da `.venv` falhar, instale o pacote `python3-venv` correspondente à versão do Python da sua distribuição. Para baixar os dados primeiro, execute `./.venv/bin/python src/download.py`.

</details>

**Conversão com menos uso de disco:** `convert.py` lê `.dbc` diretamente e cria um `.dbf` temporário por vez. Use `python3 setup.py --skip-decompress` no Linux ou `py -3 setup.py --skip-decompress` no Windows se não precisar manter os `.dbf`. O conversor pula CSVs atualizados; `src/convert.py --overwrite` os recria.

### Download e carga automatizados

O download consulta o FTP público do DATASUS e pode demorar. Adicione `--download` para incluí-lo no início do pipeline. Adicione `--load-db --user SEU_USUARIO` para criar os esquemas e carregar o MySQL. Exemplo no Linux:

```bash
python3 setup.py --download --skip-decompress --load-db --user SEU_USUARIO --host 127.0.0.1 --port 3333
```

No Windows, inicie o mesmo comando com `py -3 setup.py`. A senha é solicitada no terminal ou lida de `MYSQL_PASSWORD`. O usuário precisa poder criar esquemas e tabelas, ler `sihsus_staging` e gravar em `sihsus`. O instalador executa [`sihsus_staging.sql`](database/sql/sihsus_staging.sql) e [`sihsus.sql`](database/sql/sihsus.sql), depois [`load_staging.py`](src/load_staging.py) e [`load_sihsus.py`](src/load_sihsus.py). Para carregar CSVs já gerados, acrescente `--skip-convert --skip-decompress`.

### Solução de problemas

| Sintoma | Verificação |
| --- | --- |
| Nenhum `.dbc` ou `.dbf` encontrado | Confira `staging/dbc` e o Git LFS; ou execute com `--download`. |
| `mysql` não encontrado | Instale o cliente MySQL e adicione-o ao `PATH`. A conversão não depende dele. |
| Acesso negado ou falha de conexão | Confirme `--host`, `--port`, `--user`, senha e permissões no MySQL. |
| Catálogos ausentes | Confira `docs/official_sources/TAB_SIH/DBF/S_CID.DBF`, `TB_SIGTAW.dbf` e `staging/reference/ref_municipio.csv`. |
| Pouco espaço para DBF | Use `--skip-decompress`; o conversor usa arquivos temporários. |

## Pipeline de dados

| Etapa | Script | Entrada → saída |
| --- | --- | --- |
| Download | [`src/download.py`](src/download.py) | FTP do DATASUS → `staging/dbc` e `staging/metadata/download_manifest.csv` |
| Descompactação | [`src/decompress.py`](src/decompress.py) | `.dbc` → `staging/dbf/*.dbf` |
| Conversão | [`src/convert.py`](src/convert.py) | `.dbc` ou `.dbf` → `staging/csv/*.csv` |
| Carga bruta | [`src/load_staging.py`](src/load_staging.py) | CSV → `sihsus_staging` |
| Normalização | [`src/load_sihsus.py`](src/load_sihsus.py) | Staging e catálogos → `sihsus` |

Em `RDAC2601.dbc`, **RD** indica dados reduzidos, **AC** a UF, **26** o ano e **01** o mês. O conversor usa `latin-1` por padrão; consulte `python src/convert.py --help` para alterar codificação, diretórios, separador e sobrescrita.

## Banco de dados

Para preparar o banco manualmente, execute os DDLs no MySQL Workbench, DBeaver ou cliente `mysql`, nesta ordem:

1. [`database/sql/sihsus_staging.sql`](database/sql/sihsus_staging.sql) cria `sihsus_staging`.
2. [`database/sql/sihsus.sql`](database/sql/sihsus.sql) cria o esquema relacional `sihsus`.
3. Carregue o staging e depois o esquema relacional com o Python da `.venv`:

   **Windows (PowerShell)**

   ```powershell
   .\.venv\Scripts\python.exe src\load_staging.py --user SEU_USUARIO --port 3333
   .\.venv\Scripts\python.exe src\load_sihsus.py --user SEU_USUARIO --port 3333
   ```

   **Linux (Bash)**

   ```bash
   ./.venv/bin/python src/load_staging.py --user SEU_USUARIO --port 3333
   ./.venv/bin/python src/load_sihsus.py --user SEU_USUARIO --port 3333
   ```

A carga bruta registra `arquivo_origem` e `linha_origem` e pula arquivos já concluídos. A carga relacional retoma origens pendentes e preserva valores que não puderam ser convertidos ou vinculados em `aih.pendencias_rd`. Quando as tabelas de referência estão vazias, ela usa o [CSV municipal](staging/reference/ref_municipio.csv) e os catálogos do [TAB_SIH](docs/official_sources/TAB_SIH.zip). Para atualizar apenas municípios, use [`load_ref_municipio.py`](src/load_ref_municipio.py).

## Documentação

![Diagrama EER do banco de dados SIH/SUS](database/model/bd_sih_workbench.svg)

- [Dicionário de dados](docs/data_dictionary/data_dictionary.md) · [Mapeamento da origem](docs/data_dictionary/source_mapping.md)
- [Requisitos](docs/requirements/requirements.md) · [Linha do tempo](docs/timeline.md)
- [Modelo MySQL Workbench](database/model/bd_sih_workbench.mwb) · [Diagrama SVG](database/model/bd_sih_workbench.svg)
- [Auditoria de campos vazios](src/check_empty_fields.py) · [Fontes oficiais incluídas](docs/official_sources/)
- Apresentações: [fase 1](https://youtu.be/efw-yxMpr7k) · [fase 2](https://youtu.be/dQSCDlHe-gc)

## Perguntas de pesquisa

- Quais municípios concentram internações de pacientes residentes em outros municípios?
- Há polos hospitalares que atendem uma região inteira?
- Quais diagnósticos aparecem com maior frequência nos deslocamentos?
- O deslocamento se relaciona ao tempo de permanência, à mortalidade ou ao porte do município de origem?
- Como os fluxos variam entre UFs e competências?

## Ferramentas e fontes

O projeto usa Python para processamento, MySQL para armazenamento, MySQL Workbench ou DBeaver para inspeção do banco e TabWin para consulta dos dados originais. Os dados provêm do [DATASUS](https://datasus.saude.gov.br/transferencia-de-arquivos/), e a interpretação de campos codificados depende dos [catálogos oficiais](docs/official_sources/).
