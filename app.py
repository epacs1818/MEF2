"""Gerador de malhas e do ficheiro de dados do modulo 04_Chapa.

A interface escolhe um dos dois exercicios de viga, os dados do problema, o
elemento finito e o esquema de discretizacao; a malha e os carregamentos sao
gerados por algoritmo (ver `malha.py`) e o ficheiro e escrito no formato lido
por `04_Chapa/MEFBidimensional.py`.

Execucao:
    streamlit run app.py

Os icones dos dois exercicios estao em `assets/` e podem ser substituidos por
outros ficheiros com o mesmo nome (png, svg, jpg, jpeg ou webp).
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import convergencia
import malha
import resultados

RAIZ = Path(__file__).resolve().parent
PASTA_CHAPA = RAIZ / "04_Chapa"
PASTA_ASSETS = RAIZ / "assets"
NOME_INPUT_PADRAO = "Input_Q4_160.txt"

PROBLEMAS: dict[str, dict[str, str]] = {
    "engastada": {
        "titulo": "Viga engastada",
        "slug": "viga_engastada",
        "icone": "straighten",
        "descricao": "Bordo esquerdo encastrado e carga pontual P na extremidade livre.",
        "alt": (
            "Esquema de uma viga encastrada no bordo esquerdo, com uma seta de carga "
            "vertical na extremidade livre"
        ),
    },
    "biapoiada": {
        "titulo": "Viga biapoiada",
        "slug": "viga_biapoiada",
        "icone": "foundation",
        "descricao": "Apoios fora das bordas da viga e carga linear no bordo superior.",
        "alt": (
            "Esquema de uma viga apoiada em dois pontos exteriores, com carga "
            "distribuida no bordo superior"
        ),
    },
}

COR_LINHA = "#9aa0a6"
COR_NO = "#1a73e8"
COR_APOIO = "#188038"
COR_CARGA = "#d93025"


def _asset(slug: str) -> Path | None:
    """Primeiro ficheiro de imagem existente em assets/ para o exercicio."""
    for extensao in (".png", ".svg", ".jpg", ".jpeg", ".webp"):
        caminho = PASTA_ASSETS / f"{slug}{extensao}"
        if caminho.is_file():
            return caminho
    return None


def _nome_input() -> str:
    """Nome do ficheiro que o programa de calculo abre no seu open(...)."""
    programa = PASTA_CHAPA / "MEFBidimensional.py"
    try:
        codigo = programa.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return NOME_INPUT_PADRAO
    achado = re.search(r"open\(\s*[\"']([^\"']+)[\"']\s*,\s*[\"']r", codigo)
    return achado.group(1) if achado else NOME_INPUT_PADRAO


def _selecionar_problema(chave: str) -> None:
    st.session_state["problema"] = chave


def _cartao_problema(coluna, chave: str, dados: dict[str, str]) -> None:
    with coluna:
        with st.container(border=True):
            imagem = _asset(dados["slug"])
            if imagem is not None:
                st.image(imagem, alt=dados["alt"], width="stretch")
            else:
                st.markdown(f"## :material/{dados['icone']}:")
            st.markdown(f"**{dados['titulo']}**")
            st.caption(dados["descricao"])
            selecionado = st.session_state.get("problema") == chave
            st.button(
                "Selecionado" if selecionado else "Selecionar",
                key=f"botao_{chave}",
                type="primary" if selecionado else "secondary",
                width="stretch",
                icon=":material/check_circle:" if selecionado else ":material/touch_app:",
                on_click=_selecionar_problema,
                args=(chave,),
            )


def _seccao_problema() -> None:
    st.subheader("Exercício")
    coluna_esquerda, coluna_direita = st.columns(2, gap="medium")
    _cartao_problema(coluna_esquerda, "engastada", PROBLEMAS["engastada"])
    _cartao_problema(coluna_direita, "biapoiada", PROBLEMAS["biapoiada"])


def _grafico(malha_gerada, apoios, chave, h, L, q1, q2):
    """Malha, apoios e carga num grafico Altair (Vega-Lite)."""
    segmentos: list[dict] = []
    identificador = 0
    for elemento in malha_gerada.elementos:
        pontos = [malha_gerada.nos[no - 1] for no in elemento]
        for aresta in malha.ARESTAS[len(elemento)]:
            for (inicio, _), (fim, _) in zip(aresta, aresta[1:]):
                segmentos.append(
                    {"x": pontos[inicio][0], "y": pontos[inicio][1], "segmento": identificador}
                )
                segmentos.append(
                    {"x": pontos[fim][0], "y": pontos[fim][1], "segmento": identificador}
                )
                identificador += 1

    direcoes: dict[int, set[int]] = {}
    for no, direcao, _, _ in apoios:
        direcoes.setdefault(no, set()).add(direcao)
    dados_apoios = pd.DataFrame(
        [
            {
                "x": malha_gerada.nos[no - 1][0],
                "y": malha_gerada.nos[no - 1][1],
                "tipo": "Fixo" if len(valores) > 1 else "Rolo",
            }
            for no, valores in direcoes.items()
        ]
    )

    setas: list[dict] = []
    if chave == "engastada":
        setas.append({"x": L, "y": h, "y2": h + 0.12 * L})
    else:
        altura = 0.12 * L
        referencia = max(abs(q1), abs(q2), 1e-12)
        for x, y in malha_gerada.nos:
            if abs(y - h) < 1e-6 and -1e-6 <= x <= L + 1e-6:
                q = q1 + (q2 - q1) * (x / L)
                setas.append({"x": x, "y": h, "y2": h + altura * q / referencia})

    eixo_x = alt.X("x:Q", title=None, scale=alt.Scale(zero=False))
    eixo_y = alt.Y("y:Q", title=None, scale=alt.Scale(zero=False))

    camadas = [
        alt.Chart(pd.DataFrame(segmentos))
        .mark_line(strokeWidth=1)
        .encode(x=eixo_x, y=eixo_y, detail="segmento:N", color=alt.value(COR_LINHA)),
        alt.Chart(pd.DataFrame(malha_gerada.nos, columns=["x", "y"]))
        .mark_point(size=24, filled=True, opacity=0.85)
        .encode(x=eixo_x, y=eixo_y, color=alt.value(COR_NO)),
    ]
    if not dados_apoios.empty:
        camadas.append(
            alt.Chart(dados_apoios)
            .mark_point(size=200, filled=True, opacity=0.9)
            .encode(
                x=eixo_x,
                y=eixo_y,
                shape=alt.Shape(
                    "tipo:N", scale=alt.Scale(domain=["Fixo", "Rolo"], range=["triangle-up", "diamond"])
                ),
                color=alt.value(COR_APOIO),
            )
        )
    if setas:
        camadas.append(
            alt.Chart(pd.DataFrame(setas))
            .mark_rule(strokeWidth=1.5)
            .encode(x=eixo_x, y=eixo_y, y2="y2:Q", color=alt.value(COR_CARGA))
        )

    return alt.layer(*camadas).properties(height=260)


def _seccao_dados(chave: str):
    st.subheader("Dados do problema")
    colunas = st.columns(4)
    L = colunas[0].number_input(
        "Comprimento L", min_value=1.0, value=5000.0, step=100.0, format="%.6g"
    )
    h = colunas[1].number_input("Altura h", min_value=1.0, value=400.0, step=50.0, format="%.6g")
    espessura = colunas[2].number_input(
        "Espessura t", min_value=0.1, value=300.0, step=10.0, format="%.6g"
    )
    if chave == "biapoiada":
        a = colunas[3].number_input(
            "Afastamento dos apoios a", min_value=0.0, value=500.0, step=50.0, format="%.6g"
        )
    else:
        a = 0.0

    colunas = st.columns(2)
    young = colunas[0].number_input(
        "Módulo de elasticidade E", min_value=1.0, value=2.0e5, step=1.0e4, format="%.6g"
    )
    poisson = colunas[1].number_input(
        "Coeficiente de Poisson ν", min_value=0.0, max_value=0.49, value=0.30, step=0.01
    )
    estado = st.segmented_control(
        "Estado plano",
        ["EPT (tensão)", "EPD (deformação)"],
        default="EPT (tensão)",
        required=True,
        key="estado_plano",
    )
    tipo_ep = 1 if str(estado).startswith("EPT") else 0

    if chave == "engastada":
        P = st.number_input(
            "Carga pontual P (positiva para baixo)",
            min_value=0.0,
            value=1.0e4,
            step=1.0e3,
            format="%.6g",
        )
        q1 = q2 = 0.0
    else:
        colunas = st.columns(2)
        q1 = colunas[0].number_input(
            "Carga linear q1 em x = 0 (positiva para baixo)",
            min_value=0.0,
            value=10.0,
            step=1.0,
            format="%.6g",
        )
        q2 = colunas[1].number_input(
            "Carga linear q2 em x = L (positiva para baixo)",
            min_value=0.0,
            value=10.0,
            step=1.0,
            format="%.6g",
        )
        P = 0.0

    st.caption("Use um sistema de unidades coerente (por exemplo mm, MPa e N).")
    return L, h, a, espessura, young, poisson, tipo_ep, P, q1, q2


def _seccao_malha():
    st.subheader("Elemento e malha")
    elemento = st.segmented_control(
        "Elemento finito", list(malha.ELEMENTOS), default="Q4", required=True, key="elemento"
    )
    if elemento is None:
        st.stop()

    esquemas = malha.esquemas_de(elemento)
    esquema = st.segmented_control(
        "Esquema de discretização",
        esquemas,
        default=esquemas[1],
        required=True,
        key=f"esquema_{elemento}",
    )
    escala = st.number_input(
        "Escala (número de elementos)",
        min_value=1,
        max_value=50,
        value=5,
        step=1,
        key=f"escala_{elemento}",
        help="QA/TA divide a altura; QB/TB divide o comprimento; QC/TC mantém os elementos quadrados.",
    )

    opcoes = malha.quadraturas_de(elemento)
    padrao = malha.ELEMENTOS[elemento]["padrao"]
    quadratura = st.selectbox(
        "Quadratura",
        opcoes,
        index=opcoes.index(padrao),
        key=f"quadratura_{elemento}",
        help="Ordens de integração implementadas no programa de cálculo.",
    )
    return elemento, str(esquema), int(escala), quadratura


def _tabela(ogl) -> pd.DataFrame:
    """Resultados nodais numa tabela."""
    return pd.DataFrame(
        {
            "Nó": range(1, ogl.n_nos + 1),
            "x": [ponto[0] for ponto in ogl.coords],
            "y": [ponto[1] for ponto in ogl.coords],
            "ux": ogl.desl_x,
            "uy": ogl.desl_y,
            "σx": ogl.sig_x,
            "σy": ogl.sig_y,
            "τxy": ogl.tal_xy,
        }
    )


def _segmentos_malha(ogl, ampliacao: float) -> pd.DataFrame:
    """Segmentos das arestas de todos os elementos, com ou sem deformacao."""
    segmentos: list[dict] = []
    identificador = 0
    for _, _, nos in ogl.elementos:
        arestas = malha.ARESTAS.get(len(nos))
        if not arestas:
            continue
        for aresta in arestas:
            for (inicio, _), (fim, _) in zip(aresta, aresta[1:]):
                for local in (inicio, fim):
                    x, y = ogl.coords[nos[local] - 1]
                    segmentos.append(
                        {
                            "x": x + ampliacao * ogl.desl_x[nos[local] - 1],
                            "y": y + ampliacao * ogl.desl_y[nos[local] - 1],
                            "segmento": identificador,
                        }
                    )
                identificador += 1
    return pd.DataFrame(segmentos)


def _aba_deformada(ogl, L: float) -> None:
    maximo = max(
        ((dx * dx + dy * dy) ** 0.5 for dx, dy in zip(ogl.desl_x, ogl.desl_y)), default=0.0
    )
    automatica = 0.0 if maximo <= 0 else 0.05 * L / maximo
    fator = st.slider(
        "Ampliação da deformada",
        min_value=0.0,
        max_value=4.0,
        value=1.0,
        step=0.25,
        key="ampliacao",
        help="1,0 corresponde a uma deformada com cerca de 5 % do comprimento da viga.",
    )
    ampliacao = automatica * fator
    st.caption(f"Ampliação aplicada: ×{ampliacao:.4g}")

    eixo_x = alt.X("x:Q", title=None, scale=alt.Scale(zero=False))
    eixo_y = alt.Y("y:Q", title=None, scale=alt.Scale(zero=False))
    camadas = []

    indeformada = _segmentos_malha(ogl, 0.0)
    if not indeformada.empty:
        camadas.append(
            alt.Chart(indeformada)
            .mark_line(strokeWidth=1)
            .encode(x=eixo_x, y=eixo_y, detail="segmento:N", color=alt.value(COR_LINHA))
        )
    deformada = _segmentos_malha(ogl, ampliacao)
    if not deformada.empty and ampliacao > 0:
        camadas.append(
            alt.Chart(deformada)
            .mark_line(strokeWidth=1.5)
            .encode(x=eixo_x, y=eixo_y, detail="segmento:N", color=alt.value(COR_NO))
        )
    if camadas:
        st.altair_chart(
            alt.layer(*camadas).properties(height=300),
            width="stretch",
            alt=f"Malha indeformada (cinza) e deformada (azul) com ampliação de {ampliacao:.3g}",
        )


def _aba_campo(ogl) -> None:
    campo = st.selectbox(
        "Campo", resultados.CAMPOS, format_func=resultados.ROTULOS.get, key="campo_tensao"
    )
    dados = pd.DataFrame(
        {
            "x": [ponto[0] for ponto in ogl.coords],
            "y": [ponto[1] for ponto in ogl.coords],
            "valor": getattr(ogl, campo),
        }
    )
    eixo_x = alt.X("x:Q", title=None, scale=alt.Scale(zero=False))
    eixo_y = alt.Y("y:Q", title=None, scale=alt.Scale(zero=False))

    camadas = []
    malha_indeformada = _segmentos_malha(ogl, 0.0)
    if not malha_indeformada.empty:
        camadas.append(
            alt.Chart(malha_indeformada)
            .mark_line(strokeWidth=0.8)
            .encode(x=eixo_x, y=eixo_y, detail="segmento:N", color=alt.value(COR_LINHA))
        )
    camadas.append(
        alt.Chart(dados)
        .mark_circle(size=260, opacity=0.9)
        .encode(
            x=eixo_x,
            y=eixo_y,
            color=alt.Color(
                "valor:Q",
                title=resultados.ROTULOS[campo],
                scale=alt.Scale(scheme="redblue", domainMid=0.0),
            ),
            tooltip=[
                alt.Tooltip("x:Q", format=".4g"),
                alt.Tooltip("y:Q", format=".4g"),
                alt.Tooltip("valor:Q", format=".4e"),
            ],
        )
    )
    st.altair_chart(
        alt.layer(*camadas).properties(height=320),
        width="stretch",
        alt=f"Distribuição de {resultados.ROTULOS[campo]} nos nós da malha",
    )


def _aba_perfis(ogl) -> None:
    campo = st.selectbox(
        "Campo", resultados.CAMPOS, format_func=resultados.ROTULOS.get, key="campo_perfil"
    )
    valores = getattr(ogl, campo)
    topo = max(ponto[1] for ponto in ogl.coords)
    base = min(ponto[1] for ponto in ogl.coords)
    tolerancia = 1e-6 * max(1.0, abs(topo))

    linhas = []
    for indice, (x, y) in enumerate(ogl.coords):
        if abs(y - topo) < tolerancia:
            linhas.append({"x": x, "valor": valores[indice], "bordo": "superior"})
        elif abs(y - base) < tolerancia:
            linhas.append({"x": x, "valor": valores[indice], "bordo": "inferior"})
    dados = pd.DataFrame(linhas)
    if dados.empty:
        st.info("A malha não tem nós nos bordos superior e inferior.")
        return
    dados = dados.sort_values(["bordo", "x"])

    grafico = (
        alt.Chart(dados)
        .mark_line(point=True, strokeWidth=2)
        .encode(
            x=alt.X("x:Q", title="x"),
            y=alt.Y("valor:Q", title=resultados.ROTULOS[campo]),
            color=alt.Color("bordo:N", title="Bordo"),
            tooltip=[
                "bordo:N",
                alt.Tooltip("x:Q", format=".4g"),
                alt.Tooltip("valor:Q", format=".4e"),
            ],
        )
        .properties(height=320)
    )
    st.altair_chart(
        grafico,
        width="stretch",
        alt=f"{resultados.ROTULOS[campo]} ao longo dos bordos superior e inferior",
    )


def _aba_tabela(ogl) -> None:
    dados = _tabela(ogl)
    formato = st.column_config.NumberColumn
    st.dataframe(
        dados,
        hide_index=True,
        height=380,
        column_config={
            "Nó": formato("Nó", format="%d"),
            "x": formato("x", format="%.6g"),
            "y": formato("y", format="%.6g"),
            "ux": formato("ux", format="%.4e"),
            "uy": formato("uy", format="%.4e"),
            "σx": formato("σx", format="%.4e"),
            "σy": formato("σy", format="%.4e"),
            "τxy": formato("τxy", format="%.4e"),
        },
    )


def _seccao_resultados(texto: str, nome: str, destino: Path, L: float) -> None:
    st.subheader("Resultados")
    assinatura = hashlib.md5(texto.encode("utf-8")).hexdigest()

    colunas = st.columns([2, 3], vertical_alignment="center")
    with colunas[0]:
        premido = st.button(
            "Rodar programa desenvolvido em aula",
            type="primary",
            icon=":material/play_arrow:",
            width="stretch",
            key="rodar",
        )
    with colunas[1]:
        st.caption(f"Corre `04_Chapa/{nome}` e lê o `04_Chapa/Output.ogl` que ele escreve.")

    if premido:
        with st.status("A rodar o programa…", expanded=True) as estado:
            st.write(f"A escrever `{nome}`…")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8", newline="\n")
            st.write("A executar `MEFBidimensional.py`…")
            execucao = resultados.rodar(PASTA_CHAPA)
            if execucao.returncode != 0 or execucao.ogl is None:
                estado.update(label="O programa não terminou com sucesso", state="error")
                st.session_state.pop("resultado", None)
            else:
                estado.update(
                    label=f"Concluído em {execucao.segundos:.1f} s",
                    state="complete",
                    expanded=False,
                )
                st.session_state["resultado"] = {
                    "assinatura": assinatura,
                    "execucao": execucao,
                    "texto_ogl": (PASTA_CHAPA / "Output.ogl").read_text(encoding="utf-8"),
                }

    resultado = st.session_state.get("resultado")
    if not resultado:
        return
    if resultado["assinatura"] != assinatura:
        st.info(
            "A malha ou os dados mudaram depois da última execução. Carregue em **Rodar** outra vez.",
            icon=":material/sync:",
        )
        return

    execucao = resultado["execucao"]
    if execucao.returncode != 0 or execucao.ogl is None:
        st.error("O programa não terminou com sucesso.", icon=":material/error:")
        if execucao.stderr.strip():
            st.code(execucao.stderr.strip()[-2000:], language="text")
        with st.expander("Saída do programa"):
            st.code(execucao.stdout.strip()[-4000:], language="text")
        return

    ogl = execucao.ogl
    deslocamentos = [(dx * dx + dy * dy) ** 0.5 for dx, dy in zip(ogl.desl_x, ogl.desl_y)]
    tensoes = [abs(valor) for valor in ogl.sig_x]

    colunas = st.columns(5)
    colunas[0].metric("Nós", ogl.n_nos)
    colunas[1].metric("Elementos", ogl.n_elems)
    colunas[2].metric("|u| máx", f"{max(deslocamentos, default=0.0):.4g}")
    colunas[3].metric("|σx| máx", f"{max(tensoes, default=0.0):.4g}")
    colunas[4].metric("Tempo", f"{execucao.segundos:.1f} s")

    abas = st.tabs(["Malha deformada", "Tensões", "Perfis", "Tabela"])
    with abas[0]:
        _aba_deformada(ogl, L)
    with abas[1]:
        _aba_campo(ogl)
    with abas[2]:
        _aba_perfis(ogl)
    with abas[3]:
        _aba_tabela(ogl)

    colunas = st.columns(2)
    with colunas[0]:
        st.download_button(
            "Descarregar Output.ogl",
            data=resultado["texto_ogl"].encode("utf-8"),
            file_name="Output.ogl",
            mime="text/plain",
            icon=":material/download:",
            width="stretch",
            key="descarregar_ogl",
        )
    with colunas[1]:
        st.download_button(
            "Descarregar tabela (CSV)",
            data=_tabela(ogl).to_csv(index=False).encode("utf-8"),
            file_name="resultados.csv",
            mime="text/csv",
            icon=":material/table_view:",
            width="stretch",
            key="descarregar_csv",
        )

    linhas = execucao.stdout.strip().splitlines()
    with st.expander(f"Saída do programa ({len(linhas)} linhas)"):
        st.code("\n".join(linhas[-120:]), language="text")
        if len(linhas) > 120:
            st.caption(f"Mostradas as últimas 120 de {len(linhas)} linhas.")


def _mostrar_convergencia(tabela, L: float, elemento: str) -> None:
    analitico = float(tabela["uy analítico"].iloc[-1])
    ultima = tabela.iloc[-1]
    erro_final = ultima["Erro (%)"]

    colunas = st.columns(3)
    colunas[0].metric("Flecha analítica", f"{analitico:.4g}")
    colunas[1].metric("Flecha numérica", f"{float(ultima['uy numérico']):.4g}")
    colunas[2].metric(
        "Erro na malha mais fina", "—" if erro_final is None else f"{float(erro_final):.2f} %"
    )

    if abs(analitico) < 1e-9 * max(abs(L), 1.0):
        st.warning(
            "Neste ponto a flecha analítica é praticamente nula, por isso o erro percentual "
            "deixa de ser significativo.",
            icon=":material/warning:",
        )

    grafico = (
        alt.Chart(tabela)
        .mark_line(point=True, strokeWidth=2)
        .encode(
            x=alt.X("Elementos:Q", title="Número de elementos"),
            y=alt.Y("Erro (%):Q", title="Erro (%)", scale=alt.Scale(type="log", zero=False)),
            tooltip=[
                alt.Tooltip("Escala:Q"),
                alt.Tooltip("Elementos:Q"),
                alt.Tooltip("Nós:Q"),
                alt.Tooltip("x:Q", format=".6g"),
                alt.Tooltip("uy numérico:Q", format=".6e"),
                alt.Tooltip("uy analítico:Q", format=".6e"),
                alt.Tooltip("Erro (%):Q", format=".4f"),
            ],
        )
        .properties(height=320)
    )
    st.altair_chart(
        grafico,
        width="stretch",
        alt=f"Erro percentual da flecha em função do número de elementos {elemento}",
    )
    st.caption(
        "A flecha numérica é a média de `uy` nos nós da secção `x` (a do eixo da viga). O "
        "modelo 2D inclui deformação por corte, por isso o erro tende para alguns décimos de "
        "ponto e não para zero: é a diferença entre elasticidade 2D e a viga de Euler-Bernoulli."
    )

    st.dataframe(
        tabela,
        hide_index=True,
        column_config={
            "Escala": st.column_config.NumberColumn("Escala", format="%d"),
            "Elementos": st.column_config.NumberColumn("Elementos", format="%d"),
            "Nós": st.column_config.NumberColumn("Nós", format="%d"),
            "x": st.column_config.NumberColumn("x", format="%.6g"),
            "uy numérico": st.column_config.NumberColumn("uy numérico", format="%.6e"),
            "uy analítico": st.column_config.NumberColumn("uy analítico", format="%.6e"),
            "Erro (%)": st.column_config.NumberColumn("Erro (%)", format="%.4f"),
        },
    )
    st.download_button(
        "Descarregar estudo (CSV)",
        data=tabela.to_csv(index=False).encode("utf-8"),
        file_name="convergencia.csv",
        mime="text/csv",
        icon=":material/table_view:",
        key="descarregar_convergencia",
    )


def _seccao_convergencia(
    chave: str,
    L: float,
    h: float,
    a: float,
    elemento: str,
    esquema: str,
    quadratura: str,
    tipo_ep: int,
    young: float,
    poisson: float,
    espessura: float,
    P: float,
    q1: float,
    q2: float,
) -> None:
    st.subheader("Convergência de malha")
    st.caption(
        "Erro percentual da flecha em relação à solução analítica de Euler-Bernoulli, para "
        "malhas sucessivamente refinadas com o elemento e o esquema escolhidos."
    )

    colunas = st.columns([1, 1, 2], vertical_alignment="bottom")
    with colunas[0]:
        x_alvo = st.number_input(
            "Ponto da viga — x",
            min_value=0.0,
            max_value=float(L),
            value=float(L) if chave == "engastada" else float(L) / 2.0,
            step=max(float(L) / 100.0, 1e-9),
            format="%.6g",
            key="convergencia_x",
        )
    with colunas[1]:
        escala_maxima = st.number_input(
            "Escala máxima do estudo",
            min_value=1,
            max_value=12,
            value=6,
            step=1,
            key="convergencia_escala",
        )
    with colunas[2]:
        st.caption("Cada escala é uma resolução completa do programa de cálculo.")

    parametros = (
        chave,
        L,
        h,
        a,
        elemento,
        esquema,
        quadratura,
        tipo_ep,
        young,
        poisson,
        espessura,
        P,
        q1,
        q2,
        float(x_alvo),
        int(escala_maxima),
    )

    if st.button("Calcular convergência", icon=":material/insights:", key="convergencia_botao"):
        barra = st.progress(0.0, text="A preparar o estudo…")

        def progresso(feitos: int, total: int) -> None:
            barra.progress(feitos / total, text=f"Malha {feitos} de {total}…")

        try:
            tabela = convergencia.estudo_convergencia(
                programa=PASTA_CHAPA / "MEFBidimensional.py",
                nome_input=_nome_input(),
                problema=chave,
                L=L,
                h=h,
                a=a,
                elemento=elemento,
                esquema=esquema,
                escalas=list(range(1, int(escala_maxima) + 1)),
                young=young,
                poisson=poisson,
                espessura=espessura,
                tipo_ep=tipo_ep,
                quadratura=quadratura,
                P=P,
                q1=q1,
                q2=q2,
                x_alvo=float(x_alvo),
                progresso=progresso,
            )
        except RuntimeError as erro:
            barra.empty()
            st.error(str(erro), icon=":material/error:")
            return

        barra.empty()
        st.session_state["convergencia"] = {"parametros": parametros, "tabela": tabela}

    estudo = st.session_state.get("convergencia")
    if not estudo:
        return
    if estudo["parametros"] != parametros:
        st.info(
            "Os dados, o elemento ou o ponto mudaram. Carregue em **Calcular convergência** "
            "outra vez.",
            icon=":material/sync:",
        )
        return

    tabela = estudo["tabela"]
    if tabela.empty:
        st.warning("Não foi possível calcular nenhuma malha.", icon=":material/warning:")
        return
    _mostrar_convergencia(tabela, L, elemento)


def _apresentacao() -> Path | None:
    """PDF da apresentação que estiver na pasta da chapa."""
    candidatos = sorted(PASTA_CHAPA.glob("Apresenta*.pdf")) or sorted(PASTA_CHAPA.glob("*.pdf"))
    return candidatos[0] if candidatos else None


def _botao_apresentacao() -> None:
    ficheiro = _apresentacao()
    if ficheiro is None:
        return
    st.download_button(
        "Apresentação",
        data=ficheiro.read_bytes(),
        file_name=ficheiro.name,
        mime="application/pdf",
        icon=":material/picture_as_pdf:",
        width="stretch",
        key="descarregar_apresentacao",
    )


def main() -> None:
    st.set_page_config(page_title="Malhas MEF — chapa", layout="wide")
    cabecalho, canto = st.columns([6, 1], vertical_alignment="center")
    with cabecalho:
        st.title("Gerador de malhas — chapa")
        st.caption(
            "Os dois exercícios de viga com malha automática. O ficheiro gerado é lido por "
            "`04_Chapa/MEFBidimensional.py`."
        )
    with canto:
        _botao_apresentacao()

    _seccao_problema()
    chave = st.session_state.get("problema")
    if chave is None:
        st.info("Escolha um dos exercícios para continuar.", icon=":material/touch_app:")
        st.stop()

    L, h, a, espessura, young, poisson, tipo_ep, P, q1, q2 = _seccao_dados(chave)
    elemento, esquema, escala, quadratura = _seccao_malha()

    malha_gerada = malha.gerar_malha(chave, L, h, a, elemento, esquema, escala)
    if chave == "engastada":
        cargas = malha.carga_pontual(malha_gerada, L, h, P)
        apoios = malha.apoios_engastada(malha_gerada)
    else:
        cargas = malha.carga_linear(malha_gerada, h, L, q1, q2)
        apoios = malha.apoios_biapoiada(malha_gerada, L, a)

    st.subheader("Malha gerada")
    colunas = st.columns(4)
    colunas[0].metric("Nós", malha_gerada.n_nos)
    colunas[1].metric("Elementos", malha_gerada.n_elementos)
    colunas[2].metric("Cargas nodais", len(cargas))
    colunas[3].metric("Restrições", len(apoios))
    st.caption("Contorno dos elementos (cinza), nós (azul), apoios (verde) e carga (vermelho).")
    st.altair_chart(
        _grafico(malha_gerada, apoios, chave, h, L, q1, q2),
        width="stretch",
        alt=(
            f"Malha de {malha_gerada.n_elementos} elementos {elemento} na "
            f"{PROBLEMAS[chave]['titulo'].lower()}"
        ),
    )

    if 2 * malha_gerada.n_nos > 3000:
        st.warning(
            f"São {2 * malha_gerada.n_nos} graus de liberdade. O programa de cálculo resolve "
            "o sistema com uma matriz densa e pode demorar bastante.",
            icon=":material/hourglass:",
        )

    st.subheader("Ficheiro de entrada")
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
        titulo=f"{PROBLEMAS[chave]['titulo']} — {esquema}, escala {escala}",
    )
    nome = _nome_input()
    destino = PASTA_CHAPA / nome
    st.caption(f"Destino: `{destino.relative_to(RAIZ)}`")

    colunas = st.columns(2, vertical_alignment="bottom")
    with colunas[0]:
        if st.button(
            f"Gerar {nome}",
            type="primary",
            icon=":material/save:",
            width="stretch",
            key="gerar",
        ):
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8", newline="\n")
            st.success(f"`{nome}` gravado em `{PASTA_CHAPA.name}`.", icon=":material/check_circle:")
    with colunas[1]:
        st.download_button(
            "Descarregar",
            data=texto.encode("utf-8"),
            file_name=nome,
            mime="text/plain",
            icon=":material/download:",
            width="stretch",
        )

    linhas = texto.splitlines()
    with st.expander(f"Pré-visualização do ficheiro ({len(linhas)} linhas)"):
        if len(linhas) > 400:
            st.code("\n".join(linhas[:200]), language="text", line_numbers=True)
            st.caption(f"Mostradas as primeiras 200 de {len(linhas)} linhas.")
        else:
            st.code(texto, language="text", line_numbers=True)

    _seccao_resultados(texto, nome, destino, L)

    _seccao_convergencia(
        chave,
        L,
        h,
        a,
        elemento,
        esquema,
        quadratura,
        tipo_ep,
        young,
        poisson,
        espessura,
        P,
        q1,
        q2,
    )


if __name__ == "__main__":
    main()



