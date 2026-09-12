# https://github.com/mymatsubara/datasus-dbc-py/blob/main/datasus_dbc.pyi
# Fazendo pesquisas, encontrei o repositório para converter os DBC do datasus para DBF. Fazendo uma descompactação.

import datasus_dbc
from pathlib import Path

caminho_dbc=Path("staging/dbc")
caminho_dbf=Path("staging/dbf")
caminho_dbf.mkdir(parents=True, exist_ok=True)

for arquivo_dbc in caminho_dbc.glob("*.dbc"): 
    datasus_dbc.decompress(str(arquivo_dbc), str(caminho_dbf / arquivo_dbc.with_suffix(".dbf").name))
