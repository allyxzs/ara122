"""Gráfico SVG determinístico: a frequência de caras convergindo para
50% conforme os lançamentos crescem (escala log no eixo x)."""
import math

from . import core


def gerar_grafico():
    moeda = core.simular_moeda(100000)
    # série densa para a curva, com a mesma semente
    gerador = core.Gerador(core.SEMENTE_PADRAO)
    caras = 0
    pontos = []
    for i in range(1, 100001):
        if gerador.proximo() < 0.5:
            caras += 1
        if i in (10, 20, 40, 70, 120, 200, 350, 600, 1000, 1800, 3200,
                 5600, 10000, 18000, 32000, 56000, 100000):
            pontos.append((i, caras / i))
    L, A = 880, 460
    esq, dir_, topo, base = 70, 34, 84, 64
    larg, alt = L - esq - dir_, A - topo - base
    ymin, ymax = 0.35, 0.65

    def x_de(n):
        return esq + (math.log10(n) - 1) / 4 * larg

    def y_de(f):
        return topo + (ymax - f) / (ymax - ymin) * alt

    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{A}" viewBox="0 0 {L} {A}" role="img">',
        '<defs><linearGradient id="fundo" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0a0614"/><stop offset="1" stop-color="#1b0f33"/></linearGradient>'
        '<linearGradient id="linha" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#b388ff"/><stop offset="1" stop-color="#ff6ee7"/></linearGradient></defs>',
        f'<rect width="{L}" height="{A}" rx="18" fill="url(#fundo)"/>',
        '<text x="70" y="42" font-family="DejaVu Sans, sans-serif" font-size="24" '
        'font-weight="bold" fill="#f3eaff">ARA 122 · a frequência converge, a moeda não compensa</text>',
        f'<text x="70" y="66" font-family="DejaVu Sans, sans-serif" font-size="14" fill="#b9a3e3">'
        f'caras em até 100 mil lançamentos · semente {core.SEMENTE_PADRAO} · '
        f'final {moeda["frequencia_caras"]:.2%}</text>',
    ]
    for f in (0.4, 0.45, 0.5, 0.55, 0.6):
        y = y_de(f)
        cor = "#7cfc9a" if f == 0.5 else "#3a2a5e"
        largura = 2.5 if f == 0.5 else 1
        tracejado = ' stroke-dasharray="7 5"' if f == 0.5 else ""
        partes.append(f'<line x1="{esq}" y1="{y:.1f}" x2="{L - dir_}" y2="{y:.1f}" '
                      f'stroke="{cor}" stroke-width="{largura}"{tracejado}/>')
        partes.append(f'<text x="{esq - 10}" y="{y + 5:.1f}" text-anchor="end" '
                      f'font-family="DejaVu Sans, sans-serif" font-size="13" '
                      f'fill="{"#7cfc9a" if f == 0.5 else "#b9a3e3"}">{core._pct(f, 0)}</text>')
    caminho = " ".join(f"{'M' if i == 0 else 'L'}{x_de(n):.1f},{y_de(f):.1f}"
                       for i, (n, f) in enumerate(pontos))
    partes.append(f'<path d="{caminho}" fill="none" stroke="url(#linha)" stroke-width="3.5" '
                  'stroke-linejoin="round" stroke-linecap="round"/>')
    for n, f in pontos[::4] + [pontos[-1]]:
        partes.append(f'<circle cx="{x_de(n):.1f}" cy="{y_de(f):.1f}" r="5" fill="#ff6ee7"/>')
        partes.append(f'<text x="{x_de(n):.1f}" y="{A - 36}" text-anchor="middle" '
                      f'font-family="DejaVu Sans, sans-serif" font-size="12" fill="#b9a3e3">'
                      f'{n // 1000}k' if n >= 1000 else
                      f'<text x="{x_de(n):.1f}" y="{A - 36}" text-anchor="middle" '
                      f'font-family="DejaVu Sans, sans-serif" font-size="12" fill="#b9a3e3">{n}</text>')
    partes.append(f'<text x="{L - dir_}" y="{A - 14}" text-anchor="end" '
                  'font-family="DejaVu Sans, sans-serif" font-size="13" fill="#b9a3e3">'
                  'lançamentos (escala log)</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
