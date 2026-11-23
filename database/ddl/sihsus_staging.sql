-- Camada de entrada do SIH/SUS. Execute este DDL antes da carga dos CSVs.
-- As tabelas InnoDB permitem confirmar ou reverter um arquivo inteiro por vez. InnoDB permite que, se caso o arquivo tenha sido colocado apenas pela metade, no final do processo ele refaz tudo ou deixa o arquivo inteiro sem ser colocado, garantindo não possuir dados de uma planilha .csv pela metade
CREATE DATABASE IF NOT EXISTS sihsus_staging -- Criação do banco de dados sihsus_staging
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_bin;

USE sihsus_staging; -- seleciona o sihsus_staging para realizar as futuras alterações

-- Uma linha identifica a carga de um arquivo RD. A presença indica carga concluída.
CREATE TABLE IF NOT EXISTS stg_arquivos (
    arquivo_origem CHAR(8) NOT NULL PRIMARY KEY, -- Nome do arquivo
    total_linhas   INT UNSIGNED NOT NULL DEFAULT 0, -- Quantidade de linhas/internações
    carregado_em   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, -- Data que o arquivo foi carregado em sihsus_staging
    nome_csv       VARCHAR(12) NULL COMMENT 'Nome com extensão do CSV importado.',
    tipo           CHAR(2) NULL COMMENT 'Tipo DATASUS extraído do nome do arquivo.',
    uf             CHAR(2) NULL COMMENT 'UF do arquivo, extraída do nome.',
    ano_arquivo    SMALLINT UNSIGNED NULL,
    mes_arquivo    TINYINT UNSIGNED NULL,
    tamanho_csv    BIGINT UNSIGNED NULL COMMENT 'Tamanho do CSV em bytes.',
    sha256_csv     CHAR(64) NULL COMMENT 'SHA-256 hexadecimal dos bytes do CSV.',
    CONSTRAINT ck_stg_arquivos_metadados_periodo CHECK (
        (ano_arquivo IS NULL AND mes_arquivo IS NULL) OR
        (ano_arquivo IS NOT NULL AND mes_arquivo IS NOT NULL AND
         ano_arquivo BETWEEN 2000 AND 2099 AND mes_arquivo BETWEEN 1 AND 12)
    ),
    CONSTRAINT ck_stg_arquivos_metadados_tipo CHECK (tipo IS NULL OR tipo = 'RD')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Os campos RD selecionados ficam em texto e na ordem da origem. Códigos, zeros à esquerda e
-- células vazias são preservados para a normalização e a auditoria.
CREATE TABLE IF NOT EXISTS stg_rd (
    `UF_ZI`        VARCHAR(6)   NOT NULL,
    `ANO_CMPT`     VARCHAR(4)   NOT NULL,
    `MES_CMPT`     VARCHAR(2)   NOT NULL,
    `ESPEC`        VARCHAR(2)   NOT NULL,
    `CGC_HOSP`     VARCHAR(14)  NOT NULL,
    `N_AIH`        VARCHAR(13)  NOT NULL,
    `IDENT`        VARCHAR(1)   NOT NULL,
    `CEP`          VARCHAR(8)   NOT NULL,
    `MUNIC_RES`    VARCHAR(6)   NOT NULL,
    `NASC`         VARCHAR(8)   NOT NULL,
    `SEXO`         VARCHAR(1)   NOT NULL,
    `UTI_MES_TO`   VARCHAR(3)   NOT NULL,
    `MARCA_UTI`    VARCHAR(2)   NOT NULL,
    `UTI_INT_TO`   VARCHAR(3)   NOT NULL,
    `DIAR_ACOM`    VARCHAR(3)   NOT NULL,
    `QT_DIARIAS`   VARCHAR(3)   NOT NULL,
    `PROC_SOLIC`   VARCHAR(10)  NOT NULL,
    `PROC_REA`     VARCHAR(10)  NOT NULL,
    `VAL_SH`       VARCHAR(13)  NOT NULL,
    `VAL_SP`       VARCHAR(13)  NOT NULL,
    `VAL_TOT`      VARCHAR(14)  NOT NULL,
    `VAL_UTI`      VARCHAR(8)   NOT NULL,
    `US_TOT`       VARCHAR(10)  NOT NULL,
    `DT_INTER`     VARCHAR(8)   NOT NULL,
    `DT_SAIDA`     VARCHAR(8)   NOT NULL,
    `DIAG_PRINC`   VARCHAR(4)   NOT NULL,
    `COBRANCA`     VARCHAR(2)   NOT NULL,
    `NATUREZA`     VARCHAR(2)   NOT NULL,
    `NAT_JUR`      VARCHAR(4)   NOT NULL,
    `GESTAO`       VARCHAR(1)   NOT NULL,
    `IND_VDRL`     VARCHAR(1)   NOT NULL,
    `MUNIC_MOV`    VARCHAR(6)   NOT NULL,
    `COD_IDADE`    VARCHAR(1)   NOT NULL,
    `IDADE`        VARCHAR(2)   NOT NULL,
    `DIAS_PERM`    VARCHAR(5)   NOT NULL,
    `MORTE`        VARCHAR(1)   NOT NULL,
    `NACIONAL`     VARCHAR(3)   NOT NULL,
    `CAR_INT`      VARCHAR(2)   NOT NULL,
    `HOMONIMO`     VARCHAR(1)   NOT NULL,
    `NUM_FILHOS`   VARCHAR(2)   NOT NULL,
    `INSTRU`       VARCHAR(1)   NOT NULL,
    `CID_NOTIF`    VARCHAR(4)   NOT NULL,
    `CONTRACEP1`   VARCHAR(2)   NOT NULL,
    `CONTRACEP2`   VARCHAR(2)   NOT NULL,
    `GESTRISCO`    VARCHAR(1)   NOT NULL,
    `INSC_PN`      VARCHAR(12)  NOT NULL,
    `SEQ_AIH5`     VARCHAR(3)   NOT NULL,
    `CBOR`         VARCHAR(6)   NOT NULL,
    `CNAER`        VARCHAR(3)   NOT NULL,
    `VINCPREV`     VARCHAR(1)   NOT NULL,
    `GESTOR_COD`   VARCHAR(5)   NOT NULL,
    `GESTOR_TP`    VARCHAR(1)   NOT NULL,
    `GESTOR_CPF`   VARCHAR(15)  NOT NULL,
    `GESTOR_DT`    VARCHAR(8)   NOT NULL,
    `CNES`         VARCHAR(7)   NOT NULL,
    `CNPJ_MANT`    VARCHAR(14)  NOT NULL,
    `INFEHOSP`     VARCHAR(1)   NOT NULL,
    `CID_ASSO`     VARCHAR(4)   NOT NULL,
    `CID_MORTE`    VARCHAR(4)   NOT NULL,
    `COMPLEX`      VARCHAR(2)   NOT NULL,
    `FINANC`       VARCHAR(2)   NOT NULL,
    `FAEC_TP`      VARCHAR(6)   NOT NULL,
    `REGCT`        VARCHAR(4)   NOT NULL,
    `RACA_COR`     VARCHAR(2)   NOT NULL,
    `ETNIA`        VARCHAR(4)   NOT NULL,
    `AUD_JUST`     VARCHAR(50)  NOT NULL,
    `SIS_JUST`     VARCHAR(50)  NOT NULL,
    `VAL_SH_FED`   VARCHAR(10)  NOT NULL,
    `VAL_SP_FED`   VARCHAR(10)  NOT NULL,
    `VAL_SH_GES`   VARCHAR(10)  NOT NULL,
    `VAL_SP_GES`   VARCHAR(10)  NOT NULL,
    `VAL_UCI`      VARCHAR(10)  NOT NULL,
    `MARCA_UCI`    VARCHAR(2)   NOT NULL,
    `DIAGSEC1`     VARCHAR(4)   NOT NULL,
    `DIAGSEC2`     VARCHAR(4)   NOT NULL,
    `DIAGSEC3`     VARCHAR(4)   NOT NULL,
    `DIAGSEC4`     VARCHAR(4)   NOT NULL,
    `DIAGSEC5`     VARCHAR(4)   NOT NULL,
    `DIAGSEC6`     VARCHAR(4)   NOT NULL,
    `DIAGSEC7`     VARCHAR(4)   NOT NULL,
    `DIAGSEC8`     VARCHAR(4)   NOT NULL,
    `DIAGSEC9`     VARCHAR(4)   NOT NULL,
    `TPDISEC1`     VARCHAR(1)   NOT NULL,
    `TPDISEC2`     VARCHAR(1)   NOT NULL,
    `TPDISEC3`     VARCHAR(1)   NOT NULL,
    `TPDISEC4`     VARCHAR(1)   NOT NULL,
    `TPDISEC5`     VARCHAR(1)   NOT NULL,
    `TPDISEC6`     VARCHAR(1)   NOT NULL,
    `TPDISEC7`     VARCHAR(1)   NOT NULL,
    `TPDISEC8`     VARCHAR(1)   NOT NULL,
    `TPDISEC9`     VARCHAR(1)   NOT NULL,
    `FONTE_ORC`    VARCHAR(2)   NULL,
    -- A chave de origem combina o nome sem extensão e a posição no CSV de dados.
    stg_id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    arquivo_origem CHAR(8) NOT NULL,
    linha_origem   INT UNSIGNED NOT NULL,
    UNIQUE KEY uq_stg_rd_origem (arquivo_origem, linha_origem),
    CONSTRAINT fk_stg_rd_arquivo FOREIGN KEY (arquivo_origem)
        REFERENCES stg_arquivos (arquivo_origem)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
