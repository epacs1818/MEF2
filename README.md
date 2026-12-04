# MEF — Método dos Elementos Finitos

Material da disciplina de Introdução ao Método dos Elementos Finitos (programação de
elementos estruturais em Python + teoria, listas e livro de referência).

Organização feita por **elemento estrutural** (do mais simples para o mais complexo),
com os programas de cada tópico agrupados e cada um com o seu próprio `Input.txt`
executável.

---

## Estrutura

```
MEF/
├── README.md                       ← este ficheiro
├── app.py                          ← gerador do ficheiro de dados (Streamlit)
├── Listas/                         ← listas de exercícios
├── Livro/                          ← bibliografia
│
├── 01_Mola/                        ← sistema de molas (1 GL por nó)
├── 02_Trelica_Plana/               ← treliça plana (2 GL por nó)
├── 03_Portico_Plano/               ← pórtico plano (3 GL por nó)
└── 04_Chapa/                       ← chapa em estado plano (EPD/EPT, 2 GL por nó)
    ├── MEFBidimensional.py         ← programa de sala (Q4; Q8/Q9/T3/T6/T10 por completar)
    └── Input_Q4_160.txt            ← dados (12 nós, 5 elementos Q4)
```

Fica **uma única versão** de cada programa, a mais recente. As versões antigas
foram afastadas para `..\_versoes_antigas\`, fora deste projecto.

---

## Mapa: ficheiro → programa

| Pasta | Programa | Ficheiro de dados | Elemento / matéria | Estado |
|---|---|---|---|---|
| `01_Mola` | `InvestMola.py` | `Input.txt` | Molas (1 GL/nó) — montagem de rigidez, CC, resolução | Corre |
| `02_Trelica_Plana` | `Trelica (2).py` | `Input.txt` | Treliça plana (2 GL/nó) — deslocamentos, reações e esforços normais | Corre |
| `03_Portico_Plano` | `Portico.py` | `Input.txt` | Pórtico plano (3 GL/nó: axial + flexão) | Corre (só cargas nodais) |
| `04_Chapa` | `MEFBidimensional.py` | `Input_Q4_160.txt` | Chapa EPD/EPT (2 GL/nó) — Q4 com Gauss, pós-processamento em `Output.ogl` | Corre só com Q4 |
| raiz | `app.py` | escreve o ficheiro de cada programa | Interface Streamlit que gera os dados (valida e pré-visualiza) | Corre |

Documentos:

| Pasta | Ficheiro |
|---|---|
| `Listas` | `Lista_01_IMEF.pdf`, `Lista_02_IMEF.pdf`, `Lista_03_IMEF.pdf` |
| `Livro` | `(2013, Alves Filho) Elementos Finitos A base da tecnologia CAE.pdf` |
| `..\` (raiz do download) | `Orientaes_do_trabalho.txt` — enunciado do trabalho de chapa |

---

## Como executar

Cada programa abre o seu ficheiro de dados **por caminho relativo**, ou seja, no
directório de trabalho actual. É obrigatório entrar primeiro na pasta do programa:

| Pasta | Ficheiro lido | Programa |
|---|---|---|
| `01_Mola` | `Input.txt` | `python "InvestMola.py"` |
| `02_Trelica_Plana` | `Input.txt` | `python "Trelica (2).py"` |
| `03_Portico_Plano` | `Input.txt` | `python "Portico.py"` |
| `04_Chapa` | `Input_Q4_160.txt` | `python "MEFBidimensional.py"` |

```powershell
cd "C:\Users\Kaichou\Downloads\MEF\MEF-main\MEF-main\02_Trelica_Plana"
python "Trelica (2).py"
```

Requisitos: Python 3 + NumPy (testado com Python 3.14.6 e NumPy 2.5.4) e, para o `app.py`,
também Streamlit + pandas.

O `04_Chapa/MEFBidimensional.py` escreve o pós-processamento **`Output.ogl`** (no
directório de trabalho) com deslocamentos, deformações e tensões, para o AcadView.

## Gerar os dados com o `app.py`

```powershell
cd "C:\Users\Kaichou\Downloads\MEF\MEF-main\MEF-main"
streamlit run app.py
```

Escolhe-se o programa no `st.segmented_control` do topo, preenchem-se as tabelas (nós e
cargas, elementos, materiais, secções, condições de contorno), confere-se a
pré-visualização e carrega-se em **Gerar Input.txt**. O ficheiro é escrito na pasta do
programa com o nome que ele espera — `Input.txt` ou `Input_Q4_160.txt`, descoberto no
`open(...)` do próprio programa — ou em `Generated/`, se assim se preferir.

---

## Formato dos ficheiros de entrada

Os ficheiros seguem um padrão de blocos separados por linhas de `====`, lidos
sequencialmente com `readline()` na mesma ordem em que aparecem. O **nome** do ficheiro
depende do programa (`Input.txt` ou `Input_Q4_160.txt`), mas o formato é o mesmo:

1. **DADOS GERAIS** — `nnos`, `nelems` (+ na chapa: `n_nos_elem`, `tipo_EP`)
2. **MATERIAIS** — `nmats` e depois `mat, const` (mola/treliça/pórtico) ou
   `mat, young, poisson` (chapa)
3. **SECOES TRANSVERSAIS** — `nsect` e depois `secao, area` (treliça),
   `secao, area, inercia` (pórtico) ou `secao, espessura` (chapa); a mola não tem secções
4. **COORDENADAS** — `no, coord_x, coord_y` (treliça, pórtico e chapa; a mola não tem)
5. **ELEMENTOS** — `elem, no1, no2, material, secao` (barras) ou
   `elem, no1..n_nos_elem, material, secao` (chapa)
6. **CARREGAMENTOS** — `ncar` e depois `no, dir, val`
7. **CONDIÇÕES DE CONTORNO** — `n_cond_cont` e depois `no, dir, tipo, valor`

> ⚠️ **Não troque os ficheiros de dados entre pastas.** Cada programa lê um número fixo
> de linhas e de colunas; um ficheiro com blocos a mais ou a menos faz o parser ler a
> linha errada (sem dar erro, apenas resultados absurdos).

Diferenças entre os ficheiros de dados que estão no repositório:

| Pasta | Nós / elementos | Materiais | Secções | Coordenadas | Extras |
|---|---|---|---|---|---|
| `01_Mola` | 5 / 6 | 6 (`const` = rigidez da mola) | — | — | — |
| `02_Trelica_Plana` | 15 / 27 | 1 (`const` = E) | 3 (`area`) | Sim | — |
| `03_Portico_Plano` | 7 / 6 | 2 (`const` = E) | 3 (`area`, `inercia`) | Sim | colunas de carga distribuída |
| `04_Chapa` | 12 / 5 | 1 (`young`, `poisson`) | 1 (`espessura`) | Sim | `tipo de elemento` + `n_pont_int` |

---

## Notas e limitações (encontradas ao executar o código)

**`01_Mola/InvestMola.py`**
- Cada nó tem 1 único grau de liberdade (`ngl = 1 * nnos`).
- Aplicação de CC: só trata o tipo **1 (rigidez/apoio)**; o tipo **2 (mola)** referido no
  cabeçalho do `Input.txt` **não está implementado** (o `if` testa apenas `cc[ilin] == 1`).
- Usa `np.linalg.inv` e depois `np.linalg.solve` (o resultado é impresso duas vezes).

**`02_Trelica_Plana/Trelica (2).py`**
- Versão corrigida: `reacoes = np.dot(k_estr, desl) - f_estr` e
  `forca_normal = -f_int_elem[0]` (positivo = tração). É a única versão que fica na pasta.
- Tem um print de demonstração que obriga a `nsect ≥ 3` (`area[2]`) e a `nelems ≥ 3`
  (`matriz_rotacao(coord, 2, inc)`); o `app.py` completa as secções e avisa.

**`03_Portico_Plano/Portico.py`**
- Lê os elementos com **apenas 5 colunas** (`elem, no1, no2, material, secao`), por isso
  as colunas de **carga distribuída** do `Input.txt` (`tipo_car_distr`, `qx1`, `qx2`,
  `qy1`, `qy2`) são **ignoradas** — o programa só considera cargas nodais.
- `reacoes = np.zeros((2*nnos))` é uma linha inútil (logo é reatribuída com `3*nnos`).
- `forca_interna()` devolve apenas o último elemento calculado (o `f_int_elem` é
  sobrescrito dentro do ciclo).
- O programa com cargas distribuídas (cargas nodais equivalentes) não está nesta pasta.

**`04_Chapa/MEFBidimensional.py`** (versão desenvolvida em sala)
- Lê **`Input_Q4_160.txt`** (nome fixo no `open(...)` da linha 3; o `app.py` descobre-o
  automaticamente, para não haver dúvidas sobre o nome a gravar).
- Está implementado **apenas o Q4** (Gauss 2×2). `Q8`, `Q9`, `T3`, `T6` e `T10` estão com
  `pass` nas funções de forma, nas derivadas, na matriz `B` e na quadratura — é o item 1 do
  `Orientaes_do_trabalho.txt`. A quadratura de **Hammer** também está com `pass`, logo
  qualquer elemento triangular falha na execução.
- Escreve **`Output.ogl`** com coordenadas, deslocamentos, `eps_x`/`eps_y`/`gama_xy` e
  `sig_x`/`sig_y`/`tal_xy`, para visualização no AcadView.
- O `Input_Q4_160.txt` incluído é o exemplo de 12 nós / 5 quadriláteros (viga com
  deslocamento vertical de −1,0×10⁴ no nó 12).

---

## Notas sobre a organização

- Os nomes dos programas foram **mantidos** como o professor os forneceu; só as pastas
  e este README explicam a matéria de cada um.
- Ficou **uma única versão** de cada programa. Foram afastadas para
  `..\_versoes_antigas\` (fora do projecto): `Trelica (1).py`, `esqueleto\`,
  `Input_exemplo_4nos_6barras.txt`, `1_constitutiva\`, `2_quadrilatero_4_nos\` e
  `3_historico\`. Pode apagar-se essa pasta quando já não fizer falta.
- A pasta `04_MEF_2D` passou a chamar-se **`04_Chapa`** e o `Input.txt` de lá foi
  renomeado para **`Input_Q4_160.txt`**, o nome que o programa de sala abre.
- Foram removidos 2 ficheiros duplicados exatos (mesmo MD5): `Input (2).txt`
  (= `Input (1).txt`) e `Input (6).txt` (= `Input (5).txt`).
- Os PDFs foram renomeados para corrigir acentos quebrados no download
  (`Integrao_Numrica` → `Integracao_Numerica`, `Programao_TreliasPlanas` → `Programacao_Trelicas_Planas`)
  e para remover o sufixo `(1)` do download.


#
