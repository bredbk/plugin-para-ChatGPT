"""Encenação do Zebby V3 no palco Scarlett. Usa Gato, Humano, Pincel e o diretor do motor, sem alterá-los."""
from contextlib import contextmanager
from dataclasses import replace
from math import cos, pi, sin

import numpy as np
import skia as sk

from estudio.episodio import Movimento
from estudio.geometria import Porta, braco, ease, limitar, piso_x
from estudio.poses import pose, pulso
from estudio.scarlett import (AZUL, BRANCO, OURO, PAPEL, ROSA, TINTA, VERDE, VERMELHO, DiretorScarlett, Gato, Humano,
                              Pincel, adesivo, caminho, tinta)

PISO = 1052
TOPOS = {"telefone": "#2f5d6b", "porque": "#334664", "nome": "#80424a", "aparelho": "#2f5d6b", "toque": "#334664",
         "atende": "#80424a", "visita": "#3d5a4c", "andava": "#2f5d6b", "noite": "#243650", "patinha": "#243650",
         "cartas": "#3d5a4c", "chinelos": "#80424a", "incrivel": "#5a4470", "ninguem": "#3d5a4c", "premio": "#80424a",
         "titulo": "#80424a", "perto": "#2f5d6b", "juntos": "#80424a", "milhares": "#334664", "heroi": "#5a4470", "casa": "#3d5a4c"}


@contextmanager
def plano(d, x, y, k=1, ax=0, ay=0, giro=0):
    d.c.save()
    d.c.translate(x, y)
    d.c.rotate(giro)
    d.c.scale(k, k)
    d.c.translate(-ax, -ay)
    try:
        yield
    finally:
        d.c.restore()


class Tutora(Humano):
    """Aceita o destino de cada mão, em coordenadas do próprio desenho."""

    def gesto(self, s, m, local, extra, q):
        maos = extra.get("maos")
        if maos is None:
            return super().gesto(s, m, local, extra, q)
        r = []
        for j, alvo in zip((-1, 1), maos):
            if alvo is None:
                r.append((0, 0))
                continue
            (x, y), f = alvo
            a, b = braco(j * (x - self.pes[0]) - 56, y - 244)
            r.append((a * f, b * f))
        return tuple(r)


# Personagens no palco ------------------------------------------------------------------------
def figura(dr, d, ator, x, y, k, t, dur, emocao="feliz", acao="parar", frente=1, alvo=None, f=0.0, andou=0.0, forca=0.0,
           olhar=0.0, maos=None, giro=0.0, cauda=1.0, dobra=0.0, sombra=True):
    """Desenha gato ou tutora com os pés em (x, y). ``andou`` é a distância percorrida, para o pé não patinar."""
    obj = dr.atores[ator]
    m = Movimento(ator=ator, de=0.5, ate=0.5, acao=acao, emocao=emocao)
    q = pose(acao if acao in ("acenar", "dormir") else "parar", emocao, t, t, dur)
    raio = (34 if obj.altura > 330 else 26) * k
    passo, levanta = sin(andou / raio) * forca, cos(andou / raio) * forca
    q = replace(q, passo=passo, levantar=levanta, inclinacao=q.inclinacao + 3 * passo + giro, compressao=q.compressao + dobra)
    extra = dict(alcance=f, abraco=0.0, atraso=f, alvo=(70, -20), olhar=olhar * frente, cauda=cauda)
    if alvo:
        ox, oy = obj.OMBRO[0] - obj.pes[0], obj.OMBRO[1] - obj.pes[1]
        extra["alvo"] = limitar(frente * (alvo[0] - x) / k - ox, (alvo[1] - y) / k - oy, obj.ALCANCE)
    if maos is not None:
        extra["maos"] = maos
    larg = (150 if isinstance(obj, Gato) else 84) * k
    if sombra:
        d.c.drawOval(sk.Rect.MakeLTRB(x - larg, y - 9 * k, x + larg, y + 19 * k), tinta("#2a1c1440"))
    amassa = 1 - 0.55 * q.compressao + 0.006 * sin(2.3 * t)
    d.c.save()
    d.c.translate(x, y - 2.4 * passo * passo * k)
    d.c.scale(frente * k / amassa ** 0.6, k * amassa)
    d.c.translate(-obj.pes[0], -obj.pes[1])
    obj.desenhar(d.c, t, m, q, 0.0, extra, t, dur)
    d.c.restore()


def no_corpo(x, y, k, px, py, ator="h"):
    """Ponto do desenho do personagem em coordenadas do palco."""
    pes = (230, 400) if ator == "h" else (246, 532)
    return x + (px - pes[0]) * k, y + (py - pes[1]) * k


# Objetos -------------------------------------------------------------------------------------
def monofone(d, x, y, k=1.0, giro=0.0):
    with plano(d, x, y, k, giro=giro):
        def corpo(p):
            p.tubo(sk.Path().moveTo(-52, 4).quadTo(0, -44, 52, 4), 24, VERMELHO, 4)
            for j in (-1, 1):
                p.caixa(j * 54 - 23, -6, 46, 32, VERMELHO, 13, TINTA)
        adesivo(d.c, corpo, 5)


def telefone(d, x, y, k, t, toca=True):
    """Telefone de mesa. Quando toca, o fone treme e as ondas saem em ciclos."""
    liga = (0.5 + 0.5 * sin(5.2 * t)) ** 0.5 if toca else 0
    treme = 4 * sin(62 * t) * liga
    with plano(d, x, y, k):
        def base(p):
            p.pol([(-56, -62), (56, -62), (84, 0), (-84, 0)], VERMELHO, TINTA, 5)
            p.caixa(-88, -12, 176, 20, "#9d3126", 8, TINTA)
        adesivo(d.c, base, 6)
        d.oval(0, -34, 27, 23, PAPEL, TINTA)
        for j in range(8):
            d.oval(17 * cos(j * pi / 4), -34 + 14 * sin(j * pi / 4), 3.4, 3.2, TINTA)
        monofone(d, treme, -80 - 5 * liga, 1.0, treme * 0.9)
        if toca:
            for j in (-1, 1):
                for n in range(3):
                    f = (t * 1.35 + n / 3) % 1
                    a = sin(pi * f)
                    if a > 0.05:
                        r = 34 + 62 * f
                        d.arco(j * 66, -88, r, r, *((300, 420) if j > 0 else (120, 240)), 8 * a, OURO)


def mesinha(d, x, piso=PISO - 40):
    d.oval(x, piso + 4, 100, 14, "#2a1c1440")
    for j in (-1, 1):
        d.caixa(x + j * 74 - 9, piso - 186, 18, 188, "#7c4a34", 5, TINTA)
    d.caixa(x - 92, piso - 176, 184, 54, "#a5663f", 6, TINTA)
    d.caixa(x - 22, piso - 156, 44, 12, OURO, 5, TINTA, 3)
    d.caixa(x - 106, piso - 200, 212, 26, "#c98352", 8, TINTA)


def aparelho(d, x, y, k, giro=0.0):
    """Aparelho auditivo: corpo atrás da orelha, tubo e molde."""
    with plano(d, x, y, k, giro=giro):
        def corpo(p):
            p.tracado(sk.Path().moveTo(-2, -36).cubicTo(18, -66, 54, -42, 40, -2), TINTA, 15)
            if not p.folga:
                p.tracado(sk.Path().moveTo(-2, -36).cubicTo(18, -66, 54, -42, 40, -2), "#bfe6ea", 8)
            p.tubo(sk.Path().moveTo(-6, -30).quadTo(-34, 4, -14, 40), 32, "#d99fb8", 4)
            p.oval(38, 10, 19, 17, "#f3d6bf", TINTA)
        adesivo(d.c, corpo, 6)
        d.oval(-22, 2, 5, 5, BRANCO)
        d.linha([(-20, 18), (-15, 32)], "#a9657f", 5)


def chinelo(d, x, y, k=1.0, giro=0.0, frente=1):
    with plano(d, x, y, k, giro=giro):
        d.c.scale(frente, 1)

        def corpo(p):
            p.caixa(-62, 2, 124, 22, "#8a4a5c", 11, TINTA)
            p.pol([(-6, 4), (4, -30), (34, -38), (62, -14), (62, 6)], "#ef8fa0", TINTA, 5)
        adesivo(d.c, corpo, 5)
        d.oval(38, -18, 13, 12, BRANCO, TINTA, 3)


def trofeu(d, x, y, k, giro=0.0):
    with plano(d, x, y, k, giro=giro):
        def corpo(p):
            for j in (-1, 1):
                p.tracado(sk.Path().moveTo(j * 52, -168).cubicTo(j * 112, -176, j * 104, -92, j * 36, -98), TINTA, 21)
                if not p.folga:
                    p.tracado(sk.Path().moveTo(j * 52, -168).cubicTo(j * 112, -176, j * 104, -92, j * 36, -98), "#f0b63c", 12)
            taca = sk.Path().moveTo(-64, -196).lineTo(64, -196).cubicTo(62, -108, 34, -82, 13, -72)
            taca.lineTo(13, -44).lineTo(-13, -44).lineTo(-13, -72).cubicTo(-34, -82, -62, -108, -64, -196).close()
            if p.folga:
                p.c.drawPath(taca, tinta(BRANCO))
                p.c.drawPath(taca, tinta(BRANCO, 2 * p.folga))
            else:
                p.c.drawPath(taca, tinta(OURO))
                p.c.drawPath(taca, tinta(TINTA, 5))
            p.caixa(-44, -48, 88, 18, "#f0b63c", 6, TINTA)
            p.caixa(-60, -32, 120, 34, "#7c4a34", 6, TINTA)
        adesivo(d.c, corpo, 7)
        d.pata(0, -128, 1.05, "#c2822a")
        d.linha([(-46, -182), (-42, -140)], "#fff3c4", 8)


def carta(d, x, y, k, giro):
    with plano(d, x, y, k, giro=giro):
        adesivo(d.c, lambda p: p.caixa(-62, -40, 124, 80, PAPEL, 8, TINTA), 5)
        d.linha([(-58, -36), (0, 8), (58, -36)], TINTA, 4)
        d.coracao(0, 6, 13)


def surge(d, x, y, s, n, f, cor=OURO, giro=0.0):
    if f > 0.02:
        with plano(d, x, y, f, giro=giro):
            d.texto(0, 0, s, n, cor, 420, 5)


def coracoes(d, t, xs, y0=640):
    for n, x in enumerate(xs):
        f = (t * 0.45 + n / len(xs)) % 1
        r = 21 * ease(min(1, 4 * f)) * (1 - ease((f - 0.6) / 0.4))
        if r > 0.5:
            d.coracao(x + 14 * sin(4 * t + n), y0 - 110 * f, r)


def confete(d, t):
    for n in range(46):
        x = (n * 137.5) % 760 - 20 + 26 * sin(2 * t + n)
        y = 400 + (n * 71 + t * (120 + 9 * (n % 7))) % 620
        with plano(d, x, y, giro=(n * 40 + 170 * t * (1 if n % 2 else -1)) % 360):
            d.caixa(-7, -4, 14, 8, (OURO, "#ef8fa0", "#7cc3b8", PAPEL)[n % 4], 2)


# Cenários ------------------------------------------------------------------------------------
def tabuas(d, piso, risco, desl=0.0, topo=940):
    d.caixa(-120, topo, 960, 520, piso)
    for j in range(-3, 14):
        d.linha([(piso_x(j * 92 - 120, y, desl), y) for y in (topo, 1430)], risco, 3, True)
    for y in (966, 1012, 1076, 1158, 1262):
        d.linha([(-120, y), (840, y)], risco, 3, True)
    d.caixa(-120, topo - 23, 960, 23, PAPEL, 0, TINTA)


def janela(d, x, y, w, h, noite=False, t=0.0):
    d.caixa(x - 8, y - 8, w + 16, h + 16, PAPEL, 10, TINTA, 5)
    d.c.save()
    d.c.clipRect(sk.Rect.MakeXYWH(x + 6, y + 6, w - 12, h - 12), sk.ClipOp.kIntersect, True)
    d.caixa(x, y, w, h, "#27375c" if noite else "#93d3e0")
    if noite:
        d.oval(x + w * 0.72, y + 52, 28, 28, PAPEL)
        d.oval(x + w * 0.72 + 13, y + 45, 24, 24, "#27375c")
        for n in range(9):
            d.oval(x + 16 + n * 47 % w, y + 20 + n * 61 % h, 2.4, 2.4, PAPEL)
        g = 7 * sin(7 * t)  # o galho que bate no vidro
        d.linha([(x - 20, y + h * 0.9), (x + w * 0.35, y + h * 0.62 + g), (x + w * 0.66, y + h * 0.5 + g)], "#141c30", 13)
        d.linha([(x + w * 0.35, y + h * 0.62 + g), (x + w * 0.46, y + h * 0.36 + g)], "#141c30", 8)
    else:
        d.oval(x + w * 0.72, y + 54, 30, 30, OURO)
        d.oval(x + w * 0.2, y + h + 6, w * 0.6, 62, "#7fb069")
        d.oval(x + w * 0.9, y + h + 18, w * 0.5, 66, "#5f9a68")
        for a, b in ((0.25, 0.26), (0.42, 0.3)):
            d.oval(x + w * a + 6 * sin(0.5 * t), y + h * b, 28, 12, PAPEL)
    d.c.restore()
    d.linha([(x + w / 2, y + 4), (x + w / 2, y + h - 4)], PAPEL, 8, True)
    d.linha([(x + 4, y + h / 2), (x + w - 4, y + h / 2)], PAPEL, 8, True)


def quadrinho(d, x, y, cor):
    d.caixa(x - 44, y - 52, 88, 104, "#9a5f3c", 6, TINTA)
    d.caixa(x - 33, y - 41, 66, 82, PAPEL, 3)
    d.pata(x, y + 8, 1.0, cor)


def sala(d, t):
    d.caixa(-120, 380, 960, 580, "#f3cf9b")
    for j in range(-1, 9):
        d.caixa(j * 96 - 20, 380, 40, 580, "#f0c88f")
    d.caixa(-120, 780, 960, 150, "#4f9189")
    d.linha([(-120, 780), (840, 780)], TINTA, 4, True)
    for j in range(-1, 7):
        d.caixa(j * 130 - 40, 800, 106, 96, "#458279", 8)
    janela(d, 52, 462, 190, 210, t=t)
    quadrinho(d, 330, 540, "#c97e63")
    tabuas(d, "#c58b61", "#a87350")
    d.oval(360, 1062, 340, 78, "#d9694f", TINTA)
    d.oval(360, 1062, 304, 62, "#e6846a")


def entrada(d, dr, t, desl=0.0, bate=0.0):
    d.caixa(-120, 380, 960, 580, "#dfe3b8")
    d.caixa(-120, 770, 960, 170, "#86a86f")
    d.linha([(-120, 770), (840, 770)], TINTA, 4, True)
    tabuas(d, "#b98a5e", "#9c7049", desl)
    with plano(d, 5 * sin(44 * t) * bate - desl, 0):
        cena = next(c for c in dr.ep.cenas if c.id == "visita")
        dr.cen.porta(d, Porta(500), 0.0, 0.0, cena)
        # quem chegou aparece como silhueta no vidro da porta
        d.c.save()
        d.c.clipRect(sk.Rect.MakeLTRB(437, 490, 568, 640), sk.ClipOp.kIntersect, True)
        d.oval(503 + 3 * sin(2 * t), 572, 37, 41, "#21395370")
        d.oval(503 + 3 * sin(2 * t), 664, 66, 60, "#21395370")
        d.linha([(502, 490), (502, 640)], PAPEL, 7, True)
        d.linha([(437, 565), (568, 565)], PAPEL, 7, True)
        d.c.restore()
    x = piso_x(500, 985, desl)
    d.pol([(x - 118, 962), (x + 118, 962), (x + 138, 1008), (x - 138, 1008)], "#8d5b4c", TINTA)
    d.pata(x, 994, 0.8, "#dca877")


def quarto(d, t):
    d.caixa(-120, 380, 960, 1000, "#3d4873")
    for j in range(-1, 9):
        d.caixa(j * 96 - 20, 380, 38, 580, "#414d7a")
    tabuas(d, "#5b5068", "#4b4259")
    janela(d, 498, 442, 168, 196, True, t)


def cama(d, dr, x, t, dorme=1.0, susto=0.0, dur=2.0):
    """Cama vista de frente: cabeceira, travesseiro, tutora e colcha."""
    d.caixa(x - 236, 588, 472, 420, "#7a4b45", 46, TINTA, 6)
    d.caixa(x - 208, 616, 416, 300, "#8d5a50", 34)
    d.caixa(x - 190, 668, 380, 190, "#e9e4f2", 60, TINTA, 5)
    figura(dr, d, "c", x, 1062 - 5 * susto, 1.22, t, dur, "curioso",
           "dormir" if susto <= 0.5 else "parar", maos=(None, None), olhar=11 * susto, sombra=False)


def colcha(d, x):
    d.caixa(x - 262, 878, 524, 470, "#7a6bb0", 46, TINTA, 6)
    d.caixa(x - 262, 878, 524, 62, "#efe9f7", 30, TINTA, 6)
    for i in range(3):
        for j in range(5):
            d.pata(x - 190 + 95 * j + 40 * (i % 2), 1010 + 88 * i, 0.72, "#9486c6")


def palco_premio(d, t):
    d.caixa(-120, 380, 960, 1000, "#4a2740")
    d.c.save()
    d.c.clipRect(sk.Rect.MakeLTRB(-120, 380, 840, 1000))
    for j in (-1, 1):
        d.pol([(360 + j * 330, 360), (360 + j * 250, 360), (360 + j * -40, 1000), (360 + j * 190, 1000)], "#ffe7a41f")
    d.c.restore()
    for lado in (-1, 1):
        for n in range(4):
            x = 360 + lado * (392 - 42 * n)
            d.caixa(x - 27, 380, 54, 600 - 14 * n, ("#b83a45", "#a02f3d")[n % 2], 20, TINTA)
    for n in range(9):
        d.oval(-24 + n * 96, 400, 58, 46, ("#c9444c", "#b83a45")[n % 2], TINTA)
    d.caixa(-120, 950, 960, 500, "#a5683f", 0, TINTA)
    for y in (990, 1050, 1130, 1230):
        d.linha([(-120, y), (840, y)], "#8a5433", 4, True)


# Encenação -----------------------------------------------------------------------------------
def toques(t, centros, raio=0.24):
    return max(pulso(t, c, raio) for c in centros)


def dupla(dr, d, t, dur, centros, reage):
    """O Zebby toca no braço da tutora enquanto o telefone chama."""
    mesinha(d, 104)
    telefone(d, 104, PISO - 246, 0.86, t)
    gx, hx = 322, 540
    f = toques(t, centros)
    v = ease((t - reage) / 0.35)
    figura(dr, d, "h", hx, PISO - 14, 1.2, t, dur, "feliz" if v < 0.5 else "curioso", olhar=-13 * v, maos=(None, None))
    figura(dr, d, "g", gx + 14 * f, PISO + 4, 0.6, t, dur, "curioso", frente=1,
           alvo=(hx - 76, PISO - 100), f=f, olhar=11, giro=3 * f)


def cena(dr, d, c, t, dur, p, enc):
    id, u = c.id, ease(p)
    d.c.translate(0, -128 * enc)
    if id == "telefone":
        with plano(d, 360, 900, 1.02 + 0.05 * u, 360, 900):
            sala(d, t)
            dupla(dr, d, t, dur, (0.95, 1.6, 2.25), 9)
    elif id == "porque":
        with plano(d, 360, 860, 1.0 + 0.1 * u, 360, 860):
            sala(d, t)
            figura(dr, d, "g", 360, PISO + 10, 1.0, t, dur, "curioso", olhar=10 * sin(2 * t))
        for n, (x, y, k) in enumerate(((112, 640, 1), (618, 590, 1.25), (640, 800, 0.8))):
            surge(d, x, y + 9 * sin(3 * t + n), "?", 104 * k, ease((t - 0.2 - 0.2 * n) / 0.3), VERMELHO, 10 * sin(2 * t + n))
    elif id == "nome":
        with plano(d, 360, 900, 1.08 - 0.05 * u, 360, 900):
            sala(d, t)
            figura(dr, d, "h", 508, PISO - 10, 1.26, t, dur, "feliz", "acenar")
            figura(dr, d, "g", 232, PISO + 4, 0.68, t, dur, "feliz", olhar=6)
            coracoes(d, t, (232, 372))
    elif id == "aparelho":
        with plano(d, 360, 900, 1.0 + 0.05 * u, 360, 900):
            sala(d, t)
            mesinha(d, 600)
            telefone(d, 600, PISO - 246, 0.9, t)
            figura(dr, d, "h", 300, PISO - 8, 1.32, t, dur, "curioso", olhar=-10, maos=(None, None))
        f = ease((t - 0.25) / 0.4)
        if f > 0.02:  # o aparelho ficou guardado: aparece num balão
            with plano(d, 590, 530, f):
                d.oval(0, 0, 88, 88, PAPEL, TINTA, 6)
                aparelho(d, -6, 6, 1.05, 6 * sin(2.4 * t))
    elif id == "toque":
        with plano(d, 360, 1046, 1.16 + 0.09 * u, 425, 1052):
            sala(d, t)
            dupla(dr, d, t, dur, (0.8, 1.35, 1.9), 1.0)
        surge(d, 612, 500, "!", 130, ease((t - 1.1) / 0.25), OURO, 8 * sin(5 * t))
    elif id == "atende":
        with plano(d, 360, 860, 1.0 + 0.05 * u, 360, 860):
            sala(d, t)
            x, y, k = 360, PISO + 26, 1.52
            meio = 0.47 * dur
            a = ease(t / 0.55) * (1 - ease((t - meio) / 0.4))
            b = ease((t - meio - 0.05) / 0.5)
            maos = (((108, 178), b) if b > 0.01 else None, ((350, 176), a) if a > 0.01 else None)
            figura(dr, d, "h", x, y, k, t, dur, "feliz", maos=maos, olhar=4)
            h = dr.atores["h"]
            posto = ease((t - 0.5) / 0.15)
            if posto < 1:  # na mão, a caminho da orelha
                mx, my = h.juntas(1, *h.gesto(t, None, t, dict(maos=maos), None)[1])[2]
                aparelho(d, *no_corpo(x, y, k, mx, my - 12), 0.72, 20)
            else:
                aparelho(d, *no_corpo(x, y, k, 332, 152), 0.72, 8)
                brilho = pulso(t, 0.85, 0.35)
                for n in range(3):
                    ang = -0.9 + 0.55 * n
                    cx, cy = no_corpo(x, y, k, 344, 140)
                    d.linha([(cx + cos(ang) * 44, cy + sin(ang) * 44), (cx + cos(ang) * (44 + 32 * brilho) + 0.1, cy + sin(ang) * (44 + 32 * brilho))],
                            OURO, 8)
            if b > 0.05:
                mx, my = h.juntas(-1, *h.gesto(t, None, t, dict(maos=maos), None)[0])[2]
                px, py = no_corpo(x, y, k, mx, my)
                # as pontas do fone encostam no rosto; a curva fica para fora, na palma da mão
                monofone(d, px + 18, py, 1.0, -90 + 6 * sin(3 * t))
                d.oval(px - 3, py, 30, 27, h.a.cor, TINTA, 4)
        surge(d, 130, 505, "Alô?", 66, ease((t - meio - 0.5) / 0.3), PAPEL, -6)
    elif id == "visita":
        bate = max(pulso(t, x, 0.16) for x in (0.35, 0.65, dur - 0.42, dur - 0.18))
        with plano(d, 360, 880, 1.0 + 0.07 * u, 420, 880):
            entrada(d, dr, t, bate=bate)
            figura(dr, d, "g", 226, PISO + 4, 0.76, t, dur, "curioso", olhar=13, giro=4 * bate)
        for n, (x, y) in enumerate(((612, 560), (590, 660))):
            surge(d, x, y - 14 * bate, "TOC!", 60, ease((t - 0.25 - 0.3 * n) / 0.2) * (1 + 0.12 * bate), OURO, -8 + 14 * n)
    elif id == "andava":
        with plano(d, 360, 900, 1.03, 360, 900):
            sala(d, t)
            fase = 2 * pi * t / 2.5
            gx, vel = 360 - 178 * cos(fase), sin(fase)
            nota = ease((p - 0.66) / 0.12)
            figura(dr, d, "h", 360, PISO - 52, 1.2, t, dur, "feliz" if nota < 0.5 else "curioso",
                   olhar=13 * (gx - 360) / 178 * nota, maos=(None, None))
            # vira nas pontas, quando está parado
            lado = max(-1, min(1, 5 * vel))
            lado = lado if abs(lado) > 0.25 else (0.25 if lado >= 0 else -0.25)
            with plano(d, gx, PISO + 14, 1):
                d.c.scale(lado, 1)
                figura(dr, d, "g", 0, 0, 0.56, t, dur, "preocupado", andou=abs(178 * (1 - cos(fase))),
                       forca=min(1, abs(vel) * 2.4), olhar=8)
            surge(d, 506, 560, "!", 110, nota, VERMELHO, 8 * sin(5 * t))
    elif id == "noite":
        with plano(d, 360, 860, 1.0 + 0.06 * u, 420, 860):
            quarto(d, t)
            cama(d, dr, 286, t, dur=dur)
            colcha(d, 286)
            pula = pulso(t, 0.55, 0.22)
            figura(dr, d, "g", 572, PISO + 26 - 26 * pula, 0.74, t, dur, "assustado", olhar=6, giro=-6 * pula, sombra=pula < 0.05)
        surge(d, 420, 505, "CREC!", 62, ease((t - 0.4) / 0.2) * (0.92 + 0.08 * sin(9 * t)), OURO, -9)
        for n in range(3):
            f = (t * 0.5 + n / 3) % 1
            d.texto(152 - 30 * f, 640 - 130 * f, "z", 30 + 34 * f, PAPEL, 90)
    elif id == "patinha":
        with plano(d, 360, 800, 1.14 + 0.08 * u, 400, 780):
            quarto(d, t)
            f = toques(t, (0.55, 1.0, 1.45), 0.21)
            susto = ease((t - 1.12) / 0.16)
            cama(d, dr, 286, t, susto=susto, dur=dur)
            figura(dr, d, "g", 560 - 26 * ease(t / 0.4) - 12 * f, 884, 0.72, t, dur, "curioso", frente=-1,
                   alvo=(380, 690), f=f, olhar=-10, giro=5 * f, sombra=False)
            colcha(d, 286)
            for n in range(3):
                a = 3.5 + 0.5 * n
                g = pulso(t, 1.02, 0.2)
                if g > 0.05:
                    d.linha([(404 + 30 * cos(a), 690 + 30 * sin(a)), (404 + (30 + 34 * g) * cos(a), 690 + (30 + 34 * g) * sin(a))], OURO, 8)
    elif id == "cartas":
        desl = 250 * ease((t + 0.1) / (dur + 0.2))
        with plano(d, 360, 900, 1.04, 360, 900):
            entrada(d, dr, t, 250 + desl)
            for n, x in enumerate((700, 850, 1000)):
                quadrinho(d, x - 250 - desl, 560 + 34 * (n % 2), ("#c97e63", "#4b8078", "#8a5f95")[n])
            x = 214 + 250 * ease((t + 0.1) / (dur + 0.2))
            andou = 2 * (x - 214)
            forca = min(1.0, 2.4 * sin(pi * min(1, max(0, (t + 0.1) / (dur + 0.2)))))
            figura(dr, d, "g", x, PISO + 8, 0.92, t, dur, "feliz", andou=andou, forca=forca, olhar=8)
            carta(d, x + 8, PISO + 8 - 214 * 0.92 + 3 * sin(andou / 14), 0.95, 5 * sin(andou / 24) - 4)
    elif id == "chinelos":
        with plano(d, 360, 900, 1.02 + 0.04 * u, 360, 900):
            sala(d, t)
            anda = ease(t / (0.62 * dur))
            x = 60 + 190 * anda
            figura(dr, d, "h", 524, PISO - 10, 1.2, t, dur, "feliz", olhar=-12, maos=(None, None))
            chinelo(d, 436, PISO + 28, 0.62, 0, 1)
            figura(dr, d, "g", x, PISO + 10, 0.74, t, dur, "feliz", andou=190 * anda, forca=min(1, 3 * sin(pi * min(1, t / (0.62 * dur)))),
                   olhar=9)
            chinelo(d, x + 6, PISO + 10 - 214 * 0.74 + 2 * sin(x / 12), 0.86, 5 * sin(x / 20), 1)
    elif id == "incrivel":
        d.caixa(-120, 380, 960, 1000, "#7b5aa0")
        for n in range(12):
            a = n * pi / 6 + 0.18 * t
            d.pol([(360, 860), (360 + 1100 * cos(a), 860 + 1100 * sin(a)), (360 + 1100 * cos(a + 0.26), 860 + 1100 * sin(a + 0.26))], "#8a68b0")
        figura(dr, d, "g", 360, PISO + 24, 1.04 + 0.12 * u, t, dur, "curioso", olhar=6 * sin(1.8 * t), giro=-4 + 8 * u)
    elif id == "ninguem":
        with plano(d, 360, 880, 1.0 + 0.05 * u, 360, 880):
            d.caixa(-120, 380, 960, 580, "#e6dfae")
            d.caixa(-120, 790, 960, 150, "#7fa36b")
            tabuas(d, "#b98a5e", "#9c7049")
            d.caixa(84, 448, 552, 262, "#8a5a3a", 12, TINTA, 5)
            d.caixa(102, 466, 516, 226, "#2f6a57", 5)
            d.texto(360, 520, "AULAS DE GATO", 44, "#cfe6d8", 460)
            surge(d, 360, 614, "ZERO!", 92, ease((t - 0.45) / 0.3), OURO, -4)
            figura(dr, d, "g", 300, PISO + 10, 0.76, t, dur, "feliz", "acenar")
    elif id == "casa":
        with plano(d, 360, 900, 1.0 + 0.07 * u, 360, 830):
            d.caixa(-120, 200, 960, 1200, "#93d3e0")
            d.oval(612, 500, 46, 46, OURO)
            for n, (x, y) in enumerate(((120, 500), (430, 462))):
                for a, b, r in ((-42, 6, 30), (0, -6, 40), (44, 8, 28)):
                    d.oval(x + a + 10 * t + 6 * n, y + b, r, r * 0.62, PAPEL)
            d.oval(60, 1010, 420, 130, "#5f9a68")
            d.oval(680, 1020, 400, 140, "#7fb069")
            d.caixa(-120, 1030, 960, 400, "#86b36c")
            d.caixa(486, 560, 50, 110, "#a5563f", 0, TINTA)
            d.caixa(478, 548, 66, 20, "#8a4433", 4, TINTA)
            d.pol([(116, 730), (604, 730), (520, 600), (200, 600)], "#5a5f78", TINTA, 6)
            d.caixa(146, 730, 428, 340, "#c9694f", 0, TINTA, 6)
            for y in range(6):
                for x in range(7):
                    if (x + y) % 3 == 0:
                        d.caixa(158 + 58 * x + 14 * (y % 2), 746 + 54 * y, 34, 12, "#b5573f", 3)
            d.pol([(176, 1070), (272, 1070), (330, 1200), (130, 1200)], "#e0c9a0", TINTA, 4)
            # os dois na janela
            d.caixa(306, 778, 252, 206, PAPEL, 10, TINTA, 5)
            d.c.save()
            d.c.clipRect(sk.Rect.MakeXYWH(320, 792, 224, 178), sk.ClipOp.kIntersect, True)
            d.caixa(320, 792, 224, 178, "#f3cf9b")
            figura(dr, d, "h", 480, 1024, 0.55, t, dur, "feliz", olhar=-6, maos=(None, None), sombra=False)
            figura(dr, d, "g", 376, 1022, 0.33, t, dur, "feliz", olhar=6, sombra=False)
            d.c.restore()
            d.caixa(296, 976, 272, 20, PAPEL, 6, TINTA)
            d.caixa(172, 838, 104, 232, VERDE, 8, TINTA, 5)
            d.caixa(192, 862, 64, 66, "#93d3e0", 6, TINTA, 4)
            d.oval(258, 964, 7, 7, OURO, TINTA, 3)
            d.pata(224, 1000, 0.6, PAPEL)
            for x, k in ((60, 1.0), (662, 1.15)):
                d.oval(x, 1056, 72 * k, 52 * k, "#4d8757", TINTA)
                for n in range(4):
                    d.oval(x - 42 * k + 28 * n * k, 1048 + 14 * (n % 2), 8, 8, ("#ef8fa0", OURO)[n % 2])
            coracoes(d, t, (420, 520), 770)
    elif id == "perto":
        desl = 300 * ease((t + 0.1) / (dur + 0.2))
        forca = min(1.0, 2.4 * sin(pi * min(1, max(0, (t + 0.1) / (dur + 0.2)))))
        with plano(d, 360, 900, 1.03, 360, 900):
            d.caixa(-120, 380, 960, 580, "#f3cf9b")
            d.caixa(-120, 780, 960, 150, "#4f9189")
            d.linha([(-120, 780), (840, 780)], TINTA, 4, True)
            for n, x in enumerate((120, 420, 720, 1020)):
                if n % 2:
                    janela(d, x - 95 - desl, 462, 190, 210, t=t)
                else:
                    quadrinho(d, x - desl, 560, ("#c97e63", "#4b8078")[n // 2])
            tabuas(d, "#c58b61", "#a87350", desl)
            figura(dr, d, "h", 520, PISO - 10, 1.2, t, dur, "feliz", andou=desl, forca=0.7 * forca, maos=(None, None), olhar=6)
            figura(dr, d, "g", 206, PISO + 10, 0.62, t, dur, "feliz", andou=desl, forca=forca, olhar=9)
    elif id == "juntos":
        with plano(d, 360, 940, 1.04 + 0.07 * u, 360, 940):
            sala(d, t)
            figura(dr, d, "h", 470, PISO - 6, 1.34, t, dur, "feliz", olhar=-8, maos=(None, None))
            figura(dr, d, "g", 236, PISO + 8, 0.74, t, dur, "feliz", olhar=8, giro=3)
            coracoes(d, t, (190, 330, 610), 660)
    elif id == "milhares":
        with plano(d, 360, 880, 1.0 + 0.05 * u, 360, 880):
            palco_premio(d, t)
            for n, ator in enumerate(("p1", "p2", "p3", "p4", "p5", "p6", "p7")):
                fundo = n < 4
                x = 90 + 180 * n if fundo else 150 + 210 * (n - 4)
                sobe = ease((t - 0.12 * n) / 0.35)
                if sobe > 0.02:
                    pulo = 10 * abs(sin(2.6 * t + 1.7 * n))
                    figura(dr, d, ator, x, (PISO - 92 if fundo else PISO + 42) + 60 * (1 - sobe) - pulo, 0.4 if fundo else 0.54, t + n, dur + 9,
                           ("feliz", "curioso")[n % 2], olhar=8 * sin(t + n), sombra=pulo < 4)
    elif id == "heroi":
        d.caixa(-120, 380, 960, 1000, "#7b5aa0")
        for n in range(12):
            a = n * pi / 6 + 0.12 * t
            d.pol([(360, 860), (360 + 1100 * cos(a), 860 + 1100 * sin(a)), (360 + 1100 * cos(a + 0.26), 860 + 1100 * sin(a + 0.26))], "#8a68b0")
        v = 16 * sin(3.1 * t)
        capa = sk.Path().moveTo(300, 830).lineTo(420, 830).cubicTo(520, 900, 560 + v, 980, 590 + v, 1056)
        capa.quadTo(470 + v, 1030, 360, 1058).quadTo(250 + v, 1030, 130 + v, 1056).cubicTo(170 + v, 980, 200, 900, 300, 830).close()
        d.c.drawPath(capa, tinta(BRANCO, 18))
        d.c.drawPath(capa, tinta(VERMELHO))
        d.c.drawPath(capa, tinta(TINTA, 6))
        figura(dr, d, "g", 360, PISO + 24, 1.02 + 0.06 * u, t, dur, "feliz", olhar=5 * sin(1.8 * t))
        coracoes(d, t, (110, 610), 760)
    elif id in ("premio", "titulo"):
        with plano(d, 360, 880, 1.0 + 0.05 * u, 360, 880):
            palco_premio(d, t)
            confete(d, t)
            if id == "premio":
                sobe = ease((t - 0.35) / 0.6)
                figura(dr, d, "g", 240, PISO + 8, 0.84, t, dur, "feliz", olhar=10)
                trofeu(d, 540, PISO + 4 - 26 * sin(pi * sobe), 1.42 * max(0.02, sobe), 3 * sin(2.4 * t))
            else:
                figura(dr, d, "h", 536, PISO - 10, 1.22, t, dur, "feliz", "acenar")
                figura(dr, d, "g", 306, PISO + 6, 0.68, t, dur, "feliz", olhar=6)
                trofeu(d, 116, PISO + 8, 1.0, 2 * sin(2.4 * t))
                coracoes(d, t, (250, 400), 690)


class DiretorZebby(DiretorScarlett):
    def __init__(self, ep, tl, largura=1080, fator=1):
        super().__init__(ep, tl, largura, fator)
        self.atores["h"] = Tutora(ep.personagens["h"], 1)
        # Na cama ela está sem os óculos.
        self.atores["c"] = Tutora(ep.personagens["h"].model_copy(update={"acessorio": "nenhum"}), 1)
        base = ep.personagens["g"]
        for n, (cor, cor2, pelo) in enumerate((("#d98a45", "#b5652c", "rajado"), ("#8f939e", "#6b7080", "rajado"), ("#f0e3cc", "#c9a985", "liso"),
                                               ("#3b3a46", "#5a5868", "liso"), ("#c9793e", "#4a3a3a", "malhado"), ("#a9845f", "#7b5b40", "rajado"),
                                               ("#e2a45f", "#c07a3a", "bicolor")), 1):
            self.atores[f"p{n}"] = Gato(base.model_copy(update=dict(cor=cor, cor2=cor2, pelagem=pelo)))
        self.cen.paleta = lambda c: (TOPOS[c.id], "#f3cf9b", "#4f9189", "#c58b61")

    def palco(self, q, i, p):
        faixa = self.tl["cenas"][i]
        t, dur = q / self.fps - faixa["inicio_s"], faixa["fim_s"] - faixa["inicio_s"]
        self.c.save()
        self.c.clipRect(sk.Rect.MakeLTRB(0, 408, 720, 1280))
        cena(self, Pincel(self.c), self.ep.cenas[i], t, dur, p, ease((q - self.fim) / self.fps / 0.4))
        self.c.restore()


def efeitos(tl, sr=48000):
    """Sons curtos com altura definida, só nas pausas: nada toca por cima da voz."""
    n = round(tl["quadros"] / tl["fps"] * sr)
    y = np.zeros(n)

    def tom(ini, hz, dur, amp, queda):
        i = int(ini * sr)
        t = np.arange(max(0, min(int(dur * sr), n - i))) / sr
        y[i:i + len(t)] += amp * np.sin(2 * pi * hz * t) * np.minimum(1, t * 90) * np.exp(-queda * t) * np.minimum(1, (dur - t) * 40)

    for c in tl["cenas"]:
        a, b = c["voz_fim_s"] + 0.05, c["fim_s"]
        if c["id"] == "telefone":
            for k in range(7):
                tom(a + 0.045 * k, (1175, 1480)[k % 2], 0.08, 0.09, 12)
        if c["id"] == "visita":
            for k in range(2):
                tom(b - 0.42 + 0.24 * k, 196, 0.12, 0.2, 34)
        if c["id"] in ("premio", "titulo", "heroi"):
            for k, hz in enumerate((784, 988, 1175)):
                tom(a + 0.1 * k, hz, 0.4, 0.07, 8)
    return y
