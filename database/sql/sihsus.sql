CREATE SCHEMA IF NOT EXISTS sihsus
    DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE sihsus;

CREATE TABLE IF NOT EXISTS ref_municipio (
    cod_municipio_datasus CHAR(6) NOT NULL COMMENT 'Código de MUNIC_RES e MUNIC_MOV, sem dígito verificador.',
    cod_uf_ibge CHAR(2) NOT NULL COMMENT 'CD_UF do KML.',
    uf CHAR(2) NOT NULL COMMENT 'SIGLA_UF da sede municipal.',
    nome_uf VARCHAR(19) NOT NULL COMMENT 'NM_UF do KML.',
    reg_geo_intermediaria CHAR(4) NOT NULL COMMENT 'CD_RGINT do KML.',
    nome_reg_geo_intermediaria VARCHAR(45) NOT NULL COMMENT 'NM_RGINT do KML.',
    reg_geo_imediata CHAR(6) NOT NULL COMMENT 'CD_RGI do KML.',
    nome_reg_geo_imediata VARCHAR(64) NOT NULL COMMENT 'NM_RGI do KML.',
    municipio CHAR(5) NOT NULL COMMENT 'Cinco últimos dígitos de CD_MUN, incluindo o verificador.',
    cod_municipio_completo_ibge CHAR(7) NOT NULL COMMENT 'CD_MUN completo.',
    nome_municipio VARCHAR(45) NOT NULL COMMENT 'NM_MUN do KML.',
    categoria_localidade_sede VARCHAR(45) NOT NULL COMMENT 'CT_LOCALIDADE da sede.',
    subcategoria_localidade_sede VARCHAR(20) NULL COMMENT 'SCT_LOCALIDADE da sede.',
    cod_localidade_sede VARCHAR(12) NOT NULL COMMENT 'CD_LOCALIDADE da sede.',
    nome_localidade_sede VARCHAR(45) NOT NULL COMMENT 'NM_LOCALIDADE da sede.',
    latitude_sede DECIMAL(6,4) NOT NULL COMMENT 'LAT_LOCALIDADE da sede, em graus.',
    longitude_sede DECIMAL(7,4) NOT NULL COMMENT 'LONG_LOCALIDADE da sede, em graus.',
    ano_referencia YEAR NOT NULL COMMENT 'Ano indicado no nome do KML.',
    arquivo_fonte VARCHAR(255) NOT NULL COMMENT 'Caminho relativo do KML de origem.',
    PRIMARY KEY (cod_municipio_datasus),
    UNIQUE KEY uq_ref_municipio_ibge (cod_municipio_completo_ibge),
    KEY idx_ref_municipio_uf (uf),
    KEY idx_ref_municipio_rgint (reg_geo_intermediaria),
    KEY idx_ref_municipio_rgi (reg_geo_imediata),
    CONSTRAINT ck_ref_municipio_datasus_ibge
        CHECK (cod_municipio_datasus = LEFT(cod_municipio_completo_ibge, 6)),
    CONSTRAINT ck_ref_municipio_uf_ibge
        CHECK (cod_uf_ibge = LEFT(cod_municipio_completo_ibge, 2)),
    CONSTRAINT ck_ref_municipio_parcela_ibge
        CHECK (municipio = RIGHT(cod_municipio_completo_ibge, 5)),
    CONSTRAINT ck_ref_municipio_latitude CHECK (latitude_sede BETWEEN -90 AND 90),
    CONSTRAINT ck_ref_municipio_longitude CHECK (longitude_sede BETWEEN -180 AND 180)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
  COMMENT='Referência IBGE/DATASUS. UF e regiões mantêm código e nome para consultas geográficas.';

CREATE TABLE IF NOT EXISTS competencia (
    ano_cmpt CHAR(4) NOT NULL,
    mes_cmpt CHAR(2) NOT NULL,
    PRIMARY KEY (ano_cmpt, mes_cmpt),
    CONSTRAINT ck_competencia_ano CHECK (ano_cmpt REGEXP '^[0-9]{4}$' AND ano_cmpt <> '0000'),
    CONSTRAINT ck_competencia_mes
        CHECK (mes_cmpt IN ('01','02','03','04','05','06','07','08','09','10','11','12'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS ref_cid (
    cd_cod CHAR(4) NOT NULL COMMENT 'Código do catálogo S_CID.DBF.',
    opc CHAR(1) NULL,
    cat CHAR(1) NULL,
    subcat CHAR(1) NULL,
    cd_descr VARCHAR(50) NULL,
    restrsexo CHAR(1) NULL,
    campos_rad CHAR(3) NULL,
    estadio CHAR(1) NULL,
    repete_rad CHAR(1) NULL,
    PRIMARY KEY (cd_cod)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS ref_procedimentos (
    ip_cod CHAR(10) NOT NULL,
    ip_dscr VARCHAR(150) NOT NULL,
    PRIMARY KEY (ip_cod)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Um mesmo código de gestor pode aparecer com outro UF_ZI ou GESTOR_TP.
CREATE TABLE IF NOT EXISTS gestor (
    id_gestor BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    gestor_cpf CHAR(15) NOT NULL COMMENT 'Identificador informado no RD. Zeros indicam ausência de identificação.',
    uf_zi CHAR(6) NOT NULL COMMENT 'Código de gestão do RD, que também pode representar uma UF.',
    gestor_tp CHAR(1) NOT NULL,
    PRIMARY KEY (id_gestor),
    UNIQUE KEY uq_gestor_perfil (gestor_cpf, uf_zi, gestor_tp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Cada internação aponta para a combinação de atributos informada no seu RD.
CREATE TABLE IF NOT EXISTS estabelecimento (
    id_estabelecimento BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    cnes CHAR(7) NOT NULL,
    cgc_hosp CHAR(14) NOT NULL COMMENT 'CNPJ do estabelecimento.',
    munic_mov_rd CHAR(6) NOT NULL COMMENT 'MUNIC_MOV conforme informado no RD.',
    munic_mov CHAR(6) NULL COMMENT 'Município de atendimento encontrado em ref_municipio.',
    natureza CHAR(2) NOT NULL COMMENT 'Classificação histórica de natureza jurídica.',
    nat_jur CHAR(4) NOT NULL COMMENT 'Natureza jurídica conforme CONCLA.',
    gestao CHAR(1) NOT NULL COMMENT 'Tipo de gestão do hospital.',
    cnpj_mant CHAR(14) NOT NULL COMMENT 'CNPJ da mantenedora.',
    PRIMARY KEY (id_estabelecimento),
    UNIQUE KEY uq_estabelecimento_perfil (cnes, cgc_hosp, munic_mov_rd, natureza, nat_jur, gestao, cnpj_mant),
    KEY idx_estabelecimento_munic_mov (munic_mov),
    CONSTRAINT fk_estabelecimento_municipio FOREIGN KEY (munic_mov)
        REFERENCES ref_municipio (cod_municipio_datasus),
    CONSTRAINT ck_estabelecimento_munic_mov CHECK (munic_mov = munic_mov_rd)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS paciente (
    id_paciente BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    cep CHAR(8) NULL,
    munic_res CHAR(6) NULL,
    nasc DATE NULL,
    sexo CHAR(1) NULL,
    idade DECIMAL(2,0) NULL,
    nacional CHAR(3) NULL,
    num_filhos DECIMAL(2,0) NULL,
    instru CHAR(1) NULL,
    cbor CHAR(6) NULL COMMENT 'Ocupação conforme a CBO.',
    cnaer CHAR(3) NULL COMMENT 'Atividade econômica informada no RD.',
    vincprev CHAR(1) NULL COMMENT 'Vínculo com a Previdência.',
    raca_cor CHAR(2) NULL,
    etnia CHAR(4) NULL,
    cod_idade CHAR(1) NULL COMMENT 'Unidade de medida da idade.',
    PRIMARY KEY (id_paciente),
    KEY idx_paciente_munic_res (munic_res),
    CONSTRAINT fk_paciente_municipio FOREIGN KEY (munic_res)
        REFERENCES ref_municipio (cod_municipio_datasus),
    CONSTRAINT ck_paciente_sexo CHECK (sexo IN ('1','3')),
    CONSTRAINT ck_paciente_cod_idade CHECK (cod_idade IN ('0','2','3','4','5')),
    CONSTRAINT ck_paciente_quantidades CHECK (idade >= 0 AND num_filhos >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
  COMMENT='Dados demográficos por ocorrência RD. O identificador é da ocorrência.';

CREATE TABLE IF NOT EXISTS servicos (
    id_servicos BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    val_sh DECIMAL(13,2) NULL COMMENT 'Valor dos serviços hospitalares.',
    val_sp DECIMAL(13,2) NULL COMMENT 'Valor dos serviços profissionais.',
    val_sh_fed DECIMAL(10,2) NULL COMMENT 'Complemento federal de serviços hospitalares.',
    val_sp_fed DECIMAL(10,2) NULL COMMENT 'Complemento federal de serviços profissionais.',
    val_sh_ges DECIMAL(10,2) NULL COMMENT 'Complemento do gestor de serviços hospitalares.',
    val_sp_ges DECIMAL(10,2) NULL COMMENT 'Complemento do gestor de serviços profissionais.',
    val_sadt DECIMAL(13,2) NULL,
    val_rn DECIMAL(13,2) NULL,
    val_acomp DECIMAL(13,2) NULL,
    val_ortp DECIMAL(13,2) NULL,
    val_sangue DECIMAL(13,2) NULL,
    val_sadtsr DECIMAL(11,2) NULL,
    val_transp DECIMAL(13,2) NULL,
    val_obsang DECIMAL(11,2) NULL,
    val_ped1ac DECIMAL(11,2) NULL,
    tot_pt_sp DECIMAL(6,0) NULL COMMENT 'Total de pontos de serviços profissionais.',
    PRIMARY KEY (id_servicos)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS aih (
    id_aih BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'A carga usa o stg_id da ocorrência RD.',
    arquivo_origem CHAR(8) NOT NULL,
    linha_origem INT UNSIGNED NOT NULL COMMENT 'O primeiro registro de dados do arquivo é a linha 1.',
    ano_cmpt CHAR(4) NULL,
    mes_cmpt CHAR(2) NULL,
    n_aih CHAR(13) NOT NULL COMMENT 'Número da AIH. Pode repetir entre ocorrências.',
    ident CHAR(1) NULL COMMENT 'Tipo da AIH conforme o RD.',
    val_tot DECIMAL(14,2) NULL COMMENT 'Valor total da AIH.',
    us_tot DECIMAL(10,2) NULL COMMENT 'Valor total em dólares, conforme a origem.',
    homonimo CHAR(1) NULL,
    seq_aih5 CHAR(3) NULL COMMENT 'Sequencial da AIH de longa permanência.',
    gestor_cod CHAR(5) NULL COMMENT 'Motivo da autorização pelo gestor.',
    gestor_dt DATE NULL COMMENT 'Data da autorização pelo gestor.',
    regct CHAR(4) NULL COMMENT 'Regra contratual.',
    aud_just VARCHAR(50) NULL COMMENT 'Justificativa informada pelo auditor.',
    sis_just VARCHAR(50) NULL COMMENT 'Justificativa informada pelo estabelecimento.',
    rubrica DECIMAL(5,0) NULL,
    cpf_aut CHAR(11) NULL,
    sequencia DECIMAL(9,0) NULL COMMENT 'SEQUENCIA informada no RD.',
    remessa CHAR(21) NULL COMMENT 'REMESSA informada no RD.',
    fonte_orc CHAR(2) NULL COMMENT 'Fonte orçamentária. NULL quando ausente no layout RD.',
    id_servicos BIGINT UNSIGNED NOT NULL,
    id_gestor BIGINT UNSIGNED NOT NULL,
    pendencias_rd JSON NULL COMMENT 'Valores originais e motivos de campos que não puderam ser convertidos ou vinculados.',
    PRIMARY KEY (id_aih),
    UNIQUE KEY uq_aih_origem (arquivo_origem, linha_origem),
    UNIQUE KEY uq_aih_id_servicos (id_servicos),
    KEY idx_aih_n_aih (n_aih),
    CONSTRAINT fk_aih_competencia FOREIGN KEY (ano_cmpt, mes_cmpt)
        REFERENCES competencia (ano_cmpt, mes_cmpt),
    CONSTRAINT fk_aih_servicos FOREIGN KEY (id_servicos) REFERENCES servicos (id_servicos),
    CONSTRAINT fk_aih_gestor FOREIGN KEY (id_gestor) REFERENCES gestor (id_gestor),
    CONSTRAINT ck_aih_competencia CHECK ((ano_cmpt IS NULL) = (mes_cmpt IS NULL)),
    CONSTRAINT ck_aih_ident CHECK (ident IN ('1','5')),
    CONSTRAINT ck_aih_linha CHECK (linha_origem > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS internacao (
    id_internacao BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    espec CHAR(2) NULL,
    diar_acom DECIMAL(3,0) NULL COMMENT 'Quantidade de diárias de acompanhante.',
    qt_diarias DECIMAL(3,0) NULL,
    dt_inter DATE NULL COMMENT 'Data da internação.',
    dt_saida DATE NULL COMMENT 'Data de saída.',
    cobranca CHAR(2) NULL COMMENT 'Motivo de saída ou permanência.',
    ind_vdrl CHAR(1) NULL,
    dias_perm DECIMAL(5,0) NULL,
    morte DECIMAL(1,0) NULL COMMENT 'Indicador de óbito.',
    car_int CHAR(2) NULL COMMENT 'Caráter da internação.',
    cid_notif CHAR(4) NULL,
    contracep1 CHAR(2) NULL,
    contracep2 CHAR(2) NULL,
    gestrisco CHAR(1) NULL,
    insc_pn CHAR(12) NULL,
    infehosp CHAR(1) NULL,
    cid_morte CHAR(4) NULL,
    val_uci DECIMAL(10,2) NULL,
    marca_uci CHAR(2) NULL,
    id_estabelecimento BIGINT UNSIGNED NOT NULL,
    id_paciente BIGINT UNSIGNED NOT NULL,
    id_aih BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (id_internacao),
    UNIQUE KEY uq_internacao_id_aih (id_aih),
    UNIQUE KEY uq_internacao_id_paciente (id_paciente),
    KEY idx_internacao_dt_inter (dt_inter),
    KEY idx_internacao_morte_dt_inter (morte, dt_inter),
    CONSTRAINT fk_internacao_estabelecimento FOREIGN KEY (id_estabelecimento)
        REFERENCES estabelecimento (id_estabelecimento),
    CONSTRAINT fk_internacao_paciente FOREIGN KEY (id_paciente) REFERENCES paciente (id_paciente),
    CONSTRAINT fk_internacao_aih FOREIGN KEY (id_aih) REFERENCES aih (id_aih),
    CONSTRAINT fk_internacao_cid_notif FOREIGN KEY (cid_notif) REFERENCES ref_cid (cd_cod),
    CONSTRAINT fk_internacao_cid_morte FOREIGN KEY (cid_morte) REFERENCES ref_cid (cd_cod),
    CONSTRAINT ck_internacao_morte CHECK (morte IN (0,1)),
    CONSTRAINT ck_internacao_quantidades CHECK (diar_acom >= 0 AND qt_diarias >= 0 AND dias_perm >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS procedimentos (
    id_procedimentos BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    proc_solic CHAR(10) NULL COMMENT 'Procedimento solicitado.',
    proc_rea CHAR(10) NULL COMMENT 'Procedimento realizado.',
    num_proc CHAR(4) NULL COMMENT 'Campo histórico NUM_PROC do RD.',
    complex CHAR(2) NULL COMMENT 'Complexidade.',
    financ CHAR(2) NULL COMMENT 'Tipo de financiamento.',
    faec_tp CHAR(6) NULL COMMENT 'Subtipo de financiamento FAEC.',
    id_internacao BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (id_procedimentos),
    UNIQUE KEY uq_procedimentos_id_internacao (id_internacao),
    CONSTRAINT fk_procedimentos_internacao FOREIGN KEY (id_internacao)
        REFERENCES internacao (id_internacao),
    CONSTRAINT fk_procedimentos_solicitado FOREIGN KEY (proc_solic)
        REFERENCES ref_procedimentos (ip_cod),
    CONSTRAINT fk_procedimentos_realizado FOREIGN KEY (proc_rea)
        REFERENCES ref_procedimentos (ip_cod)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS uti (
    id_uti BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    uti_mes_in DECIMAL(2,0) NULL,
    uti_mes_an DECIMAL(2,0) NULL,
    uti_mes_al DECIMAL(2,0) NULL,
    uti_mes_to DECIMAL(3,0) NULL COMMENT 'Total de dias de UTI.',
    marca_uti CHAR(2) NULL COMMENT 'Tipo de UTI.',
    uti_int_in DECIMAL(2,0) NULL,
    uti_int_an DECIMAL(2,0) NULL,
    uti_int_al DECIMAL(2,0) NULL,
    uti_int_to DECIMAL(3,0) NULL COMMENT 'Total de diárias em unidade intermediária.',
    val_uti DECIMAL(8,2) NULL COMMENT 'Valor de UTI.',
    id_internacao BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (id_uti),
    UNIQUE KEY uq_uti_id_internacao (id_internacao),
    CONSTRAINT fk_uti_internacao FOREIGN KEY (id_internacao) REFERENCES internacao (id_internacao),
    CONSTRAINT ck_uti_quantidades CHECK (
        uti_mes_in >= 0 AND uti_mes_an >= 0 AND uti_mes_al >= 0 AND uti_mes_to >= 0
        AND uti_int_in >= 0 AND uti_int_an >= 0 AND uti_int_al >= 0 AND uti_int_to >= 0
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS diagnostico (
    id_diagnostico BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    cd_cod CHAR(4) NOT NULL,
    tpdisec CHAR(1) NULL COMMENT 'Classificação original TPDISEC. Zero indica ausência de classificação.',
    tipo_diagnostico VARCHAR(10) NOT NULL COMMENT 'Nome da coluna RD que forneceu o código.',
    id_internacao BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (id_diagnostico),
    UNIQUE KEY uq_diagnostico_internacao_tipo (id_internacao, tipo_diagnostico),
    CONSTRAINT fk_diagnostico_internacao FOREIGN KEY (id_internacao)
        REFERENCES internacao (id_internacao),
    CONSTRAINT fk_diagnostico_cid FOREIGN KEY (cd_cod) REFERENCES ref_cid (cd_cod),
    CONSTRAINT ck_diagnostico_papel CHECK (
        tipo_diagnostico IN ('DIAG_PRINC','DIAG_SECUN','CID_ASSO',
            'DIAGSEC1','DIAGSEC2','DIAGSEC3','DIAGSEC4','DIAGSEC5',
            'DIAGSEC6','DIAGSEC7','DIAGSEC8','DIAGSEC9')
    ),
    CONSTRAINT ck_diagnostico_tpdisec CHECK (
        tpdisec IS NULL OR (tpdisec IN ('0','1','2') AND tipo_diagnostico LIKE 'DIAGSEC%')
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
