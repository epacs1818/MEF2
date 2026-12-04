"""Flecha analítica (Euler-Bernoulli) e estudo de convergência de malha.

Funcoes puras (sem Streamlit): solução analítica da viga, leitura da flecha
numérica numa secção e varrimento de malhas com o programa de cálculo.

A comparação é feita com a flecha do **eixo** da viga. No modelo 2D, um nó do
bordo superior ou inferior tem `uy = v ∓ (h/2) θ`, por isso a flecha numérica é
tomada como a média de `uy` nos nós da secção `x` (que reproduz `v(x)` quando a
distribuição é linear na altura, e funciona mesmo com uma só camada de
elementos).
"""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

import pandas as pd

import malha
import resultados


def flecha_analitica(
    problema: str,
    x: float,
    L: float,
    h: float,
    a: float,
    espessura: float,
    young: float,
    P: float = 0.0,
    q1: float = 0.0,
    q2: float = 0.0,
) -> float:
    """Flecha do eixo da viga (positiva para cima) na abcissa `x`, por Euler-Bernoulli."""
    rigidez = young * espessura * h**3 / 12.0
    if problema == "engastada":
        return -P * x**2 * (3.0 * L - x) / (6.0 * rigidez)

    # biapoiada com apoios em -a e L+a e carga linear q1 -> q2 em [0, L]
    vao = L + 2.0 * a
    declive = (q2 - q1) / L
    carga = L * (q1 + q2) / 2.0
    momento_esquerda = L**2 * (q1 + 2.0 * q2) / 6.0 + a * carga
    reacao_direita = momento_esquerda / vao
    reacao_esquerda = carga - reacao_direita
    c1 = (
        -reacao_esquerda * vao**2 / 6.0
        + (q1 * L**4 / 4.0 + declive * L**5 / 20.0) / (6.0 * vao)
    )
    c2 = c1 * a
    return (
        reacao_esquerda * (x + a) ** 3 / 6.0
        - (q1 * x**4 / 4.0 + declive * x**5 / 20.0) / 6.0
        + c1 * x
        + c2
    ) / rigidez


def flecha_numerica(ogl, x_alvo: float) -> tuple[float, float]:
    """(abcissa da coluna de nós mais próxima de `x_alvo`, média de `uy` nessa coluna)."""
    colunas: dict[float, list[int]] = {}
    for indice, (x, _) in enumerate(ogl.coords):
        colunas.setdefault(round(x, 6), []).append(indice)
    chave = min(colunas, key=lambda valor: abs(valor - x_alvo))
    indices = colunas[chave]
    return chave, sum(ogl.desl_y[i] for i in indices) / len(indices)


def estudo_convergencia(
    *,
    programa: Path,
    nome_input: str,
    problema: str,
    L: float,
    h: float,
    a: float,
    elemento: str,
    esquema: str,
    escalas: list[int],
    young: float,
    poisson: float,
    espessura: float,
    tipo_ep: int,
    quadratura: str,
    P: float,
    q1: float,
    q2: float,
    x_alvo: float,
    progresso: Callable[[int, int], None] | None = None,
) -> pd.DataFrame:
    """Corre uma malha por cada escala e devolve a tabela do estudo de convergência."""
    linhas: list[dict] = []
    with tempfile.TemporaryDirectory() as pasta_temporaria:
        pasta = Path(pasta_temporaria)
        shutil.copy(programa, pasta / programa.name)

        for numero, escala in enumerate(escalas, start=1):
            malha_gerada = malha.gerar_malha(problema, L, h, a, elemento, esquema, escala)
            if problema == "engastada":
                cargas = malha.carga_pontual(malha_gerada, L, h, P)
                apoios = malha.apoios_engastada(malha_gerada)
            else:
                cargas = malha.carga_linear(malha_gerada, h, L, q1, q2)
                apoios = malha.apoios_biapoiada(malha_gerada, L, a)

            texto = malha.escrever_input(
                elemento=elemento,
                tipo_ep=tipo_ep,
                nos=malha_gerada.nos,
                elementos=malha_gerada.elementos,
                young=young,
                poisson=poisson,
                espessura=espessura,
                cargas=cargas,
                apoios=apoios,
                quadratura=quadratura,
                titulo=f"convergência, escala {escala}",
            )
            (pasta / nome_input).write_text(texto, encoding="utf-8", newline="\n")

            execucao = resultados.rodar(pasta)
            if execucao.ogl is None:
                raise RuntimeError(
                    f"A malha com escala {escala} falhou: {execucao.stderr.strip()[-500:]}"
                )

            x_usado, uy = flecha_numerica(execucao.ogl, x_alvo)
            analitico = flecha_analitica(
                problema, x_usado, L, h, a, espessura, young, P, q1, q2
            )
            erro = abs(uy - analitico) / abs(analitico) * 100.0 if analitico else None
            if erro is not None and erro <= 0.0:
                erro = None

            linhas.append(
                {
                    "Escala": escala,
                    "Elementos": execucao.ogl.n_elems,
                    "Nós": execucao.ogl.n_nos,
                    "x": x_usado,
                    "uy numérico": uy,
                    "uy analítico": analitico,
                    "Erro (%)": erro,
                }
            )

            if progresso is not None:
                progresso(numero, len(escalas))

    return pd.DataFrame(linhas)
