"""Palco horizontal de 1280 × 720 para episódios longos. Usa os personagens do motor, sem alterá-los."""
from math import cos, pi, sin

import skia as sk

from estudio.episodio import Ator
from estudio.geometria import braco, ease
from estudio.poses import piscar, pulso
from estudio.scarlett import (AZUL, BRANCO, OURO, PAPEL, ROSA, TINTA, VERDE, VERMELHO, Cachorro, Gato, Pincel, adesivo, blocos,
                              caminho, escurecer, largura_do_texto, tinta)
from miados import abertura
from zebby_arte import Tutora, figura, plano

W, H = 1280, 720
RODAPE, PISO = 500, 606  # encontro da parede com o chão e pés do primeiro plano
ZOOM = 0.045  # a câmera aproxima devagar em cada plano
ROUPAS, CHAPEUS = {}, {}  # trajes de um episódio, pelo nome da marca do ator: desenho do tronco e da cabeça
CONTINUA = set()  # planos que seguem no mesmo cenário: ficam no tamanho em que o anterior terminou


# Pessoas ------------------------------------------------------------------------------------
COLO = (("ang", 22, -42), ("ang", 22, -42))  # cotovelos para fora e mãos para dentro, como quem segura um bebê


class Pessoa(Tutora):
    """Tutora do Zebby com braços por ângulo, farda de polícia e cachos sem risco no meio."""

    so_braco = False  # quem redesenha só o braço, por cima de algo, não repete a roupa

    def gesto(self, s, m, local, extra, q):
        maos = extra.get("maos")
        if not maos or not any(a and a[0] == "ang" for a in maos):
            return super().gesto(s, m, local, extra, q)
        soltos = super().gesto(s, m, local, dict(extra, maos=[None if a and a[0] == "ang" else a for a in maos]), q)
        return tuple(a[1:] if a and a[0] == "ang" else b for a, b in zip(maos, soltos))

    def braco(self, d, ombro, cotovelo, mao):
        farda = self.a.acessorio == "quepe"
        if ombro[0] < 230 and not d.folga and not self.so_braco:
            if farda:
                self.farda(d)
            ombros = sk.RRect()  # contorno do tronco, para a roupa clara não sumir na borda branca
            ombros.setRectRadii(sk.Rect.MakeLTRB(167.5, 226.5, 292.5, 353.5), [(24, 24), (24, 24), (36, 36), (36, 36)])
            d.c.drawRRect(ombros, tinta(TINTA, 3))
            if getattr(self, "veste", None) in ROUPAS:
                ROUPAS[self.veste](d, self)
        super().braco(d, ombro, cotovelo, mao)
        if farda and not d.folga:
            dx, dy = mao[0] - cotovelo[0], mao[1] - cotovelo[1]
            n = max(1, (dx * dx + dy * dy) ** 0.5)
            px, py, nx, ny = mao[0] - 19 * dx / n, mao[1] - 19 * dy / n, -dy / n, dx / n
            d.linha([(px - 14 * nx, py - 14 * ny), (px + 14 * nx, py + 14 * ny)], OURO, 5, True)
            d.oval(*mao, 18.5, 17.5, self.a.cor, TINTA, 3)
            j = 1 if ombro[0] > 230 else -1
            d.caixa(ombro[0] - 12 + 2 * j, ombro[1] - 5, 24, 9, OURO, 3, TINTA, 2)

    def farda(self, d):
        """Camisa clara, gravata, botões, bolsos, distintivo e cinto, na cor do quepe."""
        e = escurecer(self.roupa, 0.7)
        d.pol([(204, 236), (256, 236), (230, 276)], "#dfe8f2", TINTA, 3)
        d.pol([(223, 246), (237, 246), (240, 282), (230, 294), (220, 282)], "#213953", TINTA, 2.5)
        for j in (-1, 1):
            d.caixa(230 + j * 34 - 15, 288, 30, 22, e, 4, TINTA, 2.5)
        d.pol([(264, 254), (278, 259), (276, 273), (264, 282), (252, 273), (250, 259)], OURO, TINTA, 2.5)
        for y in (302, 316):
            d.oval(230, y, 3.4, 3.4, OURO)
        d.caixa(168, 324, 124, 15, TINTA, 3)
        d.caixa(218, 321, 24, 21, OURO, 4, TINTA, 2.5)

    def cabeca(self, d, forma, s, m, v, corte, bebe, dorme, quepe, cab, e, x, p, boca):
        def forma_(cx, cy, w, h, cor, r=None, borda=TINTA):
            if corte != "longo" or abs(cx) not in (97, 98):
                return forma(cx, cy, w, h, cor, r, borda)
            if h == 130:  # mecha lateral inteira, em gota: ponta em cima e volta redonda embaixo
                j, y = (1 if cx > 0 else -1), 118 if quepe else 88
                X = lambda a: x + j * a
                mecha = sk.Path().moveTo(X(100), y).cubicTo(X(112), y + 14, X(121), y + 44, X(121), y + 76).lineTo(X(121), 224)
                mecha.cubicTo(X(121), 248, X(78), 248, X(78), 224).lineTo(X(78), y + 76).cubicTo(X(78), y + 44, X(88), y + 14, X(100), y).close()
                if d.folga:
                    d.c.drawPath(mecha, tinta(BRANCO))
                    d.c.drawPath(mecha, tinta(BRANCO, 2 * d.folga))
                else:
                    d.c.drawPath(mecha, tinta(cab))
                    d.c.drawPath(mecha, tinta(TINTA, 3))

        super().cabeca(d, forma_, s, m, v, corte, bebe, dorme, quepe, cab, e, x, p, boca)
        if corte == "longo" and not d.folga:
            for j in (-1, 1):  # cílios no canto de fora
                ex, ey = x + 40 * j + v, 164
                for a, b, c, f in ((13, 0, 21, -4),) if dorme else (((13, -3, 21, -7), (9, -9, 15, -15)) if e == "feliz" else ((8, -5, 17, -9), (6, -10, 12, -17))):
                    d.linha([(ex + j * a, ey + b), (ex + j * c, ey + f)], TINTA, 3.5)
        if corte == "cachos" and not quepe and not d.folga:
            d.caixa(x - 94, 56, 188, 66, cab, 34)
        if getattr(self, "veste", None) in CHAPEUS:
            CHAPEUS[self.veste](d, self, x, v)


class GatoLongo(Gato):
    """Gato com a boca no compasso do miado e lingueta que sai por trás do desenho da boca."""

    mia, lingua, matriz, pisca = 0.0, 0.0, None, False
    cego = panda = peluda = escuros = False  # marcas de alguns gatos

    def tronco(self, d, q, extra):
        cor = self.pelo
        if self.panda:  # corpo branco; só as orelhas e a cauda são pretas
            self.pelo = BRANCO
        super().tronco(d, q, extra)
        self.pelo = cor

    def cabeca(self, d, s, m, q, boca, extra, local, dur):
        if self.peluda:  # tufos nas bochechas
            for j in (-1, 1):
                for n in range(3):
                    d.pol([(246 + j * 140, 232 + 26 * n), (246 + j * (216 - 20 * n), 270 + 32 * n), (246 + j * (120 - 10 * n), 290 + 26 * n)], self.pelo, TINTA, 5)
        if self.panda:
            oval = d.oval
            d.oval = lambda a, b, *r, **k: None if r and r[0] == 146 else oval(a, b, *r, **k)
            super().cabeca(d, s, m, q, boca, extra, local, dur)
            d.oval = oval
        elif self.cego and not d.folga:  # sem os olhos: as pálpebras ficam sempre fechadas
            x, oval, arco = 246 + extra["olhar"] + 4 * q.olhar, d.oval, d.arco
            olho = lambda a, b: 58 < abs(a - x) < 88 and 200 < b < 264
            d.oval = lambda a, b, *r, **k: None if olho(a, b) else oval(a, b, *r, **k)
            d.arco = lambda a, b, *r, **k: None if olho(a, b) else arco(a, b, *r, **k)
            super().cabeca(d, s, m, q, boca, extra, local, dur)
            d.oval, d.arco = oval, arco
            for j in (-1, 1):
                d.arco(x + 73 * j, 234, 27, 15, 10, 170, 7, PAPEL)
        elif self.pisca and not d.folga:  # piscadinha: um olho aberto e o outro em arco
            x, oval = 246 + extra["olhar"] + 4 * q.olhar + 73, d.oval
            d.oval = lambda a, b, *r, **k: None if abs(a - x) < 14 and 200 < b < 262 else oval(a, b, *r, **k)
            super().cabeca(d, s, m, q, boca, extra, local, dur)
            d.oval = oval
            d.arco(x, 258, 28, 21, 194, 346, 7)
        else:
            super().cabeca(d, s, m, q, boca, extra, local, dur)
        if not d.folga:
            self.eixo, self.matriz = 246 + extra["olhar"] + 4 * q.olhar, d.c.getTotalMatrix()
            if self.escuros:
                for j in (-1, 1):
                    d.caixa(self.eixo + 73 * j - 54, 206, 108, 66, "#20222e", 24, TINTA, 5)
                    d.linha([(self.eixo + 73 * j - 30, 224), (self.eixo + 73 * j - 6, 218)], "#8fa3b8", 8)
                d.linha([(self.eixo - 22, 226), (self.eixo + 22, 226)], TINTA, 10)
            if self.mia > .04:
                self.focinho(d, self.mia, 0)

    def focinho(self, d, mia, lingua):
        """Língua ou boca aberta primeiro; as curvas da boca e o nariz, por cima."""
        n = self.eixo
        if mia > .04:
            d.oval(n, 283 + 13 * mia, 8 + 9 * mia, 4 + 16 * mia, "#8c3440", TINTA, 4)
            if mia > .45:
                d.oval(n, 290 + 17 * mia, 9 * mia, 7 * mia, ROSA)
        if lingua > .04:
            h = 24 * lingua
            c = sk.Path().moveTo(n - 11, 284).lineTo(n - 11, 284 + h).cubicTo(n - 11, 298 + h, n + 11, 298 + h, n + 11, 284 + h).lineTo(n + 11, 284).close()
            d.c.drawPath(c, tinta("#ef8fa0"))
            d.c.drawPath(c, tinta(TINTA, 4))
            d.linha([(n, 290), (n, 284 + h)], "#c9657a", 3)
        for j in (-1, 1):
            d.tracado(sk.Path().moveTo(n, 278).cubicTo(n + j * 2, 291, n + j * 20, 292, n + j * 24, 278), TINTA, 5)
        d.pol([(n - 10, 267), (n + 10, 267), (n, 278)], "#d4756a", "#d4756a", 2)

    def lambe(self, d, f, mia=0.0):
        """A boca e a língua de novo, no mesmo lugar da cabeça já desenhada, por cima do bebê."""
        d.c.save()
        d.c.setMatrix(self.matriz)
        n = self.eixo
        d.oval(n, 282, 50, 31, BRANCO)  # o focinho passa na frente da touca
        d.arco(n, 282, 50, 31, 12, 168, 5)
        self.focinho(d, mia, f)
        d.c.restore()


class CaoLongo(Cachorro):
    """Cachorro do motor. Com a marca ``catarata``, os olhos ficam claros e embaçados."""

    mia, catarata = 0.0, False

    def desenhar(self, c, s, m, q, boca, extra, local, dur):
        super().desenhar(c, s, m, q, boca, extra, local, dur)
        if self.catarata and m.acao != "dormir":
            d, g, v = Pincel(c), 4 * sin(3 * s) + q.compressao * 90, extra["olhar"] * .6
            c.save()
            c.rotate(.7 * q.inclinacao, 170, 200)
            for j in (-1, 1):
                if piscar(s + 1) <= .7:
                    d.oval(170 + 41 * j + v, 114 + g, 13, 17, "#b7c6d0", TINTA, 4)
                    d.oval(173 + 41 * j + v, 109 + g, 4, 5, BRANCO)
            c.restore()


# Bebês ---------------------------------------------------------------------------------------
def rosto(p, x, y, r, pele, cab, emo, t, olhar=0.0):
    p.oval(x, y, 1.05 * r, r, pele, TINTA, 4)
    if p.folga:
        return
    p.arco(x, y - 0.92 * r, 0.2 * r, 0.22 * r, 200, 60, 5, cab)
    x += olhar
    fechado = 1 if emo == "dorme" else piscar(t + 0.7)
    for j in (-1, 1):
        p.oval(x + j * 0.62 * r, y + 0.36 * r, 0.17 * r, 0.1 * r, "#f08f7b")
        ex, ey = x + j * 0.36 * r, y + 0.1 * r
        if emo == "dorme" or fechado > 0.8:
            p.arco(ex, ey, 0.16 * r, 0.1 * r, 10, 170, 4)
        elif emo == "feliz":
            p.arco(ex, ey + 2, 0.16 * r, 0.14 * r, 180, 360, 4)
        elif emo == "aperto":
            p.linha([(ex + 0.15 * r * j, ey - 0.1 * r), (ex - 0.12 * r * j, ey), (ex + 0.15 * r * j, ey + 0.1 * r)], TINTA, 4)
        else:
            p.oval(ex, ey, 0.1 * r, 0.15 * r * (1 - fechado) + 1, TINTA)
            p.oval(ex + 2, ey - 0.06 * r, 0.035 * r, 0.05 * r, BRANCO)
        if emo in ("triste", "aperto"):
            p.linha([(ex - 0.15 * r, ey - 0.26 * r - 5 * j), (ex + 0.15 * r, ey - 0.26 * r + 5 * j)], TINTA, 4)
    if emo == "feliz":
        p.oval(x, y + 0.42 * r, 0.16 * r, 0.13 * r, "#c5554f", TINTA, 3)
    elif emo == "choro":
        a = 0.6 + 0.4 * abs(sin(5 * t))
        p.oval(x, y + 0.45 * r, 0.2 * r, 0.19 * r * a, "#c5554f", TINTA, 3)
    elif emo in ("triste", "aperto"):
        p.arco(x, y + 0.5 * r, 0.16 * r, 0.11 * r, 190, 350, 4)
    elif emo == "dorme":
        p.arco(x, y + 0.36 * r, 0.09 * r, 0.08 * r, 0, 180, 4)
    else:
        p.oval(x, y + 0.43 * r, 0.07 * r, 0.07 * r, TINTA)


def bebe(d, x, y, k, modo="senta", roupa="#7cc3b8", emo="curioso", t=0.0, andou=0.0, forca=0.0, frente=1, pele="#f1c3a0",
         cab="#5b3b2e", giro=0.0, olhar=0.0, sombra=True, de_cima=False, alcanca=0.0):
    """Bebê com o apoio em (x, y): "enrolado" na manta, "engatinha" de lado ou "senta" de frente.

    Enrolado, o rosto acompanha o corpo: o alto da cabeça fica na ponta e o queixo, junto da manta. De lado, ele
    olha para o teto; com ``de_cima``, para a câmera. ``alcanca`` solta os bracinhos, que tentam pegar algo.
    """
    s, c = sin(andou / (17 * k)) * forca, cos(andou / (17 * k)) * forca
    resp = 1.5 * sin(2.2 * t)
    if sombra:
        d.oval(x, y + 3, 100 * k, 12 * k, "#2a1c1440")
    with plano(d, x, y, k, giro=giro):
        d.c.scale(frente, 1)

        def corpo(p):
            if modo == "enrolado":
                p.oval(48, -44, 104, 45 + resp * 0.6, roupa, TINTA, 4)
                if not p.folga:
                    p.linha([(-20, -76), (38, -50), (118, -62)], escurecer(roupa, 0.82), 5)
                    p.linha([(38, -50), (30, -8)], escurecer(roupa, 0.82), 5)
                p.oval(-58, -56, 60, 56, escurecer(roupa, 0.9), TINTA, 4)
                p.c.save()
                p.c.rotate(-90, -56, -54)
                rosto(p, -56 + resp * 0.4, -54, 47, pele, cab, emo, t, olhar + (0 if de_cima else 10))
                p.c.restore()
                if alcanca:
                    for j in (-1, 1):
                        a = sin(3.4 * t + 1.3 * j) * alcanca
                        mx, my = 34 + 9 * a, -44 + j * (62 + 12 * a)
                        p.tubo(caminho([(4, -44 + j * 30), (24, -44 + j * 48), (mx, my)]), 21, escurecer(roupa, 0.94), 3.5)
                        abre = 0.5 + 0.5 * sin(6.8 * t + j)
                        for n in range(4):
                            g = (-0.9 + 0.6 * n) * (0.65 + 0.35 * abre) + (pi / 2) * j
                            p.oval(mx + 15 * cos(g), my + 15 * sin(g), 5.5, 5.5, pele, TINTA, 2.5)
                        p.oval(mx, my, 13, 12.5, pele, TINTA, 3)
                        if not p.folga:
                            p.oval(mx, my, 10, 9.5, pele)
            elif modo == "engatinha":
                p.tubo(caminho([(-52, -58), (-66 + 16 * s, -34), (-84 + 16 * s, -12 - 9 * max(0, c))]), 27, escurecer(roupa, 0.88), 4)
                p.tubo(caminho([(30, -64), (44 - 14 * s, -14 - 10 * max(0, -c))]), 23, escurecer(roupa, 0.88), 4)
                p.oval(46 - 14 * s, -10 - 10 * max(0, -c), 14, 11, pele, TINTA, 3)
                p.oval(-14, -72 + 2 * abs(s), 74, 45, roupa, TINTA, 4)
                p.oval(-50, -70 + 2 * abs(s), 38, 41, BRANCO, TINTA, 4)
                p.tubo(caminho([(-44, -54), (-50 - 16 * s, -30), (-72 - 16 * s, -11 - 9 * max(0, -c))]), 27, roupa, 4)
                p.tubo(caminho([(40, -62), (56 + 14 * s, -12 - 10 * max(0, c))]), 23, roupa, 4)
                p.oval(58 + 14 * s, -9 - 10 * max(0, c), 15, 12, pele, TINTA, 3)
                rosto(p, 62, -124 + 3 * abs(s), 61, pele, cab, emo, t, 9 + olhar)
            elif modo == "em_pe":  # de pé, segurando a borda; as mãos ficam por cima da grade, com ``maos_na_borda``
                for j in (-1, 1):
                    p.tubo(caminho([(j * 24, -66), (j * 28, -14)]), 32, escurecer(roupa, 0.9), 4)
                    p.oval(j * 32, -8, 24, 13, pele, TINTA, 3)
                p.oval(0, -112, 54, 62, roupa, TINTA, 4)
                p.oval(0, -74, 48, 32, BRANCO, TINTA, 4)
                for j in (-1, 1):
                    p.tubo(caminho([(j * 42, -142), (j * 66, -132), (j * 70, -156)]), 23, roupa, 4)
                rosto(p, 0, -226 + resp, 66, pele, cab, emo, t, olhar)
            else:
                for j in (-1, 1):
                    p.oval(j * 52, -18, 40, 21, roupa, TINTA, 4)
                    p.oval(j * 88, -20, 15, 19, pele, TINTA, 3)
                p.oval(0, -58, 58, 56, roupa, TINTA, 4)
                for j in (-1, 1):
                    a = 9 * sin(4 * t + j) if emo in ("feliz", "choro") else 0
                    p.tubo(caminho([(j * 46, -84), (j * 78, -62 - a)]), 23, roupa, 4)
                    p.oval(j * 84, -60 - a, 14, 13, pele, TINTA, 3)
                rosto(p, 0, -146 + resp, 66, pele, cab, emo, t, olhar)
        adesivo(d.c, corpo, 6)


def maos_na_borda(d, x, y, k, pele):
    for j in (-1, 1):
        d.oval(x + j * 70 * k, y - 158 * k, 15 * k, 14 * k, pele, TINTA, 3)


# Móveis e objetos ----------------------------------------------------------------------------
def berco(d, x, y, w=330, h=232, cor="#c98352", frente=False, rosto_x=None, vao=40, desce=0):
    """Berço em duas camadas: a de trás antes de quem está dentro, a da frente depois.

    ``rosto_x`` abre um vão na grade para não riscar o rosto; ``desce`` abaixa a grade de quem está sentado.
    """
    e = escurecer(cor, 0.72)
    if not frente:
        d.oval(x, y + 6, w * 0.6, 15, "#2a1c1440")
        d.caixa(x - w / 2, y - h, w, h - 34, escurecer(cor, 0.55), 8, TINTA)
        for n in range(1, 9):
            d.caixa(x - w / 2 + n * w / 9 - 4, y - h, 8, h - 60, e)
        d.caixa(x - w / 2 - 4, y - h - 6, w + 8, 18, cor, 8, TINTA)  # barra de cima
        d.caixa(x - w / 2 + 6, y - 92, w - 12, 46, PAPEL, 10, TINTA)
        return
    d.caixa(x - w / 2 + 6, y - 66, w - 12, 34, cor, 4, TINTA)
    for n in range(1, 9):
        gx = x - w / 2 + n * w / 9
        if all(abs(gx - r) > vao for r in ((rosto_x,) if isinstance(rosto_x, (int, float)) else rosto_x or ())):
            d.caixa(gx - 5, y - h + 74 + desce, 10, h - 126 - desce, cor, 4, TINTA, 2.5)
    d.caixa(x - w / 2 - 4, y - h + 62 + desce, w + 8, 20, cor, 9, TINTA)
    for j in (-1, 1):
        d.caixa(x + j * w / 2 - 12, y - h - 14, 24, h + 14, cor, 9, TINTA)


def caixa_papelao(d, x, y, w=300, h=112, frente=False):
    if not frente:
        d.oval(x, y + 4, w * 0.6, 14, "#2a1c1440")
        d.pol([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2 - 22, y - h - 30), (x - w / 2 + 22, y - h - 30)], "#8d5a37", TINTA)
        d.caixa(x - w / 2, y - h, w, h, "#7a4c2e", 0, TINTA)
        for j in (-1, 1):
            d.pol([(x + j * w / 2, y - h), (x + j * (w / 2 + 62), y - h - 22), (x + j * (w / 2 + 40), y - h - 52),
                   (x + j * (w / 2 - 22), y - h - 30)], "#e0a064", TINTA)
        return
    d.caixa(x - w / 2, y - h + 20, w, h - 20, "#c98a52", 5, TINTA)
    d.caixa(x - 20, y - h + 22, 40, h - 24, "#e6b97f")
    d.linha([(x - w / 2 + 24, y - 28), (x - w / 2 + 74, y - 28)], "#9a6336", 5)


def sofa(d, x, y, w=460, cor="#6d5fa0"):
    e = escurecer(cor, 0.8)
    d.oval(x, y + 6, w * 0.56, 16, "#2a1c1440")
    d.caixa(x - w / 2 + 20, y - 236, w - 40, 190, cor, 44, TINTA)
    d.caixa(x - w / 2 + 34, y - 108, w - 68, 66, escurecer(cor, 1.0), 20, TINTA)
    d.linha([(x, y - 104), (x, y - 46)], e, 4)
    d.caixa(x - w / 2 + 20, y - 50, w - 40, 38, e, 10, TINTA)
    for j in (-1, 1):
        d.caixa(x + j * (w / 2 - 28) - 34, y - 150, 68, 138, cor, 28, TINTA)
        d.caixa(x + j * (w / 2 - 40) - 9, y - 14, 18, 18, "#5a3a2a", 4, TINTA)


def urso(d, x, y, k=1.0, t=0.0):
    c, e = "#c98a58", "#f0d2a4"
    with plano(d, x, y, k):
        def corpo(p):
            for j in (-1, 1):
                p.oval(j * 84, -34, 54, 36, c, TINTA, 5)
                p.oval(j * 100, -150, 30, 56, c, TINTA, 5)
                p.oval(j * 70, -352, 34, 33, c, TINTA, 5)
                p.oval(j * 70, -352, 17, 16, e)
            p.oval(0, -120, 100, 108, c, TINTA, 5)
            p.oval(0, -112, 62, 72, e)
            p.oval(0, -276, 104, 90, c, TINTA, 5)
        adesivo(d.c, corpo, 7)
        d.oval(0, -248, 44, 32, e, TINTA, 4)
        d.oval(0, -264, 14, 10, TINTA)
        for j in (-1, 1):
            d.oval(j * 42, -294, 9, 11, TINTA)
            d.pol([(0, -188), (j * 46, -210), (j * 46, -166)], VERMELHO, TINTA)
        d.arco(0, -250, 14, 12, 20, 160, 4)


def relogio(d, x, y, r, hora, minuto=0):
    d.oval(x, y, r, r, PAPEL, TINTA, 7)
    for n in range(12):
        a = n * pi / 6
        d.linha([(x + 0.78 * r * sin(a), y - 0.78 * r * cos(a)), (x + 0.86 * r * sin(a), y - 0.86 * r * cos(a))], TINTA, 4)
    for f, a, w in ((0.46, (hora + minuto / 60) * pi / 6, 8), (0.68, minuto * pi / 30, 5)):
        d.linha([(x, y), (x + f * r * sin(a), y - f * r * cos(a))], TINTA, w)
    d.oval(x, y, 7, 7, VERMELHO)


def termometro(d, x, y, k, f):
    """``f`` de 0 (frio) a 1 (quente)."""
    with plano(d, x, y, k):
        adesivo(d.c, lambda p: (p.caixa(-20, -190, 40, 200, PAPEL, 20, TINTA), p.oval(0, 20, 36, 36, PAPEL, TINTA)), 6)
        cor = "#4a90c8" if f < 0.45 else VERMELHO
        d.oval(0, 20, 24, 24, cor)
        d.caixa(-8, 10 - 40 - 140 * f, 16, 50 + 140 * f, cor, 8)
        for n in range(6):
            d.linha([(26, -20 - 28 * n), (38, -20 - 28 * n)], PAPEL, 5)


def ondas(d, x, y, t, lado=1, k=1.0, cor=OURO, forca=1.0):
    """Miado: arcos que saem da boca em ciclos."""
    for n in range(3):
        f = (t * 1.3 + n / 3) % 1
        a = sin(pi * f) * forca
        if a > 0.08:
            r = (26 + 66 * f) * k
            d.arco(x, y, r, r, *((-38, 38) if lado > 0 else (142, 218)), 8 * a * k, cor)


def texto(d, x, y, s, n, cor=PAPEL, larg=1100, cont=0, f=1.0, giro=0.0):
    if f > 0.02:
        with plano(d, x, y, f, giro=giro):
            d.texto(0, 0, s, n, cor, larg, cont)


def balao(d, x, y, rx, ry, f, pontas=()):
    if f > 0.02:
        for px, py, r in pontas:
            d.oval(px, py, r * f, r * f, PAPEL, TINTA)
        d.oval(x, y, rx * f, ry * f, PAPEL, TINTA, 5)


def coracoes(d, t, pontos, r=20):
    for n, (x, y) in enumerate(pontos):
        f = (t * 0.42 + n / len(pontos)) % 1
        q = r * ease(min(1, 4 * f)) * (1 - ease((f - 0.6) / 0.4))
        if q > 0.5:
            d.coracao(x + 12 * sin(4 * t + n), y - 90 * f, q)


def confete(d, t):
    for n in range(70):
        x, y = (n * 137.5) % 1360 - 40 + 26 * sin(2 * t + n), (n * 71 + t * (110 + 9 * (n % 7))) % 640
        with plano(d, x, y, giro=(n * 40 + 170 * t * (1 if n % 2 else -1)) % 360):
            d.caixa(-7, -4, 14, 8, (OURO, "#ef8fa0", "#7cc3b8", PAPEL)[n % 4], 2)


def neve(d, t):
    for i in range(90):
        z = 0.6 + 0.4 * ((i * 7) % 5) / 4
        d.oval((i * 97 + 24 * sin(0.9 * t + i)) % 1330 - 25, (i * 137 + 100 * z * t) % 740 - 10, 6 * z, 6 * z, "#fffdf2e0")


def monte(d, x, y, w, h, cor="#f4f8fc"):
    """Montinho de neve encostado no chão em ``y``."""
    p = sk.Path().moveTo(x - w / 2, y)
    p.cubicTo(x - 0.46 * w, y - 0.5 * h, x - 0.34 * w, y - 0.62 * h, x - 0.24 * w, y - 0.56 * h)
    p.cubicTo(x - 0.16 * w, y - 1.08 * h, x + 0.12 * w, y - 1.12 * h, x + 0.18 * w, y - 0.66 * h)
    p.cubicTo(x + 0.32 * w, y - 0.78 * h, x + 0.45 * w, y - 0.42 * h, x + w / 2, y)
    d.oval(x, y + 2, w * 0.54, 9, "#2a1c1430")
    d.tracado(p.close(), TINTA, 7)
    d.c.drawPath(p, tinta(cor))
    e = escurecer(cor, 0.87)
    d.linha([(x - 0.3 * w, y - 0.2 * h), (x - 0.08 * w, y - 0.12 * h), (x + 0.1 * w, y - 0.2 * h)], e, 5)
    d.linha([(x - 0.06 * w, y - 0.7 * h), (x + 0.06 * w, y - 0.66 * h)], e, 5)


def capa_de_neve(d, x, y, w, h=16):
    """Neve acumulada em cima de um toldo, degrau ou lampião: reta embaixo e ondulada em cima."""
    n = max(2, round(w / 60))
    p = sk.Path().moveTo(x, y)
    for i in range(n):
        a = x + w * i / n
        p.cubicTo(a + 0.1 * w / n, y - h * (1.25 if i % 2 else 1), a + 0.9 * w / n, y - h * (1.25 if i % 2 else 1), a + w / n, y - 0.3 * h * (i < n - 1))
    d.tracado(p.close(), TINTA, 6)
    d.c.drawPath(p, tinta("#f7fafd"))


def fumaca(d, t, dens, y0=0.0):
    """Nuvens claras e lentas. Cobrem de cima para baixo conforme ``dens``."""
    for n in range(int(34 * dens)):
        x = (n * 211 + 18 * t * (1 + n % 3)) % 1500 - 110
        y = y0 + ((n * 83) % 300) * (0.45 + 0.75 * dens) + 10 * sin(0.8 * t + n)
        d.oval(x, y, 120 + 13 * (n % 5), 58 + 7 * (n % 4), "#8f8f9b46")


def presente(d, x, y, w, h, cor, fita=OURO):
    d.caixa(x - w / 2, y - h, w, h, cor, 5, TINTA)
    d.caixa(x - w * 0.09, y - h, w * 0.18, h, fita)
    d.caixa(x - w / 2 - 6, y - h - 6, w + 12, h * 0.26, cor, 5, TINTA)
    d.caixa(x - w * 0.09, y - h - 4, w * 0.18, h * 0.24, fita)
    for j in (-1, 1):
        d.oval(x + j * w * 0.13, y - h - 18, w * 0.14, 13, fita, TINTA)


def pinheiro(d, x, y, k, t):
    with plano(d, x, y, k):
        d.caixa(-18, -50, 36, 52, "#7a4a35", 3, TINTA)
        for w, a, b in ((150, -44, -190), (122, -140, -272), (90, -228, -350)):
            d.pol([(-w, a), (w, a), (0, b)], "#3f7d5a", TINTA, 5)
        for n in range(13):
            yy = -62 - 21 * n
            xx = (132 - 8.6 * n) * sin(2.3 * n + 0.6)
            d.oval(xx, yy, 11, 11, (VERMELHO, OURO, "#7cc3e0")[n % 3] if sin(3 * t + n) > -0.6 else PAPEL, TINTA, 3)
        d.pol([(26 * (1 if n % 2 == 0 else 0.45) * sin(n * pi / 5), -356 - 26 * (1 if n % 2 == 0 else 0.45) * cos(n * pi / 5)) for n in range(10)],
              OURO, TINTA)


def janela(d, x, y, w, h, noite=False, t=0.0, frio=False):
    d.caixa(x - 8, y - 8, w + 16, h + 16, PAPEL, 10, TINTA, 5)
    d.c.save()
    d.c.clipRect(sk.Rect.MakeXYWH(x + 6, y + 6, w - 12, h - 12), sk.ClipOp.kIntersect, True)
    d.caixa(x, y, w, h, "#27375c" if noite else "#93d3e0")
    if noite:
        d.oval(x + w * 0.72, y + 44, 24, 24, PAPEL)
        d.oval(x + w * 0.72 + 11, y + 38, 21, 21, "#27375c")
        for n in range(9):
            d.oval(x + 16 + n * 47 % w, y + 20 + n * 61 % h, 2.4, 2.4, PAPEL)
    else:
        d.oval(x + w * 0.72, y + 48, 26, 26, OURO)
        d.oval(x + w * 0.2, y + h + 6, w * 0.6, 56, "#7fb069")
        d.oval(x + w * 0.9, y + h + 18, w * 0.5, 60, "#5f9a68")
        for a, b in ((0.25, 0.26), (0.42, 0.3)):
            d.oval(x + w * a + 6 * sin(0.5 * t), y + h * b, 26, 11, PAPEL)
    if frio:
        for n in range(16):
            d.oval(x + (n * 53) % w, y + (n * 37 + 40 * t) % h, 4, 4, BRANCO)
    d.c.restore()
    d.linha([(x + w / 2, y + 4), (x + w / 2, y + h - 4)], PAPEL, 8, True)
    d.linha([(x + 4, y + h / 2), (x + w - 4, y + h / 2)], PAPEL, 8, True)


def quadro_parede(d, x, y, cor, k=1.0):
    with plano(d, x, y, k):
        d.caixa(-44, -50, 88, 100, "#9a5f3c", 6, TINTA)
        d.caixa(-33, -39, 66, 78, PAPEL, 3)
        d.pata(0, 8, 1.0, cor)


def cama(d, x, y, k=1.0, cor="#6f86b8", frente=False):
    """Cama de lado: cabeceira à esquerda. Quem dorme entra entre as duas camadas."""
    with plano(d, x, y, k):
        if not frente:
            d.oval(0, 6, 330, 18, "#2a1c1440")
            d.caixa(-312, -250, 36, 252, "#8a5a3a", 12, TINTA, 5)
            d.caixa(-290, -112, 580, 84, "#7a4c32", 8, TINTA, 5)
            d.caixa(-280, -150, 566, 62, PAPEL, 22, TINTA, 5)
            d.caixa(-268, -196, 176, 66, BRANCO, 30, TINTA, 5)
        else:
            # A coberta sobe até o queixo e desce para os pés: esconde o ombro de quem está deitado.
            c = sk.Path().moveTo(-124, -60).lineTo(-124, -196).cubicTo(-122, -250, -60, -248, 0, -238)
            c.cubicTo(110, -222, 190, -196, 250, -186).cubicTo(284, -180, 288, -160, 288, -120).lineTo(288, -60).close()
            d.c.drawPath(c, tinta(cor))
            d.c.drawPath(c, tinta(TINTA, 5))
            for n in range(6):
                d.oval(-14 + 52 * n, -128 + 22 * (n % 2) - 6 * (n < 3), 9, 9, "#a9badf")
            v = sk.Path().moveTo(-130, -60).lineTo(-130, -200).cubicTo(-130, -250, -100, -254, -66, -250)
            v.cubicTo(-78, -190, -78, -130, -70, -60).close()
            d.c.drawPath(v, tinta(PAPEL))
            d.c.drawPath(v, tinta(TINTA, 5))
            d.caixa(276, -156, 32, 158, "#8a5a3a", 12, TINTA, 5)


# Cenários ------------------------------------------------------------------------------------
def interior(d, parede, faixa, rodape, piso, noite=False, desl=0.0):
    if noite:
        parede, faixa, rodape, piso = (escurecer(c, 0.55) for c in (parede, faixa, rodape, piso))
        parede, faixa = (("#%02x%02x%02x" % tuple(min(255, int(int(c[i:i + 2], 16) * m)) for i, m in ((1, .8), (3, .9), (5, 1.45)))) for c in (parede, faixa))
    d.caixa(-160, -120, 1600, RODAPE + 120, parede)
    for j in range(-3, 22):
        d.caixa(j * 112 - desl % 112, -120, 50, RODAPE + 120, faixa)
    d.caixa(-160, 382, 1600, 120, rodape)
    d.linha([(-160, 382), (1440, 382)], TINTA, 4, True)
    d.caixa(-160, RODAPE, 1600, 380, piso)
    risco = escurecer(piso, 0.85)
    for j in range(-8, 26):
        a = j * 92 - desl % 92
        d.linha([(640 + (a - 640) * 0.9, RODAPE), (640 + (a - 640) * 1.7, 880)], risco, 3, True)
    for y in (526, 566, 622, 694):
        d.linha([(-160, y), (1440, y)], risco, 3, True)
    d.caixa(-160, RODAPE - 20, 1600, 20, escurecer(PAPEL, 0.7) if noite else PAPEL, 0, TINTA)


SALAS = {
    "bogota": ("#f3cf9b", "#f0c88f", "#4f9189", "#c58b61"), "bebe": ("#cfe3e6", "#c2dade", "#e8a9a0", "#c99a6c"),
    "deposito": ("#d9d2c2", "#d1c9b6", "#8a93a5", "#a8a29a"), "russia": ("#c9d6c4", "#bfcebb", "#6f9a86", "#9c8f80"),
    "colonia": ("#e9d3b0", "#e2c99f", "#8f6a8c", "#a87350"), "natal": ("#e8c6a0", "#e2bc92", "#9b4a45", "#b07c55"),
    "cozinha": ("#e3e0c4", "#dad6b4", "#7fa6a0", "#c4b7a4"), "kansas": ("#d8c7e0", "#cfbcd9", "#7c6aa5", "#bb8a63"),
    "pixie": ("#f0c9c4", "#eabfb9", "#7d9cc0", "#bf906a"), "hospital": ("#c9e6e1", "#bfe0da", "#7fc0ba", "#c7cfcf"),
}


def sala(d, nome, noite=False, desl=0.0):
    interior(d, *SALAS[nome], noite, desl)


def hospital(d, t, hora=None):
    """Consultório: armário de remédios, maca, soro, quadro de letras e balança."""
    sala(d, "hospital")
    d.caixa(70, 100, 120, 120, BRANCO, 16, TINTA, 5)
    d.caixa(118, 118, 24, 84, VERMELHO, 4)
    d.caixa(88, 148, 84, 24, VERMELHO, 4)
    if hora is None:
        d.caixa(262, 92, 116, 168, BRANCO, 6, TINTA, 5)  # quadro de letras
    for n, (s, k) in enumerate((("E", 46), ("F P", 32), ("T O Z", 23), ("L P E D", 17))):
        if hora is None:
            d.texto(320, (124, 168, 205, 236)[n], s, k, TINTA, 100)
    janela(d, 610, 84, 170, 170, hora is not None, t)
    if hora is not None:
        relogio(d, 272, 160, 56, hora)
    x = 850  # armário de remédios
    d.caixa(x, 96, 200, 420, "#eef4f5", 8, TINTA, 5)
    d.caixa(x + 14, 112, 172, 232, "#a9d3d8", 5, TINTA, 3)
    for j in range(3):
        y = 182 + 76 * j
        for n in range(4):
            h = (34, 46, 28, 40)[(n + j) % 4]
            d.caixa(x + 24 + 40 * n, y - h, 28, h, (OURO, "#e58f7a", "#7c9fd0", BRANCO)[(n + 2 * j) % 4], 5, TINTA, 2.5)
            d.caixa(x + 29 + 40 * n, y - h - 9, 18, 10, PAPEL, 2, TINTA, 2)
        d.caixa(x + 14, y, 172, 9, "#8fb4ba", 0, TINTA, 2)
    d.linha([(x + 100, 114), (x + 100, 342)], TINTA, 4, True)
    for j in (0, 1):
        d.caixa(x + 14 + 88 * j, 362, 84, 138, "#d5e3e5", 5, TINTA, 3)
        d.oval(x + 86 + 28 * j, 430, 6, 6, TINTA)
    d.linha([(1108, 170), (1108, 560)], "#7d8c96", 8)  # soro
    d.linha([(1084, 176), (1132, 176)], "#7d8c96", 8)
    d.linha([(1084, 562), (1132, 562)], "#7d8c96", 8)
    d.caixa(1116, 184, 40, 66, "#d6eef5", 10, TINTA, 3)
    d.caixa(1121, 214, 30, 32, "#8cc9e0", 6)
    d.tracado(sk.Path().moveTo(1136, 250).cubicTo(1136, 330, 1170, 330, 1172, 400), "#8cc9e0", 4)
    d.caixa(1070, 422, 330, 38, "#5f9fa8", 14, TINTA, 4)  # maca
    d.caixa(1090, 402, 86, 30, BRANCO, 14, TINTA, 4)
    d.caixa(1080, 458, 320, 14, "#8a98a2", 3, TINTA, 3)
    for a in (1110, 1230, 1350):
        d.linha([(a, 472), (a, 556)], "#8a98a2", 10)
        d.oval(a, 562, 10, 10, TINTA)
    d.caixa(18, 470, 110, 26, "#8a98a2", 6, TINTA, 3)  # balança
    d.linha([(36, 470), (36, 300)], "#8a98a2", 9)
    d.oval(36, 292, 26, 26, PAPEL, TINTA, 4)
    d.linha([(36, 292), (48, 280)], VERMELHO, 4)


def ceu(d, noite=True):
    d.caixa(-160, -120, 1600, 760, "#2f4168" if noite else "#93d3e0")
    if noite:
        for n in range(44):
            d.oval((n * 173) % 1440 - 80, (n * 61) % 330, 2.6, 2.6, PAPEL)
        d.oval(1090, 116, 48, 48, PAPEL)
        d.oval(1112, 100, 42, 42, "#2f4168")
    else:
        d.oval(1090, 120, 54, 54, OURO)
        for x, y, k in ((190, 120, 1.2), (640, 84, 0.9)):
            for a, b, r in ((-42, 6, 30), (0, -6, 40), (44, 8, 28)):
                d.oval(x + a * k, y + b * k, r * k, r * 0.62 * k, PAPEL)


def chao(d, cor):
    d.caixa(-160, RODAPE, 1600, 400, cor, 0, TINTA)
    e = escurecer(cor, 0.86)
    for y in (528, 572, 636):
        d.linha([(-160, y), (1440, y)], e, 3, True)
    for j in range(-8, 24):
        d.linha([(640 + (j * 120 - 640) * 0.9, RODAPE), (640 + (j * 120 - 640) * 1.7, 880)], e, 3, True)


def casas(d, cores, noite=True, base=0, xis=False, neva=False):
    for j in range(-1, 8):
        x, h = j * 190 - 40, 240 + 40 * ((j * 7 + base) % 4)
        cor = cores[(j + base) % len(cores)]
        cor = escurecer(cor, 0.62) if noite else cor
        d.caixa(x, RODAPE - h, 184, h + 4, cor, 3, TINTA)
        d.pol([(x - 12, RODAPE - h), (x + 196, RODAPE - h), (x + 92, RODAPE - h - 92)], PAPEL if neva else escurecer(cor, 0.62), TINTA)
        if xis:  # enxaimel alemão
            m = "#4a3328"
            for a in (6, 92, 178):
                d.linha([(x + a, RODAPE - h + 4), (x + a, RODAPE)], m, 9, True)
            for b in (0, 88, 176):
                d.linha([(x + 4, RODAPE - h + b + 6), (x + 180, RODAPE - h + b + 6)], m, 9, True)
            d.linha([(x + 10, RODAPE - h + 90), (x + 88, RODAPE - h + 10)], m, 7, True)
            d.linha([(x + 174, RODAPE - h + 90), (x + 96, RODAPE - h + 10)], m, 7, True)
        for a in (30, 110):
            for b in range(2):
                d.caixa(x + a, RODAPE - h + 24 + b * 88, 44, 52, (OURO if (j + a + b) % 3 else "#3d5273") if noite else "#bfe3ea", 4, TINTA, 3)


def raios(d, x, y, a, b, t):
    d.caixa(-160, -120, 1600, 960, a)
    for n in range(14):
        g = n * pi / 7 + 0.1 * t
        d.pol([(x, y), (x + 1700 * cos(g), y + 1700 * sin(g)), (x + 1700 * cos(g + 0.22), y + 1700 * sin(g + 0.22))], b)


def palco_premio(d, t):
    d.caixa(-160, -120, 1600, 960, "#4a2740")
    for j in (-1, 1):
        d.pol([(640 + j * 520, -20), (640 + j * 420, -20), (640 - j * 60, 520), (640 + j * 260, 520)], "#ffe7a41f")
    for lado in (-1, 1):
        for n in range(5):
            d.caixa(640 + lado * (650 - 46 * n) - 30, -40, 60, 570 - 14 * n, ("#b83a45", "#a02f3d")[n % 2], 20, TINTA)
    for n in range(14):
        d.oval(-20 + n * 100, -4, 62, 48, ("#c9444c", "#b83a45")[n % 2], TINTA)
    d.caixa(-160, RODAPE, 1600, 400, "#a5683f", 0, TINTA)
    for y in (540, 600, 670):
        d.linha([(-160, y), (1440, y)], "#8a5433", 4, True)


def ambulancia(d, x, y, t, k=1.0):
    with plano(d, x, y, k):
        d.caixa(-300, -270, 600, 236, BRANCO, 40, TINTA, 5)
        d.caixa(-298, -120, 596, 26, VERMELHO, 0, TINTA)
        d.caixa(-262, -240, 130, 90, "#bfe3ea", 14, TINTA)
        for a, b in ((24, 84), (84, 24)):
            d.caixa(40 - a / 2, -190 - b / 2, a, b, VERMELHO, 4)
        luz = 0.5 + 0.5 * sin(9 * t)
        d.caixa(-60, -298, 100, 30, VERMELHO, 12, TINTA)
        d.oval(-34 + 48 * luz, -283, 15, 9, "#ffd9d0")
        for j in (-1, 1):
            d.oval(j * 186, -34, 46, 46, TINTA)
            d.oval(j * 186, -34, 23, 23, PAPEL)


def jornal(d, x, y, k, titulo, giro=0.0, figura_=None):
    with plano(d, x, y, k, giro=giro):
        adesivo(d.c, lambda p: p.caixa(-210, -250, 420, 500, PAPEL, 6, TINTA), 7)
        d.texto(0, -206, titulo, 44, TINTA, 380)
        d.linha([(-186, -176), (186, -176)], TINTA, 5)
        d.caixa(-186, -158, 372, 236, "#d9cdb0", 4, TINTA)
        for n in range(6):
            d.linha([(-186, 104 + 24 * n), (-14, 104 + 24 * n)], "#a89c86", 7)
            d.linha([(14, 104 + 24 * n), (186 - 40 * (n == 5), 104 + 24 * n)], "#a89c86", 7)
        if figura_:
            d.c.save()
            d.c.clipRect(sk.Rect.MakeXYWH(-182, -154, 364, 228), sk.ClipOp.kIntersect, True)
            figura_()
            d.c.restore()


# Direção -------------------------------------------------------------------------------------
class Quadro:
    """O que uma cena precisa saber: tempo no plano, começo de cada fala e atalhos de desenho."""

    def __init__(self, dr, d, t, dur, falas, cap, ordem, nome="", fins=()):
        self.nome, self.fins = nome, fins
        self.dr, self.d, self.t, self.dur, self.falas, self.cap, self.ordem = dr, d, t, dur, falas, cap, ordem
        self.u = ease(t / dur)

    def f(self, n=0, atraso=0.0, s=0.45):
        """De 0 a 1 a partir da fala ``n`` do plano."""
        return ease((self.t - (self.falas[n] if n < len(self.falas) else 1e9) - atraso) / s)

    def mia(self, *atores):
        """De 0 a 1: quanto a boca do gato está aberta agora, pela mesma tabela que faz o som."""
        r = 0.0
        for m in self.dr.miados:
            if m["quadro"] == self.nome and m["fala"] < len(self.fins) and (not atores or m["gato"] in atores):
                x = (self.t - self.fins[m["fala"]] - m["dt"]) / m["dur"]
                if 0 < x < 1:
                    r = max(r, float(abertura(x, m["som"])))
        return r

    def g(self, ator, x, y=PISO, k=0.6, emo="feliz", **kw):
        self.dr.atores[ator].mia = self.mia(ator)
        figura(self.dr, self.d, ator, x, y, k, self.t, self.dur + 0.01, emo, **kw)

    def h(self, ator, x, y=PISO, k=1.12, emo="feliz", **kw):
        if kw.get("acao") != "acenar":
            kw.setdefault("maos", (None, None))
        figura(self.dr, self.d, ator, x, y, k, self.t, self.dur + 0.01, emo, **kw)

    def anda(self, a, b, ini, fim):
        """Posição, distância andada e força do passo num trajeto entre dois instantes."""
        p = (self.t - ini) / max(0.01, fim - ini)
        x = a + (b - a) * ease(p)
        return x, abs(x - a), min(1.0, 3 * sin(pi * min(1, max(0, p))))


class DiretorLongo:
    """``planos`` liga o nome do plano à função que desenha; ``elenco`` cria os atores pelo contrato do motor."""

    def __init__(self, tl, elenco, planos, capitulos, largura=1920, fator=1, miados=()):
        self.miados = miados
        self.tl, self.fps, self.planos, self.capitulos = tl, tl["fps"], planos, capitulos
        self.saida, self.largura, self.fator = largura, largura * fator, fator
        self.atores = {}
        for n, (k, v) in enumerate(elenco.items()):
            v = dict(v)
            marca = v.pop("marca", None)
            a = Ator(**v)
            self.atores[k] = GatoLongo(a) if a.tipo == "gato" else CaoLongo(a) if a.tipo == "cao" else Pessoa(a, n)
            if marca:
                setattr(self.atores[k], marca, True)
                self.atores[k].veste = marca
        self.sup = sk.Surface(self.largura, self.largura * 9 // 16)
        self.menor = sk.Surface(self.saida, self.saida * 9 // 16) if fator > 1 else self.sup
        self.c = self.sup.getCanvas()
        self.c.scale(self.largura / W, self.largura / W)
        self.lista = []
        for c in tl["cenas"]:
            if not self.lista or self.lista[-1]["quadro"] != c["quadro"] or self.lista[-1]["cap"] != c["capitulo"]:
                self.lista.append(dict(quadro=c["quadro"], cap=c["capitulo"], ini=c["quadro_inicio"], falas=[], fins=[], ordem=tl["cenas"].index(c)))
            self.lista[-1]["falas"].append(c["voz_inicio_s"] - self.lista[-1]["ini"] / self.fps)
            self.lista[-1]["fins"].append(c["voz_fim_s"] - self.lista[-1]["ini"] / self.fps)
            self.lista[-1]["fim"] = c["quadro_fim"]
        self.lista[-1]["fim"] = tl["quadros"]

    def plano_(self, p, q):
        t, dur = (q - p["ini"]) / self.fps, (p["fim"] - p["ini"]) / self.fps
        d = Pincel(self.c)
        self.c.save()
        with plano(d, 640, 380, 1.0 + ZOOM * (1 if p["quadro"] in CONTINUA else ease(t / dur)), 640, 380):
            self.planos[p["quadro"]](Quadro(self, d, t, dur, p["falas"], self.capitulos.get(p["cap"], {}), p["ordem"], p["quadro"], p["fins"]))
        self.c.restore()

    def quadro(self, q):
        i = next(n for n, p in enumerate(self.lista) if q < p["fim"])
        p, n = self.lista[i], round(0.2 * self.fps)
        self.plano_(p, q)
        if i and q - p["ini"] < n:
            # O plano anterior some por cima do novo. Cada quadro continua independente dos outros.
            self.c.saveLayerAlpha(None, round(255 * (1 - ease((q - p["ini"] + 1) / (n + 1)))))
            self.plano_(self.lista[i - 1], p["ini"] - 1)
            self.c.restore()
        d, t = Pincel(self.c), q / self.fps
        self.etiquetas(d, p)
        for c in self.tl["cenas"]:
            if c["voz_inicio_s"] - 0.05 <= t < c["fim_s"] - 0.05:
                self.legenda(d, c, t)
        if self.fator > 1:
            self.menor.getCanvas().drawImageRect(self.sup.makeImageSnapshot(), sk.Rect.MakeWH(self.saida, self.saida * 9 // 16),
                                                 sk.SamplingOptions(sk.FilterMode.kLinear))
        return self.menor.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]

    def etiquetas(self, d, p):
        d.caixa(1068, 24, 184, 38, "#342831d0", 12)
        d.texto(1160, 43, "@GatoDramaTV", 22, PAPEL, 160)
        cap = self.capitulos.get(p["cap"])
        if cap and cap["nome"] and p["quadro"] != "cartao":
            w = largura_do_texto(cap["nome"], 26) + 68
            d.caixa(28, 22, w, 42, VERMELHO, 12, TINTA, 3)
            d.oval(52, 43, 16, 16, PAPEL)
            d.texto(52, 43, str(cap["numero"]), 22, TINTA, 24)
            d.texto(78 + (w - 68) / 2, 43, cap["nome"], 26, PAPEL, w - 60)

    def legenda(self, d, c, t):
        inteira = c["legenda"].replace("|", " ")
        linhas = [inteira] if len(inteira) <= 46 else [b for p in c["legenda"].split("|") for b in blocos(p, 46)]
        ini, fala, total = c["voz_inicio_s"], c["voz_fim_s"] - c["voz_inicio_s"], sum(map(len, linhas))
        for n, s in enumerate(linhas):
            f = ini + fala * len(s) / total
            if t < f + (0.3 if n == len(linhas) - 1 else 0) and t >= ini - 0.05:
                w = largura_do_texto(s, 38) + 52
                d.caixa(640 - w / 2, 640, w, 58, "#342831e6", 16)
                d.texto(640, 669, s, 38, PAPEL, 1180)
                return
            ini = f

