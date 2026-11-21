# Fontes de dados e referências

Este documento reúne as fontes externas usadas para montar as bases do projeto e aponta para as cópias e manifestos mantidos no repositório. O recorte analisado é composto por arquivos reduzidos (RD) do SIH/SUS, por competência e unidade da Federação; consulte o manifesto para os arquivos efetivamente presentes.

## Dados de internações

- **Sistema de Informações Hospitalares do SUS (SIH/SUS), arquivos reduzidos (RD)** — Ministério da Saúde, DATASUS. Os arquivos são distribuídos em formato DBC e convertidos pelo pipeline do projeto. A cobertura local está registrada em [`staging/metadata/download_manifest.csv`](../../staging/metadata/download_manifest.csv), com UF, competência, data de carga, tamanho e hash SHA-256 de cada arquivo.
  - [Transferência de Arquivos do DATASUS](https://datasus.saude.gov.br/transferencia-de-arquivos/)
  - [Arquivos RD incluídos no projeto](../../staging/dbc/)

## Referências geográficas e demográficas

- **Localidades do Brasil — Censo Demográfico 2022** — IBGE, Coordenação de Estruturas Territoriais. Os arquivos KML municipais fornecem nomes, códigos e atributos das localidades; o projeto usa os dados das sedes municipais para compor a referência geográfica.
  - [Produto Localidades do Brasil e arquivos KML municipais](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/geociencias/organizacao-do-territorio/estrutura-territorial/27385-localidades.html)
  - Arquivo de origem mantido no repositório: [`Localidades_Municipios_kml.zip`](../official_sources/IBGE/Localidades_Municipios_kml.zip).
  - [Referência municipal compilada](../../staging/reference/municipality_reference.csv). A coluna `arquivo_fonte` registra o KML de origem de cada município; `ano_referencia` registra o ano do arquivo.
- **Estimativas da população residente para os municípios** — IBGE. A referência local foi gerada a partir das planilhas ODS oficiais de 1º de julho de 2025 e 2026, usando o código IBGE de sete dígitos.
  - [Estimativa 2025 (ODS)](https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/POP2025_20260828.ods)
  - [Estimativa 2026 (ODS)](https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2026/POP2026_20261029.ods)
  - [CSV municipal usado pelo projeto](../../staging/reference/municipality_population.csv). A coluna `arquivo_fonte` preserva o nome da planilha de origem.

## Catálogos de códigos do SIH/SUS

- **TAB_SIH** — Ministério da Saúde, DATASUS. O arquivo [`TAB_SIH.zip`](../official_sources/TAB_SIH.zip) contém tabelas auxiliares distribuídas com o sistema. O carregador usa os seguintes membros para descrever ou classificar campos preservados no modelo:
  - `DBF/S_CID.DBF`: códigos e descrições de diagnósticos CID-10.
  - `DBF/TB_SIGTAW.dbf`: códigos e descrições de procedimentos SIGTAP.
  - `DBF/CBO.dbf`: códigos e descrições de ocupações.
  - `DBF/TCNESBR.dbf`: códigos e nomes de estabelecimentos CNES.
  - `CNV/RACACOR.CNV`, `CNV/CARATEND.CNV` e `CNV/SAIDAPERM.CNV`: raça/cor, caráter de atendimento e motivo de saída/permanência.
  - `CNV/SEXO.CNV`, `CNV/IDENT.CNV` e `CNV/MORTES.CNV`: sexo, tipo de AIH e indicador de óbito.
  - [Página de transferência do DATASUS](https://datasus.saude.gov.br/transferencia-de-arquivos/)

## Reprodução das referências

Para regenerar o CSV populacional a partir das planilhas ODS, execute na raiz do repositório:

```bash
python -m src.reference.prepare_population_reference POP2025_20260828.ods POP2026_20261029.ods
```

O script grava `staging/reference/municipality_population.csv`. Para atualizar a referência geográfica, consulte a página do produto do IBGE e mantenha os KMLs usados como origem; seus caminhos relativos são registrados no CSV municipal. As etapas para carregar as referências no banco estão em [instalação e pipeline](installation-and-pipeline.md).

## Observações sobre o escopo

- Os CSVs no repositório são referências derivadas, não substituem as publicações originais.
- As fontes e o período coberto pelos arquivos RD podem mudar. O manifesto representa o conjunto efetivamente baixado para este projeto.
- Os dados de internações são registros administrativos do SIH/SUS e devem ser interpretados conforme as limitações e definições do sistema.
