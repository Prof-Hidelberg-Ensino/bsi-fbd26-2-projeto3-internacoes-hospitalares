"""Caminhos dos dados que o programa procura a partir da raiz do repositório."""

from pathlib import Path


RAIZ_PROJETO = Path(__file__).resolve().parents[1]
PASTA_STAGING = RAIZ_PROJETO / "staging"
