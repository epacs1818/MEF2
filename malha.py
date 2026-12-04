"""Geracao de malhas e do ficheiro de dados do modulo 04_Chapa.

Funcoes puras (sem Streamlit): malha de elementos finitos 2D, cargas nodais
equivalentes e o texto do ficheiro de entrada lido por
`04_Chapa/MEFBidimensional.py`.

Convencoes locais dos elementos (as que o programa de calculo espera):

    Q4    cantos (xmin,ymin) (xmax,ymin) (xmin,ymax) (xmax,ymax)
    Q8    os 4 cantos + arestas 5 = base, 6 = direita, 7 = topo, 8 = esquerda
    Q9    os 8 anteriores + o centro
    T3    (0,0) (1,0) (0,1) do triangulo de referencia
    T6    os 3 vertices + os pontos medios das arestas
    T10   os 3 vertices + 2 nos a 1/3 e 2/3 de cada aresta + o centroide
"""

from __future__ import annotations

from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Elementos e quadratura
# ---------------------------------------------------------------------------
ELEMENTOS: dict[str, dict] = {
    "Q4": {"familia": "quad", "n_nos_elem": 4, "padrao": "Gauss 2x2"},
    "Q8": {"familia": "quad", "n_nos_elem": 8, "padrao": "Gauss 3x3"},
    "Q9": {"familia": "quad", "n_nos_elem": 9, "padrao": "Gauss 3x3"},
    "T3": {"familia": "tri", "n_nos_elem": 3, "padrao": "Hammer 1"},
    "T6": {"familia": "tri", "n_nos_elem": 6, "padrao": "Hammer 3"},
    "T10": {"familia": "tri", "n_nos_elem": 10, "padrao": "Hammer 7"},
}

# rotulo -> (n_pont_int_csi, n_pont_int_eta, n_pont_int)
QUADRATURAS: dict[str, tuple[int, int, int]] = {
    "Gauss 1x1": (1, 1, 0),
    "Gauss 2x2": (2, 2, 0),
    "Gauss 3x3": (3, 3, 0),
    "Gauss 4x4": (4, 4, 0),
    "Hammer 1": (0, 0, 1),
    "Hammer 3": (0, 0, 3),
    "Hammer 4": (0, 0, 4),
    "Hammer 6": (0, 0, 6),
    "Hammer 7": (0, 0, 7),
}

# arestas de cada elemento: lista de (no local, parametro t em [0, 1])
ARESTAS: dict[int, list[list[tuple[int, float]]]] = {
    3: [
        [(0, 0.0), (1, 1.0)],
        [(1, 0.0), (2, 1.0)],
        [(2, 0.0), (0, 1.0)],
    ],
    4: [
        [(0, 0.0), (1, 1.0)],
        [(1, 0.0), (3, 1.0)],
        [(2, 0.0), (3, 1.0)],
        [(0, 0.0), (2, 1.0)],
    ],
    6: [
        [(0, 0.0), (3, 0.5), (1, 1.0)],
        [(1, 0.0), (4, 0.5), (2, 1.0)],
        [(2, 0.0), (5, 0.5), (0, 1.0)],
    ],
    8: [
        [(0, 0.0), (4, 0.5), (1, 1.0)],
        [(1, 0.0), (5, 0.5), (3, 1.0)],
        [(2, 0.0), (6, 0.5), (3, 1.0)],
        [(0, 0.0), (7, 0.5), (2, 1.0)],
    ],
    10: [
        [(0, 0.0), (3, 1.0 / 3.0), (4, 2.0 / 3.0), (1, 1.0)],
        [(1, 0.0), (5, 1.0 / 3.0), (6, 2.0 / 3.0), (2, 1.0)],
        [(2, 0.0), (7, 1.0 / 3.0), (8, 2.0 / 3.0), (0, 1.0)],
    ],
}
ARESTAS[9] = ARESTAS[8]

# Gauss-Legendre de 3 pontos em [-1, 1] (exacta ate ao grau 5)
_GAUSS_3 = (
    (-0.7745966692414834, 5.0 / 9.0),
    (0.0, 8.0 / 9.0),
    (0.7745966692414834, 5.0 / 9.0),
)


def quadraturas_de(elemento: str) -> list[str]:
    """Rotulos de quadratura compativeis com a familia do elemento."""
    quad = ELEMENTOS[elemento]["familia"] == "quad"
    return [rotulo for rotulo in QUADRATURAS if rotulo.startswith("Gauss") == quad]


def esquemas_de(elemento: str) -> list[str]:
    """Rotulos dos esquemas de malha (A por altura, B longitudinal, C quadrados)."""
    if ELEMENTOS[elemento]["familia"] == "quad":
        return ["QA (por altura)", "QB (longitudinal)", "QC (quadrados)"]
    return ["TA (por altura)", "TB (longitudinal)", "TC (quadrados)"]


# ---------------------------------------------------------------------------
# Malha
# ---------------------------------------------------------------------------
@dataclass
class Malha:
    nos: list[tuple[float, float]]
    elementos: list[list[int]]
    blocos: list[tuple[float, float, int]] = field(default_factory=list)
    n_y: int = 1

    @property
    def n_nos(self) -> int:
        return len(self.nos)

    @property
    def n_elementos(self) -> int:
        return len(self.elementos)


def _meio(p: tuple[float, float], q: tuple[float, float]) -> tuple[float, float]:
    return (0.5 * (p[0] + q[0]), 0.5 * (p[1] + q[1]))


def _a_um_terco(p: tuple[float, float], q: tuple[float, float], fracao: float) -> tuple[float, float]:
    return (p[0] + fracao * (q[0] - p[0]), p[1] + fracao * (q[1] - p[1]))


def _divisoes(
    problema: str, L: float, h: float, a: float, esquema: str, escala: int
) -> tuple[list[tuple[float, float, int]], int]:
    """Blocos longitudinais (x0, x1, n_elementos) e numero de divisoes na altura."""
    k = max(1, int(escala))
    letra = esquema[1].upper()  # QA/TA -> A, QB/TB -> B, QC/TC -> C
    if letra == "A":  # por altura: k camadas, 1 elemento no vao
        n_y = k
        aresta = float(L)
        n_vao = 1
    elif letra == "B":  # longitudinal: k elementos no vao, 1 camada
        n_y = 1
        n_vao = k
        aresta = L / k
    else:  # quadrados: aresta = h / k
        n_y = k
        aresta = h / k
        n_vao = max(1, round(L / aresta))

    blocos: list[tuple[float, float, int]] = []
    if problema == "biapoiada" and a > 1e-9:
        n_ext = max(1, round(a / aresta))
        blocos.append((-a, 0.0, n_ext))
    blocos.append((0.0, L, n_vao))
    if problema == "biapoiada" and a > 1e-9:
        blocos.append((L, L + a, n_ext))
    return blocos, n_y


def _linhas(blocos: list[tuple[float, float, int]], n_y: int, h: float):
    xs = [blocos[0][0]]
    for x0, x1, n in blocos:
        for i in range(1, n + 1):
            xs.append(x0 + (x1 - x0) * i / n)
    ys = [h * j / n_y for j in range(n_y + 1)]
    return xs, ys


def _nos_quadrilatero(A, B, C, D, n_nos_elem: int) -> list[tuple[float, float]]:
    nos = [A, B, C, D]
    if n_nos_elem >= 8:
        nos += [_meio(A, B), _meio(B, D), _meio(C, D), _meio(A, C)]
    if n_nos_elem == 9:
        nos.append(_meio(A, D))
    return nos


def _nos_triangulo(P0, P1, P2, n_nos_elem: int) -> list[tuple[float, float]]:
    nos = [P0, P1, P2]
    if n_nos_elem == 6:
        nos += [_meio(P0, P1), _meio(P1, P2), _meio(P0, P2)]
    elif n_nos_elem == 10:
        nos += [
            _a_um_terco(P0, P1, 1.0 / 3.0),
            _a_um_terco(P0, P1, 2.0 / 3.0),
            _a_um_terco(P1, P2, 1.0 / 3.0),
            _a_um_terco(P1, P2, 2.0 / 3.0),
            _a_um_terco(P2, P0, 1.0 / 3.0),
            _a_um_terco(P2, P0, 2.0 / 3.0),
            ((P0[0] + P1[0] + P2[0]) / 3.0, (P0[1] + P1[1] + P2[1]) / 3.0),
        ]
    return nos


def gerar_malha(
    problema: str, L: float, h: float, a: float, elemento: str, esquema: str, escala: int
) -> Malha:
    """Malha estruturada da viga. `problema` = "engastada" ou "biapoiada"."""
    info = ELEMENTOS[elemento]
    n_nos_elem = info["n_nos_elem"]
    blocos, n_y = _divisoes(problema, L, h, a, esquema, escala)
    xs, ys = _linhas(blocos, n_y, h)

    elementos_coord: list[list[tuple[float, float]]] = []
    for j in range(n_y):
        for i in range(len(xs) - 1):
            A = (xs[i], ys[j])
            B = (xs[i + 1], ys[j])
            C = (xs[i], ys[j + 1])
            D = (xs[i + 1], ys[j + 1])
            if info["familia"] == "quad":
                elementos_coord.append(_nos_quadrilatero(A, B, C, D, n_nos_elem))
            else:
                elementos_coord.append(_nos_triangulo(A, B, C, n_nos_elem))
                elementos_coord.append(_nos_triangulo(B, D, C, n_nos_elem))

    # numeracao por linhas (y crescente, depois x crescente), como no ficheiro
    # de exemplo do professor
    chaves = {
        (round(ponto[0], 6), round(ponto[1], 6))
        for elemento_coord in elementos_coord
        for ponto in elemento_coord
    }
    nos = sorted(chaves, key=lambda chave: (chave[1], chave[0]))
    indice = {chave: numero + 1 for numero, chave in enumerate(nos)}
    elementos = [
        [indice[(round(ponto[0], 6), round(ponto[1], 6))] for ponto in elemento_coord]
        for elemento_coord in elementos_coord
    ]
    return Malha(nos=nos, elementos=elementos, blocos=blocos, n_y=n_y)



# ---------------------------------------------------------------------------
# Cargas e apoios
# ---------------------------------------------------------------------------
def _lagrange(t: float, parametros: list[float]) -> list[float]:
    """Funcoes de forma 1D de Lagrange nos parametros dados, avaliadas em t."""
    valores = []
    for a, ta in enumerate(parametros):
        valor = 1.0
        for b, tb in enumerate(parametros):
            if b != a:
                valor *= (t - tb) / (ta - tb)
        valores.append(valor)
    return valores


def _no_em(malha: Malha, x: float, y: float) -> int:
    """Numero do no mais proximo de (x, y)."""
    indice = min(
        range(malha.n_nos),
        key=lambda i: (malha.nos[i][0] - x) ** 2 + (malha.nos[i][1] - y) ** 2,
    )
    return indice + 1


def carga_pontual(malha: Malha, x: float, y: float, valor: float) -> list[tuple[int, int, float]]:
    """Forca vertical no no mais proximo de (x, y); `valor` positivo = para baixo."""
    return [(_no_em(malha, x, y), 2, -valor)]


def carga_linear(
    malha: Malha, h: float, L: float, q1: float, q2: float
) -> list[tuple[int, int, float]]:
    """Carga linear q1 -> q2 no bordo superior do vao [0, L]; positiva = para baixo.

    As forcas nodais sao as consistentes, f_a = integral de N_a(x) q(x) dx ao
    longo da aresta (Gauss de 3 pontos, exacto para arestas ate ao grau 3).
    """
    forcas: dict[int, float] = {}
    tolerancia = 1e-6 * max(1.0, abs(h))
    for elemento in malha.elementos:
        for aresta in ARESTAS[len(elemento)]:
            indices = [elemento[no_local] for no_local, _ in aresta]
            pontos = [malha.nos[indice - 1] for indice in indices]
            if not all(abs(ponto[1] - h) < tolerancia for ponto in pontos):
                continue
            if not all(-tolerancia <= ponto[0] <= L + tolerancia for ponto in pontos):
                continue
            x0, x1 = pontos[0][0], pontos[-1][0]
            comprimento = x1 - x0
            jacobiano = abs(comprimento)
            parametros = [t for _, t in aresta]
            for g, peso in _GAUSS_3:
                t = 0.5 * (g + 1.0)
                q = q1 + (q2 - q1) * (x0 + t * comprimento) / L
                for indice, forma in zip(indices, _lagrange(t, parametros)):
                    forcas[indice] = forcas.get(indice, 0.0) + forma * q * jacobiano * 0.5 * peso
    return [(no, 2, -valor) for no, valor in sorted(forcas.items())]


def apoios_engastada(malha: Malha) -> list[tuple[int, int, int, float]]:
    """Encastramento: todos os nos do bordo esquerdo, direcoes 1 e 2."""
    x_min = min(ponto[0] for ponto in malha.nos)
    lista: list[tuple[int, int, int, float]] = []
    for indice, (x, _) in enumerate(malha.nos, start=1):
        if abs(x - x_min) < 1e-9:
            lista += [(indice, 1, 1, 0.0), (indice, 2, 1, 0.0)]
    return lista


def apoios_biapoiada(malha: Malha, L: float, a: float) -> list[tuple[int, int, int, float]]:
    """Apoio fixo em (-a, 0) e rolo (so direcao 2) em (L + a, 0)."""
    esquerdo = _no_em(malha, -a, 0.0)
    direito = _no_em(malha, L + a, 0.0)
    return [(esquerdo, 1, 1, 0.0), (esquerdo, 2, 1, 0.0), (direito, 2, 1, 0.0)]


# ---------------------------------------------------------------------------
# Ficheiro de entrada (o formato lido por 04_Chapa/MEFBidimensional.py)
# ---------------------------------------------------------------------------
SEP_60 = "=" * 60


def _num(valor: float) -> str:
    return f"{float(valor):.6E}"


def _linha(*colunas: object) -> str:
    return "\t" + "\t".join(str(coluna) for coluna in colunas)


def escrever_input(
    *,
    elemento: str,
    tipo_ep: int,
    nos: list[tuple[float, float]],
    elementos: list[list[int]],
    young: float,
    poisson: float,
    espessura: float,
    cargas: list[tuple[int, int, float]],
    apoios: list[tuple[int, int, int, float]],
    quadratura: str,
    titulo: str,
) -> str:
    """Texto completo do ficheiro de dados do modulo 04_Chapa."""
    n_csi, n_eta, n_pont = QUADRATURAS[quadratura]
    n_nos_elem = ELEMENTOS[elemento]["n_nos_elem"]
    tipo_elemento = 1 if ELEMENTOS[elemento]["familia"] == "quad" else 2

    linhas = [
        SEP_60,
        "\t\t\t\ttipo de elemento",
        "=== Quadrilateral (1) == Triangular(2) =====================",
        _linha(tipo_elemento),
        SEP_60,
        "",
        "==== Número de pontos de integração ========================",
        "tipo de elemento:  \t\t\tcsi\t\t\t\teta",
        "\tQuadrilateral(Gauss):  n_pont_int_csi\tn_pont_int_eta",
        "\tTriangular(Hammer):\t   n_pont_int\t",
        "-----------------------------------------------------------",
        "\tQuadrilateral",
        "==== n_pont_int_csi === n_pont_int_eta ====================",
    ]
    if tipo_elemento == 1:
        linhas.append(_linha(n_csi, n_eta))
    linhas += [
        "===========================================================",
        "\tTriangular",
        "==== n_pont_int ===========================================",
    ]
    if tipo_elemento == 2:
        linhas.append(_linha(n_pont))
    linhas += [
        "===========================================================",
        "",
        "===== DADOS GERAIS =========================================",
        "\tnnos\tnelems\tn_nos_elem\t\t\ttipo_EP ",
        "================================ (EPD = 0) == (EPT = 1)=====",
        _linha(len(nos), len(elementos), n_nos_elem, tipo_ep),
        "============================================================",
        "",
        "===== MATERIAIS ================",
        "\tnmats",
        "================================",
        "\t1",
        "================================",
        "\tmat\t\tyoung\t\tpoisson",
        "================================",
        _linha(1, _num(young), _num(poisson)),
        "================================",
        "",
        "== SECOES TRANSVERSAIS =========",
        "\tnsect",
        "=====================================",
        "\t1",
        "=====================================",
        "\tsecao\t\tespessura\t",
        "=====================================",
        _linha(1, _num(espessura)),
        "=====================================",
        "",
        "==== COORDENADAS =============================",
        "\tno\tcoord_x\t\tcoord_y",
        "==============================================",
    ]
    linhas += [_linha(i, _num(x), _num(y)) for i, (x, y) in enumerate(nos, start=1)]
    linhas += [
        "==============================================",
        "",
        "==== ELEMENTOS ====================================================",
        "\telem\tno1\t...\tn_nos_elem\t\tmaterial\tsecao_transversal",
        "===================================================================",
    ]
    linhas += [_linha(i, *conectividade, 1, 1) for i, conectividade in enumerate(elementos, start=1)]
    linhas += [
        "===================================================================",
        "",
        "==== CARREGAMENTOS ===============",
        "\tncar",
        "==================================",
        _linha(len(cargas)),
        "==================================",
        "\tno\t\tdir\t\tval",
        "==================================",
    ]
    linhas += [_linha(no, direcao, _num(valor)) for no, direcao, valor in cargas]
    linhas += [
        "==================================",
        "",
        "=== CONDIÇÕES DE CONTORNO =====================",
        "\tn_cond_cont",
        "================================================",
        _linha(len(apoios)),
        "================================================",
        "\tno\t\tdir\t\t\ttipo\t\t\tvalor",
        "===================(1)rig= (2)mola==============",
    ]
    linhas += [_linha(no, direcao, tipo, _num(valor)) for no, direcao, tipo, valor in apoios]
    linhas += ["================================================", ""]
    linhas += [
        "",
        f"# Gerado pelo app.py - {titulo}",
        f"# Malha: {len(nos)} nos, {len(elementos)} elementos {elemento} ({quadratura})",
    ]
    return "\n".join(linhas) + "\n"




