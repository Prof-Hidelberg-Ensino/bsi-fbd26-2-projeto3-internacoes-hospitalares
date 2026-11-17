# GERADO PELO CHATGPT

from __future__ import annotations

import argparse
import codecs
import csv
import os
import struct
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


ARQUIVO_SCRIPT = Path(__file__).resolve()
RAIZ_PROJETO = ARQUIVO_SCRIPT.parent.parent if ARQUIVO_SCRIPT.parent.name == "src" else ARQUIVO_SCRIPT.parent


@dataclass(frozen=True)
class CampoDBF:
    nome: str
    tipo: str
    inicio: int
    tamanho: int


def listar_arquivos(pasta: Path, extensao: str) -> list[tuple[Path, Path]]:
    """Retorna (caminho absoluto, caminho relativo) de arquivos da pasta."""
    if not pasta.is_dir():
        return []
    return sorted(
        ((p, p.relative_to(pasta)) for p in pasta.rglob("*")
         if p.is_file() and p.suffix.casefold() == extensao),
        key=lambda item: item[1].as_posix().casefold(),
    )


def selecionar_entradas(pasta_dbc: Path, pasta_dbf: Path) -> list[tuple[Path, Path]]:
    """Da preferencia aos DBCs; inclui DBFs que nao tenham DBC equivalente."""
    entradas: dict[str, tuple[Path, Path]] = {}

    for origem, relativo in listar_arquivos(pasta_dbf, ".dbf"):
        chave = relativo.with_suffix("").as_posix().casefold()
        entradas[chave] = (origem, relativo)

    for origem, relativo in listar_arquivos(pasta_dbc, ".dbc"):
        chave = relativo.with_suffix("").as_posix().casefold()
        entradas[chave] = (origem, relativo)

    return [entradas[chave] for chave in sorted(entradas)]


def ler_cabecalho_dbf(arquivo) -> tuple[list[CampoDBF], int, int, int]:
    """Le o layout dBASE do DBF sem carregar seus registros na memoria."""
    cabecalho = arquivo.read(32)
    if len(cabecalho) != 32:
        raise ValueError("Cabecalho DBF ausente ou truncado")

    quantidade = struct.unpack_from("<I", cabecalho, 4)[0]
    tamanho_cabecalho = struct.unpack_from("<H", cabecalho, 8)[0]
    tamanho_registro = struct.unpack_from("<H", cabecalho, 10)[0]
    if tamanho_cabecalho < 33 or tamanho_registro < 1:
        raise ValueError("Tamanhos invalidos no cabecalho DBF")

    campos: list[CampoDBF] = []
    posicao = 1  # O primeiro byte de cada registro indica exclusao logica.
    terminador_encontrado = False

    while arquivo.tell() < tamanho_cabecalho:
        primeiro_byte = arquivo.read(1)
        if not primeiro_byte:
            raise ValueError("Descritores de campos DBF truncados")
        if primeiro_byte == b"\r":
            terminador_encontrado = True
            break

        restante = arquivo.read(31)
        if len(restante) != 31:
            raise ValueError("Descritor de campo DBF incompleto")
        descritor = primeiro_byte + restante
        nome_bytes = descritor[:11].split(b"\x00", 1)[0]
        nome = nome_bytes.decode("latin-1").strip()
        tipo = chr(descritor[11])
        tamanho = descritor[16]

        if not nome or not tamanho:
            raise ValueError("Campo DBF com nome ou comprimento invalido")
        # RD e SP usam principalmente campos de texto (C), numericos (N/F)
        # e datas (D). Outros tipos binarios nao devem ser lidos como texto.
        if tipo not in {"C", "N", "F", "D", "L"}:
            raise ValueError(
                f"Campo {nome!r} usa tipo DBF {tipo!r}, nao suportado "
                "por esta exportacao textual"
            )

        campos.append(CampoDBF(nome, tipo, posicao, tamanho))
        posicao += tamanho

    if not terminador_encontrado or not campos:
        raise ValueError("Layout de campos DBF ausente ou invalido")
    if posicao > tamanho_registro:
        raise ValueError("Campos DBF excedem o tamanho declarado dos registros")

    return campos, quantidade, tamanho_cabecalho, tamanho_registro


def converter_valor(bruto: bytes, tipo: str, encoding: str) -> str:
    """Remove apenas preenchimento DBF; preserva zeros a esquerda."""
    if tipo == "C":
        bruto = bruto.rstrip(b" \x00")
    else:
        bruto = bruto.strip(b" \x00")
    return bruto.decode(encoding, errors="strict")


def exportar_dbf(
    arquivo_dbf: Path,
    destino_csv: Path,
    encoding: str,
    separador: str,
    colunas_minusculas: bool,
) -> tuple[int, int]:
    """Exporta um DBF para CSV em fluxo, criando o arquivo final atomicamente."""
    destino_csv.parent.mkdir(parents=True, exist_ok=True)
    arquivo_temporario: Path | None = None

    try:
        with arquivo_dbf.open("rb") as origem:
            campos, quantidade, inicio_registros, tamanho_registro = ler_cabecalho_dbf(origem)
            tamanho_minimo = inicio_registros + quantidade * tamanho_registro
            if arquivo_dbf.stat().st_size < tamanho_minimo:
                raise ValueError("DBF truncado: tamanho menor do que o declarado")
            origem.seek(inicio_registros)

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=destino_csv.parent,
                prefix=f".{destino_csv.stem}_",
                suffix=".tmp",
                delete=False,
            ) as saida:
                arquivo_temporario = Path(saida.name)
                escritor = csv.writer(saida, delimiter=separador, lineterminator="\n")
                nomes = [campo.nome.lower() if colunas_minusculas else campo.nome for campo in campos]
                escritor.writerow(nomes)
                exportados = 0
                excluidos = 0

                for indice in range(quantidade):
                    registro = origem.read(tamanho_registro)
                    if len(registro) != tamanho_registro:
                        raise ValueError(f"Registro DBF {indice + 1} incompleto")
                    if registro[0:1] == b"*":
                        excluidos += 1
                        continue  # Registro logicamente excluido no formato DBF.
                    if registro[0:1] != b" ":
                        raise ValueError(f"Marcador invalido no registro DBF {indice + 1}")

                    escritor.writerow([
                        converter_valor(
                            registro[campo.inicio:campo.inicio + campo.tamanho],
                            campo.tipo,
                            encoding,
                        )
                        for campo in campos
                    ])
                    exportados += 1

        # Evita CSV incompleto se a conversao falhar no meio do processo.
        os.replace(arquivo_temporario, destino_csv)
        return exportados, excluidos
    finally:
        if arquivo_temporario is not None:
            arquivo_temporario.unlink(missing_ok=True)


def converter_arquivo(
    origem: Path,
    destino: Path,
    encoding: str,
    separador: str,
    colunas_minusculas: bool,
    pasta_temporaria: Path | None,
) -> tuple[int, int]:
    if origem.suffix.casefold() == ".dbf":
        return exportar_dbf(origem, destino, encoding, separador, colunas_minusculas)

    try:
        import datasus_dbc
    except ImportError as erro:
        raise RuntimeError(
            "Dependencia ausente: instale com 'pip install datasus-dbc'"
        ) from erro

    with tempfile.TemporaryDirectory(prefix="datasus_convert_", dir=pasta_temporaria) as pasta:
        dbf_intermediario = Path(pasta) / f"{origem.stem}.dbf"
        datasus_dbc.decompress(str(origem), str(dbf_intermediario))
        if not dbf_intermediario.is_file():
            raise RuntimeError("A descompactacao DBC nao gerou o DBF esperado")
        return exportar_dbf(
            dbf_intermediario, destino, encoding, separador, colunas_minusculas
        )


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Converte arquivos DATASUS DBC/DBF para CSV, um arquivo de cada vez."
    )
    parser.add_argument("--dbc-dir", type=Path, default=RAIZ_PROJETO / "staging/dbc")
    parser.add_argument("--dbf-dir", type=Path, default=RAIZ_PROJETO / "staging/dbf")
    parser.add_argument("--csv-dir", type=Path, default=RAIZ_PROJETO / "staging/csv")
    parser.add_argument(
        "--encoding", default="latin-1",
        help="Codificacao do DBF (padrao: latin-1; alternativa: cp1252)",
    )
    parser.add_argument(
        "--delimiter", default=",", help="Separador do CSV (padrao: virgula)"
    )
    parser.add_argument(
        "--lowercase-columns", action="store_true",
        help="Exporta nomes dos campos em minusculas (sem alterar valores)",
    )
    parser.add_argument(
        "--overwrite", action="store_true",
        help="Recria os CSVs mesmo quando ja estao atualizados",
    )
    parser.add_argument(
        "--temp-dir", type=Path, default=None,
        help="Pasta com espaco para DBFs temporarios (padrao: pasta temporaria do sistema)",
    )
    return parser


def main() -> int:
    parser = criar_parser()
    argumentos = parser.parse_args()

    try:
        codecs.lookup(argumentos.encoding)
    except LookupError:
        parser.error(f"Codificacao desconhecida: {argumentos.encoding}")
    if len(argumentos.delimiter) != 1 or argumentos.delimiter in {'"', "\r", "\n"}:
        parser.error("O separador deve ser um unico caractere valido para CSV")
    if argumentos.temp_dir is not None and not argumentos.temp_dir.is_dir():
        parser.error("--temp-dir precisa apontar para uma pasta existente")

    entradas = selecionar_entradas(argumentos.dbc_dir, argumentos.dbf_dir)
    if not entradas:
        print(
            f"Nenhum arquivo .dbc ou .dbf encontrado em "
            f"{argumentos.dbc_dir} / {argumentos.dbf_dir}", file=sys.stderr
        )
        return 1

    sucessos = erros = ignorados = 0
    linhas_total = 0
    print(f"Encontrados {len(entradas)} arquivos para avaliar. CSV: {argumentos.csv_dir}")

    for origem, relativo in entradas:
        destino = argumentos.csv_dir / relativo.with_suffix(".csv")
        if (not argumentos.overwrite and destino.is_file()
                and destino.stat().st_mtime_ns >= origem.stat().st_mtime_ns):
            print(f"[PULADO] {destino} (ja atualizado)")
            ignorados += 1
            continue
        try:
            linhas, excluidos = converter_arquivo(
                origem, destino, argumentos.encoding, argumentos.delimiter,
                argumentos.lowercase_columns, argumentos.temp_dir
            )
            linhas_total += linhas
            sucessos += 1
            obs = f" ({excluidos} registros DBF excluidos)" if excluidos else ""
            print(f"[OK] {origem.name} -> {destino} | {linhas} linhas{obs}", flush=True)
        except Exception as erro:
            erros += 1
            print(f"[ERRO] {origem}: {erro}", file=sys.stderr, flush=True)

    print(
        f"Resumo: {sucessos} convertido(s), {ignorados} pulado(s), "
        f"{erros} erro(s), {linhas_total} linhas exportadas."
    )
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
