"""Seleção dos arquivos para as etapas de descompactação e conversão."""

from pathlib import Path


def listar_arquivos(pasta: Path, extensao: str) -> list[tuple[Path, Path]]:
    """Lista origens e caminhos relativos para reproduzir as subpastas na saída."""
    arquivos = [
        (caminho, caminho.relative_to(pasta))
        for caminho in pasta.rglob("*")
        if caminho.is_file() and caminho.suffix.casefold() == extensao
    ]
    return sorted(arquivos, key=lambda item: item[1].as_posix().casefold())


def arquivo_atualizado(origem: Path, destino: Path) -> bool:
    """A saída existente pode ser reutilizada se for tão recente quanto a origem."""
    return destino.is_file() and destino.stat().st_mtime_ns >= origem.stat().st_mtime_ns
