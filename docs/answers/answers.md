# Deslocamento nas internações do SUS

Nas competências de janeiro de 2025 a julho de 2026, **8.519.434 das 23.207.731 internações (36,71%)** ocorreram fora do município de residência. Cada registro conta uma internação, e uma mesma pessoa pode aparecer mais de uma vez. A internação é **local** quando o município de residência coincide com o do estabelecimento e **deslocada** quando eles diferem. Todas as consultas estão no arquivo `.sql`: [Consultas SQL](../../database/general_query.sql)

Para executar as consultas no MySQL, rode primeiro a preparação abaixo. Use a mesma conexão nas consultas seguintes, pois as tabelas temporárias pertencem à sessão.

<details>
<summary>SQL de preparação das tabelas temporárias</summary>

```sql
USE sihsus;

SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
-- Com autocommit ativo, aplica READ COMMITTED apenas à próxima transação.
-- Evita locks de leitura nas tabelas de origem do CREATE TABLE ... SELECT.
-- SOLUCAO PARA UM ERRO DE LOCK PESADO NAS TABELAS TEMPORARIAS

-- tmp_fluxos - TABELA TEMPORÁRIA
CREATE TEMPORARY TABLE tmp_fluxos AS
SELECT STRAIGHT_JOIN
       arquivo_origem,
       ano_cmpt,
       mes_cmpt,
       municipio_origem,
       municipio_destino,
       situacao,
       COUNT(*) AS internacoes,
       COUNT(dias_perm) AS com_permanencia,
       SUM(dias_perm) AS soma_dias_permanencia,
       COUNT(morte) AS com_desfecho,
       SUM(CASE WHEN morte = 1 THEN 1 ELSE 0 END) AS obitos
FROM vw_internacao_deslocamento
GROUP BY arquivo_origem, ano_cmpt, mes_cmpt,
         municipio_origem, municipio_destino, situacao;

-- tmp_pares_anuais - TABELA TEMPORÁRIA
CREATE TEMPORARY TABLE tmp_pares_anuais AS
SELECT ano_cmpt, municipio_origem, municipio_destino, situacao,
       SUM(internacoes) AS internacoes
FROM tmp_fluxos
WHERE situacao IN ('LOCAL', 'DESLOCADA')
GROUP BY ano_cmpt, municipio_origem, municipio_destino, situacao;

-- tmp_cids - TABELA TEMPORÁRIA
CREATE TEMPORARY TABLE tmp_cids AS
SELECT STRAIGHT_JOIN v.situacao,
       CASE WHEN LEFT(d.cd_cod, 3) = 'U99' THEN NULL
            ELSE d.cd_cod END AS cid_principal,
       COUNT(*) AS internacoes
FROM sihsus.vw_internacao_deslocamento AS v
LEFT JOIN sihsus.diagnostico AS d
       ON d.id_internacao = v.id_internacao
      AND d.tipo_diagnostico = 'DIAG_PRINC'
WHERE v.situacao IN ('LOCAL', 'DESLOCADA')
GROUP BY v.situacao, cid_principal;

-- tmp_cid_capitulos - TABELA TEMPORÁRIA
-- A lista usa os intervalos de CNV/CID10CAP.CNV do TAB_SIH.
CREATE TEMPORARY TABLE tmp_cid_capitulos (
    capitulo INT PRIMARY KEY,
    inicio CHAR(3) NOT NULL,
    fim CHAR(3) NOT NULL,
    nome VARCHAR(100) NOT NULL
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- insert em tmp_cid_capitulos - TABELA TEMPORÁRIA
INSERT INTO tmp_cid_capitulos (capitulo, inicio, fim, nome) VALUES
    (1, 'A00', 'B99', 'Doenças infecciosas e parasitárias'),
    (2, 'C00', 'D48', 'Neoplasias'),
    (3, 'D50', 'D89', 'Doenças do sangue e transtornos imunitários'),
    (4, 'E00', 'E90', 'Doenças endócrinas, nutricionais e metabólicas'),
    (5, 'F00', 'F99', 'Transtornos mentais e comportamentais'),
    (6, 'G00', 'G99', 'Doenças do sistema nervoso'),
    (7, 'H00', 'H59', 'Doenças do olho e anexos'),
    (8, 'H60', 'H95', 'Doenças do ouvido e da apófise mastoide'),
    (9, 'I00', 'I99', 'Doenças do aparelho circulatório'),
    (10, 'J00', 'J99', 'Doenças do aparelho respiratório'),
    (11, 'K00', 'K93', 'Doenças do aparelho digestivo'),
    (12, 'L00', 'L99', 'Doenças da pele e do tecido subcutâneo'),
    (13, 'M00', 'M99', 'Doenças do sistema osteomuscular e do tecido conjuntivo'),
    (14, 'N00', 'N99', 'Doenças do aparelho geniturinário'),
    (15, 'O00', 'O99', 'Gravidez, parto e puerpério'),
    (16, 'P00', 'P96', 'Afecções originadas no período perinatal'),
    (17, 'Q00', 'Q99', 'Malformações congênitas e anomalias cromossômicas'),
    (18, 'R00', 'R99', 'Sintomas, sinais e achados anormais de exames'),
    (19, 'S00', 'T98', 'Lesões, envenenamentos e consequências de causas externas'),
    (20, 'V01', 'Y98', 'Causas externas de morbidade e mortalidade'),
    (21, 'Z00', 'Z99', 'Contatos com serviços de saúde'),
    (22, 'U04', 'U98', 'Códigos para propósitos especiais');
```

</details>

## P01 — Municípios que mais recebem internações de fora

> Quais municípios concentram o maior volume de pacientes vindos de fora?

Contar as internações deslocadas por município do estabelecimento mostra onde a demanda de outros municípios é maior. Recife liderou com **357.239** internações de fora, seguido por São Paulo (213.999) e Belo Horizonte (208.685). [Internações de fora por município de atendimento](src/p01_internacoes_de_fora_por_municipio.csv)

<a id="sql-p01"></a>

<details>
<summary>SQL de P01 — Internações de fora por destino</summary>

```sql
SELECT
	d.cod_municipio_datasus AS cod_municipio,
	d.uf,
	d.nome_municipio AS municipio,
	SUM(f.internacoes) AS internacoes_de_fora,
	COUNT(DISTINCT f.municipio_origem) AS municipios_atendidos
FROM tmp_fluxos AS f
JOIN ref_municipio AS d ON d.cod_municipio_datasus = f.municipio_destino
WHERE f.situacao = 'DESLOCADA'
GROUP BY d.uf, d.nome_municipio, d.cod_municipio_datasus
ORDER BY internacoes_de_fora DESC, municipio;
```

</details>

## P02 — Concentração das internações em polos hospitalares

> Existe um padrão de "hub" hospitalar, onde poucos municípios atendem uma região inteira?

Dos 2.903 municípios que receberam internações de fora, os dez primeiros concentraram **1.677.170** delas, ou **19,69%** do total de deslocadas. Isso indica concentração em alguns destinos. Para saber se um deles atende uma região inteira, seria preciso identificar os municípios de origem e verificar quanto do fluxo de cada um segue para esse destino. [Internações de fora e número de origens por destino](src/p01_internacoes_de_fora_por_municipio.csv)

A participação de 19,69% foi calculada somando os dez primeiros destinos do resultado de P01 e dividindo pelo total de internações de fora. [Ver SQL de P01](#sql-p01)

## P03 — Porte e vizinhança entre origem e destino

> O deslocamento ocorre mais entre municípios pequenos e vizinhos maiores, ou também entre municípios de porte similar?

Entre residentes de municípios com menos de 20 mil habitantes, **73,92%** das internações ocorreram em outro município.

## P04 — Diagnósticos associados ao deslocamento

> Que tipos de diagnóstico mais motivam deslocamento, indicando ausência de especialidade local?

Por capítulo da CID-10, **lesões, envenenamentos e consequências de causas externas** tiveram o maior volume de internações deslocadas (1.116.899). Nesse grupo, **41,88%** das internações ocorreram fora do município de residência. Entre as internações por neoplasias, essa proporção chegou a **51,26%**. Para investigar se a falta de uma especialidade motivou o deslocamento, seria preciso conhecer a oferta de serviços na origem. [P04.b — Internações por capítulo da CID-10](src/p04.b_deslocamentos_por_capitulo_cid10.csv)

O detalhamento por diagnóstico mostra que o código individual mais frequente nas internações deslocadas foi **O80.0, parto espontâneo cefálico**, com 269.226 registros. [P04.a — Internações por diagnóstico principal](src/p04.a_deslocamentos_por_diagnostico_principal.csv)

As consultas de diagnóstico excluem 991 internações sem diagnóstico principal disponível, sendo 310 deslocadas e 681 locais. Os intervalos dos capítulos seguem `CNV/CID10CAP.CNV`, com uma exceção no capítulo XXII. A consulta separa `U99`, que o catálogo identifica como diagnóstico indisponível. [TAB_SIH, catálogo do DATASUS](../official_sources/TAB_SIH.zip)

<details>
<summary>SQL de P04.b — Capítulos da CID-10</summary>

```sql
select
	c.capitulo as numero_capitulo_cid10,
	c.nome AS capitulo_cid10,
	SUM(CASE WHEN t.situacao = 'DESLOCADA' THEN t.internacoes ELSE 0 END)
	AS internacoes_deslocadas,
	SUM(CASE WHEN t.situacao = 'LOCAL' THEN t.internacoes ELSE 0 END)
	AS internacoes_locais,
	ROUND(100.0 * SUM(CASE WHEN t.situacao = 'DESLOCADA' THEN t.internacoes ELSE 0 END)
	/ SUM(t.internacoes), 2) AS percentual_deslocadas_no_cid
FROM tmp_cids AS t
LEFT JOIN sihsus.ref_cid AS r ON r.cd_cod = t.cid_principal
LEFT JOIN tmp_cid_capitulos AS c ON LEFT(t.cid_principal, 3) BETWEEN c.inicio AND c.fim
WHERE t.cid_principal IS NOT NULL
GROUP BY c.capitulo
ORDER BY internacoes_deslocadas DESC, c.capitulo;
```

</details>

<details>
<summary>SQL de P04.a — Diagnósticos principais</summary>

```sql
select
	t.cid_principal,
	r.cd_descr AS descricao_cid,
	c.capitulo as numero_capitulo_cid10,
	c.nome AS capitulo_cid10,
	SUM(CASE WHEN t.situacao = 'DESLOCADA' THEN t.internacoes ELSE 0 END)
	AS internacoes_deslocadas,
	SUM(CASE WHEN t.situacao = 'LOCAL' THEN t.internacoes ELSE 0 END)
	AS internacoes_locais,
	ROUND(100.0 * SUM(CASE WHEN t.situacao = 'DESLOCADA' THEN t.internacoes ELSE 0 END)
	/ SUM(t.internacoes), 2) AS percentual_deslocadas_no_cid
FROM tmp_cids AS t
LEFT JOIN sihsus.ref_cid AS r ON r.cd_cod = t.cid_principal
LEFT JOIN tmp_cid_capitulos AS c ON LEFT(t.cid_principal, 3) BETWEEN c.inicio AND c.fim
WHERE t.cid_principal IS NOT NULL
GROUP BY t.cid_principal, r.cd_descr, c.capitulo, c.nome
ORDER BY internacoes_deslocadas DESC, t.cid_principal;
```

</details>

## P05 — Permanência e óbitos segundo o local de atendimento

> Pacientes que se deslocam têm tempo de permanência ou taxa de óbito diferente dos atendidos localmente?

As internações deslocadas duraram em média **5,10 dias**, ante **4,78 dias** nas locais. O percentual com desfecho de óbito foi ligeiramente menor nas deslocadas (**4,17%**, ante **4,33%** nas locais). A comparação descreve os dois grupos sem ajuste por gravidade ou diagnóstico. [Permanência e óbitos nas internações locais e deslocadas](src/p05_permanencia_e_obitos_por_situacao.csv)

<details>
<summary>SQL de P05 — Permanência e óbitos por situação</summary>

```sql
SELECT
	situacao, SUM(internacoes) AS internacoes,
	SUM(com_permanencia) AS com_permanencia,
	ROUND(SUM(soma_dias_permanencia) / NULLIF(SUM(com_permanencia), 0), 2) AS media_dias,
	SUM(com_desfecho) AS com_desfecho, SUM(obitos) AS obitos,
	ROUND(100.0 * SUM(obitos) / NULLIF(SUM(com_desfecho), 0), 2) AS percentual_obitos,
	ROUND(100.0 * SUM(obitos) / NULLIF(SUM(SUM(obitos)) OVER (), 0),2) AS taxa_mortalidade
FROM tmp_fluxos
WHERE situacao IN ('LOCAL', 'DESLOCADA')
GROUP BY situacao
ORDER BY situacao;
```

</details>

## P06 — Diferenças por região e UF de residência

> Esse padrão de deslocamento varia por região do país?

Calcular a proporção sobre as internações dos residentes de cada região permite comparar regiões com volumes diferentes. O **Sul** teve a maior proporção de atendimentos fora do município (44,82%) e o **Norte**, a menor (25,65%). Em números absolutos, o Sudeste liderou com 2.953.507 internações deslocadas. [P06.a — Deslocamentos por região de residência](src/p06.a_deslocamentos_por_regiao_de_residencia.csv)

O detalhamento por UF revela diferenças dentro de uma mesma região. No Nordeste, **59,63%** das internações de residentes de Pernambuco ocorreram fora de seu município, ante **32,35%** no Maranhão. A coluna `entre_ufs` permite identificar quantas internações envolveram também a travessia de uma divisa estadual. [P06.b — Deslocamentos por UF de residência](src/p06.b_deslocamentos_por_uf_de_residencia.csv)

<details>
<summary>SQL de P06.a — Região de residência</summary>

```sql
SELECT
	o.grande_regiao AS regiao_origem,
	SUM(f.internacoes) AS internacoes,
	SUM(CASE WHEN f.situacao = 'DESLOCADA' THEN f.internacoes ELSE 0 END) AS deslocadas,
	SUM(CASE WHEN f.situacao = 'LOCAL' THEN f.internacoes ELSE 0 END) AS local,
	ROUND(100.0 * SUM(CASE WHEN f.situacao = 'DESLOCADA' THEN f.internacoes ELSE 0 END)
		/ SUM(f.internacoes), 2) AS percentual_deslocadas,
	SUM(CASE WHEN o.uf <> d.uf THEN f.internacoes ELSE 0 END) AS entre_ufs,
	SUM(CASE WHEN o.grande_regiao <> d.grande_regiao THEN f.internacoes ELSE 0 END) AS entre_regioes
FROM tmp_fluxos AS f
JOIN vw_municipio_regiao AS o ON o.cod_municipio_datasus = f.municipio_origem
JOIN vw_municipio_regiao AS d ON d.cod_municipio_datasus = f.municipio_destino
WHERE f.situacao IN ('LOCAL', 'DESLOCADA')
GROUP BY o.grande_regiao
ORDER BY percentual_deslocadas DESC, regiao_origem;
```

</details>

<details>
<summary>SQL de P06.b — UF de residência</summary>

```sql
SELECT
	o.grande_regiao AS regiao_origem, o.uf AS uf_origem,
	SUM(f.internacoes) AS classificadas,
	SUM(CASE WHEN f.situacao = 'DESLOCADA' THEN f.internacoes ELSE 0 END) AS deslocadas,
	ROUND(100.0 * SUM(CASE WHEN f.situacao = 'DESLOCADA' THEN f.internacoes ELSE 0 END)
		/ SUM(f.internacoes), 2) AS percentual_deslocadas,
	SUM(CASE WHEN f.situacao = 'LOCAL' THEN f.internacoes ELSE 0 END) AS locais,
	ROUND(100.0 * SUM(CASE WHEN f.situacao = 'LOCAL' THEN f.internacoes ELSE 0 END)
		/ SUM(f.internacoes), 2) AS percentual_locais,
	SUM(CASE WHEN o.uf <> d.uf THEN f.internacoes ELSE 0 END) AS entre_ufs,
	SUM(CASE WHEN o.grande_regiao <> d.grande_regiao THEN f.internacoes ELSE 0 END) AS entre_regioes
FROM tmp_fluxos AS f
JOIN vw_municipio_regiao AS o ON o.cod_municipio_datasus = f.municipio_origem
JOIN vw_municipio_regiao AS d ON d.cod_municipio_datasus = f.municipio_destino
WHERE f.situacao IN ('LOCAL', 'DESLOCADA')
GROUP BY o.grande_regiao, o.uf
ORDER BY percentual_deslocadas DESC, uf_origem;
```

</details>

## P07 — Evolução mensal do deslocamento

> O deslocamento mudou ao longo do tempo — é crescente, estável ou sazonal?

Comparando janeiro a junho de cada ano, com as 27 UFs com carga conferida em todos esses meses, a parcela de deslocadas subiu de **36,25% em 2025** para **36,97% em 2026**. Isso indica uma alta de 0,72 ponto percentual entre os semestres. Julho de 2026 chegou a 38,16%, com carga conferida para 25 UFs. A série cobre apenas um ano completo, o que limita a identificação de sazonalidade. [Internações e cobertura por competência mensal](src/p07_deslocamentos_por_competencia_mensal.csv)

<details>
<summary>SQL de P07 — Deslocamentos por competência mensal</summary>

```sql
SELECT
    f.ano_cmpt AS ano,
    f.mes_cmpt AS mes,
    SUM(f.total) AS total_internacoes,
    SUM(f.classificadas) AS classificadas,
    SUM(f.deslocadas) AS deslocadas,
    ROUND(
        100.0 * SUM(f.deslocadas)
        / NULLIF(SUM(f.classificadas), 0),
        2
    ) AS percentual_deslocadas,
    COUNT(DISTINCT a.uf) AS uf_com_carga
FROM (
    SELECT -- UMA CONSULTA DENTRO DA CONSULTA
        ano_cmpt,
        mes_cmpt,
        arquivo_origem,
        SUM(internacoes) AS total,
        SUM(
            CASE
                WHEN situacao IN ('LOCAL', 'DESLOCADA')
                THEN internacoes
                ELSE 0
            END
        ) AS classificadas,
        SUM(
            CASE
                WHEN situacao = 'DESLOCADA'
                THEN internacoes
                ELSE 0
            END
        ) AS deslocadas
    FROM tmp_fluxos
    WHERE ano_cmpt IS NOT NULL
      AND mes_cmpt IS NOT NULL
    GROUP BY
        ano_cmpt,
        mes_cmpt,
        arquivo_origem
) AS f
LEFT JOIN sihsus_staging.stg_arquivos AS a
    ON a.arquivo_origem = f.arquivo_origem
    AND a.tipo = 'RD'
    AND f.ano_cmpt = a.ano_arquivo
    AND f.mes_cmpt = a.mes_arquivo
    AND a.total_linhas = f.total
GROUP BY
    f.ano_cmpt,
    f.mes_cmpt
ORDER BY
    ano,
    mes;
```

</details>

## P08 — Frequência e distância por porte do município de residência

> Existe relação entre o porte populacional do município de origem e a distância/frequência de deslocamento?

Quanto maior o porte da origem, menor a proporção de internações fora do município. Ela caiu de **73,92%** na faixa abaixo de 20 mil habitantes para **9,46%** na de 500 mil ou mais. A distância média teve outro comportamento. Seu maior valor (**93,6 km**) ocorreu na faixa de 20 mil a menos de 100 mil habitantes. A média considera a distância em linha reta entre as sedes municipais e dá o mesmo peso a cada internação deslocada. [Frequência e distância por porte da origem](src/p08_frequencia_e_distancia_por_porte_da_origem.csv)

<a id="sql-p08"></a>

<details>
<summary>SQL de P08 — Porte da origem e distância</summary>

```sql
SELECT
	pares.faixa_populacional,
	SUM(pares.internacoes) AS internacoes_classificadas,
	SUM(CASE WHEN pares.situacao = 'DESLOCADA' THEN pares.internacoes ELSE 0 END) AS internacoes_deslocadas,
	ROUND(100 * SUM(CASE WHEN pares.situacao = 'DESLOCADA' THEN pares.internacoes ELSE 0 END)
		/ SUM(pares.internacoes), 2) AS percentual_deslocadas,
	SUM(CASE WHEN pares.distancia_km IS NOT NULL THEN pares.internacoes ELSE 0 END) AS deslocadas_com_distancia,
	ROUND(SUM(pares.distancia_km * pares.internacoes)
		/ NULLIF(SUM(CASE WHEN pares.distancia_km IS NOT NULL THEN pares.internacoes ELSE 0 END), 0), 1)
		AS distancia_media_km
FROM (
	SELECT f.internacoes, f.situacao,
		CASE
			WHEN p.populacao IS NULL THEN '5. Sem estimativa'
			WHEN p.populacao < 20000 THEN '1. Menos de 20 mil'
			WHEN p.populacao < 100000 THEN '2. De 20 a menos de 100 mil'
			WHEN p.populacao < 500000 THEN '3. De 100 a menos de 500 mil'
			ELSE '4. 500 mil ou mais'
		END AS faixa_populacional,
		CASE WHEN f.situacao = 'DESLOCADA' THEN
			ST_Distance_Sphere(
				POINT(o.longitude_sede, o.latitude_sede),
				POINT(d.longitude_sede, d.latitude_sede)
			) / 1000
		END AS distancia_km
	FROM tmp_pares_anuais AS f
	JOIN sihsus.ref_municipio AS o ON o.cod_municipio_datasus = f.municipio_origem
	JOIN sihsus.ref_municipio AS d ON d.cod_municipio_datasus = f.municipio_destino
	LEFT JOIN sihsus.ref_populacao_municipio AS p
		ON p.codigo_ibge = o.cod_municipio_completo_ibge AND p.ano = f.ano_cmpt
) AS pares
GROUP BY pares.faixa_populacional
ORDER BY pares.faixa_populacional;
```

</details>

## P09 — Volume total por município do estabelecimento

> Quantas internações ocorrem por município do estabelecimento?

Somando as internações de moradores locais e de fora, **São Paulo** teve o maior volume (1.196.699), seguido por Rio de Janeiro (561.857) e Recife (533.381). Recife passa da terceira para a primeira posição quando se consideram apenas as internações de fora, como em P01. [Total de internações por município do estabelecimento](src/p09_internacoes_por_municipio_do_estabelecimento.csv)

<details>
<summary>SQL de P09 — Internações por município do estabelecimento</summary>

```sql
SELECT
	f.municipio_destino AS codigo_destino,
	d.uf,
	d.nome_municipio AS municipio,
	SUM(f.internacoes) AS total_internacoes
FROM tmp_fluxos AS f
LEFT JOIN ref_municipio AS d ON d.cod_municipio_datasus = f.municipio_destino
GROUP BY f.municipio_destino, d.uf, d.nome_municipio
ORDER BY total_internacoes DESC, codigo_destino;
```

</details>

## P10 — Total de internações locais e deslocadas

> Em quantas o município de residência é diferente do município do estabelecimento?

Em **8.519.434 internações (36,71%)**, os municípios eram diferentes. Nas outras **14.688.297 (63,29%)**, o atendimento ocorreu no próprio município de residência. Os percentuais usam as 23.207.731 internações do período como denominador. [Contagem de internações locais e deslocadas](src/p10_total_de_internacoes_locais_e_deslocadas.csv)

<details>
<summary>SQL de P10 — Internações locais e deslocadas</summary>

```sql
SELECT
	situacao,
	SUM(internacoes) AS internacoes
FROM tmp_fluxos
GROUP BY situacao
ORDER BY situacao;
```

</details>

## P11 — Alcance dos municípios que recebem pacientes de fora

> Quais municípios recebem mais pacientes de fora, e de quantos municípios distintos?

Cada município de residência conta uma vez por destino, independentemente do número de internações. **Recife** recebeu o maior volume (357.239 internações de **1.082** municípios). **São Paulo** teve o maior alcance geográfico em número de origens (**1.745**, com 213.999 internações), seguido por Belo Horizonte (**1.729**, com 208.685 internações). [Internações de fora e municípios de origem por destino](src/p01_internacoes_de_fora_por_municipio.csv)

<details>
<summary>SQL de P01 usado em P11 — Volume e número de municípios de origem</summary>

```sql
SELECT
	d.cod_municipio_datasus AS cod_municipio,
	d.uf,
	d.nome_municipio AS municipio,
	SUM(f.internacoes) AS internacoes_de_fora,
	COUNT(DISTINCT f.municipio_origem) AS municipios_atendidos
FROM tmp_fluxos AS f
JOIN ref_municipio AS d ON d.cod_municipio_datasus = f.municipio_destino
WHERE f.situacao = 'DESLOCADA'
GROUP BY d.uf, d.nome_municipio, d.cod_municipio_datasus
ORDER BY internacoes_de_fora DESC, municipio;
```

</details>

## P12 — Média de dias e percentual de óbitos

> Qual a média de dias de permanência e o percentual de óbitos, comparando internações locais e deslocadas?

| Situação | Permanência média | Óbitos / internações com desfecho | Percentual de óbitos |
| --- | ---: | ---: | ---: |
| Local | 4,78 dias | 635.358 / 14.688.297 | 4,33% |
| Deslocada | 5,10 dias | 355.062 / 8.519.434 | 4,17% |

Para comparar a mortalidade entre grupos, usa-se `percentual_obitos`, calculado sobre as internações com desfecho registrado em cada grupo. A coluna `taxa_mortalidade` informa a participação de cada grupo no total de óbitos. [Permanência, desfechos e óbitos por situação](src/p05_permanencia_e_obitos_por_situacao.csv)

<details>
<summary>SQL de P05 usado em P12 — Permanência e óbitos</summary>

```sql
SELECT
	situacao, SUM(internacoes) AS internacoes,
	SUM(com_permanencia) AS com_permanencia,
	ROUND(SUM(soma_dias_permanencia) / NULLIF(SUM(com_permanencia), 0), 2) AS media_dias,
	SUM(com_desfecho) AS com_desfecho, SUM(obitos) AS obitos,
	ROUND(100.0 * SUM(obitos) / NULLIF(SUM(com_desfecho), 0), 2) AS percentual_obitos,
	ROUND(100.0 * SUM(obitos) / NULLIF(SUM(SUM(obitos)) OVER (), 0),2) AS taxa_mortalidade
FROM tmp_fluxos
WHERE situacao IN ('LOCAL', 'DESLOCADA')
GROUP BY situacao
ORDER BY situacao;
```

</details>

## P13 — Diagnóstico principal mais frequente nas internações deslocadas

> Qual diagnóstico principal mais aparece em internações deslocadas? (precisa da tabela de CID)

Ordenando os códigos pelo número de internações deslocadas, **O80.0 (parto espontâneo cefálico)** ocupa a primeira posição, com **269.226**. Esse valor corresponde a **29,04% das internações com esse diagnóstico**. As outras 657.816 ocorreram no município de residência. [Contagens e percentuais por diagnóstico principal](src/p04.a_deslocamentos_por_diagnostico_principal.csv)

<details>
<summary>SQL de P04.a usado em P13 — Diagnósticos por volume de internações deslocadas</summary>

```sql
select
	t.cid_principal,
	r.cd_descr AS descricao_cid,
	c.capitulo as numero_capitulo_cid10,
	c.nome AS capitulo_cid10,
	SUM(CASE WHEN t.situacao = 'DESLOCADA' THEN t.internacoes ELSE 0 END)
	AS internacoes_deslocadas,
	SUM(CASE WHEN t.situacao = 'LOCAL' THEN t.internacoes ELSE 0 END)
	AS internacoes_locais,
	ROUND(100.0 * SUM(CASE WHEN t.situacao = 'DESLOCADA' THEN t.internacoes ELSE 0 END)
	/ SUM(t.internacoes), 2) AS percentual_deslocadas_no_cid
FROM tmp_cids AS t
LEFT JOIN sihsus.ref_cid AS r ON r.cd_cod = t.cid_principal
LEFT JOIN tmp_cid_capitulos AS c ON LEFT(t.cid_principal, 3) BETWEEN c.inicio AND c.fim
WHERE t.cid_principal IS NOT NULL
GROUP BY t.cid_principal, r.cd_descr, c.capitulo, c.nome
ORDER BY internacoes_deslocadas DESC, t.cid_principal;
```

</details>
