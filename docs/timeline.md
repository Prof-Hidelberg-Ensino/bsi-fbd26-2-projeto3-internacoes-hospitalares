# Linha do tempo e documentação do banco SIH/SUS
Este arquivo consolida a evolução da modelagem e os artefatos entregues do projeto de internações hospitalares. As referências são relativas à raiz do repositório.

| Etapa             | Resultado                                      | Referências                                                                                               |
| ----------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Modelo conceitual | Entidades e relacionamentos iniciais.          | [DER conceitual](../database/model/DER_conceitual.drawio)                                                 |
| Modelo lógico     | Tabelas, chaves, índices e relacionamentos.    | [Workbench](../database/model/bd_sih_workbench.mwb), [DER em SVG](../database/model/bd_sih_workbench.svg) |
| Dicionário        | Campos, origens e divergências documentados.   | [dicionário](data_dictionary/data_dictionary.md)                                                          |
| Implementação     | DDL de staging e DDL do banco normalizado.     | [staging SQL](../database/sql/sihsus_staging.sql), [SIHSUS SQL](../database/sql/sihsus.sql)               |

## 1. Alterações feitas no DER

As alterações abaixo são as decisões registradas na versão atual do modelo e no DDL.

- O grão foi ajustado para preservar a **ocorrência do registro RD**, e não assumir que `N_AIH` é único. `aih` passou a ter `id_aih`, `arquivo_origem` e `linha_origem`.
- AIH e serviços foram relacionados por `aih.id_servicos`, com uma linha de `servicos` por ocorrência.
- Gestor e estabelecimento passaram a ser perfis identificados por `id_gestor` e `id_estabelecimento`, preservando os códigos do RD.
- Diagnósticos foram desdobrados em linhas de `diagnostico`, com `tipo_diagnostico` representando os papéis do layout RD.
- Municípios, CID-10, procedimentos e competência foram separados em tabelas de referência.
- O staging foi separado do modelo analítico para receber o RD como texto e conservar valores brutos antes das conversões.
- Foram adicionados `CHECK`, índices, FKs, datas tipadas, decimais exatos e `aih.pendencias_rd` para rastreabilidade.

Pendências de grão clínico, AIHs de longa permanência, vínculo da UTI, larguras históricas e unicidade paciente/internação estão detalhadas na [auditoria](data_dictionary/auditoria_der.md).

## 2. Projeto lógico dos dados

### 2.1 Dicionário de dados

O dicionário completo, campo a campo, está em [docs/data_dictionary/data_dictionary.md](data_dictionary/data_dictionary.md). A rastreabilidade entre tabelas, campos RD e fontes está em [source_mapping.md](data_dictionary/source_mapping.md).

| Grupo | Tabelas | Finalidade |
|---|---|---|
| Referência | `ref_municipio`, `ref_cid`, `ref_procedimentos`, `competencia` | Domínios e catálogos usados pelas FKs. |
| Dimensões | `gestor`, `estabelecimento`, `paciente`, `servicos` | Atributos da ocorrência RD. |
| Fato principal | `aih`, `internacao` | AIH e evento de internação. |
| Detalhes | `procedimentos`, `uti`, `diagnostico` | Procedimentos, UTI e diagnósticos. |
| Staging | `stg_arquivos`, `stg_rd` | Recepção bruta e auditável. |

### 2.3 Grau de normalização

O schema analítico atende, como regra, à **3ª Forma Normal (3FN)**: atributos são atômicos; grupos repetitivos de diagnóstico viram linhas; dependências parciais são evitadas; e catálogos são separados dos fatos, eliminando dependências transitivas.

O staging não é 3FN por decisão: é uma área de aterrissagem, com todas as colunas do RD em uma tabela e tipos textuais para não perder valores brutos. Portanto: **staging desnormalizado para ingestão; `sihsus` normalizado até 3FN, sujeito às pendências de grão da auditoria**.

## 3. Scripts SQL de criação das tabelas

Os blocos identificam os scripts executáveis; o conteúdo integral permanece nos arquivos versionados.

### 3.1 Staging

Arquivo: [database/sql/sihsus_staging.sql](../database/sql/sihsus_staging.sql)

```sql
CREATE DATABASE IF NOT EXISTS sihsus_staging
    DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE sihsus_staging;
CREATE TABLE IF NOT EXISTS stg_arquivos (...);
CREATE TABLE IF NOT EXISTS stg_rd (..., stg_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    arquivo_origem CHAR(8) NOT NULL, linha_origem INT UNSIGNED NOT NULL,
    UNIQUE KEY uq_stg_rd_origem (arquivo_origem, linha_origem),
    FOREIGN KEY (arquivo_origem) REFERENCES stg_arquivos (arquivo_origem));
```

O arquivo completo contém as 114 colunas do layout RD, identificadores de origem e a FK de controle de carga.

### 3.2 Modelo analítico

Arquivo: [database/sql/sihsus.sql](../database/sql/sihsus.sql)

```sql
CREATE SCHEMA IF NOT EXISTS sihsus
    DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE sihsus;
CREATE TABLE IF NOT EXISTS ref_municipio (...);
CREATE TABLE IF NOT EXISTS competencia (...);
CREATE TABLE IF NOT EXISTS ref_cid (...);
CREATE TABLE IF NOT EXISTS ref_procedimentos (...);
CREATE TABLE IF NOT EXISTS gestor (...);
CREATE TABLE IF NOT EXISTS estabelecimento (...);
CREATE TABLE IF NOT EXISTS paciente (...);
CREATE TABLE IF NOT EXISTS servicos (...);
CREATE TABLE IF NOT EXISTS aih (...);
CREATE TABLE IF NOT EXISTS internacao (...);
CREATE TABLE IF NOT EXISTS procedimentos (...);
CREATE TABLE IF NOT EXISTS uti (...);
CREATE TABLE IF NOT EXISTS diagnostico (...);
```

O DDL integral contém colunas, PKs, FKs, índices, `CHECKs`, engine, charset/collation e comentários de origem de cada tabela.

## 4. Dump do banco de dados


- [sihsus_staging.sql](../database/sql/sihsus_staging.sql) — cria schema e tabelas de staging.
- [sihsus.sql](../database/sql/sihsus.sql) — cria schema analítico e tabelas.

