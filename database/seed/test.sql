-- Carga pequena e autocontida para MySQL 8.0.19+.
-- Execute database/ddl/sihsus_staging.sql e database/ddl/sihsus.sql antes deste arquivo.
-- Use um banco vazio: os IDs fixos abaixo servem apenas para demonstracao.
-- Oito internacoes ficticias (quatro em PE e quatro na PB), em jan/fev de 2025.
-- Os municipios e as populacoes foram copiados de staging/reference/.
-- Os hospitais, pacientes, AIHs, CIDs e procedimentos abaixo sao exemplos de teste.
-- Este arquivo carrega o esquema analitico sihsus; nao representa dados reais do RD.

USE sihsus;
SET NAMES utf8mb4;
START TRANSACTION;

INSERT INTO ref_municipio (
    cod_municipio_datasus, cod_uf_ibge, uf, nome_uf,
    reg_geo_intermediaria, nome_reg_geo_intermediaria,
    reg_geo_imediata, nome_reg_geo_imediata, municipio,
    cod_municipio_completo_ibge, nome_municipio,
    categoria_localidade_sede, subcategoria_localidade_sede,
    cod_localidade_sede, nome_localidade_sede,
    latitude_sede, longitude_sede, ano_referencia, arquivo_fonte
) VALUES
('250400','25','PB','Paraíba','2502','Campina Grande','250005','Campina Grande','04009','2504009','Campina Grande','Cidade','Sede Municipal','2504009','Campina Grande',-7.2191,-35.8898,2022,'PB/campina_grande_2504009_localidades_2022.kml'),
('250750','25','PB','Paraíba','2501','João Pessoa','250001','João Pessoa','07507','2507507','João Pessoa','Cidade','Sede Municipal','2507507','João Pessoa',-7.1688,-34.8638,2022,'PB/joao_pessoa_2507507_localidades_2022.kml'),
('260410','26','PE','Pernambuco','2602','Caruaru','260009','Caruaru','04106','2604106','Caruaru','Cidade','Sede Municipal','2604106','Caruaru',-8.2847,-35.9713,2022,'PE/caruaru_2604106_localidades_2022.kml'),
('261160','26','PE','Pernambuco','2601','Recife','260001','Recife','11606','2611606','Recife','Cidade','Sede Municipal','2611606','Recife',-8.0632,-34.8711,2022,'PE/recife_2611606_localidades_2022.kml');

INSERT INTO ref_populacao_municipio (codigo_ibge, ano, populacao, arquivo_fonte) VALUES
('2504009',2025,443911,'POP2025_20260828.ods'),
('2507507',2025,897633,'POP2025_20260828.ods'),
('2604106',2025,405408,'POP2025_20260828.ods'),
('2611606',2025,1588376,'POP2025_20260828.ods');

INSERT INTO competencia (ano_cmpt, mes_cmpt) VALUES ('2025','01'), ('2025','02');

INSERT INTO ref_cid (cd_cod, cd_descr) VALUES
('J189','Pneumonia não especificada'),
('I219','Infarto agudo do miocárdio não especificado'),
('O800','Parto espontâneo cefálico');

INSERT INTO ref_procedimentos (ip_cod, ip_dscr) VALUES
('TESTPROC1','Procedimento fictício de teste 1'),
('TESTPROC2','Procedimento fictício de teste 2');

INSERT INTO gestor (id_gestor, gestor_cpf, uf_zi, gestor_tp) VALUES
(1,'000000000000000','260000','1'),
(2,'000000000000000','250000','1');

INSERT INTO estabelecimento (
    id_estabelecimento, cnes, cgc_hosp, munic_mov_rd, munic_mov,
    natureza, nat_jur, gestao, cnpj_mant
) VALUES
(1,'9000001','00000000000001','261160','261160','01','0001','1','00000000000001'),
(2,'9000002','00000000000002','260410','260410','01','0001','1','00000000000002'),
(3,'9000003','00000000000003','250750','250750','01','0001','1','00000000000003'),
(4,'9000004','00000000000004','250400','250400','01','0001','1','00000000000004');

INSERT INTO paciente (id_paciente, munic_res, sexo, idade, cod_idade) VALUES
(1,'261160','1',45,'4'),
(2,'260410','3',36,'4'),
(3,'250750','1',72,'4'),
(4,NULL,'3',28,'4'),
(5,'250750','3',31,'4'),
(6,'250400','1',57,'4'),
(7,'261160','1',64,'4'),
(8,'250400','3',22,'4');

INSERT INTO servicos (id_servicos, val_sh, val_sp) VALUES
(1,800.00,200.00), (2,1200.00,300.00),
(3,2400.00,600.00), (4,700.00,100.00),
(5,900.00,200.00), (6,1600.00,400.00),
(7,2000.00,500.00), (8,500.00,100.00);

INSERT INTO aih (
    id_aih, arquivo_origem, linha_origem, ano_cmpt, mes_cmpt,
    n_aih, ident, val_tot, id_servicos, id_gestor
) VALUES
(1,'TSTPE251',1,'2025','01','9000000000001','1',1000.00,1,1),
(2,'TSTPE251',2,'2025','01','9000000000002','1',1500.00,2,1),
(3,'TSTPE251',3,'2025','02','9000000000003','1',3000.00,3,1),
(4,'TSTPE251',4,'2025','02','9000000000004','1',800.00,4,1),
(5,'TSTPB251',1,'2025','01','9000000000005','1',1100.00,5,2),
(6,'TSTPB251',2,'2025','01','9000000000006','1',2000.00,6,2),
(7,'TSTPB251',3,'2025','02','9000000000007','1',2500.00,7,2),
(8,'TSTPB251',4,'2025','02','9000000000008','1',600.00,8,2);

INSERT INTO internacao (
    id_internacao, dt_inter, dt_saida, dias_perm, morte, car_int,
    id_estabelecimento, id_paciente, id_aih
) VALUES
(1,'2025-01-05','2025-01-08',3,0,'01',1,1,1),
(2,'2025-01-10','2025-01-15',5,0,'01',1,2,2),
(3,'2025-02-03','2025-02-11',8,1,'02',1,3,3),
(4,'2025-02-12','2025-02-14',2,0,'01',2,4,4),
(5,'2025-01-07','2025-01-09',2,0,'01',3,5,5),
(6,'2025-01-13','2025-01-19',6,0,'02',3,6,6),
(7,'2025-02-09','2025-02-13',4,1,'02',3,7,7),
(8,'2025-02-18','2025-02-19',1,0,'01',4,8,8);

INSERT INTO procedimentos (id_procedimentos, proc_solic, proc_rea, id_internacao) VALUES
(1,'TESTPROC1','TESTPROC1',1), (2,'TESTPROC1','TESTPROC1',2),
(3,'TESTPROC2','TESTPROC2',3), (4,'TESTPROC1','TESTPROC1',4),
(5,'TESTPROC1','TESTPROC1',5), (6,'TESTPROC2','TESTPROC2',6),
(7,'TESTPROC2','TESTPROC2',7), (8,'TESTPROC1','TESTPROC1',8);

INSERT INTO uti (id_uti, uti_mes_to, uti_int_to, val_uti, id_internacao) VALUES
(1,0,0,0.00,1), (2,0,0,0.00,2), (3,3,0,900.00,3), (4,0,0,0.00,4),
(5,0,0,0.00,5), (6,1,0,300.00,6), (7,2,0,600.00,7), (8,0,0,0.00,8);

INSERT INTO diagnostico (id_diagnostico, cd_cod, tipo_diagnostico, id_internacao) VALUES
(1,'J189','DIAG_PRINC',1), (2,'J189','DIAG_PRINC',2),
(3,'I219','DIAG_PRINC',3), (4,'J189','DIAG_PRINC',4),
(5,'O800','DIAG_PRINC',5), (6,'I219','DIAG_PRINC',6),
(7,'I219','DIAG_PRINC',7), (8,'O800','DIAG_PRINC',8),
(9,'J189','DIAGSEC1',3), (10,'J189','DIAGSEC1',7);

COMMIT;
