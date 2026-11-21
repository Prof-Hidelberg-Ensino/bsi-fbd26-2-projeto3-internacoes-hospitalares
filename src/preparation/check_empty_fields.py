"""Verifica se os valores de uma coluna dos CSVs são numericamente iguais a zero.

A auditoria lê cada arquivo linha por linha e grava um resumo por arquivo.
Células vazias ou ausentes entram na contagem de valores diferentes de zero.
"""

import argparse
import codecs
import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TextIO


TODOS_ZERO = "TODOS ZERO"
VALORES_NAO_ZERO = "VALORES DIFERENTES DE ZERO"
# A ordem das chaves define as colunas do relatório CSV.
RESULTADO_VAZIO = {
    "arquivo": "",
    "coluna": "",
    "total_registros": 0,
    "valores_zero": 0,
    "valores_diferentes_de_zero": 0,
    "percentual_zero": "",
    "somente_zero": "",
    "status": "",
    "exemplos_diferentes_de_zero": "",
    "encoding": "",
    "delimitador": "",
    "erro": "",
}


def detectar_delimitador(amostra: str) -> str:
    """Tenta detectar o separador e usa o mais frequente no cabeçalho como alternativa."""
    delimitadores = ";,\t|"
    try:
        return csv.Sniffer().sniff(amostra, delimiters=delimitadores).delimiter
    except csv.Error:
        linhas = amostra.splitlines()
        primeira_linha = linhas[0] if linhas else ""
        return max(delimitadores, key=primeira_linha.count)


def valor_e_zero(valor: str) -> bool:
    """Reconhece zero em formatos numéricos brasileiros e internacionais."""
    valor = valor.strip().replace("\u00a0", "")
    if not valor:
        return False
    if "," in valor:
        # Quando os dois separadores aparecem, o último representa a parte decimal.
        if valor.rfind(".") > valor.rfind(","):
            valor = valor.replace(",", "")
        else:
            valor = valor.replace(".", "").replace(",", ".")
    try:
        return Decimal(valor) == 0
    except InvalidOperation:
        return False


def analisar_coluna(arquivo: TextIO, coluna: str, quantidade_exemplos: int) -> dict:
    """Calcula as métricas de uma coluna em um CSV aberto na codificação escolhida."""
    amostra = arquivo.read(8192)
    if not amostra.strip():
        return {"status": "ARQUIVO VAZIO"}

    arquivo.seek(0)
    delimitador = detectar_delimitador(amostra)
    leitor = csv.reader(arquivo, delimiter=delimitador)
    cabecalho = next(leitor, None)
    if cabecalho is None:
        return {"delimitador": delimitador, "status": "ARQUIVO VAZIO"}

    nomes = [item.strip().lstrip("\ufeff").strip().casefold() for item in cabecalho]
    chave = coluna.strip().casefold()
    if chave not in nomes:
        return {
            "delimitador": delimitador,
            "status": "COLUNA NÃO ENCONTRADA",
            "erro": f"A coluna '{coluna}' não existe no cabeçalho.",
        }

    indice_coluna = nomes.index(chave)
    exemplos = []
    total = zeros = 0
    for numero_registro, linha in enumerate(leitor, start=2):
        if not linha:
            continue
        total += 1
        valor = linha[indice_coluna] if indice_coluna < len(linha) else ""
        if valor_e_zero(valor):
            zeros += 1
        elif len(exemplos) < quantidade_exemplos:
            exemplos.append(f"registro {numero_registro}: {valor!r}")

    if not total:
        return {"delimitador": delimitador, "status": "SEM REGISTROS"}

    return {
        "delimitador": delimitador,
        "total_registros": total,
        "valores_zero": zeros,
        "valores_diferentes_de_zero": total - zeros,
        "percentual_zero": round(zeros / total * 100, 2),
        "somente_zero": "SIM" if total == zeros else "NÃO",
        "status": TODOS_ZERO if total == zeros else VALORES_NAO_ZERO,
        "exemplos_diferentes_de_zero": " | ".join(exemplos),
    }


def analisar_arquivo(caminho: Path, coluna: str, encoding: str, quantidade_exemplos: int) -> dict:
    """Tenta as codificações previstas e registra o estado da leitura no relatório."""
    codificacoes = ("utf-8-sig", "cp1252", "latin-1") if encoding.lower() == "auto" else (encoding,)
    resultado = {**RESULTADO_VAZIO, "arquivo": str(caminho), "coluna": coluna}
    ultimo_erro = None
    for codificacao in codificacoes:
        resultado["encoding"] = codificacao
        try:
            with caminho.open(encoding=codificacao, newline="") as arquivo:
                return resultado | analisar_coluna(arquivo, coluna, quantidade_exemplos)
        except UnicodeDecodeError as erro:
            # Reinicia a leitura se um byte inválido aparecer em qualquer parte do arquivo.
            ultimo_erro = erro
        except (OSError, csv.Error) as erro:
            return resultado | {"status": "ERRO", "erro": str(erro)}

    return resultado | {"status": "ERRO DE CODIFICAÇÃO", "encoding": encoding, "erro": str(ultimo_erro)}


def salvar_relatorio(resultados: list[dict], caminho_saida: Path) -> None:
    """Grava o relatório consolidado em CSV UTF-8 com BOM e separador ponto e vírgula."""
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    with caminho_saida.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=RESULTADO_VAZIO.keys(), delimiter=";")
        escritor.writeheader()
        escritor.writerows(resultados)


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pasta", nargs="?", type=Path, default=Path("staging/csv"), help="Pasta contendo os CSVs")
    parser.add_argument("--coluna", default="UTI_MES_TO", help="Nome da coluna que será verificada")
    parser.add_argument("--saida", type=Path, default=Path("relatorio_zeros.csv"), help="Caminho do relatório CSV")
    parser.add_argument("--encoding", default="auto", help="Codificação dos arquivos ou auto para tentar detectá-la")
    parser.add_argument("--exemplos", type=int, default=5, help="Máximo de exemplos de valores diferentes de zero")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Audita os CSVs da pasta e sinaliza falha se algum arquivo não contiver só zeros."""
    parser = criar_parser()
    args = parser.parse_args(argv)
    if args.exemplos < 0:
        parser.error("--exemplos não pode ser negativo.")
    if args.encoding.lower() != "auto":
        try:
            codecs.lookup(args.encoding)
        except LookupError:
            parser.error(f"Codificação desconhecida: {args.encoding}")
    if not args.pasta.exists():
        parser.error(f"A pasta não existe: {args.pasta}")
    if not args.pasta.is_dir():
        parser.error(f"O caminho informado não é uma pasta: {args.pasta}")

    saida = args.saida.resolve()
    arquivos = sorted(
        arquivo for arquivo in args.pasta.iterdir()
        if arquivo.is_file() and arquivo.suffix.lower() == ".csv" and arquivo.resolve() != saida
    )
    if not arquivos:
        print(f"Nenhum arquivo CSV encontrado em: {args.pasta}")
        return 1

    linha = "=" * 65
    print(f"{linha}\nVERIFICAÇÃO DE VALORES ZERO\n{linha}")
    print(f"Pasta: {args.pasta.resolve()}\nColuna: {args.coluna}\nArquivos encontrados: {len(arquivos)}\n")

    resultados = []
    for arquivo in arquivos:
        resultado = analisar_arquivo(arquivo, args.coluna, args.encoding, args.exemplos)
        resultados.append(resultado)
        status = resultado["status"]
        if status == TODOS_ZERO:
            print(f"[OK] {arquivo.name}: {resultado['valores_zero']}/{resultado['total_registros']} valores iguais a zero.")
        elif status == VALORES_NAO_ZERO:
            print(f"[FALHA] {arquivo.name}: {resultado['valores_diferentes_de_zero']} valores diferentes de zero.")
            print(f"       Exemplos: {resultado['exemplos_diferentes_de_zero']}")
        else:
            print(f"[ERRO] {arquivo.name}: {status} - {resultado['erro']}")

    salvar_relatorio(resultados, args.saida)
    contagem = Counter(resultado["status"] for resultado in resultados)
    total_ok = contagem[TODOS_ZERO]
    total_falhas = contagem[VALORES_NAO_ZERO]
    total_erros = len(resultados) - total_ok - total_falhas
    print(f"\n{linha}\nRESUMO DA VERIFICAÇÃO\n{linha}")
    print(f"Total de arquivos: {len(resultados)}")
    print(f"Todos os valores são zero: {total_ok}")
    print(f"Possuem valores diferentes de zero: {total_falhas}")
    print(f"Arquivos com erros ou sem registros: {total_erros}")
    print(f"\nRelatório gerado em: {saida}")
    return int(total_ok != len(resultados))


if __name__ == "__main__":
    raise SystemExit(main())
