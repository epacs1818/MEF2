"""Execucao do programa de calculo da chapa e leitura do `Output.ogl`.

Funcoes puras (sem Streamlit): chamar `04_Chapa/MEFBidimensional.py` num
subprocesso e interpretar o ficheiro de pos-processamento que ele escreve.

O programa de calculo le `Input_Q4_160.txt` e escreve `Output.ogl` no
directorio de trabalho, por isso e corrido com `cwd` igual a pasta 04_Chapa.
"""

from __future__ import annotations

import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

CAMPOS = ("sig_x", "sig_y", "tal_xy", "eps_x", "eps_y", "gama_xy")

ROTULOS = {
    "sig_x": "σx",
    "sig_y": "σy",
    "tal_xy": "τxy",
    "eps_x": "εx",
    "eps_y": "εy",
    "gama_xy": "γxy",
}


@dataclass
class Ogl:
    """Conteudo do `Output.ogl` ja interpretado."""

    n_nos: int
    n_elems: int
    coords: list[tuple[float, float]]
    desl_x: list[float]
    desl_y: list[float]
    eps_x: list[float]
    eps_y: list[float]
    gama_xy: list[float]
    sig_x: list[float]
    sig_y: list[float]
    tal_xy: list[float]
    elementos: list[tuple[int, int, list[int]]] = field(default_factory=list)


@dataclass
class Execucao:
    """Resultado de uma chamada ao programa de calculo."""

    returncode: int
    stdout: str
    stderr: str
    segundos: float
    ogl: Ogl | None


def ler_ogl(texto: str) -> Ogl:
    """Interpreta o texto do `Output.ogl`."""
    linhas = texto.splitlines()

    inicio_nos = linhas.index("n.nos n.elem n.listas") + 2
    n_nos, n_elems = (int(valor) for valor in linhas[inicio_nos].split()[:2])

    def coluna(cabecalho: str, indice: int) -> list[float]:
        inicio = linhas.index(cabecalho) + 1
        while linhas[inicio].lstrip().startswith("#"):
            inicio += 1
        return [float(linhas[inicio + k].split()[indice]) for k in range(n_nos)]

    inicio_elementos = next(i for i, linha in enumerate(linhas) if linha.startswith("tpelem"))
    elementos = []
    for k in range(n_elems):
        campos = [int(valor) for valor in linhas[inicio_elementos + 2 + k].split()]
        elementos.append((campos[0], campos[1], campos[2:]))

    coordenadas = coluna("coordx coordy coordz deslx delsy deslz", 0)
    ordenadas = coluna("coordx coordy coordz deslx delsy deslz", 1)

    return Ogl(
        n_nos=n_nos,
        n_elems=n_elems,
        coords=list(zip(coordenadas, ordenadas)),
        desl_x=coluna("desl_x", 3),
        desl_y=coluna("desl_y", 3),
        eps_x=coluna("eps_x", 3),
        eps_y=coluna("eps_y", 3),
        gama_xy=coluna("gama_xy", 3),
        sig_x=coluna("sig_x", 3),
        sig_y=coluna("sig_y", 3),
        tal_xy=coluna("tal_xy", 3),
        elementos=elementos,
    )


def rodar(pasta: Path, programa: str = "MEFBidimensional.py", timeout: float = 600.0) -> Execucao:
    """Corre o programa de calculo em `pasta` e le o `Output.ogl` que ele escreve."""
    inicio = time.perf_counter()
    try:
        processo = subprocess.run(
            [sys.executable, programa],
            cwd=pasta,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return Execucao(-1, "", f"O programa excedeu {timeout:.0f} s.", time.perf_counter() - inicio, None)
    except OSError as erro:
        return Execucao(-1, "", str(erro), time.perf_counter() - inicio, None)

    segundos = time.perf_counter() - inicio
    if processo.returncode != 0:
        return Execucao(processo.returncode, processo.stdout, processo.stderr, segundos, None)

    ficheiro = pasta / "Output.ogl"
    if not ficheiro.is_file():
        return Execucao(processo.returncode, processo.stdout, "O programa nao escreveu Output.ogl.", segundos, None)

    try:
        ogl = ler_ogl(ficheiro.read_text(encoding="utf-8"))
    except (ValueError, IndexError) as erro:
        return Execucao(processo.returncode, processo.stdout, f"Output.ogl ilegivel: {erro}", segundos, None)

    return Execucao(processo.returncode, processo.stdout, processo.stderr, segundos, ogl)
