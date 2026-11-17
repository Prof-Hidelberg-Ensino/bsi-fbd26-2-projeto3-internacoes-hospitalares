## 1. Objetivo

Este documento especifica os requisitos do banco de dados relacional desenvolvido a partir dos dados de internações hospitalares do **Sistema de Informações Hospitalares do SUS (SIH/SUS)**, disponibilizados pelo **DATASUS**.

O banco deverá permitir o armazenamento, organização, relacionamento e consulta dos dados necessários à análise do subtema:

> **Fluxo de deslocamento hospitalar entre municípios.**
> - O foco analítico consiste em identificar internações realizadas fora do município de residência e analisar seus padrões territoriais, temporais e clínicos.

---

## 2. Requisitos de Dados

### RD01: Preservação dos dados originais
- Os arquivos `.dbc` obtidos do DATASUS devem ser armazenados sem modificação na área de `STAGING`.
- **Objetivo:** preservar a fonte original dos dados e possibilitar reprocessamento.

### RD02: Identificação do arquivo de origem
Cada carga realizada no banco deverá possuir metadados suficientes para identificar seu arquivo de origem.
Devem ser registrados, quando aplicáveis:
- nome do arquivo
- tipo do arquivo
- UF
- competência
- data da carga
- tamanho do arquivo
- identificador da carga
- hash do arquivo


### RD03: Tabelas de domínio
Campos codificados deverão, quando existir documentação de referência disponível, possuir associação com tabelas de domínio.

Exemplos:
- raça/cor
- município
- diagnóstico
- procedimento
- caráter da internação
- motivo de saída
- ocupação
- estabelecimento

### RD04: Valores ausentes
Campos vazios, desconhecidos ou não documentados não deverão receber valores inferidos arbitrariamente.

O banco deverá permitir distingui-los de valores efetivamente conhecidos.

## 3. Requisitos Funcionais
### RF01: Carga dos dados
O processo de carga deverá permitir inserir no banco os registros provenientes dos arquivos RD selecionados para o projeto.

### RF02: Reexecução da carga
O mesmo processo de ETL deverá poder ser executado novamente sem gerar duplicações indevidas ou perda de consistência.

### RF03: Rastreabilidade da internação
O banco deverá permitir identificar a origem de um registro carregado, incluindo a carga e o arquivo dos quais ele foi obtido.


### RF04: Identificação de deslocamento
O banco deverá permitir distinguir:

- internações realizadas no próprio município de residência
- internações realizadas em município diferente do município de residência

### RF05: Fluxo origem-destino
O banco deverá permitir consultar a quantidade de internações para cada combinação entre:
- município de residência
- município de internação

### RF06: Municípios receptores
O banco deverá permitir identificar e ordenar municípios de acordo com a quantidade de internações de residentes provenientes de outros municípios.

### RF07: Municípios de origem
O banco deverá permitir identificar quais municípios apresentam maior quantidade de internações de seus residentes realizadas fora do próprio município.

### RF08: Hubs hospitalares
O banco deverá permitir identificar municípios que recebem internações provenientes de diversos municípios de origem.

A análise poderá utilizar indicadores como:
- quantidade de internações externas recebidas
- quantidade de municípios de origem distintos
- participação das internações externas no total de internações realizadas no município


### RF09: Diagnóstico e deslocamento
O banco deverá permitir relacionar os diagnósticos das internações aos fluxos entre municípios.

Deverá ser possível identificar quais diagnósticos apresentam maior ocorrência entre internações realizadas fora do município de residência.

### RF10: Permanência hospitalar
O banco deverá permitir comparar o tempo de permanência entre:
- internações locais
- internações com deslocamento intermunicipal


### RF11: Mortalidade hospitalar
O banco deverá permitir comparar a ocorrência de óbitos hospitalares entre:
- internações locais
- internações com deslocamento intermunicipal

### RF12: Análise territorial
O banco deverá permitir agregar os fluxos hospitalares por diferentes níveis territoriais disponíveis no modelo, como:

- município
- Unidade Federativa
- região

### RF13: Análise temporal
O banco deverá permitir analisar a evolução do fluxo de internações ao longo das competências.

Deverão ser possíveis análises de:
- crescimento
- redução
- estabilidade
- sazonalidade

### RF14: Consulta por estabelecimento
O banco deverá permitir consultar os estabelecimentos associados às internações e aos fluxos intermunicipais.

### RF15: Consulta por AIH
O banco deverá permitir relacionar as informações referentes à AIH às respectivas internações conforme os identificadores disponíveis na fonte.

## 4. Perguntas de Negócio

O modelo deverá fornecer dados suficientes para responder, por meio de consultas SQL, às seguintes perguntas:

1. Quais municípios recebem o maior número de internações de pessoas residentes em outros municípios?
2. Quais municípios mais encaminham seus residentes para internações fora de seu território?
3. Quais são os principais fluxos entre municípios de origem e destino?
4. Existem municípios que funcionam como polos ou hubs hospitalares regionais?
5. Quais diagnósticos aparecem com maior frequência nas internações que envolvem deslocamento?
6. Internações realizadas fora do município de residência apresentam diferença no tempo médio de permanência?
7. Internações realizadas fora do município de residência apresentam diferença na mortalidade hospitalar?
8. Como os padrões de deslocamento variam entre estados e regiões?
9. Como os fluxos hospitalares variam ao longo do tempo?
10. Existem períodos do ano com aumento significativo dos deslocamentos hospitalares?
11. Quais estabelecimentos recebem maior quantidade de internações provenientes de outros municípios?
12. De quantos municípios diferentes são provenientes as internações recebidas pelos principais municípios de destino?

---

## 5. Regras de Negócio
### RN01: Internação local
Uma internação será classificada como **local** quando o município de residência e o município de internação forem iguais.

### RN02: Deslocamento intermunicipal
Uma internação será classificada como **deslocamento intermunicipal** quando:
  - `município de residência ≠ município de internação`

### RN03: Município de origem
Para análises de deslocamento, o município de residência será considerado o **município de origem**.

### RN04: Município de destino
Para análises de deslocamento, o município onde ocorreu a internação será considerado o **município de destino**.

### RN05: Dados desconhecidos
Registros sem município de residência ou município de internação válido não deverão ser classificados automaticamente como deslocamento ou internação local.

### RN06: Código original
Os códigos fornecidos pelo DATASUS deverão ser preservados mesmo quando existir uma tabela de domínio contendo sua descrição.

---

## 7. Requisitos Não Funcionais

### RNF01: Proveniência
Os dados armazenados deverão possuir informações suficientes para rastrear sua origem até o processo de carga e o arquivo correspondente.

### RNF02: Repetibilidade
O pipeline de aquisição e carga deverá permitir sua execução múltiplas vezes de maneira controlada.

### RNF03: Idempotência da carga
A reexecução da carga de um arquivo já processado não deverá gerar duplicações indevidas no banco normalizado.

### RNF04: SGBD
O projeto físico deverá ser compatível com **MySQL**.

### RNF05: Consistência de tipos
Os tipos definidos no modelo físico deverão ser compatíveis com o domínio real dos dados e não apenas com sua representação textual no arquivo de origem.

### RNF06: Tratamento de códigos desconhecidos
A existência de um código sem correspondência na tabela de referência não deverá provocar perda do registro original.
A inconsistência deverá permanecer identificável para posterior análise.