"""Prepara o ambiente e executa o pipeline de dados do SIH/SUS.

Cria a .venv, instala as dependências e executa os módulos de src.
Por padrão, usa os DBCs locais. O download pelo FTP e a carga no MySQL são opcionais.
"""

from __future__ import annotations

import argparse
import getpass
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path


ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
ESQUEMAS_SQL = ("database/sql/sihsus_staging.sql", "database/sql/sihsus.sql")


def executar(comando: list[str], *, ambiente: dict[str, str] | None = None, dry_run: bool = False) -> None:
    """Executa uma etapa com o diretório de trabalho fixado na raiz do projeto."""
    print("+ " + " ".join(comando), flush=True)
    if not dry_run:
        subprocess.run(comando, cwd=ROOT, env=ambiente, check=True)


def preparar_banco(args: argparse.Namespace, mysql: str, argumentos_staging: list[str]) -> None:
    """Cria os esquemas e carrega primeiro o staging, depois as tabelas relacionais."""
    ambiente = os.environ.copy()
    senha = ambiente.get("MYSQL_PASSWORD")
    if senha is None and not args.dry_run:
        senha = getpass.getpass("Senha do MySQL: ")
    if senha is not None:
        ambiente["MYSQL_PASSWORD"] = senha

    # O cliente mysql usa MYSQL_PWD e os carregadores Python usam MYSQL_PASSWORD.
    ambiente_cliente = dict(ambiente, MYSQL_PWD=senha or "")
    conexao = ["--host", args.host, "--port", str(args.port), "--user", args.user]
    cliente = [mysql, "--protocol=TCP", "--default-character-set=utf8mb4", *conexao]
    for sql in ESQUEMAS_SQL:
        print(f"+ {mysql} ... < {sql}", flush=True)
        if not args.dry_run:
            with (ROOT / sql).open("rb") as arquivo:
                subprocess.run(cliente, stdin=arquivo, cwd=ROOT, env=ambiente_cliente, check=True)

    executar(
        [str(PYTHON), "-m", "src.database.load_staging", *conexao, *argumentos_staging],
        ambiente=ambiente, dry_run=args.dry_run,
    )
    executar(
        [str(PYTHON), "-m", "src.database.load_sihsus", *conexao],
        ambiente=ambiente, dry_run=args.dry_run,
    )


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Baixa arquivos DBC do DATASUS antes do processamento")
    parser.add_argument("--load-db", action="store_true", help="Cria os esquemas e carrega os dados no MySQL")
    parser.add_argument(
        "--staging-from-dbc", action="store_true",
        help="Carrega o staging a partir de DBCs com --load-db, usando CSVs temporários",
    )
    parser.add_argument("--skip-decompress", action="store_true", help="Pula a geração de DBFs permanentes")
    parser.add_argument("--skip-convert", action="store_true", help="Pula a exportação dos CSVs permanentes")
    parser.add_argument("--csv-dir", type=Path, help="Pasta de saída da conversão e de entrada da carga de staging")
    parser.add_argument("--host", default="127.0.0.1", help="Servidor MySQL (padrão: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=3333, help="Porta MySQL (padrão: 3333)")
    parser.add_argument("--user", help="Usuário MySQL; obrigatório com --load-db")
    parser.add_argument("--dry-run", action="store_true", help="Mostra as etapas sem executá-las")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = criar_parser()
    args = parser.parse_args(argv)

    if sys.version_info < (3, 10):
        parser.error("Python 3.10 ou superior é necessário")
    if args.staging_from_dbc and not args.load_db:
        parser.error("--staging-from-dbc exige --load-db")
    if args.staging_from_dbc and args.csv_dir is not None:
        parser.error("--csv-dir só pode ser usado no fluxo de CSVs permanentes")
    if args.load_db and not args.user:
        parser.error("--user é obrigatório com --load-db")
    if not 1 <= args.port <= 65535:
        parser.error("--port deve estar entre 1 e 65535")
    mysql = shutil.which("mysql") if args.load_db else None
    if args.load_db and not mysql and not args.dry_run:
        parser.error("Cliente 'mysql' não encontrado no PATH; instale o MySQL Client")

    argumento_csv = ["--csv-dir", str(args.csv_dir)] if args.csv_dir is not None else []
    try:
        if not PYTHON.is_file():
            print(f"+ Criando ambiente virtual em {VENV}", flush=True)
            if not args.dry_run:
                venv.create(VENV, with_pip=True)

        executar([str(PYTHON), "-m", "pip", "install", "-r", "requirements.txt"], dry_run=args.dry_run)

        if args.download:
            executar([str(PYTHON), "-m", "src.preparation.download"], dry_run=args.dry_run)

        if not args.staging_from_dbc:
            if not args.skip_decompress:
                executar([str(PYTHON), "-m", "src.preparation.decompress"], dry_run=args.dry_run)

            if not args.skip_convert:
                executar([str(PYTHON), "-m", "src.preparation.convert", *argumento_csv], dry_run=args.dry_run)

        if args.load_db:
            argumentos_staging = argumento_csv
            if args.staging_from_dbc:
                argumentos_staging = ["--source", "dbc"]
                if not args.skip_decompress:
                    argumentos_staging.append("--keep-dbf")
            preparar_banco(args, mysql or "mysql", argumentos_staging)

    except (OSError, subprocess.CalledProcessError) as erro:
        print(f"[ERRO] Preparação interrompida: {erro}", file=sys.stderr)
        return 1

    print("[OK] Etapas concluídas." if not args.dry_run else "[OK] Simulação concluída.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
