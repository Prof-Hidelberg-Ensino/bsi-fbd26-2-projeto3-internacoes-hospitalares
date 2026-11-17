"""Prepara o ambiente e executa o pipeline de dados do SIH/SUS."""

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


def executar(comando: list[str], *, ambiente: dict[str, str] | None = None, dry_run: bool = False) -> None:
    print("+ " + " ".join(comando), flush=True)
    if not dry_run:
        subprocess.run(comando, cwd=ROOT, env=ambiente, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Baixa arquivos DBC do DATASUS antes do processamento")
    parser.add_argument("--load-db", action="store_true", help="Cria os esquemas e carrega os dados no MySQL")
    parser.add_argument("--skip-decompress", action="store_true", help="Não gera os DBFs permanentes (convert.py usa DBFs temporários)")
    parser.add_argument("--skip-convert", action="store_true", help="Não converte os arquivos para CSV")
    parser.add_argument("--host", default="127.0.0.1", help="Servidor MySQL (padrão: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=3333, help="Porta MySQL (padrão: 3333)")
    parser.add_argument("--user", help="Usuário MySQL; obrigatório com --load-db")
    parser.add_argument("--dry-run", action="store_true", help="Mostra as etapas sem executá-las")
    args = parser.parse_args()

    if sys.version_info < (3, 10):
        parser.error("Python 3.10 ou superior é necessário")
    if args.load_db and not args.user:
        parser.error("--user é obrigatório com --load-db")
    if not 1 <= args.port <= 65535:
        parser.error("--port deve estar entre 1 e 65535")
    mysql = shutil.which("mysql") if args.load_db else None
    if args.load_db and not mysql and not args.dry_run:
        parser.error("Cliente 'mysql' não encontrado no PATH; instale o MySQL Client")

    try:
        if not PYTHON.is_file():
            print(f"+ Criando ambiente virtual em {VENV}", flush=True)
            if not args.dry_run:
                venv.create(VENV, with_pip=True)

        executar([str(PYTHON), "-m", "pip", "install", "-r", "requirements.txt"], dry_run=args.dry_run)

        if args.download:
            executar([str(PYTHON), "src/download.py"], dry_run=args.dry_run)

        if not args.skip_decompress:
            executar([str(PYTHON), "src/decompress.py"], dry_run=args.dry_run)

        if not args.skip_convert:
            executar([str(PYTHON), "src/convert.py"], dry_run=args.dry_run)

        if args.load_db:
            ambiente = os.environ.copy()
            senha = ambiente.get("MYSQL_PASSWORD")
            if senha is None and not args.dry_run:
                senha = getpass.getpass("Senha do MySQL: ")
            if senha is not None:
                ambiente["MYSQL_PASSWORD"] = senha
                ambiente["MYSQL_PWD"] = senha  # Usado somente pelos processos mysql abaixo.
            mysql_base = [mysql or "mysql", "--host", args.host, "--port", str(args.port), "--user", args.user]
            for sql in ("database/sql/sihsus_staging.sql", "database/sql/sihsus.sql"):
                print(f"+ {mysql_base[0]} ... < {sql}", flush=True)
                if not args.dry_run:
                    with (ROOT / sql).open("rb") as arquivo:
                        subprocess.run(mysql_base, stdin=arquivo, cwd=ROOT, env=ambiente, check=True)
            for script in ("src/load_staging.py", "src/load_sihsus.py"):
                executar([str(PYTHON), script, "--host", args.host, "--port", str(args.port), "--user", args.user], ambiente=ambiente, dry_run=args.dry_run)

    except (OSError, subprocess.CalledProcessError) as erro:
        print(f"[ERRO] Preparação interrompida: {erro}", file=sys.stderr)
        return 1

    print("[OK] Etapas concluídas." if not args.dry_run else "[OK] Simulação concluída.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
