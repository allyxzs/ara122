"""Núcleo do ARA 122 Probabilidade Intuitiva.

Chance e risco explicados com exemplos reais: moeda e dado simulados
com semente fixa (determinístico), probabilidade teórica de eventos,
combinação/binomial, e a tradução de porcentagens para "1 em N" —
que é como o cérebro entende risco. Só biblioteca padrão.
"""
import math
from fractions import Fraction

VERSAO = "1.0.0"
PORTA_PADRAO = 1220
DATA_REFERENCIA = "2026-12-16"
SEMENTE_PADRAO = 122


class ErroProbabilidade(ValueError):
    pass


def _pct(fracao, casas=2):
    return f"{fracao * 100:.{casas}f}%".replace(".", ",")


def _um_em_texto(um_em):
    if abs(um_em - round(um_em)) < 0.05:
        return f"{round(um_em):,}".replace(",", ".")
    if um_em < 10:
        return f"{um_em:.1f}".replace(".", ",")
    return f"{um_em:,.0f}".replace(",", ".")


class Gerador:
    """LCG clássico (Numerical Recipes) — mesma sequência em qualquer
    máquina e fácil de reproduzir no JavaScript da página."""

    def __init__(self, semente=SEMENTE_PADRAO):
        self.estado = int(semente) % (2 ** 32) or 1

    def proximo(self):
        self.estado = (1664525 * self.estado + 1013904223) % (2 ** 32)
        return self.estado / 2 ** 32

    def inteiro(self, lados):
        return int(self.proximo() * lados) + 1


def _validar_lancamentos(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1 or n > 1_000_000:
        raise ErroProbabilidade("lançamentos precisa ser um inteiro entre 1 e 1000000")
    return n


def simular_moeda(lancamentos=1000, semente=SEMENTE_PADRAO):
    """Joga a moeda e devolve a frequência de caras convergindo para 50%."""
    _validar_lancamentos(lancamentos)
    gerador = Gerador(semente)
    caras = 0
    marcos = []
    alvos = {10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, lancamentos}
    for i in range(1, lancamentos + 1):
        if gerador.proximo() < 0.5:
            caras += 1
        if i in alvos:
            marcos.append({"lancamentos": i, "caras": caras,
                           "frequencia": round(caras / i, 4)})
    return {
        "experimento": "moeda",
        "lancamentos": lancamentos,
        "semente": semente,
        "caras": caras,
        "coroas": lancamentos - caras,
        "frequencia_caras": round(caras / lancamentos, 4),
        "teorica": 0.5,
        "desvio": round(abs(caras / lancamentos - 0.5), 4),
        "marcos": marcos,
        "leitura": (
            f"Em {lancamentos} lançamentos saíram {caras} caras "
            f"({_pct(caras / lancamentos, 1)}). A moeda não \"compensa\" o passado: "
            "quem converge é a frequência, pela lei dos grandes números — "
            "e ela converge devagar, na raiz quadrada do número de jogadas."
        ),
    }


def simular_dado(lancamentos=6000, lados=6, semente=SEMENTE_PADRAO):
    _validar_lancamentos(lancamentos)
    if not isinstance(lados, int) or lados < 2 or lados > 100:
        raise ErroProbabilidade("lados precisa ser um inteiro entre 2 e 100")
    gerador = Gerador(semente)
    contagens = {face: 0 for face in range(1, lados + 1)}
    for _ in range(lancamentos):
        contagens[gerador.inteiro(lados)] += 1
    return {
        "experimento": "dado",
        "lados": lados,
        "lancamentos": lancamentos,
        "semente": semente,
        "contagens": {str(f): c for f, c in contagens.items()},
        "frequencias": {str(f): round(c / lancamentos, 4) for f, c in contagens.items()},
        "esperado_por_face": round(lancamentos / lados, 1),
        "teorica": round(1 / lados, 4),
        "leitura": (
            f"Cada face deveria sair ~{lancamentos / lados:.0f} vezes em "
            f"{lancamentos} jogadas ({_pct(1 / lados, 1)} cada). Desvios de alguns "
            "por cento são o normal — dado honesto não sai perfeitinho."
        ),
    }


def probabilidade_soma_dados(soma, dados=2, lados=6):
    """Probabilidade exata (fração) da soma de N dados, por enumeração."""
    if not isinstance(dados, int) or dados < 1 or dados > 6:
        raise ErroProbabilidade("dados precisa ser um inteiro entre 1 e 6")
    if not isinstance(lados, int) or lados < 2 or lados > 20:
        raise ErroProbabilidade("lados precisa ser um inteiro entre 2 e 20")
    distribuicao = {0: 1}
    for _ in range(dados):
        nova = {}
        for total, maneiras in distribuicao.items():
            for face in range(1, lados + 1):
                nova[total + face] = nova.get(total + face, 0) + maneiras
        distribuicao = nova
    total_maneiras = lados ** dados
    maneiras = distribuicao.get(soma, 0)
    fracao = Fraction(maneiras, total_maneiras)
    return {
        "soma": soma, "dados": dados, "lados": lados,
        "maneiras": maneiras, "total": total_maneiras,
        "fracao": f"{fracao.numerator}/{fracao.denominator}",
        "probabilidade": round(maneiras / total_maneiras, 4),
        "distribuicao": {str(s): round(m / total_maneiras, 4)
                         for s, m in sorted(distribuicao.items())},
    }


def combinacao(n, k):
    if not (isinstance(n, int) and isinstance(k, int)) or n < 0 or k < 0 or k > n:
        raise ErroProbabilidade("combinação pede inteiros com 0 <= k <= n")
    return math.comb(n, k)


def probabilidade_binomial(sucessos, tentativas, p):
    """P(exatamente k sucessos em n tentativas independentes com prob. p)."""
    if not (isinstance(sucessos, int) and isinstance(tentativas, int)):
        raise ErroProbabilidade("sucessos e tentativas precisam ser inteiros")
    if tentativas < 0 or sucessos < 0 or sucessos > tentativas:
        raise ErroProbabilidade("é preciso 0 <= sucessos <= tentativas")
    if not (0.0 <= p <= 1.0):
        raise ErroProbabilidade("p precisa estar entre 0 e 1")
    prob = math.comb(tentativas, sucessos) * p ** sucessos * (1 - p) ** (tentativas - sucessos)
    pelo_menos_um = 1 - (1 - p) ** tentativas
    return {
        "sucessos": sucessos, "tentativas": tentativas, "p": p,
        "probabilidade_exata": round(prob, 6),
        "probabilidade_pelo_menos_um": round(pelo_menos_um, 6),
        "esperado": round(tentativas * p, 2),
    }


def traduzir_risco(probabilidade):
    """Traduz probabilidade para as formas que o cérebro entende."""
    if not (0.0 <= probabilidade <= 1.0):
        raise ErroProbabilidade("probabilidade precisa estar entre 0 e 1")
    if probabilidade == 0:
        return {"probabilidade": 0, "porcentagem": "0%", "um_em": None,
                "leitura": "Impossível (neste modelo)."}
    um_em = 1 / probabilidade
    pct = probabilidade * 100
    porcentagem = (f"{pct:.6f}%".replace(".", ",") if pct < 0.01
                   else f"{pct:.4g}%".replace(".", ","))
    return {
        "probabilidade": round(probabilidade, 8),
        "porcentagem": porcentagem,
        "um_em": round(um_em, 1),
        "leitura": (
            f"{porcentagem} é o mesmo que, em média, "
            f"1 em cada {_um_em_texto(um_em)} tentativas."
        ),
    }


# Exemplos reais (ordens de grandeza públicas e estáveis, para intuição).
EXEMPLOS_REAIS = [
    {"nome": "Cara numa moeda honesta", "probabilidade": 0.5,
     "nota": "o 50% mais honesto que existe"},
    {"nome": "Sair 6 num dado", "probabilidade": 1 / 6,
     "nota": "em 6 jogadas, chance de NÃO sair nenhum 6 é 33%"},
    {"nome": "Soma 7 com dois dados", "probabilidade": 6 / 36,
     "nota": "a soma mais provável do jogo de tabuleiro"},
    {"nome": "Pelo menos um 6 em 4 jogadas de dado", "probabilidade": 1 - (5 / 6) ** 4,
     "nota": "o problema que fez Pascal e Fermat inventarem a probabilidade"},
    {"nome": "Chuva num dia com previsão de 30%", "probabilidade": 0.30,
     "nota": "30% não é \"provavelmente não\": em 10 dias assim, chove em ~3"},
    {"nome": "Acertar a sena (6 de 60)", "probabilidade": 1 / math.comb(60, 6),
     "nota": "jogar toda semana por 80 anos ainda deixa a chance abaixo de 0,01%"},
]


def demo():
    moeda = simular_moeda(10000)
    dado = simular_dado(6000)
    soma7 = probabilidade_soma_dados(7)
    return {
        "agente": "ara122",
        "data_referencia": DATA_REFERENCIA,
        "semente": SEMENTE_PADRAO,
        "moeda": moeda,
        "dado": dado,
        "soma_dois_dados": soma7,
        "exemplos_reais": [
            {**e, **{"traducao": traduzir_risco(e["probabilidade"])}}
            for e in EXEMPLOS_REAIS
        ],
        "armadilha": (
            "Falácia do jogador: depois de 5 caras seguidas, a próxima jogada "
            "continua 50/50. A moeda não tem memória nem dívida — quem tem "
            "memória é a frequência acumulada, e ela converge sem \"compensar\"."
        ),
    }


def relatorio_demo(d=None):
    d = d or demo()
    m, dado, soma = d["moeda"], d["dado"], d["soma_dois_dados"]
    linhas = [
        f"ARA 122 · Probabilidade Intuitiva — demo de {d['data_referencia']} (semente {d['semente']})",
        "",
        f"Moeda jogada {m['lancamentos']} vezes: {m['caras']} caras "
        f"({_pct(m['frequencia_caras'])}), {m['coroas']} coroas. Teórico: 50%.",
        "Convergência da frequência de caras:",
    ]
    for marco in m["marcos"]:
        barra = "█" * round(marco["frequencia"] * 40)
        linhas.append(f"  n={marco['lancamentos']:>6}  {_pct(marco['frequencia'])}  {barra}")
    linhas += [
        "",
        f"Dado de {dado['lados']} lados jogado {dado['lancamentos']} vezes "
        f"(esperado ~{dado['esperado_por_face']:.0f} por face):",
    ]
    for face, qtd in dado["contagens"].items():
        linhas.append(f"  face {face}: {qtd:>5}  ({_pct(dado['frequencias'][face])})  "
                      + "█" * round(qtd / dado["lancamentos"] * 120))
    linhas += [
        "",
        f"Soma 7 com dois dados: {soma['maneiras']} de {soma['total']} maneiras "
        f"= {soma['fracao']} = {_pct(soma['probabilidade'])}.",
        "",
        "Risco traduzido (exemplos reais):",
    ]
    for e in d["exemplos_reais"]:
        linhas.append(f"  {e['nome']}: {e['traducao']['porcentagem']} "
                      f"(1 em {_um_em_texto(e['traducao']['um_em'])}) — {e['nota']}")
    linhas += ["", f"⚠ {d['armadilha']}"]
    return "\n".join(linhas) + "\n"
