# python ./src/check_empty_fields.py --coluna VAL_UTI


import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path


def detectar_delimitador(amostra):
    """Detecta o delimitador utilizado no CSV."""
    try:
        return csv.Sniffer().sniff(
            amostra,
            delimiters=";,\t|"
        ).delimiter
    except csv.Error:
        primeira_linha = amostra.splitlines()[0] if amostra.splitlines() else ""
        delimitadores = [";", ",", "\t", "|"]

        melhor = max(delimitadores, key=primeira_linha.count)

        return melhor if primeira_linha.count(melhor) > 0 else ";"


def valor_e_zero(valor):
    """Verifica se um valor representa numericamente zero."""

    valor = valor.strip().replace("\u00a0", "")

    if not valor:
        return False

    # Trata formatos numéricos brasileiros e internacionais.
    if "," in valor and "." in valor:
        if valor.rfind(",") > valor.rfind("."):
            valor = valor.replace(".", "").replace(",", ".")
        else:
            valor = valor.replace(",", "")
    elif "," in valor:
        valor = valor.replace(",", ".")

    try:
        return Decimal(valor) == 0
    except InvalidOperation:
        return False


def analisar_arquivo(caminho, coluna, encoding, quantidade_exemplos):
    """Analisa um CSV e verifica se todos os valores da coluna são zero."""

    codificacoes = (
        ["utf-8-sig", "cp1252", "latin-1"]
        if encoding.lower() == "auto"
        else [encoding]
    )

    ultimo_erro = None

    for codificacao in codificacoes:
        try:
            with caminho.open(
                "r",
                encoding=codificacao,
                newline=""
            ) as arquivo:

                amostra = arquivo.read(8192)

                resultado = {
                    "arquivo": str(caminho),
                    "coluna": coluna,
                    "total_registros": 0,
                    "valores_zero": 0,
                    "valores_diferentes_de_zero": 0,
                    "percentual_zero": "",
                    "somente_zero": "",
                    "status": "",
                    "exemplos_diferentes_de_zero": "",
                    "encoding": codificacao,
                    "delimitador": "",
                    "erro": ""
                }

                if not amostra.strip():
                    resultado["status"] = "ARQUIVO VAZIO"
                    return resultado

                arquivo.seek(0)

                delimitador = detectar_delimitador(amostra)
                resultado["delimitador"] = delimitador

                leitor = csv.reader(
                    arquivo,
                    delimiter=delimitador
                )

                cabecalho = next(leitor, None)

                if cabecalho is None:
                    resultado["status"] = "ARQUIVO VAZIO"
                    return resultado

                cabecalho = [
                    item.strip().lstrip("\ufeff").strip()
                    for item in cabecalho
                ]

                indice_coluna = next(
                    (
                        i for i, nome in enumerate(cabecalho)
                        if nome.casefold() == coluna.strip().casefold()
                    ),
                    None
                )

                if indice_coluna is None:
                    resultado["status"] = "COLUNA NÃO ENCONTRADA"
                    resultado["erro"] = (
                        f"A coluna '{coluna}' não existe no cabeçalho."
                    )
                    return resultado

                exemplos = []

                for numero_registro, linha in enumerate(leitor, start=2):

                    if not linha:
                        continue

                    resultado["total_registros"] += 1

                    valor = (
                        linha[indice_coluna]
                        if indice_coluna < len(linha)
                        else ""
                    )

                    if valor_e_zero(valor):
                        resultado["valores_zero"] += 1

                    else:
                        resultado["valores_diferentes_de_zero"] += 1

                        if len(exemplos) < quantidade_exemplos:
                            exemplos.append(
                                f"registro {numero_registro}: {valor!r}"
                            )

                total = resultado["total_registros"]
                zeros = resultado["valores_zero"]
                diferentes = resultado["valores_diferentes_de_zero"]

                if total == 0:
                    resultado["status"] = "SEM REGISTROS"

                elif diferentes == 0:
                    resultado["status"] = "TODOS ZERO"
                    resultado["somente_zero"] = "SIM"

                else:
                    resultado["status"] = "VALORES DIFERENTES DE ZERO"
                    resultado["somente_zero"] = "NÃO"

                if total > 0:
                    resultado["percentual_zero"] = round(
                        (zeros / total) * 100,
                        2
                    )

                resultado["exemplos_diferentes_de_zero"] = " | ".join(
                    exemplos
                )

                return resultado

        except UnicodeDecodeError as erro:
            ultimo_erro = erro
            continue

        except (OSError, csv.Error) as erro:
            resultado = {
                "arquivo": str(caminho),
                "coluna": coluna,
                "total_registros": 0,
                "valores_zero": 0,
                "valores_diferentes_de_zero": 0,
                "percentual_zero": "",
                "somente_zero": "",
                "status": "ERRO",
                "exemplos_diferentes_de_zero": "",
                "encoding": codificacao,
                "delimitador": "",
                "erro": str(erro)
            }
            return resultado

    return {
        "arquivo": str(caminho),
        "coluna": coluna,
        "total_registros": 0,
        "valores_zero": 0,
        "valores_diferentes_de_zero": 0,
        "percentual_zero": "",
        "somente_zero": "",
        "status": "ERRO DE CODIFICAÇÃO",
        "exemplos_diferentes_de_zero": "",
        "encoding": encoding,
        "delimitador": "",
        "erro": str(ultimo_erro)
    }


def salvar_relatorio(resultados, caminho_saida):
    """Salva os resultados em um CSV consolidado."""

    caminho_saida.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    campos = [
        "arquivo",
        "coluna",
        "total_registros",
        "valores_zero",
        "valores_diferentes_de_zero",
        "percentual_zero",
        "somente_zero",
        "status",
        "exemplos_diferentes_de_zero",
        "encoding",
        "delimitador",
        "erro"
    ]

    with caminho_saida.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=campos,
            delimiter=";"
        )

        escritor.writeheader()
        escritor.writerows(resultados)


def criar_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Valida se uma coluna possui apenas valores iguais a zero "
            "em vários arquivos CSV."
        )
    )

    parser.add_argument(
        "pasta",
        nargs="?",
        type=Path,
        default=Path("staging/csv"),
        help="Pasta contendo os arquivos CSV."
    )

    parser.add_argument(
        "--coluna",
        default="UTI_MES_IN",
        help="Nome da coluna que será verificada."
    )

    parser.add_argument(
        "--saida",
        type=Path,
        default=Path("relatorio_zeros.csv"),
        help="Caminho do relatório CSV de saída."
    )

    parser.add_argument(
        "--encoding",
        default="auto",
        help="Codificação dos arquivos ou auto para detecção automática."
    )

    parser.add_argument(
        "--exemplos",
        type=int,
        default=5,
        help="Quantidade máxima de exemplos de valores diferentes de zero."
    )

    return parser


def main():
    parser = criar_parser()
    args = parser.parse_args()

    if args.exemplos < 0:
        parser.error("--exemplos não pode ser negativo.")

    if not args.pasta.exists():
        parser.error(f"A pasta não existe: {args.pasta}")

    if not args.pasta.is_dir():
        parser.error(f"O caminho informado não é uma pasta: {args.pasta}")

    arquivos = sorted(
        arquivo
        for arquivo in args.pasta.iterdir()
        if arquivo.is_file()
        and arquivo.suffix.lower() == ".csv"
        and arquivo.resolve() != args.saida.resolve()
    )

    if not arquivos:
        print(f"Nenhum arquivo CSV encontrado em: {args.pasta}")
        return 1

    print("=" * 65)
    print("VERIFICAÇÃO DE VALORES ZERO")
    print("=" * 65)

    print(f"Pasta: {args.pasta.resolve()}")
    print(f"Coluna: {args.coluna}")
    print(f"Arquivos encontrados: {len(arquivos)}")
    print()

    resultados = []

    for arquivo in arquivos:

        resultado = analisar_arquivo(
            arquivo,
            args.coluna,
            args.encoding,
            args.exemplos
        )

        resultados.append(resultado)

        status = resultado["status"]

        if status == "TODOS ZERO":

            print(
                f"[OK] {arquivo.name}: "
                f"{resultado['valores_zero']}/"
                f"{resultado['total_registros']} valores iguais a zero."
            )

        elif status == "VALORES DIFERENTES DE ZERO":

            print(
                f"[FALHA] {arquivo.name}: "
                f"{resultado['valores_diferentes_de_zero']} "
                "valores diferentes de zero."
            )

            print(
                f"       Exemplos: "
                f"{resultado['exemplos_diferentes_de_zero']}"
            )

        else:

            print(
                f"[ERRO] {arquivo.name}: "
                f"{status} - {resultado['erro']}"
            )

    salvar_relatorio(
        resultados,
        args.saida
    )

    total_ok = sum(
        1 for r in resultados
        if r["status"] == "TODOS ZERO"
    )

    total_falhas = sum(
        1 for r in resultados
        if r["status"] == "VALORES DIFERENTES DE ZERO"
    )

    total_erros = len(resultados) - total_ok - total_falhas

    print()
    print("=" * 65)
    print("RESUMO DA VERIFICAÇÃO")
    print("=" * 65)

    print(f"Total de arquivos: {len(resultados)}")
    print(f"Todos os valores são zero: {total_ok}")
    print(f"Possuem valores diferentes de zero: {total_falhas}")
    print(f"Arquivos com erros ou sem registros: {total_erros}")

    print()
    print(f"Relatório gerado em: {args.saida.resolve()}")

    return 0 if total_ok == len(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
