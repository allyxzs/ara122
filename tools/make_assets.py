#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 122 com PIL.

Cena: painel preto com neon roxo — dado gigante herói, frequência de
caras em número enorme, curva de convergência e risco traduzido.
No GIF, os lançamentos crescem de 10 a 100 mil e a frequência assenta
nos 50%. Dados reais do núcleo (semente 122).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from probabilidade_intuitiva import core  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
L, A = 1280, 800
FUNDO = (6, 3, 13)
VIDRO = (24, 14, 44)
BORDA = (90, 64, 150)
TEXTO = (243, 234, 255)
SUAVE = (185, 163, 227)
ROXO = (167, 139, 250)
ROSA = (255, 110, 231)
LIMA = (124, 252, 154)
PONTOS = {1: [(50, 50)], 2: [(28, 28), (72, 72)], 3: [(26, 26), (50, 50), (74, 74)],
          4: [(28, 28), (72, 28), (28, 72), (72, 72)],
          5: [(26, 26), (74, 26), (50, 50), (26, 74), (74, 74)],
          6: [(28, 24), (72, 24), (28, 50), (72, 50), (28, 76), (72, 76)]}


def fonte(tamanho, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    caminho = "/usr/share/fonts/truetype/dejavu/" + nome
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def pct(f, casas=1):
    return f"{f * 100:.{casas}f}%".replace(".", ",")


def serie(n_max):
    gerador = core.Gerador(core.SEMENTE_PADRAO)
    caras = 0
    pontos = []
    for i in range(1, n_max + 1):
        if gerador.proximo() < 0.5:
            caras += 1
        if i >= 10 and (i == n_max or int(math.log10(i) * 8) != int(math.log10(i - 1) * 8)):
            pontos.append((i, caras / i))
    return caras, pontos


def dado(dr, x, y, tamanho, face):
    for i in range(tamanho):
        t = i / tamanho
        cor = (int(124 + (217 - 124) * t), int(58 + (70 - 58) * t),
               int(237 + (239 - 237) * t))
        dr.line([(x + i, y), (x + i, y + tamanho)], fill=cor)
    mascara = Image.new("L", (tamanho, tamanho), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, tamanho, tamanho], 36, fill=255)
    return mascara


def cena(n_max, face=6):
    caras, pontos = serie(n_max)
    freq = caras / n_max
    img = Image.new("RGB", (L, A), FUNDO)
    dr = ImageDraw.Draw(img, "RGBA")
    dr.ellipse([760, -340, 1440, 300], fill=(46, 16, 101, 110))
    dr.ellipse([-280, 500, 420, 980], fill=(27, 15, 51, 100))
    dr.rounded_rectangle([48, 40, 118, 110], 18, fill=(124, 58, 237))
    dr.text((57, 60), "122", font=fonte(26, True), fill=(255, 255, 255))
    dr.text((136, 44), "Probabilidade Intuitiva", font=fonte(38, True), fill=TEXTO)
    dr.text((138, 90), "Chance e risco com exemplos reais", font=fonte(20), fill=SUAVE)
    for i, rotulo in enumerate(["Simulador", "API demo", "Saúde"]):
        x = 876 + i * 124
        dr.rounded_rectangle([x, 52, x + 112, 94], 21,
                             fill=ROSA if i == 0 else VIDRO, outline=BORDA)
        dr.text((x + 14, 62), rotulo, font=fonte(16, i == 0),
                fill=(22, 10, 46) if i == 0 else SUAVE)

    # cartão herói
    dr.rounded_rectangle([48, 140, 760, 712], 24, fill=VIDRO, outline=BORDA, width=2)
    mascara = dado(dr, 84, 176, 190, face)
    img.paste(Image.new("RGB", (190, 190), VIDRO), (84, 176),
              Image.eval(mascara, lambda v: 255 - v))
    dr = ImageDraw.Draw(img, "RGBA")
    for px, py in PONTOS[face]:
        cx, cy = 84 + px * 1.9, 176 + py * 1.9
        dr.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=TEXTO)
    dr.text((308, 190), "FREQUÊNCIA DE CARAS", font=fonte(16, True), fill=SUAVE)
    dr.text((306, 216), pct(freq, 2), font=fonte(88, True), fill=ROSA)
    dr.text((308, 322), f"teórico 50% · {n_max:,} jogadas · semente 122".replace(",", "."),
            font=fonte(18), fill=SUAVE)
    # curva
    caixa = (84, 400, 724, 600)
    dr.rounded_rectangle(caixa, 18, fill=(10, 5, 22), outline=BORDA)
    esq, dir_, topo, base = caixa[0] + 52, caixa[2] - 18, caixa[1] + 18, caixa[3] - 34
    margem = max(0.06, max(abs(f - 0.5) for _, f in pontos) * 1.15)
    ymin, ymax = 0.5 - margem, 0.5 + margem

    def x_de(n):
        return esq + (math.log10(max(10, n)) - 1) / 4 * (dir_ - esq)

    def y_de(f):
        return topo + (ymax - f) / (ymax - ymin) * (base - topo)

    y50 = y_de(0.5)
    for x in range(int(esq), int(dir_), 14):
        dr.line([(x, y50), (x + 7, y50)], fill=LIMA, width=2)
    dr.text((caixa[0] + 10, y50 - 10), "50%", font=fonte(15, True), fill=LIMA)
    pts = [(x_de(n), y_de(f)) for n, f in pontos]
    if len(pts) > 1:
        dr.line(pts, fill=ROSA, width=4, joint="curve")
    dr.ellipse([pts[-1][0] - 7, pts[-1][1] - 7, pts[-1][0] + 7, pts[-1][1] + 7], fill=ROSA)
    dr.text((dir_ - 210, caixa[3] - 28), "lançamentos (log)", font=fonte(15), fill=SUAVE)
    # métricas
    for i, (rotulo, valor) in enumerate([
            ("SUCESSOS", f"{caras:,}".replace(",", ".")),
            ("ESPERADO", f"{n_max // 2:,}".replace(",", ".")),
            ("DESVIO", pct(abs(freq - 0.5), 2))]):
        x = 84 + i * 216
        dr.rounded_rectangle([x, 622, x + 200, 688], 16, fill=(16, 8, 32), outline=BORDA)
        dr.text((x + 18, 634), rotulo, font=fonte(13, True), fill=SUAVE)
        dr.text((x + 18, 652), valor, font=fonte(28, True), fill=TEXTO)

    # risco traduzido
    dr.rounded_rectangle([788, 140, 1232, 712], 24, fill=VIDRO, outline=BORDA, width=2)
    dr.text((820, 164), "Risco traduzido", font=fonte(28, True), fill=TEXTO)
    exemplos = core.demo()["exemplos_reais"]
    y = 208
    for e in exemplos:
        dr.text((820, y), e["traducao"]["porcentagem"], font=fonte(25, True), fill=ROXO)
        nome = e["nome"]
        if len(nome) > 34:
            nome = nome[:33] + "…"
        dr.text((820, y + 36), nome, font=fonte(17), fill=TEXTO)
        dr.text((820, y + 58), f"1 em {core._um_em_texto(e['traducao']['um_em'])}",
                font=fonte(15), fill=SUAVE)
        y += 80
        if e is not exemplos[-1]:
            dr.line([(820, y - 8), (1200, y - 8)], fill=(60, 42, 94))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(10000, 6).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(n, face) for n, face in
               [(10, 3), (50, 5), (100, 2), (500, 6), (1000, 4),
                (5000, 1), (10000, 6), (50000, 5), (100000, 6), (100000, 6)]]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=520, loop=0)
    print("print.png e demo.gif gerados")


if __name__ == "__main__":
    main()
