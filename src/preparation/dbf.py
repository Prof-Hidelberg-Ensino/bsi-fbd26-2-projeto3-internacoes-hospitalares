"""Leitura do formato dBASE usado nos arquivos RD e SP do SIH/SUS.

O cabeçalho contém o número de registros e descreve seus campos. Cada registro
tem largura fixa e começa com um byte que indica se foi excluído logicamente.
"""

import struct
from dataclasses import dataclass
from typing import BinaryIO


@dataclass(frozen=True)
class CampoDBF:
    """Nome, tipo e posição de um campo dentro de um registro."""

    nome: str
    tipo: str
    inicio: int
    tamanho: int


def ler_cabecalho_dbf(arquivo: BinaryIO) -> tuple[list[CampoDBF], int, int, int]:
    """Retorna os campos, o total de registros, a posição inicial e a largura em bytes."""
    cabecalho = arquivo.read(32)
    if len(cabecalho) != 32:
        raise ValueError("Cabecalho DBF ausente ou truncado")

    # Esses três números aparecem juntos no cabeçalho em ordem little-endian.
    quantidade, inicio_registros, tamanho_registro = struct.unpack_from("<IHH", cabecalho, 4)
    if inicio_registros < 33 or tamanho_registro < 1:
        raise ValueError("Tamanhos invalidos no cabecalho DBF")

    campos: list[CampoDBF] = []
    posicao = 1  # O primeiro byte do registro é o marcador de exclusão.
    terminador_encontrado = False
    while arquivo.tell() < inicio_registros:
        primeiro_byte = arquivo.read(1)
        if not primeiro_byte:
            raise ValueError("Descritores de campos DBF truncados")
        if primeiro_byte == b"\r":  # O byte 0x0D encerra os descritores.
            terminador_encontrado = True
            break

        descritor = primeiro_byte + arquivo.read(31)
        if len(descritor) != 32:
            raise ValueError("Descritor de campo DBF incompleto")
        nome = descritor[:11].split(b"\x00", 1)[0].decode("latin-1").strip()
        tipo = chr(descritor[11])
        tamanho = descritor[16]
        if not nome or not tamanho:
            raise ValueError("Campo DBF com nome ou comprimento invalido")
        # Esses tipos têm representação textual em DBF e podem ser lidos como texto.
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

    return campos, quantidade, inicio_registros, tamanho_registro


def converter_valor(bruto: bytes, tipo: str, encoding: str) -> str:
    """Retira o preenchimento do campo e mantém os códigos e zeros à esquerda."""
    if tipo == "C":
        bruto = bruto.rstrip(b" \x00")
    else:
        bruto = bruto.strip(b" \x00")
    return bruto.decode(encoding, errors="strict")


def valores_do_registro(registro: bytes, campos: list[CampoDBF], encoding: str) -> list[str]:
    """Extrai os campos selecionados do registro na ordem pedida."""
    return [
        converter_valor(registro[campo.inicio:campo.inicio + campo.tamanho], campo.tipo, encoding)
        for campo in campos
    ]
