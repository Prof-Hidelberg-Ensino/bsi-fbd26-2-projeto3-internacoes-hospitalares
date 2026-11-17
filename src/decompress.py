"""Descompacta os arquivos DBC do DATASUS para DBF."""

import argparse
import sysgit
from pathlib import Path
from tempfile import NamedTemporaryFile


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dbc-dir", type=Path, default=Path("staging/dbc"), help="Pasta dos DBCs de entrada")
    parser.add_argument("--dbf-dir", type=Path, default=Path("staging/dbf"), help="Pasta de destino dos DBFs")
    return parser


def main() -> int:
    args = criar_parser().parse_args()
    try:
        import datasus_dbc
    except ImportError:
        print("Instale as dependências com python -m pip install -r requirements.txt.", file=sys.stderr)
        return 1

    args.dbf_dir.mkdir(parents=True, exist_ok=True)
    arquivos = sorted(args.dbc_dir.glob("*.dbc"))
    if not arquivos:
        print(f"Nenhum arquivo .dbc encontrado em {args.dbc_dir}.")
    for origem in arquivos:
        destino = args.dbf_dir / origem.with_suffix(".dbf").name
        with NamedTemporaryFile(dir=destino.parent, suffix=".tmp", delete=False) as arquivo:
            temporario = Path(arquivo.name)
        try:
            datasus_dbc.decompress(str(origem), str(temporario))
            temporario.replace(destino)
        finally:
            temporario.unlink(missing_ok=True)
        print(f"[OK] {origem.name} → {destino}")
    print(f"{len(arquivos)} arquivo(s) descompactado(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
