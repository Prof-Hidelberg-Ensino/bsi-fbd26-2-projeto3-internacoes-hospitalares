"""Descompacta os DBCs do DATASUS em DBFs que podem ser reutilizados na conversão.

A saída conserva as subpastas da entrada. Por padrão, um DBF mais recente
que o DBC de origem é reaproveitado. Use --overwrite para recriá-lo.
"""

import argparse
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from ..paths import PASTA_STAGING
from .dbf import ler_cabecalho_dbf
from .files import arquivo_atualizado, listar_arquivos


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dbc-dir", type=Path, default=PASTA_STAGING / "dbc", help="Pasta dos DBCs de entrada")
    parser.add_argument("--dbf-dir", type=Path, default=PASTA_STAGING / "dbf", help="Pasta de destino dos DBFs")
    parser.add_argument("--overwrite", action="store_true", help="Recria também DBFs já atualizados")
    return parser


def descompactar(origem: Path, destino: Path, biblioteca) -> None:
    """Valida o DBF intermediário antes de publicar o resultado no destino."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    # O arquivo precisa estar fechado para a biblioteca abrir o caminho no Windows.
    with NamedTemporaryFile(dir=destino.parent, suffix=".tmp", delete=False) as arquivo:
        temporario = Path(arquivo.name)
    try:
        biblioteca.decompress(str(origem), str(temporario))
        with temporario.open("rb") as arquivo:
            _, quantidade, inicio, tamanho = ler_cabecalho_dbf(arquivo)
        if temporario.stat().st_size < inicio + quantidade * tamanho:
            raise ValueError("DBF descompactado está truncado.")
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Descompacta cada arquivo e devolve código 1 se houver falhas."""
    args = criar_parser().parse_args(argv)
    try:
        import datasus_dbc
    except ImportError:
        print("Instale as dependências com python -m pip install -r requirements.txt.", file=sys.stderr)
        return 1

    arquivos = listar_arquivos(args.dbc_dir, ".dbc")
    if not arquivos:
        print(f"Nenhum arquivo .dbc encontrado em {args.dbc_dir}.", file=sys.stderr)
        return 1

    concluidos = pulados = falhas = 0
    for origem, relativo in arquivos:
        destino = args.dbf_dir / relativo.with_suffix(".dbf")
        try:
            if not args.overwrite and arquivo_atualizado(origem, destino):
                pulados += 1
                continue
            descompactar(origem, destino, datasus_dbc)
        except (OSError, RuntimeError, ValueError) as erro:
            print(f"[ERRO] {origem} | {erro}", file=sys.stderr)
            falhas += 1
            continue
        concluidos += 1
        print(f"[OK] {origem.name} → {destino}")
    print(f"{concluidos} arquivo(s) descompactado(s), {pulados} atualizado(s), {falhas} falha(s).")
    return int(falhas > 0)


if __name__ == "__main__":
    raise SystemExit(main())
