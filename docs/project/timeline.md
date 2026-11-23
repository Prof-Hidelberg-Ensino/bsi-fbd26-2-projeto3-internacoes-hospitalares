# Estrutura do Projeto


| Etapa                 | Conteúdo da disciplina                  | Produto do projeto                         |
| --------------------- | --------------------------------------- | ------------------------------------------ |
| Descoberta            | dados, informação, banco de dados       | fonte + exploração + subtemas              |
| Requisitos            | levantamento de requisitos              | escopo + perguntas que o BD deve responder |
| Projeto conceitual    | ER                                      | DER + Dicionário de Dados conceitual       |
| Projeto lógico        | Modelo relacional                       | Relações, PK, FK, cardinalidades           |
| Normalização          | 1FN, 2FN, 3FN                           | Modelo normalizado                         |
| Projeto físico        | SQL/DDL                                 | banco criado no SGBD                       |
| Aquisição e carga     | importação/ETL                          | dados reais carregados                     |
| Operação e manutenção | SQL, índices, views, backup, alterações | banco funcionando e documentado            |

# Descoberta
[Fontes de dados e referências do projeto](../guides/references.md)

## Descrição dos dados
Dicionário de dados: [../data/data_dictionary.md](../data/data_dictionary.md)
Mapeamento de campos: [../data/source_mapping.md](../data/source_mapping.md)

# Entregável 01 da 2ª VA · SIH/SUS

## Evolução do DER

- Os grupos repetidos de diagnóstico viraram linhas ligadas ao catálogo CID-10.
- Datas do evento foram convertidas para DATE. Competência conserva ano e mês de processamento em campos próprios.
- Municípios ganharam UF, regiões imediata e intermediária e coordenadas das sedes. A população foi vinculada pelo código completo IBGE e pelo ano da estimativa.
- O staging registra arquivo, linha e metadados de carga. Falhas de conversão ou de vínculo são rastreáveis em `aih.pendencias_rd`.

## Projeto lógico

```mermaid
erDiagram
    stg_arquivos ||--o{ stg_rd : registra
    stg_rd ||..o| aih : "rastreia por arquivo e linha"
    ref_municipio ||--o{ ref_populacao_municipio : "tem estimativas"
    ref_municipio |o--o{ paciente : "valida residência"
    ref_municipio |o--o{ estabelecimento : "valida atendimento"
    competencia |o--o{ aih : "identifica competência"
    gestor ||--o{ aih : autoriza
    servicos ||--o| aih : "detalha valores"
    aih ||--o| internacao : vincula
    estabelecimento ||--o{ internacao : atende
    paciente ||--o| internacao : "descreve a ocorrência"
    internacao ||--o| procedimentos : "registra procedimentos"
    internacao ||--o| uti : "registra diárias"
    internacao ||--o{ diagnostico : "tem diagnósticos"
    ref_procedimentos |o--o{ procedimentos : "descreve códigos"
    ref_cid ||--o{ diagnostico : "descreve CID"
    ref_cid |o--o{ internacao : "valida CID de notificação e de morte"
    ref_dominio_rd |o..o{ estabelecimento : "descreve CNES"
    ref_dominio_rd |o..o{ paciente : "descreve códigos demográficos"
    ref_dominio_rd |o..o{ internacao : "descreve códigos da internação"
```

## DDL dos esquemas

Os DDL estão em `database/sql`



## Dump populado e validação
