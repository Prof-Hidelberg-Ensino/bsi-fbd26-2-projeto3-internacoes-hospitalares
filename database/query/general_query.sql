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


-- -----------------------------------------------------------

-- P01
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

-- P02 PENDENTE

-- P03 IRRELEVANTE

-- P04.A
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

-- P04.B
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

-- P05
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

-- P06.A Deslocamento por região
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

-- P06.B Deslocamento por UF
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


-- P07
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

-- P08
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


-- P09
SELECT
	f.municipio_destino AS codigo_destino,
	d.uf,
	d.nome_municipio AS municipio,
	SUM(f.internacoes) AS total_internacoes
FROM tmp_fluxos AS f
LEFT JOIN ref_municipio AS d ON d.cod_municipio_datasus = f.municipio_destino
GROUP BY f.municipio_destino, d.uf, d.nome_municipio
ORDER BY total_internacoes DESC, codigo_destino;

-- P10
SELECT
	situacao,
	SUM(internacoes) AS internacoes
FROM tmp_fluxos
GROUP BY situacao
ORDER BY situacao;

-- P11: mesmo que p1

-- P12: mesmo que p5

-- p13: aparece em p04.a

