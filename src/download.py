# ================================================================================================
# ================================================================================================
# FALTA REFLETIR SOBRE TRATAMENTO DE DADOS E EXCEPTIONs
# Queria utilizar hash/checksum para verificar integridade, mas não sei se tem boa compatibilidade com servidor
# decidir como guardar no staging, vai ser raw e compressed? dentro vai ser dividido em pastas referentes ao ano, estado...?
# ================================================================================================
# ================================================================================================

#  USA FTP PARA TRANSFERÊNCIAS DE ARQUIVOS

# Exemplo de arquivo com informações completas: ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RDAC2601.dbc
# ACESSAR EM : https://datasus.saude.gov.br/transferencia-de-arquivos/

# Biblioteca para realizar a conexão FTP com o servidor
from ftplib import FTP
# Biblioteca para lidar com loca de diretórios no computador
from pathlib import Path

# ================================================================================================
# CONFIGURAÇÕES
# ================================================================================================
# Onde vai ser armazenado os arquivos compactados do projeto.
DIRETORIO_ARMAZENAMENTO = Path("staging/dbc")

def main():
    # Permite que a conexão seja encerrada corretamente em caso de erro
    global ftp, ftp_arquivos
    with conectar_ftp() as ftp:
        ftp_arquivos = set(ftp.nlst())
        download()

# ================================================================================================
# CONECTA AO FTP DO DATASUS
# ================================================================================================
FTP_HOST = "ftp.datasus.gov.br"
FTP_PATH = "/dissemin/publicos/SIHSUS/200801_/Dados/"

def conectar_ftp():
    ftp = FTP(FTP_HOST)
    ftp.login() #acesso anonimo
    ftp.cwd(FTP_PATH)
    return ftp

# ================================================================================================
# ESCOPO: Depende da necessidade dos arquivos.
# ================================================================================================
# O tipo pode ser RD ou SP
TIPO = ["RD"]

# Todos os estados abrangidos pelo escopo do subtema
UF_TOTAL = ["AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA","PB","PE","PI","PR","RJ","RN","RO","RR","RS","SC","SE","SP","TO"]

# Todos os anos da análise de dados
ANOS = ["25","26"]

# Todos os meses do ano
MESES = ["01","02","03","04","05","06","07","08", "09", "10","11","12"]

# PADRÃO DE ARQUIVOS:
# RDAC2601
# RD: dado reduzido, pode ser SP contendo dados de serviços hospitalares
# AC: UF do estado, pode ser PB, PE, etc
# 26: Ano
# 01: mês

def escopo_dados (TIPO, UF_TOTAL, ANOS, MESES):
    escopo = [
        [tipo,uf,ano,mes]
        for tipo in TIPO
        for uf in UF_TOTAL
        for ano in ANOS
        for mes in MESES
        ]
    return escopo

def escopo_to_string (escopo):
    escopo_nomes = [
        f"{i[0]}{i[1]}{i[2]}{i[3]}.dbc"
        for i in escopo
    ]
    return escopo_nomes

# ================================================================================================
# TRATAMENTO PRÉVIO DOS DADOS SELECIONADOS NO ESCOPO
# ================================================================================================
ESCOPO_MAX = escopo_to_string(escopo_dados(TIPO, UF_TOTAL, ANOS, MESES))
def verificar_escopo():
    elementos_ausentes = []
    elementos_existentes = []
    elementos_disponiveis = []
    elementos_incompletos = []
    for elemento in ESCOPO_MAX:
        if elemento not in ftp_arquivos:
            elementos_ausentes.append(elemento)
            continue
        caminho_local = obter_caminho(elemento)
        if caminho_local.exists() and not tamanho_arquivo_igual(elemento):
            elementos_incompletos.append(elemento)
            continue
        if caminho_local.exists():
            elementos_existentes.append(elemento)
            continue
        elementos_disponiveis.append(elemento)
    return {
        "ausentes": elementos_ausentes,
        "existentes": elementos_existentes,
        "disponiveis": elementos_disponiveis,
        "incompletos": elementos_incompletos
    }

# ================================================================================================
# DOWNLOAD
# ================================================================================================
def download():
    for elemento in verificar_escopo()["disponiveis"]:
        caminho_local = obter_caminho(elemento, True)
        while not tamanho_arquivo_igual(elemento): # Se tiver problema no FTP, vai gerar um loop infinito? Verificar.
            print(f"Baixando: {elemento}")
            # With garante que a operação seja encerrada mesmo se acontecer um erro. O habitual seria:
            # arquivo = open("dados.txt", "wb")
            # arquivo.write(...) # ocorre erro aqui
            # arquivo.close() # então arquivo.close() não sera executado
            with open(caminho_local, "wb") as arquivo:
                ftp.retrbinary(
                    f"RETR {elemento}",
                    arquivo.write
                        )
        registrar_metadados(elemento)

# ================================================================================================
# VERIFICA SE O ARQUIVO FOI BAIXADO POR COMPLETO
# ================================================================================================
def tamanho_arquivo_igual(elemento):
    caminho_local = obter_caminho(elemento)
    if not caminho_local.exists():
        return False

    return caminho_local.stat().st_size == ftp.size(elemento)

# ================================================================================================
# OBTEM O CAMINHO LOCAL DO ELEMENTO E GARANTE QUE EXISTE, DO CONTRÁRIO, CRIA-SE
# ================================================================================================
def obter_caminho(elemento, criar_caminho=False):
    caminho_local = DIRETORIO_ARMAZENAMENTO / elemento

    if criar_caminho == True:
        caminho_local.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    return caminho_local

# ================================================================================================
# METADADOS
# ================================================================================================
import csv
from datetime import datetime

ARQUIVO_METADATA = Path("staging/metadata/download_manifest.csv")

def registrar_metadados(elemento):
    caminho = obter_caminho(elemento)

    if not ARQUIVO_METADATA.exists():
        ARQUIVO_METADATA.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        with open(ARQUIVO_METADATA,"a",newline="",encoding="utf-8") as arquivo:
            csv.writer(arquivo).writerow([
                "nome_arquivo",
                "tipo",
                "uf",
                "ano_competencia",
                "mes_competencia",
                "data_carga",
                "tamanho_bytes",
                "sha256",
                "path"
            ])
    with open(ARQUIVO_METADATA,"a",newline="",encoding="utf-8") as arquivo:
        csv.writer(arquivo).writerow([
            elemento, # todo o nome
            elemento[0:2], # tipo
            elemento[2:4], # uf
            elemento[4:6], # ano competencia
            elemento[6:8], # mes competencia
            datetime.now().isoformat(timespec="seconds"), # data e hora atual do fim do download(), com precisão em segundos
            caminho.stat().st_size,
            calcular_hash(caminho),
            caminho
            ])

import hashlib
def calcular_hash(caminho): # o hash é um cálculo de todos os bytes do arquivo, determinando todo o conteúdo resumido em 64 caracteres hexadecimais, serve para comparar integridade, pois se 1 bit estiver diferente, todo o hash será diferente
    sha256 = hashlib.sha256()

    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(8192), b""):
            sha256.update(bloco)

    return sha256.hexdigest()

# ================================================================================================
main()
