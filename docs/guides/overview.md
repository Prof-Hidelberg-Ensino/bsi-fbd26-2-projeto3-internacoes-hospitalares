# Visão geral e arquitetura

O projeto de Fundamentos de Banco de Dados da UFRPE/UAST organiza registros do Sistema de Informações Hospitalares do SUS para investigar deslocamentos entre município de residência e de atendimento.

~~~text
staging/dbc/*.dbc        Arquivos originais do DATASUS
         ↓
staging/dbf/*.dbf        DBFs temporários ou permanentes
         ↓
staging/csv/*.csv        Campos do RD em CSV UTF-8
         ↓
MySQL sihsus_staging     Valores brutos, origem e metadados
         ↓
MySQL sihsus             Ocorrências tipadas e vinculadas aos catálogos
         ↓
Consultas e análises manuais no MySQL
~~~


## Proveniência da ocorrência

- O [manifesto de download](../../staging/metadata/download_manifest.csv) conserva nome, tipo, UF, competência, data do download, tamanho, SHA-256 e caminho do DBC.
- `stg_rd` guarda os valores recebidos e identifica a linha por arquivo e posição no CSV.
- `stg_arquivos` registra a conclusão da carga, o tamanho e o hash do CSV.
- `sihsus` preserva a procedência em aih e distribui os atributos em tabelas relacionadas. Os códigos ou valores rejeitados em conversões ficam em `aih.pendencias_rd`.
- Um número de AIH pode aparecer em mais de uma ocorrência RD. A análise usa a ocorrência como sua unidade de contagem.

[Mapeamento dos dados](../data/source_mapping.md) · [Modelo relacional](../project/timeline.md#2-projeto-lógico)

## Estrutura do projeto

| Caminho | Conteúdo |
| --- | --- |
| `setup.py` | Prepara o ambiente e executa o pipeline. |
| `src/` | Módulos de preparação, cargas e referências. |
| database/sql/ | DDL, consultas e verificações MySQL. |
| database/sample/ | Exportação populada de um recorte reproduzível. |
| database/model/ | Modelos produzidos nas fases anteriores. O DER atualizado está no entregável. |
| docs/ | Entregável, requisitos e dicionário físico. |
| staging/ | Arquivos de entrada, metadados e referências. |
| docs/guides/ | Guias de uso e interpretação. |

O projeto usa Python e MySQL. A interface Python e o módulo de análise foram removidos; consultas e análises serão feitas manualmente depois. A importação dos catálogos lê DBFs e CNVs do TAB_SIH e usa as estimativas do IBGE em CSV. [Instalação](installation-and-pipeline.md) · [Fontes de referência](references.md)
