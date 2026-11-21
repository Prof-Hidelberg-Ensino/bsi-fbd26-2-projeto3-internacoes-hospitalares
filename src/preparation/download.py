"""Baixa DBCs do FTP do DATASUS e registra cada download no manifesto.

Os nomes seguem o padrão tipo, UF, ano e mês de competência, como RDPE2501.dbc.
Os caminhos padrão são relativos à pasta em que o comando é executado.
"""

import argparse
import csv
import hashlib
import re
from datetime import datetime
from ftplib import FTP, all_errors
from itertools import product
from pathlib import Path
from tempfile import NamedTemporaryFile


DIRETORIO_ARMAZENAMENTO = Path("staging/dbc")
ARQUIVO_METADATA = Path("staging/metadata/download_manifest.csv")
FTP_HOST = "ftp.datasus.gov.br"
FTP_PATH = "/dissemin/publicos/SIHSUS/200801_/Dados/"
COLUNAS_MANIFESTO = (
    "nome_arquivo", "tipo", "uf", "ano_competencia", "mes_competencia",
    "data_carga", "tamanho_bytes", "sha256", "path",
)
TIPOS = ("RD", "SP")
UF_TOTAL = (
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT",
    "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
)
ANOS = ("25", "26")
MESES = tuple(f"{mes:02d}" for mes in range(1, 13))


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dbc-dir", type=Path, default=DIRETORIO_ARMAZENAMENTO, help="Pasta de destino dos DBCs")
    parser.add_argument("--manifest", type=Path, default=ARQUIVO_METADATA, help="CSV de metadados dos downloads")
    parser.add_argument("--ftp-host", default=FTP_HOST, help="Servidor FTP")
    parser.add_argument("--ftp-path", default=FTP_PATH, help="Pasta de dados no FTP")
    parser.add_argument("--types", default="RD", help="Tipos RD ou SP, separados por vírgula")
    parser.add_argument("--ufs", default=",".join(UF_TOTAL), help="Siglas das UFs, separadas por vírgula")
    parser.add_argument("--years", default=",".join(ANOS), help="Anos com 2 ou 4 dígitos, separados por vírgula")
    parser.add_argument("--months", default=",".join(MESES), help="Meses de 01 a 12, separados por vírgula")
    return parser


def separar_lista(texto: str) -> tuple[str, ...]:
    """Normaliza os filtros e mantém a ordem da primeira ocorrência."""
    return tuple(dict.fromkeys(item.strip().upper() for item in texto.split(",")))


def calcular_hash(caminho: Path) -> str:
    """Calcula SHA-256 em fluxo para arquivos que podem exceder a memória."""
    sha256 = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            sha256.update(bloco)
    return sha256.hexdigest()


def registrar_metadados(manifesto: Path, caminho: Path) -> None:
    """Acrescenta ao histórico os metadados do DBC recém-baixado."""
    manifesto.parent.mkdir(parents=True, exist_ok=True)
    precisa_cabecalho = not manifesto.exists() or manifesto.stat().st_size == 0
    nome = caminho.name
    with manifesto.open("a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        if precisa_cabecalho:
            escritor.writerow(COLUNAS_MANIFESTO)
        escritor.writerow([
            nome, nome[:2], nome[2:4], nome[4:6], nome[6:8],
            datetime.now().isoformat(timespec="seconds"),
            caminho.stat().st_size, calcular_hash(caminho), caminho,
        ])


def baixar_arquivo(ftp: FTP, destino: Path, tamanho: int | None, nome_ftp: str | None = None) -> None:
    """Só publica o DBC após a transferência e a conferência de tamanho."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    arquivo = NamedTemporaryFile(dir=destino.parent, suffix=".part", delete=False)
    temporario = Path(arquivo.name)
    try:
        with arquivo:
            ftp.retrbinary(f"RETR {nome_ftp or destino.name}", arquivo.write)
        if tamanho is not None and temporario.stat().st_size != tamanho:
            raise OSError(f"Download incompleto de {destino.name}.")
        # Fechar o arquivo antes da troca também permite executar no Windows.
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Valida os filtros e processa apenas os arquivos disponíveis no FTP."""
    parser = criar_parser()
    args = parser.parse_args(argv)
    tipos = separar_lista(args.types)
    ufs = separar_lista(args.ufs)
    anos = separar_lista(args.years)
    meses = separar_lista(args.months)
    if not set(tipos).issubset(TIPOS):
        parser.error("--types aceita RD e SP.")
    if not set(ufs).issubset(UF_TOTAL):
        parser.error("--ufs precisa conter siglas válidas de UFs.")
    if not all(re.fullmatch(r"(?:[0-9]{2}|[0-9]{4})", ano) for ano in anos):
        parser.error("--years aceita anos com 2 ou 4 dígitos.")
    if not set(meses).issubset(MESES):
        parser.error("--months aceita meses de 01 a 12.")
    anos = tuple(dict.fromkeys(ano[-2:] for ano in anos))

    baixados = existentes = ausentes = 0
    try:
        print(f"Conectando ao FTP {args.ftp_host}…")
        with FTP(args.ftp_host, timeout=60) as ftp:
            ftp.login()
            ftp.cwd(args.ftp_path)
            # O FTP pode listar caminhos completos ou usar outra caixa na extensão.
            disponiveis = {Path(nome).name.casefold(): nome for nome in ftp.nlst()}
            ftp.voidcmd("TYPE I")
            for tipo, uf, ano, mes in product(tipos, ufs, anos, meses):
                nome = f"{tipo}{uf}{ano}{mes}.dbc"
                nome_ftp = disponiveis.get(nome.casefold())
                if nome_ftp is None:
                    ausentes += 1
                    continue
                destino = args.dbc_dir / nome
                tamanho = ftp.size(nome_ftp)
                if destino.is_file() and destino.stat().st_size == tamanho:
                    existentes += 1
                    continue
                print(f"Baixando {nome}…")
                baixar_arquivo(ftp, destino, tamanho, nome_ftp)
                registrar_metadados(args.manifest, destino)
                baixados += 1
    except all_errors as erro:
        print(f"[ERRO] Download interrompido. {erro}")
        return 1

    print(f"{baixados} arquivo(s) baixado(s), {existentes} já existente(s) e {ausentes} ausente(s) no FTP.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
