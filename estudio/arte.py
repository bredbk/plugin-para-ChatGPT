"""Ilustração vetorial em coordenadas de palco de 360 × 640."""

import os
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import skia as sk

from .poses import piscar, pose

FONTE = Path(__file__).parent / "fontes" / "DejaVuSans-Bold.ttf"

TINTA = "#322940"
CREME = "#FFF3DB"
ROSA = "#F27169"
VERDE = "#24796F"


def cor(hexadecimal):
    return int("ff" + hexadecimal[1:], 16)


@lru_cache(128)
def tinta(c, w=0):
    p = sk.Paint(Color=cor(c), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


class Tela:
    def __init__(self, canvas):
        self.c = canvas
        # A fonte vem junto para o vídeo sair igual em qualquer computador.
        fonte = os.getenv("GATOS_FONTE") or str(FONTE)
        self.tipo = sk.Typeface.MakeFromFile(fonte)
        if not self.tipo:
            raise ValueError(f"Fonte não encontrada: {fonte}. Confira GATOS_FONTE.")

    def oval(self, x, y, a, b, k):
        self.c.drawOval(sk.Rect.MakeXYWH(x - a, y - b, 2 * a, 2 * b), tinta(k))

    def caixa(self, x, y, a, b, r, k):
        self.c.drawRoundRect(sk.Rect.MakeXYWH(x, y, a, b), r, r, tinta(k))

    def linha(self, x, y, u, v, k, w):
        self.c.drawLine(x, y, u, v, tinta(k, w))

    def curva(self, x, y, u, v, a, b, k, w):
        self.c.drawPath(sk.Path().moveTo(x, y).quadTo(u, v, a, b), tinta(k, w))

    def pol(self, k, *pares):
        p = sk.Path().moveTo(*pares[0])
        for pt in pares[1:]:
            p.lineTo(*pt)
        self.c.drawPath(p.close(), tinta(k))

    def tamanho(self, linhas, n, largura):
        """Maior tamanho, até n, em que todas as linhas cabem na largura."""
        f = sk.Font(self.tipo, n)
        return min([n] + [n * largura / f.measureText(s) for s in linhas if s])

    def texto(self, s, y, n, k, largura=300):
        f = sk.Font(self.tipo, n)
        f.setSubpixel(True)
        if f.measureText(s) > largura:
            f.setSize(n * largura / f.measureText(s))
        self.c.drawString(s, 180 - f.measureText(s) / 2, y, f, tinta(k))


class Rosto:
    def desenhar(self, d, e, t, boca, animal, olhar):
        fechado = piscar(t)
        for i in (-1, 1):
            x = 17 * i + olhar
            d.oval(25 * i, 9, 7, 3.6, "#F49986")
            if e in ("feliz", "dormir"):
                arco = -9 + 2 * sin(t * 5) if e == "feliz" else 10
                d.curva(x - 6, 2, x, arco, x + 6, 2, TINTA, 3)
            else:
                h = (10 if e == "assustado" else 7) * (1 - fechado) + 0.6
                d.oval(x, 0, 6.3, h, TINTA)
                if h > 1:
                    brilho = min(2, (h - 1) * 0.6)
                    d.oval(x + 1.6, -h * 0.35, brilho, brilho, "#FFFFFF")
                if e in ("preocupado", "triste", "bravo", "curioso"):
                    # O canto interno sobe na tristeza e desce na raiva.
                    interno = 4 if e == "bravo" else -4 if e != "curioso" else -i * 3
                    y = -12 - 0.7 * sin(t * 3) + fechado
                    d.linha(x - 5 * i, y + interno, x + 4 * i, y, TINTA, 2.6)
                if e == "triste":
                    d.oval(x + 3 * i, 11, 2.4, 4, "#6ED1F1")
        if animal:
            d.oval(0, 10, 14, 9, CREME)
            d.oval(0, 5, 4, 2.8, TINTA)
        if boca > 0.1 or e == "assustado":
            d.oval(0, 13, 5, 3 + boca * 5, TINTA)
            d.oval(0, 15 + boca * 3, 3, 1.8, ROSA)
        else:
            d.curva(
                -5,
                12,
                0,
                7 if e in ("triste", "preocupado", "bravo") else 18,
                5,
                12,
                TINTA,
                2,
            )


class Personagem:
    def __init__(self, modelo):
        self.k = modelo.cor
        self.tipo = modelo.tipo
        self.rosto = Rosto()

    def animar(self, d, m, u, t, boca, local, duracao):
        a = m.acao
        gesto = pose(a, m.emocao, t, local, duracao)
        x = 360 * (m.de + (m.ate - m.de) * u)
        c = d.c
        c.save()
        c.translate(x, 323 if m.plano == "fundo" else 380)
        escala = 0.86 if m.plano == "fundo" else 1
        c.scale(escala, escala)
        d.oval(0, 0, 45 - gesto.altura * 0.18, 7, "#D6A079")
        c.translate(0, -gesto.altura)
        c.scale(1 + gesto.compressao * 0.45, 1 - gesto.compressao)
        if m.ate < m.de or (m.ate == m.de and x > 180):
            c.scale(-1, 1)
        if a == "dormir":
            c.scale(1, 0.72)
        self.corpo(d, a, gesto, t, u)
        c.translate(0, -self.altura + sin(t * 3) * 1.8)
        c.rotate(gesto.inclinacao)
        self.cabeca(d, t, gesto)
        self.rosto.desenhar(
            d,
            "dormir" if a == "dormir" else m.emocao,
            t,
            boca if a == "miar" else 0,
            isinstance(self, Animal),
            gesto.olhar,
        )
        c.restore()


class Animal(Personagem):
    altura = 82

    def corpo(self, d, a, gesto, t, u):
        ritmo = 1.6 if a == "dormir" else 6 if a == "correr" else 4
        arco = sin(ritmo * t)
        d.curva(
            -18, -22, -62 + 5 * arco, -10 - 5 * gesto.passo,
            -52 + 8 * cos(ritmo * t - 0.4),
            -55 + 10 * arco + 18 * gesto.recolher, self.k, 13,
        )
        d.oval(0, -34, 33, 36, self.k)
        d.oval(1, -30, 21, 25, CREME)
        for i in (-1, 1):
            aceno = gesto.aceno if i == 1 else 0
            x = i * (19 + 10 * gesto.passo - 5 * gesto.recolher) + 22 * aceno
            y = -7 - 9 * max(0, gesto.levantar * i) - 12 * gesto.recolher - 31 * aceno
            d.linha(i * 18, -32, x, y - 2, self.k, 17)
            d.oval(x, y, 11, 7, CREME)
        d.caixa(-28, -57, 56, 10, 5, VERDE)
        d.oval(0, -46, 5, 5, "#FFCC54")

    def cabeca(self, d, t, gesto):
        for i in (-1, 1):
            if self.tipo == "gato":
                h = -47 + 2 * cos(t * 4 + i) - gesto.orelhas
                d.pol(self.k, (i * 42, -5), (i * 36, h), (i * 5, -22))
                d.pol("#FCA092", (i * 36, -13), (i * 33, h + 8), (i * 16, -22))
            else:
                y = -10 + sin(t * 5 + i) * 4 - gesto.orelhas * 0.6
                d.oval(i * 37, y, 13, 25, "#744439")
        d.oval(0, 0, 43, 34, self.k)
        if self.tipo == "gato":
            for i in (-1, 0, 1):
                d.linha(10 * i, -29 + abs(i) * 2, 9 * i, -22 + abs(i) * 2, "#BA613D", 4)
            for i in (-1, 1):
                for j in (0, 1):
                    d.linha(34 * i, 9 + 5 * j, 47 * i, 6 + 10 * j, TINTA, 1.4)
        else:
            d.oval(16, -1, 14, 17, CREME)


class Pessoa(Personagem):
    @property
    def altura(self):
        return {"bebe": 65, "crianca": 109, "adulto": 137}[self.tipo]

    def corpo(self, d, a, gesto, t, u):
        if self.tipo == "bebe":
            d.oval(0, -32, 34, 36, VERDE)
            d.linha(-21, -48, 17, -20, CREME, 5)
            return
        h = self.altura
        for i in (-1, 1):
            x = i * (13 + gesto.passo * 10)
            pe = -7 - 8 * max(0, gesto.levantar * i) - 10 * gesto.recolher
            d.linha(i * 12, -44, x, pe - 2, TINTA, 14)
            d.oval(x, pe, 11, 7, ROSA)
            mao = 47 - 7 * i * gesto.passo
            y = -h + 64 + 8 * i * gesto.passo - 32 * gesto.recolher
            if a == "acenar" and i == 1:
                y -= 68 * gesto.aceno
            if a == "abraçar":
                mao = 47 + 11 * sin(pi * u) - 6 * u
                y = -h + 49 - 31 * u
            d.linha(17 * i, -h + 40, mao * i, y, "#EB755B", 14)
            d.oval(mao * i, y, 8, 8, self.k)
        d.caixa(-25, -h + 19, 50, h - 50, 13, "#FFC04B")
        d.caixa(-26, -h + 25, 52, 10, 5, VERDE)

    def cabeca(self, d, t, gesto):
        d.oval(0, -6, 42, 41, TINTA)
        for i in (-1, 1):
            d.oval(37 * i, 2, 7, 8, self.k)
        d.oval(0, 0, 37, 32, self.k)
        d.oval(-11, -26, 24, 10, TINTA)
        d.caixa(-41, -44, 82, 23, 11, ROSA)
        d.oval(0, -47, 10, 9, CREME)


class Cenario:
    def fundo(self, d, c, t):
        noite = c.clima == "noite"
        ceu = "#434473" if noite else "#A9C9D8" if c.clima == "chuva" else "#9DE1E3"
        d.caixa(-100, -100, 560, 850, 0, ceu)
        if c.clima in ("sol", "noite"):
            d.oval(263, 115, 38, 38, CREME if noite else "#FFE193")
        for x, y in [(32, 130), (140, 90), (300, 174)]:
            x += 8 * sin(t * 0.6)
            d.oval(x, y, 44, 12, CREME)
            d.oval(x - 8, y - 8, 21, 15, CREME)
        if c.cenario in ("casa", "hospital"):
            d.caixa(
                -100, -50, 560, 400, 0, "#F3BE9A" if c.cenario == "casa" else "#88CEC6"
            )
            d.caixa(81, 85, 198, 159, 10, CREME)
            d.caixa(89, 93, 182, 143, 6, ceu)
            d.linha(180, 90, 180, 240, CREME, 7)
            d.linha(85, 160, 275, 160, CREME, 7)
            if c.cenario == "hospital":
                self.cruz(d, 46, 173)
            else:
                for x in (60, 300):
                    d.caixa(x - 16, 71, 32, 198, 12, ROSA)
        elif c.cenario == "parque":
            for x in range(-40, 480, 90):
                d.oval(x, 316, 100, 100 + 30 * sin(x), "#67BA98")
            for x in [24, 336]:
                self.arvore(d, x, 306)
        else:
            for j in range(-1, 6):
                x = j * 84
                y = 175 + 31 * cos(j * 5)
                d.caixa(x, y, 81, 183, 4, ["#D68170", "#46889A", "#FEBF76"][j % 3])
                for a in [14, 46]:
                    for b in [20, 60, 100]:
                        d.caixa(x + a, y + b, 19, 26, 3, CREME)
            if c.cenario == "estacao":
                d.caixa(-50, 129, 460, 22, 6, VERDE)
                for x in [40, 320]:
                    d.caixa(x, 146, 12, 175, 3, VERDE)
                d.oval(180, 146, 26, 26, TINTA)
                d.oval(180, 146, 22, 22, CREME)
                d.linha(180, 132, 180, 146, TINTA, 3)
                d.linha(180, 146, 192, 146, TINTA, 3)
        d.caixa(-100, 305, 560, 450, 0, "#E9F5F6" if c.clima == "neve" else "#FAD4A3")
        for j in range(15):
            d.oval((j * 97) % 400, 318 + j * 8, 8 + j % 6, 2, "#E8B589")

    def cruz(self, d, x, y):
        d.caixa(x - 6, y - 17, 12, 34, 2, ROSA)
        d.caixa(x - 17, y - 6, 34, 12, 2, ROSA)

    def arvore(self, d, x, y):
        d.linha(x, y, x, y - 85, "#8A5046", 17)
        d.oval(x, y - 107, 48, 74, VERDE)
        d.oval(x - 11, y - 132, 36, 41, "#409D80")

    def objeto(self, d, c, t):
        x = 360 * c.posicao
        o = c.objeto
        if o == "caixa":
            d.caixa(x - 40, 332, 80, 59, 3, "#C07E50")
            d.caixa(x - 45, 324, 90, 17, 2, "#EFAB62")
            d.caixa(x - 7, 325, 14, 66, 1, "#FFDA94")
        elif o == "bola":
            d.oval(x, 398, 24, 4, "#DAA378")
            d.oval(x, 378, 21, 21, "#E3404D")
            d.curva(x - 19, 372, x, 391, x + 18, 370, CREME, 4)
            d.oval(x - 8, 367, 5, 3, "#FFB0A0")
        elif o == "arvore":
            self.arvore(d, x, 339)
        elif o in ("banco", "cama"):
            for i in (-1, 1):
                d.linha(x + i * 55, 293, x + i * 55, 346, TINTA, 9)
            d.caixa(x - 65, 292, 130, 24, 5, CREME if o == "cama" else "#B97255")
            d.caixa(x - 71, 317, 142, 14, 4, VERDE)
        elif o in ("ambulancia", "trem"):
            d.caixa(x - 86, 221, 172, 88, 14, CREME)
            for i in (-1, 1):
                d.oval(x + 53 * i, 306, 13, 13, TINTA)
                d.caixa(x + 51 * i - 23, 232, 46, 33, 6, VERDE)
            d.caixa(x - 86, 275, 172, 9, 2, ROSA)
            if o == "ambulancia":
                self.cruz(d, x, 250)

    def clima(self, d, c, t):
        if c.clima in ("chuva", "neve"):
            for i in range(70):
                y = (i * 73 + t * (239 if c.clima == "chuva" else 44)) % 500
                x = (i * 47 - y * 0.18) % 370
                if c.clima == "chuva":
                    d.linha(x, y, x - 2, y + 11, CREME, 1.2)
                else:
                    d.oval(x, y, 2, 2, "#FFFFFF")
