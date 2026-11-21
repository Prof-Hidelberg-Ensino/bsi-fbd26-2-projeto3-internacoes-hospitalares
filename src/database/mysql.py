"""Conexão e operações SQL usadas pelas cargas e pela análise do SIH/SUS.

As cargas definem os nomes das tabelas e das colunas no código. Os valores dos
arquivos entram no SQL somente pelos parâmetros do conector.
"""

from __future__ import annotations

import argparse
import getpass
import os


TAMANHO_LOTE = 1000


def adicionar_argumentos_mysql(parser: argparse.ArgumentParser) -> None:
    """Adiciona as opções de conexão dos comandos de carga."""
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3333, help="Porta do MySQL (padrão: 3333)")
    parser.add_argument("--user", required=True, help="Usuário do MySQL")


def conectar_mysql(args: argparse.Namespace, banco: str = "sihsus"):
    """Abre a conexão em UTF-8 e pede a senha se MYSQL_PASSWORD estiver ausente."""
    import mysql.connector

    senha = os.getenv("MYSQL_PASSWORD")
    if senha is None:
        senha = getpass.getpass("Senha do MySQL: ")
    return mysql.connector.connect(
        host=args.host,
        port=args.port,
        user=args.user,
        password=senha,
        database=banco,
        charset="utf8mb4",
        sql_mode="STRICT_ALL_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE",
        connection_timeout=10,
    )


def sql_inserir(tabela: str, colunas: tuple[str, ...]) -> str:
    """Monta um INSERT parametrizado para os nomes fixos do esquema do projeto."""
    campos = ", ".join(f"`{coluna.lower()}`" for coluna in colunas)
    marcadores = ", ".join(["%s"] * len(colunas))
    return f"INSERT INTO `{tabela}` ({campos}) VALUES ({marcadores})"


def inserir_lotes(cursor, sql: str, dados: list[tuple]) -> None:
    """Envia os registros em lotes para limitar o tamanho de cada INSERT."""
    for inicio in range(0, len(dados), TAMANHO_LOTE):
        cursor.executemany(sql, dados[inicio:inicio + TAMANHO_LOTE])
