"""Interface gráfica para as operações do projeto SIH/SUS."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from tkinter import filedialog, messagebox, ttk
from tkinter.font import nametofont

import check_empty_fields
import convert
import decompress
import download
import load_ref_municipio
import load_sihsus
import load_staging


SRC = Path(__file__).resolve().parent
RAIZ = SRC.parent


@dataclass(frozen=True)
class Campo:
    argumento: str
    rotulo: str
    tipo: str = "texto"
    dica: str = ""
    obrigatorio: bool = False

    @property
    def destino(self) -> str:
        return self.argumento.removeprefix("--").replace("-", "_")


@dataclass(frozen=True)
class Operacao:
    script: str
    titulo: str
    descricao: str
    parser: argparse.ArgumentParser
    campos: tuple[Campo, ...]

    def padrao(self, campo: Campo) -> str | bool:
        valor = self.parser.get_default(campo.destino)
        if campo.tipo == "checkbox":
            return bool(valor)
        if isinstance(valor, Path) and valor.is_relative_to(RAIZ):
            valor = valor.relative_to(RAIZ)
        return "" if valor is None else str(valor)


MYSQL = (
    Campo("--host", "Servidor MySQL"),
    Campo("--port", "Porta"),
    Campo("--user", "Usuário MySQL (obrigatório)", obrigatorio=True),
    Campo("senha", "Senha do MySQL", "senha", "Em branco, usa MYSQL_PASSWORD se definida."),
)
OPERACOES = (
    Operacao(
        "download.py", "Baixar do DATASUS",
        "Baixe os DBCs do recorte selecionado e registre os arquivos no manifesto.",
        download.criar_parser(),
        (
            Campo("--types", "Tipos de arquivo", dica="RD ou SP, separados por vírgula."),
            Campo("--ufs", "Estados (UFs)", dica="Siglas separadas por vírgula."),
            Campo("--years", "Anos", dica="Use 2 ou 4 dígitos, como em 25,2026."),
            Campo("--months", "Meses", dica="De 01 a 12, separados por vírgula."),
            Campo("--dbc-dir", "Destino dos DBCs", "pasta"),
            Campo("--manifest", "Manifesto de download", "saida_csv"),
            Campo("--ftp-host", "Servidor FTP"),
            Campo("--ftp-path", "Pasta no FTP"),
        ),
    ),
    Operacao(
        "decompress.py", "Descompactar DBC",
        "Gere os arquivos DBF a partir dos DBCs baixados.",
        decompress.criar_parser(),
        (
            Campo("--dbc-dir", "Pasta dos DBCs", "pasta"),
            Campo("--dbf-dir", "Destino dos DBFs", "pasta"),
        ),
    ),
    Operacao(
        "convert.py", "Converter para CSV",
        "Exporte os dados dos DBCs ou DBFs para arquivos CSV.",
        convert.criar_parser(),
        (
            Campo("--dbc-dir", "Pasta dos DBCs", "pasta"),
            Campo("--dbf-dir", "Pasta dos DBFs", "pasta"),
            Campo("--csv-dir", "Destino dos CSVs", "pasta"),
            Campo("--temp-dir", "Pasta temporária", "pasta", "Em branco, usa a pasta temporária do sistema."),
            Campo("--encoding", "Codificação dos DBFs"),
            Campo("--delimiter", "Separador do CSV", dica="Um caractere, por exemplo vírgula ou ponto e vírgula."),
            Campo("--lowercase-columns", "Cabeçalhos em minúsculas", "checkbox"),
            Campo("--overwrite", "Recriar CSVs já atualizados", "checkbox"),
        ),
    ),
    Operacao(
        "check_empty_fields.py", "Auditar coluna dos CSVs",
        "Verifique se os valores de uma coluna são iguais a zero e gere um relatório.",
        check_empty_fields.criar_parser(),
        (
            Campo("pasta", "Pasta dos CSVs", "pasta"),
            Campo("--coluna", "Coluna a verificar"),
            Campo("--saida", "Relatório de saída", "saida_csv"),
            Campo("--encoding", "Codificação dos CSVs", dica="Use auto para detectar a codificação."),
            Campo("--exemplos", "Máximo de exemplos"),
        ),
    ),
    Operacao(
        "load_staging.py", "Carregar staging",
        "Importe os CSVs de internações para o esquema sihsus_staging.",
        load_staging.criar_parser(),
        MYSQL + (
            Campo("--csv-dir", "Pasta dos CSVs", "pasta"),
            Campo("--delimiter", "Separador do CSV"),
        ),
    ),
    Operacao(
        "load_sihsus.py", "Carregar SIH/SUS",
        "Carregue o esquema relacional sihsus a partir do staging e dos catálogos.",
        load_sihsus.criar_parser(),
        MYSQL + (
            Campo("--dbf-dir", "Pasta dos catálogos TAB_SIH", "pasta"),
            Campo("--batch-size", "Linhas por transação"),
        ),
    ),
    Operacao(
        "load_ref_municipio.py", "Atualizar municípios",
        "Carregue o CSV de referência na tabela sihsus.ref_municipio.",
        load_ref_municipio.criar_parser(),
        MYSQL + (Campo("--csv", "CSV de referência municipal", "entrada_csv"),),
    ),
)


def preparar_execucao(
    operacao: Operacao, valores: dict[str, str | bool],
) -> tuple[list[str], dict[str, str]]:
    python = Path(sys.executable)
    if python.name.casefold() == "pythonw.exe":
        python = python.with_name("python.exe")
    comando = [str(python), "-u", str(SRC / operacao.script)]
    ambiente = dict(os.environ, PYTHONIOENCODING="utf-8")
    posicionais = []
    for campo in operacao.campos:
        valor = valores[campo.argumento]
        if campo.tipo == "senha":
            ambiente["MYSQL_PASSWORD"] = str(valor) or ambiente.get("MYSQL_PASSWORD", "")
        elif campo.tipo == "checkbox":
            if valor:
                comando.append(campo.argumento)
        elif valor == "":
            if campo.obrigatorio:
                raise ValueError("Preencha o usuário do MySQL.")
        elif campo.argumento.startswith("--"):
            comando.append(f"{campo.argumento}={valor}")
        else:
            posicionais.append(str(valor))
    if posicionais:
        comando.extend(["--", *posicionais])
    return comando, ambiente


def ler_saida(processo: subprocess.Popen[str], eventos: Queue[str | int]) -> None:
    try:
        with processo.stdout as saida:
            for linha in saida:
                eventos.put(linha)
    except OSError as erro:
        eventos.put(f"[ERRO] Falha ao ler a saída do processo. {erro}\n")
    eventos.put(processo.wait())


class Aplicativo:
    def __init__(self, janela: tk.Tk):
        self.janela = janela
        self.processo: subprocess.Popen[str] | None = None
        self.eventos: Queue[str | int] = Queue()
        self.interrompido = False
        self.operacao = OPERACOES[0]
        self.valores = {
            operacao.script: {
                campo.argumento: (tk.BooleanVar if campo.tipo == "checkbox" else tk.StringVar)(
                    janela, value=operacao.padrao(campo),
                )
                for campo in operacao.campos
            }
            for operacao in OPERACOES
        }

        janela.title("SIH/SUS · Internações hospitalares")
        janela.geometry("1050x730")
        janela.minsize(870, 660)
        janela.protocol("WM_DELETE_WINDOW", self.fechar)
        janela.configure(background="#eef3f6")
        janela.columnconfigure(0, weight=1)
        janela.rowconfigure(1, weight=1)
        self.configurar_estilos()
        ttk.Label(janela, text="SIH/SUS · Internações hospitalares", style="Cabecalho.TLabel").grid(
            row=0, column=0, sticky="ew",
        )

        corpo = ttk.Frame(janela, padding=16)
        corpo.grid(row=1, column=0, sticky="nsew")
        corpo.columnconfigure(1, weight=1)
        corpo.rowconfigure(0, weight=1)
        menu = ttk.Frame(corpo, style="Painel.TFrame", padding=12)
        menu.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        ttk.Label(menu, text="Operações", style="Secao.TLabel").pack(anchor="w", padx=8, pady=(3, 12))
        self.botoes_menu = {}
        for operacao in OPERACOES:
            botao = ttk.Button(
                menu, text=operacao.titulo, style="Menu.TButton",
                command=lambda selecionada=operacao: self.selecionar(selecionada),
            )
            botao.pack(fill="x", pady=2)
            self.botoes_menu[operacao.script] = botao

        conteudo = ttk.Frame(corpo, style="Painel.TFrame", padding=(20, 16))
        conteudo.grid(row=0, column=1, sticky="nsew")
        conteudo.columnconfigure(0, weight=1)
        conteudo.rowconfigure(5, weight=1)
        self.titulo = ttk.Label(conteudo, style="Titulo.TLabel")
        self.titulo.grid(row=0, column=0, sticky="w")
        self.descricao = ttk.Label(conteudo, style="Dica.TLabel", wraplength=555)
        self.descricao.grid(row=1, column=0, sticky="w", pady=(3, 12))
        self.formulario = ttk.Frame(conteudo, style="Painel.TFrame")
        self.formulario.grid(row=2, column=0, sticky="ew")
        self.formulario.columnconfigure((0, 1), weight=1, uniform="campos")

        acoes = ttk.Frame(conteudo, style="Painel.TFrame")
        acoes.grid(row=3, column=0, sticky="ew", pady=(8, 16))
        ttk.Button(acoes, text="Restaurar padrões", command=self.restaurar).pack(side="left")
        self.executar = ttk.Button(acoes, text="Executar", style="Executar.TButton", command=self.iniciar)
        self.executar.pack(side="right")
        self.parar = ttk.Button(acoes, text="Interromper", command=self.interromper, state="disabled")
        self.parar.pack(side="right", padx=(0, 8))

        rodape = ttk.Frame(conteudo, style="Painel.TFrame")
        rodape.grid(row=4, column=0, sticky="ew", pady=(0, 6))
        ttk.Label(rodape, text="Saída da execução", style="Secao.TLabel").pack(side="left")
        self.status = ttk.Label(rodape, text="Pronto", style="Dica.TLabel")
        self.status.pack(side="right")
        console = ttk.Frame(conteudo, style="Painel.TFrame")
        console.grid(row=5, column=0, sticky="nsew")
        console.columnconfigure(0, weight=1)
        console.rowconfigure(0, weight=1)
        self.saida = tk.Text(
            console, height=6, width=1, wrap="word", font="TkFixedFont", padx=10, pady=8,
            background="#edf3f6", foreground="#15283a", relief="flat", state="disabled",
        )
        self.saida.grid(row=0, column=0, sticky="nsew")
        barra = ttk.Scrollbar(console, orient="vertical", command=self.saida.yview)
        barra.grid(row=0, column=1, sticky="ns")
        self.saida.configure(yscrollcommand=barra.set)
        self.selecionar(self.operacao)

    def configurar_estilos(self) -> None:
        estilo = ttk.Style(self.janela)
        estilo.theme_use("clam")
        fonte = nametofont("TkDefaultFont", root=self.janela).actual("family")
        estilo.configure("TFrame", background="#eef3f6")
        estilo.configure("Painel.TFrame", background="white")
        estilo.configure("TLabel", background="white", foreground="#15283a", font="TkDefaultFont")
        estilo.configure("Cabecalho.TLabel", background="#15283a", foreground="white",
                         font=(fonte, 18, "bold"), padding=(22, 14))
        estilo.configure("Titulo.TLabel", font=(fonte, 17, "bold"))
        estilo.configure("Secao.TLabel", font=(fonte, 10, "bold"))
        estilo.configure("Dica.TLabel", foreground="#4e6270")
        estilo.configure("TButton", padding=(9, 5))
        estilo.configure("Menu.TButton", anchor="w", padding=(8, 8), background="white",
                         foreground="#15283a", borderwidth=0)
        estilo.map("Menu.TButton", background=[("active", "#edf3f6")])
        estilo.configure("Selecionado.Menu.TButton", background="#dbeeea", foreground="#124d49")
        estilo.map("Selecionado.Menu.TButton", background=[("active", "#ceebe4")])
        estilo.configure("Executar.TButton", background="#16645e", foreground="white")
        estilo.map("Executar.TButton", background=[("disabled", "#e3e9eb"), ("active", "#104e49")],
                   foreground=[("disabled", "#4e6270")])
        estilo.configure("TCheckbutton", background="white", foreground="#15283a")

    def selecionar(self, operacao: Operacao) -> None:
        self.operacao = operacao
        self.titulo.configure(text=operacao.titulo)
        self.descricao.configure(text=operacao.descricao)
        for script, botao in self.botoes_menu.items():
            botao.configure(style="Selecionado.Menu.TButton" if script == operacao.script else "Menu.TButton")
        for widget in self.formulario.winfo_children():
            widget.destroy()
        for indice, campo in enumerate(operacao.campos):
            painel = ttk.Frame(self.formulario, style="Painel.TFrame")
            painel.grid(row=indice // 2, column=indice % 2, sticky="new", padx=(0, 10), pady=(0, 8))
            painel.columnconfigure(0, weight=1)
            variavel = self.valores[operacao.script][campo.argumento]
            if campo.tipo == "checkbox":
                ttk.Checkbutton(painel, text=campo.rotulo, variable=variavel).grid(sticky="w")
                continue
            rotulo = ttk.Label(painel, text=campo.rotulo)
            rotulo.grid(row=0, column=0, sticky="w", pady=(0, 2))
            entrada = ttk.Entry(painel, textvariable=variavel, width=1, show="•" if campo.tipo == "senha" else "")
            entrada.grid(row=1, column=0, sticky="ew", ipady=3)
            rotulo.bind("<Button-1>", lambda evento, widget=entrada: widget.focus_set())
            if campo.tipo in {"pasta", "entrada_csv", "saida_csv"}:
                ttk.Button(
                    painel, text="Procurar…",
                    command=lambda tipo=campo.tipo, var=variavel: self.procurar(tipo, var),
                ).grid(row=1, column=1, padx=(5, 0), sticky="ns")
            if campo.dica:
                ttk.Label(painel, text=campo.dica, style="Dica.TLabel", wraplength=246).grid(
                    row=2, column=0, columnspan=2, sticky="w", pady=(2, 0),
                )

    def restaurar(self) -> None:
        for campo in self.operacao.campos:
            self.valores[self.operacao.script][campo.argumento].set(self.operacao.padrao(campo))

    def procurar(self, tipo: str, variavel: tk.StringVar) -> None:
        caminho = RAIZ / Path(variavel.get())
        pasta = caminho if tipo == "pasta" else caminho.parent
        opcoes = dict(parent=self.janela, initialdir=pasta if pasta.is_dir() else RAIZ)
        if tipo == "pasta":
            escolhido = filedialog.askdirectory(**opcoes)
        else:
            opcoes.update(filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*")])
            if tipo == "saida_csv":
                escolhido = filedialog.asksaveasfilename(**opcoes, initialfile=caminho.name, defaultextension=".csv")
            else:
                escolhido = filedialog.askopenfilename(**opcoes)
        if escolhido:
            variavel.set(escolhido)

    def iniciar(self) -> None:
        valores = {chave: var.get() for chave, var in self.valores[self.operacao.script].items()}
        try:
            comando, ambiente = preparar_execucao(self.operacao, valores)
            self.processo = subprocess.Popen(
                comando, cwd=RAIZ, env=ambiente, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                encoding="utf-8", errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except (OSError, ValueError) as erro:
            messagebox.showerror("Não foi possível executar", str(erro), parent=self.janela)
            return
        self.interrompido = False
        self.executar.state(["disabled"])
        self.parar.state(["!disabled"])
        self.status.configure(text="Em execução")
        self.escrever(self.operacao.titulo + "\n\n", limpar=True)
        Thread(target=ler_saida, args=(self.processo, self.eventos), daemon=True).start()
        self.janela.after(75, self.atualizar_saida)

    def escrever(self, texto: str, *, limpar: bool = False) -> None:
        self.saida.configure(state="normal")
        if limpar:
            self.saida.delete("1.0", "end")
        seguir = limpar or self.saida.yview()[1] >= 0.999
        self.saida.insert("end", texto)
        if seguir:
            self.saida.see("end")
        self.saida.configure(state="disabled")

    def atualizar_saida(self) -> None:
        linhas = []
        retorno = None
        for _ in range(200):
            try:
                evento = self.eventos.get_nowait()
            except Empty:
                break
            if isinstance(evento, int):
                retorno = evento
                break
            linhas.append(evento)
        if linhas:
            self.escrever("".join(linhas))
        if retorno is None:
            self.janela.after(75, self.atualizar_saida)
            return
        self.processo = None
        self.executar.state(["!disabled"])
        self.parar.state(["disabled"])
        if self.interrompido:
            estado = "Interrompido"
        elif retorno == 0:
            estado = "Concluído"
        else:
            estado = f"Finalizado com código {retorno}"
        self.status.configure(text=estado)
        self.escrever(f"\n{estado}.\n")

    def interromper(self) -> None:
        if self.processo is None or self.processo.poll() is not None:
            return
        self.processo.terminate()
        self.interrompido = True
        self.parar.state(["disabled"])
        self.status.configure(text="Interrompendo…")

    def fechar(self) -> None:
        if self.processo is not None and self.processo.poll() is None:
            if not messagebox.askyesno("Execução em andamento", "Interromper a operação e fechar a janela?",
                                       parent=self.janela):
                return
            self.interromper()
        self.janela.destroy()


def main() -> None:
    janela = tk.Tk()
    Aplicativo(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
