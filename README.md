<div align="center">
  
<img src="https://api.iconify.design/lucide/map-pin-plus-inside.svg?color=%235dd62c" width="100" alt="Localização">

<h1 style="color: #5dd62c; margin-bottom: 0;">SIH/SUS</h1>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-8.0.19%2B-4479A1?logo=mysql&logoColor=white) ![DATASUS](https://img.shields.io/badge/Fonte-DATASUS%20SIH%2FSUS-00856A)  

<h3 style="margin-top: 0;">Internações Hospitalares</h3>


    Pipeline de dados e banco relacional para analisar deslocamentos entre municípios brasileiros

<span style="color: #5dd62c;">  

[Visão geral](#visão-geral) · [Instalação](#instalação) · [Banco e consultas](#banco-e-consultas) · [Documentação](#documentação)

</span>

</div>

## 01. Visão geral

Projeto da disciplina **Fundamentos de Banco de Dados** da **UFRPE/UAST**, ministrada pelo Prof. Hidelberg (**Berg**) Oliveira Albuquerque. O projeto organiza dados públicos de internações para identificar fluxos entre o município de residência e o de atendimento. O recorte usa arquivos RD (reduzidos) das **27 unidades federativas** nas competências de **2025** e **2026** disponíveis na origem. [DATASUS · SIH/SUS](https://datasus.saude.gov.br/transferencia-de-arquivos/)

~~~text
DATASUS (.dbc) → DBF → CSV → MySQL sihsus_staging → MySQL sihsus
~~~


## 02. Instalação

> [!TIP]
> Adiante todo o trabalho de instalação, executando:
> ~~~bash
> py -3 setup.py --load-db --staging-from-dbc --skip-decompress --port 3306 --user root
> ~~~

> [!IMPORTANT]
> Guia de instalação avançado: [installation-and-pipeline.md](docs/guides/installation-and-pipeline.md)

> [!WARNING]
> Requer **Python 3.10+** com **venv** e **pip**. Para obter os DBCs versionados, use **Git LFS**. As cargas e consultas requerem **MySQL 8.0.19+**.

~~~powershell
# Windows, na raiz do projeto
git lfs pull
py -3 setup.py --skip-decompress
~~~

~~~bash
# Linux, na raiz do projeto
git lfs pull
python3 setup.py --skip-decompress
~~~

O instalador cria a pasta `.venv`, instala as dependências e prepara os CSVs. A opção `--skip-decompress` usa DBFs temporários durante a conversão. Use `--download` para incluir o download dos arquivos pela conexão FTP. Com o cliente mysql no PATH, acrescente `--load-db --user SEU_USUARIO` para criar os esquemas e executar as duas cargas. A porta padrão do projeto é `3333`. [Instalação e comandos manuais](docs/guides/installation-and-pipeline.md)

Com `--load-db`, use `--staging-from-dbc` para carregar os DBCs locais com CSVs temporários. Acrescente `--skip-decompress` para usar DBFs temporários também. [Carga a partir de DBC](docs/guides/installation-and-pipeline.md#carga-a-partir-de-dbc)

## 03. Banco e consultas

1. Execute os DDLs de [staging](database/ddl/sihsus_staging.sql) e [SIH/SUS](database/ddl/sihsus.sql), nessa ordem.
2. Rode os módulos `src.database.load_staging` e `src.database.load_sihsus`, nessa ordem. A carga relacional lê os catálogos do `TAB_SIH.zip` e as referências municipais incluídas no repositório. [Comandos da carga manual](docs/guides/installation-and-pipeline.md#etapas-manuais)
3. Execute o [script de consultas](database/query/general_query.sql) em um cliente MySQL. Os resultados exportados e suas análises estão reunidos em [respostas às perguntas](docs/answers/answers.md).

### Teste rápido sem baixar os arquivos RD

Em um banco vazio, execute [o DDL de staging](database/ddl/sihsus_staging.sql) e [o DDL analítico](database/ddl/sihsus.sql), nessa ordem. Depois, execute [a carga leve](database/seed/test.sql) no cliente MySQL. Ela insere oito internações fictícias em Pernambuco e na Paraíba, além das referências necessárias para testar as tabelas, as visões e as consultas de deslocamento. O arquivo tem cerca de 6 KB e não precisa de DBC, CSV ou da carga Python.

As quatro cidades e suas populações vêm dos CSVs de referência do projeto; os registros de internação são exemplos. Execute o script apenas em um esquema `sihsus` recém-criado, pois ele usa IDs fixos. A consulta P07 de `database/query/general_query.sql` depende dos metadados de carga em `sihsus_staging.stg_arquivos`; com esta amostra, `uf_com_carga` fica zero.


## 04. Documentação

- Estrutura do código em `src/`, da preparação dos arquivos às cargas do banco. [Guia dos programas Python](docs/guides/python-applications.md#organização-do-código)
- [Site da documentação, do código e dos resultados em CSV](website/README.md)
- Guias de execução, scripts Python, SQL e referências. [Índice da documentação](docs/README.md)
- Alterações do modelo, DER atualizado, normalização e DDL. [Timeline do projeto](docs/project/timeline.md)
- Tipos, chaves e proveniência de todos os campos. [Dicionário de dados](docs/data/data_dictionary.md) · [Mapeamento RD](docs/data/source_mapping.md)
- Escopo e perguntas do projeto. [Requisitos](docs/requirements/requirements.md) · [Perguntas de pesquisa](docs/requirements/questions.md)
- Materiais das fases anteriores. [Apresentação da fase 1](https://youtu.be/efw-yxMpr7k) · [Apresentação da fase 2](https://youtu.be/dQSCDlHe-gc)
