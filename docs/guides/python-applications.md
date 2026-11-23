# Guia das aplicações Python

Execute os comandos a partir da raiz do repositório. Nos exemplos, `python` é o executável da `.venv`, localizado em `.\.venv\Scripts\python.exe` no Windows e `./.venv/bin/python` no Linux. Para uma etapa individual, use `python -m` seguido do nome do módulo. Os módulos de terminal listam suas opções em `--help`.

## Organização do código

As funções e a documentação de cada etapa ficam nos módulos de `src/`. Na raiz, `setup.py` prepara o ambiente e executa o pipeline.

| Categoria | Responsabilidade |
| --- | --- |
| [`preparation/`](../../src/preparation) | Baixa DBCs, descompacta para DBF, converte para CSV e audita os CSVs. |
| [`database/`](../../src/database) | Importa arquivos RD de CSV ou DBC no staging e carrega o banco relacional. `rd_fields.py` descreve o mapeamento e as validações do RD. |
| [`reference/`](../../src/reference) | Lê catálogos do DATASUS e prepara referências municipais e populacionais do IBGE. |
O módulo de análise e a interface Python foram removidos do escopo atual. As consultas são executadas diretamente no MySQL. [Script de consultas](../../database/general_query.sql) · [Resultados e análises](../answers/answers.md)

## Orquestração e arquivos

| Comando ou módulo | Entrada, saída e parâmetros |
| --- | --- |
| [`python setup.py`](../../setup.py) | Prepara a `.venv` e encadeia o processamento. `--download` inclui o FTP. `--skip-decompress` e `--skip-convert` pulam a geração de arquivos permanentes. `--load-db` cria e carrega os esquemas. Com `--load-db`, `--staging-from-dbc` usa DBCs como entrada. `--csv-dir` define a pasta da conversão e da carga por CSV. `--dry-run` exibe o plano de execução. |
| [`src.preparation.download`](../../src/preparation/download.py) | Baixa DBCs do FTP e acrescenta ao manifesto o tamanho, horário e hash. Exemplo de recorte com `--types RD --ufs PE,PB --years 2025 --months 01,02`. `--dbc-dir` e `--manifest` controlam as saídas. |
| [`src.preparation.decompress`](../../src/preparation/decompress.py) | Gera DBF por DBC após conferir o cabeçalho e o tamanho. `--dbc-dir` define a origem, `--dbf-dir` a saída e `--overwrite` força a recriação. |
| [`src.preparation.convert`](../../src/preparation/convert.py) | Exporta CSV UTF-8 a partir de DBFs ou DBCs. `--dbc-dir`, `--dbf-dir`, `--csv-dir` e `--temp-dir` controlam as pastas. Ajuste `--encoding` para a codificação de entrada e `--delimiter` para o CSV. Use `--lowercase-columns` para cabeçalhos em minúsculas ou `--overwrite` para regenerar saídas. |
| [`src.preparation.check_empty_fields`](../../src/preparation/check_empty_fields.py) | Audita o valor zero numa coluna dos CSVs e grava o relatório. Exemplo com `staging/csv --coluna UTI_MES_TO --saida relatorio_zeros.csv`. Campos vazios entram na contagem de valores diferentes de zero. |
| [`src.reference.prepare_population_reference`](../../src/reference/prepare_population_reference.py) | Recebe um ODS oficial por ano e gera o CSV municipal de população. Use `--saida` para criar uma versão em outro caminho. Veja as publicações exatas em [Referências](references.md). |

## Cargas MySQL

Os carregadores recebem `--user` e aceitam `--host` e `--port`. Os padrões são `127.0.0.1` e `3333`. A senha vem de `MYSQL_PASSWORD` ou de um prompt oculto no terminal.

| Módulo | Entrada, saída e parâmetros |
| --- | --- |
| [`src.database.load_staging`](../../src/database/load_staging.py) | Importa CSVs RD em UTF-8 com `--csv-dir` ou DBCs RD com `--source dbc --dbc-dir PASTA`. Na carga por DBC, `--keep-dbf` salva os DBFs em `--dbf-dir`. Valida o layout e confirma cada arquivo com seus metadados em `stg_arquivos`. |
| [`src.database.load_sihsus`](../../src/database/load_sihsus.py) | Transforma linhas de staging nas tabelas normalizadas. `--batch-size` ajusta o tamanho da transação. `--dbf-dir` usa catálogos extraídos quando presentes, `--tab-sih-zip` define a origem padrão dos catálogos e `--population-csv` escolhe a série populacional. |
| [`src.reference.load_municipality_reference`](../../src/reference/load_municipality_reference.py) | Atualiza os dados geográficos em `ref_municipio` a partir do CSV indicado por `--csv`. |
| [reference_catalogs.py](../../src/reference/reference_catalogs.py) | Módulo chamado pela carga relacional para interpretar DBFs e CNVs do TAB_SIH e importar a população anual. |