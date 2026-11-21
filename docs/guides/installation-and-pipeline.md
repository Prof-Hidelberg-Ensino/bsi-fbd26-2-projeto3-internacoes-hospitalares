# Instalação e execução do pipeline

## Pré-requisitos

- **Python 3.10+** com **venv** e **pip**.
- **Git LFS** para baixar os arquivos DBC do repositório.
- Servidor **MySQL 8.0.19+** para as cargas e consultas. O modo automatizado com --load-db requer também o cliente mysql no PATH.
- **Espaço em disco** para os DBCs, CSVs e o banco. A conversão pode usar DBFs temporários.

---

Para obter uma cópia do projeto com os DBCs, clone com o Git LFS configurado.

~~~bash
git lfs install
git clone https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto3-internacoes-hospitalares.git
cd bsi-fbd26-2-projeto3-internacoes-hospitalares
git lfs pull
~~~

## Pipeline automático
A forma mais limpa de automatizar toda instalação e carregar o banco de dados com os dados, evitando salvar arquivos `.dbf` e `.csv`, é:

~~~powershell
py -3 setup.py --load-db --staging-from-dbc --skip-decompress --user {USUARIO}
~~~

~~~bash
py -3 setup.py --load-db --staging-from-dbc --skip-decompress --user {USUARIO}   
~~~

## Etapas manuais

Execute os comandos na raiz do repositório.

**Windows PowerShell**

~~~powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.preparation.convert
~~~

**Linux**

~~~bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m src.preparation.convert
~~~


Execute primeiro `database/sql/sihsus_staging.sql` e depois `database/sql/sihsus.sql` no cliente MySQL. As instruções criam tabelas ausentes e atualizam as visões. Em seguida, execute a carga bruta e a relacional.


~~~powershell
.\.venv\Scripts\python.exe -m src.database.load_staging --user SEU_USUARIO --port 3333
.\.venv\Scripts\python.exe -m src.database.load_sihsus --user SEU_USUARIO --port 3333
~~~

~~~bash
./.venv/bin/python -m src.database.load_staging --user SEU_USUARIO --port 3333
./.venv/bin/python -m src.database.load_sihsus --user SEU_USUARIO --port 3333
~~~

O carregador inicializa o CSV municipal e os catálogos oficiais do `TAB_SIH.zip` e sincroniza as estimativas do IBGE. Os CSVs RD com a mesma origem e o mesmo SHA-256 são pulados na repetição. A carga relacional retoma as linhas ainda sem AIH. [Proveniência e integridade](database-and-analyses.md)

A carga aceita os arquivos RD com o cabeçalho original e descarta os campos marcados com 🟥 antes de inserir os dados no staging. [Mapeamento do layout RD](../data/source_mapping.md)

### Carga a partir de DBC

Com o esquema `sihsus_staging` criado, execute o módulo com o Python da `.venv`. Use `--dbc-dir` para escolher a pasta dos arquivos RD. O padrão é `staging/dbc`.

~~~bash
# Usar DBFs temporários
python -m src.database.load_staging --source dbc --user SEU_USUARIO

# Salvar os DBFs em staging/dbf
python -m src.database.load_staging --source dbc --keep-dbf --user SEU_USUARIO
~~~

`--dbf-dir PASTA` escolhe o destino quando `--keep-dbf` está ativo. Os CSVs ficam em uma pasta temporária por arquivo para preservar a validação e a comparação de SHA-256 com as cargas anteriores. Ao alternar entre os modos, use a mesma codificação de DBF e o mesmo delimitador da exportação original com cabeçalhos no formato padrão.

Para fazer a carga pelo instalador, use `python setup.py --load-db --staging-from-dbc --user SEU_USUARIO`. Acrescente `--skip-decompress` para usar DBFs temporários.

## Pastas de dados

| Pasta | Uso |
| --- | --- |
| `staging/dbc/` | Originais comprimidos, versionados via Git LFS. |
| `staging/dbf/` | DBFs permanentes, quando solicitados. |
| `staging/csv/` | CSVs usados pela carga bruta. |
| `staging/metadata/` | Manifesto de download e hash SHA-256 dos DBCs. |
| `staging/reference/` | Referências de municípios e estimativas de população. |
| `database/sample/` | Dump restaurável de amostra. |
| `database/backup/` | Exportações completas guardadas localmente. |
