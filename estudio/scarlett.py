"""Visual "scarlett": personagens de adesivo do GatoDrama, dirigidos só pelo roteiro.

Arte do padrão Scarlett/Quilty e dos estudos do Flame (cauda contínua, pata solta e escala
de objetos), sem nada preso a um episódio. Coordenadas de palco em 720 × 1280.

Tudo é vetor com suavização de borda e posição fracionária: um movimento lento anda frações
de pixel, em vez de pular de pixel em pixel. Cada quadro depende só do tempo.
"""

import hashlib
import os
from dataclasses import replace
from contextlib import contextmanager
from functools import lru_cache
from math import cos, pi, sin
from multiprocessing import get_context
from pathlib import Path

import av
import numpy as np
import skia as sk

from .arte import Tela
from .convites import DURACAO_LIKE_S, convite_curtir, cor_da_pata, patinha
from .geometria import PX_CM, Porta, braco, ease, limitar
from .poses import piscar, pose, pulso
from .voz import cena_no_quadro

FONTE = Path(__file__).parent / "fontes" / "LiberationSerif-Bold.ttf"
TINTA, PAPEL, BRANCO = "#342831", "#fff5da", "#fffdf2"
VERMELHO, AZUL, OURO, ROSA, VERDE = "#c64431", "#213953", "#ffd367", "#f4988b", "#4b8078"
CHAO = 1052  # onde os pés do primeiro plano se apoiam
CHAO_PORTA = 978  # quem mexe na porta fica no plano dela
BUEIRO_Y, BUEIRO_A, BUEIRO_B = 1004, 226, 58  # vão da galeria: centro e raios internos
CARGA = 0.40  # escala do animal no colo de um adulto
PERFIL = {"pt": "@GatoDramaTV", "en": "@KittyDramaTV"}
CONVITE = {"pt": ("Inscreva-se no", "GatoDramaTV"), "en": ("Subscribe to", "KittyDramaTV")}
SELO = {("pt", "real"): "HISTÓRIA REAL", ("pt", "ficcao"): "FICÇÃO",
        ("en", "real"): "TRUE STORY", ("en", "ficcao"): "FICTION"}
# (topo, parede, rodapé, piso). O episódio sorteia por onde começar, para os vídeos não ficarem iguais.
PALETAS = [
    ("#334664", "#f5d6a4", "#51968f", "#c88c63"), ("#80424a", "#eba48a", "#b9635e", "#c98a63"),
    ("#3d5a4c", "#e6dfae", "#7fa36b", "#b98a5e"), ("#5a4470", "#e3c3dc", "#9a77ad", "#b98567"),
    ("#2f5d6b", "#c9e2dc", "#5f9fa4", "#c79a6d"), ("#7a5230", "#f6cf8f", "#c97f4b", "#a9714d"),
]
PESADAS = ("triste", "preocupado", "assustado", "bravo")


def sorteio(texto):
    return int(hashlib.sha256(texto.encode()).hexdigest()[:8], 16)


@lru_cache(None)
def tipo_de_letra():
    t = sk.Typeface.MakeFromFile(str(FONTE))
    if not t:
        raise ValueError(f"Fonte não encontrada: {FONTE}")
    return t


@lru_cache(512)
def largura_do_texto(s, n):
    return sk.Font(tipo_de_letra(), n).measureText(s)


@lru_cache(512)
def tinta(c, w=0.0, redondo=True):
    argb = int(c[1:7], 16) | (int(c[7:9], 16) if len(c) == 9 else 255) << 24
    p = sk.Paint(Color=argb, AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap if redondo else sk.Paint.kButt_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


class Pincel:
    """Formas com contorno por dentro. Com ``folga``, desenha só a silhueta branca do adesivo."""

    def __init__(self, c, folga=0.0):
        self.c, self.folga = c, folga

    def oval(self, x, y, a, b, c=None, borda=None, w=4):
        f = self.folga
        if f:
            self.c.drawOval(sk.Rect.MakeLTRB(x - a - f, y - b - f, x + a + f, y + b + f), tinta(BRANCO))
            return
        if c:
            self.c.drawOval(sk.Rect.MakeLTRB(x - a, y - b, x + a, y + b), tinta(c))
        if borda:
            h = w / 2
            self.c.drawOval(sk.Rect.MakeLTRB(x - a + h, y - b + h, x + a - h, y + b - h), tinta(borda, w))

    def caixa(self, x, y, w, h, c, r=0, borda=None, k=4):
        if w <= 0 or h <= 0:
            return
        f, r = self.folga, min(r, w / 2, h / 2)
        if f:
            self.c.drawRoundRect(sk.Rect.MakeXYWH(x - f, y - f, w + 2 * f, h + 2 * f), r + f, r + f, tinta(BRANCO))
            return
        self.c.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, tinta(c))
        if borda and w > k and h > k:
            m, q = k / 2, max(0, r - k / 2)
            self.c.drawRoundRect(sk.Rect.MakeXYWH(x + m, y + m, w - k, h - k), q, q, tinta(borda, k))

    def tracado(self, path, c, w, redondo=True):
        self.c.drawPath(path, tinta(BRANCO, w + 2 * self.folga) if self.folga else tinta(c, w, redondo))

    def linha(self, pts, c=TINTA, w=4, reta=False):
        self.tracado(caminho(pts), c, w, not reta)

    def pol(self, pts, c, borda=None, w=4):
        p = caminho(pts).close()
        if self.folga:
            self.c.drawPath(p, tinta(BRANCO))
            self.c.drawPath(p, tinta(BRANCO, 2 * self.folga))
            return
        self.c.drawPath(p, tinta(c))
        if borda:
            self.c.drawPath(p, tinta(borda, w))

    def arco(self, x, y, a, b, ini, fim, w=5, c=TINTA):
        if self.folga:
            return
        h = w / 2
        self.c.drawArc(sk.Rect.MakeLTRB(x - a + h, y - b + h, x + a - h, y + b - h), ini, (fim - ini) % 360, False,
                       tinta(c, w))

    def tubo(self, path, w, c, borda=3.5):
        """Membro arredondado, com o contorno de uma peça só."""
        self.tracado(path, TINTA, w + 2 * borda)
        if not self.folga:
            self.tracado(path, c, w)

    def texto(self, x, y, s, n, c=TINTA, largura=615, contorno=0):
        n = min(n, n * largura / max(1, largura_do_texto(s, n)))
        f = sk.Font(tipo_de_letra(), n)
        f.setSubpixel(True)
        m = f.getMetrics()
        px, py = x - f.measureText(s) / 2, y - (m.fAscent + m.fDescent) / 2
        if contorno:
            self.c.drawString(s, px, py, f, tinta(TINTA, 2 * contorno))
        self.c.drawString(s, px, py, f, tinta(c))

    def coracao(self, x, y, r, c=VERMELHO):
        p = sk.Path().moveTo(x, y + r)
        p.cubicTo(x - 1.9 * r, y - 0.25 * r, x - 0.95 * r, y - 1.45 * r, x, y - 0.45 * r)
        p.cubicTo(x + 0.95 * r, y - 1.45 * r, x + 1.9 * r, y - 0.25 * r, x, y + r)
        self.c.drawPath(p.close(), tinta(c))

    def pata(self, x, y, k, c):
        self.oval(x, y, 21 * k, 16 * k, c)
        for j in (-1, 0, 1):
            self.oval(x + j * 19 * k, y - 25 * k + abs(j) * 6 * k, 7 * k, 10 * k, c)


def caminho(pts):
    p = sk.Path().moveTo(*map(float, pts[0]))
    for q in pts[1:]:
        p.lineTo(*map(float, q))
    return p


def articulado(a, b, c, curva=0.26):
    """Ombro, cotovelo e mão numa linha só, com a dobra arredondada."""
    m1 = [curva * p + (1 - curva) * q for p, q in zip(a, b)]
    m2 = [curva * p + (1 - curva) * q for p, q in zip(c, b)]
    return sk.Path().moveTo(*a).lineTo(*m1).quadTo(*b, *m2).lineTo(*c)


def adesivo(c, desenhar, folga):
    """Silhueta branca primeiro, desenho por cima."""
    desenhar(Pincel(c, folga))
    desenhar(Pincel(c))


def escurecer(c, k=0.6):
    return "#" + "".join(f"{round(int(c[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def lagrima(d, x, y, s, fase=0.0):
    t = (s * 0.8 + fase) % 1
    k = min(1, t * 5, (1 - t) * 4)
    d.oval(x, y + 20 * t * t, 7 * k, 10 * k, "#7cc9ee", TINTA, min(2, 9 * k))


# Personagens ----------------------------------------------------------------------------
class Gato:
    """Desenho com os pés em (246, 532), virado para a direita."""

    pes, altura = (246, 532), 470
    OMBRO = (304, 426)  # pata que gesticula, em repouso
    ALCANCE = 96  # a pata solta não vai além disto; quem se aproxima é o corpo

    def __init__(self, ator):
        self.a, self.pelo = ator, ator.cor
        self.marca = ator.cor2 or escurecer(ator.cor)
        # Gato preto inteiro: patas e focinho escuros e olhos dourados, senão o rosto some.
        luz = sum(int(ator.cor[i:i + 2], 16) * p for i, p in ((1, 0.3), (3, 0.59), (5, 0.11)))
        self.preto_solido = ator.pelagem == "liso" and luz < 60
        self.patas = "#403e50" if self.preto_solido else BRANCO
        self.peito = "#353345" if self.preto_solido else (BRANCO if ator.pelagem != "liso" else PAPEL)

    def desenhar(self, c, s, m, q, boca, extra, local, dur):
        dorme = m.acao == "dormir"
        c.save()
        c.translate(2 * self.pes[0], 0)
        c.scale(-1, 1)  # a cauda fica do lado contrário ao gesto e ao caminho
        adesivo(c, lambda d: self.cauda(d, s, 0.35 if dorme else extra["cauda"], m.emocao), 9)
        c.restore()
        dy = 5 * sin(3 * s) + q.compressao * 150 - 5 * q.recolher + (58 if dorme else 0)
        giro = q.inclinacao + 2.5 * extra["olhar"] / 14

        def corpo(d):
            self.tronco(d, q, extra)
            if self.a.coleira:
                d.caixa(168, 359 + dy, 156, 27, self.a.coleira, 12, TINTA)
            c.save()
            c.translate(0, dy)
            c.rotate(giro, 246, 300)
            self.cabeca(d, s, m, q, boca, extra, local, dur)
            c.restore()
            d.oval(189 - 52 * extra["abraco"], 427 - 34 * extra["abraco"], 24, 34, self.patas, TINTA)

        adesivo(c, corpo, 9)
        self.pata_solta(c, s, m, q, extra)

    def cauda(self, d, s, exposta, emocao):
        """Uma silhueta contínua que afina até a ponta. A onda chega na ponta com atraso."""
        if self.a.sem_cauda or exposta <= 0.02:
            return
        u = np.linspace(0, 1, 48)
        ritmo, forca = {"feliz": (4.2, 20), "bravo": (7, 17), "assustado": (9, 6)}.get(emocao, (2.6, 14))
        baixa = 44 if emocao in ("triste", "assustado") else 0
        onda = forca * np.sin(ritmo * s - 1.5 * u)
        x = 301 + exposta * (180 * u + 26 * np.sin(pi * u))
        y = 448 + 24 * np.sin(pi * u) - (116 - baixa + onda) * u**2
        eixo = np.stack([x, y], axis=1)
        tang = np.gradient(eixo, axis=0)
        tang /= np.linalg.norm(tang, axis=1)[:, None]
        normal = np.stack([-tang[:, 1], tang[:, 0]], axis=1)

        def faixa(r):
            lado = normal * (r - 6 * u[:, None])
            arco = np.linspace(0, pi, 16)[:, None]
            ponta = eixo[-1] + (r - 6) * (normal[-1] * np.cos(arco) + tang[-1] * np.sin(arco))
            return np.vstack([eixo + lado, ponta, (eixo - lado)[::-1]])

        if d.folga:
            d.c.drawPath(caminho(faixa(29 + d.folga)).close(), tinta(BRANCO))
            return
        d.pol(faixa(29), TINTA)
        d.pol(faixa(24), self.marca if getattr(self,"ragdoll",False) else self.pelo)
        if self.a.pelagem in ("rajado", "malhado"):
            cor = self.marca if self.a.pelagem == "rajado" else BRANCO
            lado = normal * (24 - 6 * u[:, None])
            for i in (21, 33):  # longe da ponta
                j = i + 5
                d.pol(np.vstack([(eixo + lado)[i:j], (eixo - lado)[i:j][::-1]]), cor)

    def tronco(self, d, q, extra):
        d.oval(246, 393, 118, 130, self.pelo, TINTA, 6)
        d.oval(246, 404, 76, 99, self.peito)
        for j in (-1, 1):
            x = 246 + j * 66 + 20 * j * q.passo
            y = 505 - 17 * max(0, q.levantar * j) - 23 * q.recolher
            d.oval(x, y, 39, 27, self.patas, TINTA, 5)
            for h in (-10, 10):
                d.arco(x + h, y + 24, 6, 10, 200, 315, 3)

    def pata_solta(self, c, s, m, q, extra):
        """A pata conserva o tamanho e faz um arco curto até o alvo."""
        x0, y0 = self.OMBRO
        if m.acao == "acenar":
            f = q.aceno
            x, y, palma = x0 + (49 + 9 * sin(8 * s)) * f, y0 - (44 - 6 * cos(8 * s)) * f, f
        else:
            f, (dx, dy) = max(extra["alcance"], extra["abraco"]), extra["alvo"]
            x, y, palma = x0 + dx * f, y0 + dy * f - 40 * f * (1 - f), 0

        def pata(d):
            d.oval(x, y, 25, 34, self.patas, TINTA)
            if palma > 0.5 and not d.folga:
                k = ease((palma - 0.5) * 2)
                d.oval(x, y + 8, 12 * k, 10 * k, ROSA)
                for r in (-1, 0, 1):
                    d.oval(x + 11 * r, y - 10 - 4 * (1 - abs(r)), 4.6 * k, 5.6 * k, ROSA)

        if f > 0.02:
            adesivo(c, pata, 5)
        else:
            pata(Pincel(c))

    def cabeca(self, d, s, m, q, boca, extra, local, dur):
        c, e, tipo = d.c, m.emocao, self.a.pelagem
        liso, rajado, bicolor, malhado = (tipo == t for t in ("liso", "rajado", "bicolor", "malhado"))
        dorme, feliz = m.acao == "dormir", e == "feliz"
        baixa = 12 if e in ("triste", "assustado") else 0
        for j in (-1, 1):
            tip = 246 + j * (139 - q.orelhas * 0.7 - pulso(local, 0.85 + 0.14 * j, 0.15) * 8)
            orelha = sk.Path().moveTo(246 + j * 161, 196).lineTo(tip + j * 7, 70 + baixa)
            orelha.quadTo(tip, 54 + baixa, tip - j * 9, 66 + baixa).lineTo(246 + j * 66, 139).close()
            if d.folga:
                c.drawPath(orelha, tinta(BRANCO))
                c.drawPath(orelha, tinta(BRANCO, 2 * d.folga))
                continue
            c.drawPath(orelha, tinta(self.marca if getattr(self,"ragdoll",False) else self.pelo))
            c.drawPath(orelha, tinta(TINTA, 4))
            d.pol([(246 + j * 143, 158), (tip - j * 2, 88 + baixa), (246 + j * 91, 137)], ROSA)
        if d.folga:
            d.oval(246, 229, 184, 144)
            for j in (-1, 1):
                for h in range(3):
                    d.linha([(246 + j * 148, 258 + h * 16), (246 + j * 208, 244 + h * 29)])
            return
        v = extra["olhar"]  # o rosto desliza na direção do olhar, como quem vira a cabeça
        eixo = 246 + v + 4 * q.olhar
        d.oval(246, 229, 184, 144, self.pelo if (rajado or liso) else BRANCO)
        c.save()
        c.clipPath(sk.Path().addOval(sk.Rect.MakeLTRB(62, 85, 430, 373)), sk.ClipOp.kIntersect, True)
        c.translate(0.35 * v, 0)
        if getattr(self, "ragdoll", False):
            from .victor import mascara
            mascara(d, eixo-0.35*v)
        if getattr(self, "winnie", False):
            from .winnie import pelagem
            pelagem(d,eixo-.35*v)
        if getattr(self, "fumaca", False):
            from .chamine import manchas
            manchas(d,eixo-.35*v)
        if getattr(self, "tartaruga", False):
            from .natal import pelo
            pelo(d)
        if bicolor or malhado:
            for j in (-1, 1):
                cor = self.marca if malhado and j == 1 else self.pelo
                d.oval(246 + j * 172, 83 if bicolor else 77, 146, 139 if bicolor else 132, cor)
        if rajado or malhado:
            for j in (-1, 0, 1):
                x = 246 + j * 36
                d.pol([(x - 13, 78), (x + 13, 78), (x - j * 8, 155 - abs(j) * 16)], escurecer(self.marca, 0.85))
        if rajado:
            for j in (-1, 1):
                for y in (203, 232):
                    d.pol([(246 + j * 192, y - 10), (246 + j * 128, y + 6), (246 + j * 192, y + 16)], self.marca)
        c.restore()
        if rajado:
            # A faixa branca do focinho acompanha o nariz, não as listras da testa.
            d.pol([(eixo, 194), (eixo - 33, 273), (eixo + 33, 273)], BRANCO)
        if rajado or liso:
            d.oval(eixo, 298, 68, 40, "#4c4657" if self.preto_solido else BRANCO)
        d.oval(246, 229, 184, 144, None, TINTA, 6)
        fechado = 1 if dorme else max(piscar(s), ease(pulso(local, 0.62 * dur, 0.4)) if feliz else 0)
        for j in (-1, 1):
            d.oval(246 + j * 108 + 0.5 * v, 273, 27, 14, "#ffb0a2")
            for h in range(3):
                d.linha([(246 + j * 148, 258 + h * 16), (246 + j * 208, 244 + h * 29 + 2 * sin(3 * s + h))])
            x = eixo + j * 73
            h = (36 if e == "assustado" else 32) * (1 - fechado)
            if dorme:
                d.arco(x, 237, 27, 14, 10, 170, 6, PAPEL if self.preto_solido else TINTA)
            elif h < 5:
                d.arco(x, 262 if feliz else 237, 28, 21, *((194, 346) if feliz else (10, 170)), 7, PAPEL if self.preto_solido else TINTA)
            else:
                if getattr(self,"winnie",False):
                    d.oval(x,240,31,h+6,"#c6c975",TINTA,3)
                if getattr(self,"fumaca",False):
                    d.oval(x,240,30,h+6,"#fbd576",TINTA,3)
                if getattr(self,"ragdoll",False):
                    d.oval(x,240,30,h+5,"#88d4f1",TINTA,3)
                if self.preto_solido:
                    d.oval(x, 240, 26, h + 2, "#e7c872")
                d.oval(x, 240, 20 if self.preto_solido else 24, h, "#141421" if self.preto_solido else TINTA)
                d.oval(x - 7, 240 - 0.34 * h, 9, 0.34 * h, BRANCO)
                d.oval(x + 9, 240 + 0.38 * h, 5, 0.16 * h, OURO)
                if e == "triste":
                    lagrima(d, x + j * 8, 280, s, 0.4 * (j > 0))
            if not dorme and e in PESADAS:
                g = 11 if e == "bravo" else -10
                d.linha([(x - 17, 190 + g * j), (x + 17, 190 - g * j)], TINTA, 6)
        # A locução é externa. Só um miado marcado no roteiro abre o sorriso.
        if self.a.acessorio == "oculos":
            for lado in (-1, 1):
                xx = eixo + lado * 73
                d.oval(xx, 241, 52, 47, None, TINTA, 12)
                d.oval(xx, 241, 49, 44, None, "#cb4170", 7)
                d.linha([(xx - 28, 218), (xx - 21, 212)], BRANCO, 4)
            d.linha([(eixo - 23, 237), (eixo + 23, 237)], TINTA, 9)
            d.linha([(eixo - 23, 237), (eixo + 23, 237)], "#cb4170", 5)
        n = eixo
        aberta = pulso(local, min(0.55, dur / 2), min(0.24, dur / 2)) if m.acao == "miar" else 0
        if e == "assustado" and not dorme:
            d.oval(n, 299, 12, 15, TINTA)
        elif e in ("triste", "bravo") and not dorme:
            d.arco(n, 303, 18, 12, 190, 350, 5)
        else:
            if aberta > 0.04:
                d.oval(n, 286 + 8 * aberta, 12 * aberta, 14 * aberta, ROSA, TINTA, 3)
            # As duas curvas se encontram exatamente na ponta do nariz.
            for j in (-1, 1):
                curva = sk.Path().moveTo(n, 278)
                curva.cubicTo(n + j * 2, 291, n + j * 20, 292, n + j * 24, 278)
                d.tracado(curva, TINTA, 5)
        d.pol([(n - 10, 267), (n + 10, 267), (n, 278)], "#d4756a", "#d4756a", 2)


class Cachorro:
    pes, altura = (170, 330), 300
    OMBRO, ALCANCE = (216, 250), 60

    def __init__(self, ator):
        self.a, self.pelo, self.orelha = ator, ator.cor, ator.cor2 or escurecer(ator.cor, 0.55)

    def desenhar(self, c, s, m, q, boca, extra, local, dur):
        e, dorme, v = m.emocao, m.acao == "dormir", extra["olhar"] * 0.6
        ritmo = 13 if e == "feliz" else 4
        g = 30 if dorme else 4 * sin(3 * s) + q.compressao * 90

        def corpo(d):
            def o(x, y, w, h, cor):
                d.oval(170 + x, 320 + y, w, h, cor, TINTA)

            abana = 17 * sin(ritmo * s)
            rabo = sk.Path().moveTo(120, 262).quadTo(70, 262, 52 - 0.6 * abana, 204 + 0.3 * abs(abana))
            d.tubo(rabo, 20, escurecer(self.pelo, 0.85))
            o(0, -87, 73, 92, self.pelo)
            o(0, -73, 47, 65, PAPEL)
            for j in (-1, 1):
                o(j * 46 + 15 * j * q.passo, -12 - 11 * max(0, q.levantar * j), 32, 20, BRANCO)
            c.save()
            c.rotate(0.7 * q.inclinacao, 170, 200)
            o(0, -196 + g, 101, 89, self.pelo)
            for j in (-1, 1):
                o(99 * j, -193 + g + 4 * sin(ritmo * 0.4 * s) - 14 * q.recolher, 31, 66, self.orelha)
                if d.folga:
                    continue
                x = 170 + 41 * j + v
                if dorme or piscar(s + 1) > 0.7:
                    d.arco(x, 114 + g, 15, 10, 10, 170, 5)
                else:
                    d.oval(x, 114 + g, 11, 20 if e == "assustado" else 16, TINTA)
                    d.oval(x + 3, 108 + g, 4, 5, BRANCO)
                if e in PESADAS and not dorme:
                    k = 7 if e == "bravo" else -7
                    d.linha([(x - 14, 84 + g + k * j), (x + 14, 84 + g - k * j)], TINTA, 5)
            if not d.folga:
                n = 170 + v
                if e == "feliz" or (m.acao == "miar" and boca > 0.12):
                    d.oval(n, 191 + g, 15, 22 + 8 * boca + 2 * sin(6 * s), ROSA, TINTA)
                d.oval(n, 159 + g, 51, 31, PAPEL, TINTA)
                d.oval(n, 135 + g, 19, 12, TINTA)
                if e in ("triste", "bravo", "preocupado"):
                    d.arco(n, 175 + g, 16, 10, 190, 350, 4)
            c.restore()
            f = max(extra["alcance"], extra["abraco"], q.aceno if m.acao == "acenar" else 0)
            if f > 0.02:
                dx, dy = (46 + 7 * sin(8 * s), -40) if m.acao == "acenar" else extra["alvo"]
                d.oval(216 + dx * f, 250 + dy * f - 24 * f * (1 - f), 20, 25, BRANCO, TINTA)

        adesivo(c, corpo, 7)


class Humano:
    """Proporções do desenho de referência do autor: 360 de altura, braços verticais em repouso."""

    pes, altura = (230, 400), 360
    OMBRO, ALCANCE = (286, 244), 86
    CABELOS = ("#503039", "#372336", "#68505a", "#8a5a34")
    CALCAS = ("#352734", "#33405a", "#4d3442", "#4a4f3a")

    def __init__(self, ator, indice=0):
        self.a = ator
        # Jaleco: tronco e mangas brancos, frente lisa e cruz no peito (direção de arte do dono).
        self.roupa = "#ffffff" if ator.acessorio == "jaleco" else ator.cor2 or ("#4d8078", "#cd6345", "#57759b", "#b9793f")[indice % 4]
        self.cabelo = ator.cabelo or self.CABELOS[indice % 4]
        self.calca = self.CALCAS[indice % 4]

    def gesto(self, s, m, local, extra, q):
        """Ângulos (manga, antebraço) da esquerda e da direita. O ombro gira antes e o antebraço segue."""
        ombro, ante = ease((local - 0.22) / 0.8), ease((local - 0.36) / 0.86)
        if "colo" in extra:  # as duas mãos apoiam o animal e se abrem quando ele salta
            f = extra["colo"]
            par = 22 - 8 * f, -62 + 78 * f
            return par, par
        if m.acao == "iluminar":
            return (0, 0), (32 * ombro, (67 + 5 * sin(2.2 * s)) * ante)
        if m.acao == "acenar":
            return (0, 0), (54 * ombro, (140 + 15 * sin(6.5 * s) * ante) * ante)
        if m.acao in ("alcançar", "abraçar"):
            a, b = braco(*extra["alvo"])
            k = extra["alcance"] if m.acao == "alcançar" else extra["abraco"]
            atraso = extra["atraso"]
            esq = (-30 * k, -74 * atraso) if m.acao == "abraçar" else (0, 0)
            return esq, (a * k, b * atraso)
        if m.emocao == "assustado":
            return (46 * ombro, 166 * ante), (46 * ombro, 166 * ante)
        if m.acao == "parar" and m.emocao in ("curioso", "preocupado"):
            return (0, 0), (20 * ombro, 203 * ante)
        if m.emocao == "bravo":
            return (36 * ombro, -36 * ante), (36 * ombro, -36 * ante)  # mãos na cintura
        b = 15 * q.passo
        return (max(0, -b), 1.25 * max(0, -b)), (max(0, b), 1.25 * max(0, b))

    def desenhar(self, c, s, m, q, boca, extra, local, dur):
        e, x, p, v = m.emocao, 230, self.a, extra["olhar"] * 0.75
        corte, bebe, dorme = p.corte, p.tipo == "bebe", m.acao == "dormir"
        quepe, cab = p.acessorio == "quepe", self.cabelo
        g = 1.8 * cos(2.5 * s) + (7 if dorme else 0) + q.compressao * 60

        def corpo(d):
            def forma(cx, cy, w, h, cor, r=None, borda=TINTA):
                if r is None:
                    d.oval(x + cx, cy, w / 2, h / 2, cor, borda, 3)
                else:
                    d.caixa(x + cx - w / 2, cy - h / 2, w, h, cor, r, borda, 3)

            for j in (-1, 1):
                forma(j * 33 + 9 * j * q.passo, 361 - 13 * max(0, q.levantar * j), 53, 78, self.calca, 25)
            forma(0, 290, 128, 130, self.roupa, 38)
            forma(0, 256, 122, 58, self.roupa, 22, None)
            if p.acessorio == "jaleco":
                forma(-32, 278, 32, 11, "#d33a38", 2, None)
                forma(-32, 278, 11, 32, "#d33a38", 2, None)
            altos = []
            for j, angulos in zip((-1, 1), self.gesto(s, m, local, extra, q)):
                ombro, cot, mao = self.juntas(j, *angulos)
                if m.acao in ("alcançar", "abraçar") and mao[1] < 226:
                    altos.append((ombro, cot, mao))  # mão acima do ombro passa na frente do cabelo
                    continue
                self.braco(d, ombro, cot, mao)
            c.save()
            c.rotate(0.6 * q.inclinacao + 0.12 * v, x, 235)
            c.translate(0, g)
            self.cabeca(d, forma, s, m, v, corte, bebe, dorme, quepe, cab, e, x, p, boca)
            c.restore()
            for pontos in altos:
                self.braco(d, *pontos)

        adesivo(c, corpo, 7)

    def juntas(self, j, a, b):
        """Ombro, cotovelo e mão do lado j (-1 esquerda, 1 direita) para os ângulos dados."""
        ombro = (self.pes[0] + j * (82 - 26 * min(1, abs(a) / 45)), 244)
        cot = (ombro[0] + j * 44 * sin(a * pi / 180), ombro[1] + 44 * cos(a * pi / 180))
        return ombro, cot, (cot[0] + j * 44 * sin(b * pi / 180), cot[1] + 44 * cos(b * pi / 180))

    def maos(self, d, s, m, local, extra, q):
        """As mãos de novo, por cima do que elas seguram."""
        for j, angulos in zip((-1, 1), self.gesto(s, m, local, extra, q)):
            d.oval(*self.juntas(j, *angulos)[2], 18.5, 17.5, self.a.cor, TINTA, 3)

    def braco(self, d, ombro, cotovelo, mao):
        d.tubo(articulado(ombro, cotovelo, mao), 34, self.roupa, 3)
        d.oval(*mao, 18.5, 17.5, self.a.cor, TINTA, 3)

    def cabeca(self, d, forma, s, m, v, corte, bebe, dorme, quepe, cab, e, x, p, boca):
        if corte == "coque" and not bebe:
            forma(73, 57, 75, 74, cab)
        forma(0, 145, 202, 201, p.cor)
        if bebe:
            d.arco(x, 52, 14, 16, 200, 60, 6, cab)
        else:
            forma(0, 83, 198, 86, "#213953" if quepe else cab, 40)
            if quepe:
                forma(0, 119, 210, 22, TINTA, 8, None)
                d.oval(x + 0.6 * v, 88, 14, 14, OURO)
            for j in (-1, 1):
                forma(j * 98, 136, 27, 97 if corte in ("coque", "longo") else 76, cab)
            if corte == "longo":
                for j in (-1, 1):
                    forma(j * 97, 184, 40, 130, cab, 20)
            if corte == "cachos" and not quepe:
                cachos = ((-81, 83), (-53, 61), (-18, 54), (18, 54), (53, 61), (81, 83))
                for a, b in cachos:
                    forma(a, b, 63, 60, cab)
                if not d.folga:
                    for a, b in cachos:
                        forma(a, b, 57, 54, cab, None, None)
            elif corte == "coque" and not quepe and not d.folga:
                forma(-39, 103, 106, 58, cab)
                forma(-33, 90, 111, 61, cab, None, None)
        if d.folga:
            return
        fechado = piscar(s + 1.3)
        for j in (-1, 1):
            ex, ey = x + 40 * j + v, 164
            d.oval(x + 65 * j + 0.7 * v, 183, 13.5, 7, "#f08f7b")
            if dorme:
                d.arco(ex, ey - 2, 15, 9, 10, 170, 5)
            elif e == "feliz":
                d.arco(ex, ey, 15, 12, 180, 360, 5)
            else:
                h = (17 if e == "assustado" else 13) * (1 - fechado) + 1
                d.oval(ex, ey, 9, h, TINTA)
                if h > 6:
                    d.oval(ex + 3, ey - 5, 3, 4, BRANCO)
            if e == "triste":
                lagrima(d, ex + 4 * j, ey + 20, s, 0.4 * (j > 0))
            if e in PESADAS and not dorme:
                k = 6 if e == "bravo" else -6
                d.linha([(ex - 14, ey - 23 + k * j), (ex + 14, ey - 23 - k * j)], TINTA, 5)
        n = x + 0.9 * v
        if e == "assustado":
            d.oval(n, 206, 10, 13, TINTA)
        elif e == "feliz":
            d.arco(n, 191.5, 13, 11.5, 0, 180, 4)
        elif e in PESADAS:
            d.arco(n, 210, 15, 11, 190, 350, 5)
        else:
            d.oval(n, 201, 7, 6, TINTA)
        if p.acessorio == "oculos":
            for j in (-1, 1):
                d.oval(x + 40 * j + v, 163.5, 29, 24.5, None, TINTA, 3)
            d.linha([(x - 11 + v, 160), (x + 11 + v, 160)], TINTA, 3)


def criar(ator, indice):
    if ator.tipo == "gato":
        return Gato(ator)
    return Cachorro(ator) if ator.tipo == "cao" else Humano(ator, indice)


# Cenário --------------------------------------------------------------------------------
class Cenario:
    INTERNOS = ("casa", "hospital", "abrigo", "escola")
    PLACA = {"pt": "BOMBEIROS", "en": "FIRE DEPT"}

    def __init__(self, ep, idioma):
        self.ep, self.idioma, self.base = ep, idioma, sorteio(ep.id)
        ordem = list(dict.fromkeys(c.cenario for c in ep.cenas))
        self.indice = {c: i for i, c in enumerate(ordem)}

    def paleta(self, c):
        if c.cenario == "quartel" or (c.cenario == "rua" and c.clima == "noite"):
            return "#243650" if c.clima == "noite" else "#334664", "#ffdda7", "#efb480", "#c7875d"
        return PALETAS[(self.base + self.indice[c.cenario]) % len(PALETAS)]

    def desenhar(self, c):
        """Parte parada da cena, gravada em vetor para repetir em qualquer escala."""
        _, parede, rodape, piso = self.paleta(c)
        gravador = sk.PictureRecorder()
        d = Pincel(gravador.beginRecording(sk.Rect.MakeXYWH(-90, 300, 900, 1130)))
        noite, neve = c.clima == "noite", c.clima == "neve"
        ceu = "#33406b" if noite else "#93acb9" if c.clima in ("chuva", "neve") else "#8fd0de"
        d.caixa(-90, 300, 900, 1130, parede)
        if c.cenario == "quartel":
            self._quartel(d, c, noite)
        elif c.cenario == "rua" and noite:
            self._rua_a_noite(d, neve)
        else:
            getattr(self, "_" + ("interno" if c.cenario in self.INTERNOS else "externo"))(
                d, c, parede, rodape, piso, ceu, noite, neve)
        if c.placa and c.cenario != "quartel":
            self.placa(d, getattr(c.placa, self.idioma), c)
        return gravador.finishRecordingAsPicture()

    def _astro(self, d, x, y, r, noite, fundo):
        if fundo == "#93acb9":  # chuva e neve: céu fechado
            for a, b, q in ((-0.5, 0.2, 0.62), (0.5, 0.25, 0.6), (0, -0.1, 0.8)):
                d.oval(x + a * r, y + b * r, r * q, r * q * 0.72, "#c3d0d6")
            return
        d.oval(x, y, r, r, PAPEL if noite else OURO)
        if noite:
            d.oval(x + r * 0.45, y - r * 0.2, r * 0.85, r * 0.85, fundo)

    @staticmethod
    def _piso_calmo(d, cor, linha):
        """Poucas linhas largas: o olho fica no personagem."""
        d.caixa(-90, 912, 900, 520, cor)
        d.linha([(-90, 912), (810, 912)], TINTA, 3)
        for y in (944, 1022, 1150):
            d.linha([(-90, y), (810, y)], linha, 3, True)
        for x in (66, 351, 636):
            d.linha([(x, 912), (x * 1.75 - 263, 1430)], linha, 3, True)

    def _quartel(self, d, c, noite):
        """Fachada de tijolos com o portão da garagem. A placa da cena vira o letreiro."""
        parede, tijolo, papel, porta, risco = ("#6b6a78", "#5a5968", "#c9c3b4", "#1a2d43", "#2f4258") if noite else (
            "#ffdda7", "#efb480", PAPEL, AZUL, "#475a70")
        d.caixa(-90, 300, 900, 620, parede)
        for k, y in enumerate(range(426, 912, 44)):
            for x in range(-90, 800, 115):
                d.caixa(x + 48 * (k % 2), y, 108, 38, tijolo, 6)
        d.caixa(50, 424, 620, 500, papel, 18, TINTA)
        d.caixa(74, 524, 572, 400, porta, 3, TINTA)
        for y in range(552, 912, 35):
            d.linha([(78, y), (642, y)], risco, 5, True)
        d.texto(360, 474, (getattr(c.placa, self.idioma) if c.placa else self.PLACA[self.idioma]).upper(), 45, VERMELHO, 520)
        self._piso_calmo(d, "#6f5a58" if noite else "#c7875d", "#5f4c4c" if noite else "#ac674e")

    def _rua_a_noite(self, d, neve):
        """Silhueta da cidade em dois azuis, sem disputar atenção com a ação."""
        d.caixa(-90, 300, 900, 660, "#476683")
        d.oval(579, 492, 46, 46, PAPEL)
        d.oval(558, 476, 42, 42, "#476683")
        for k in range(-1, 9):
            x, y = 96 * k - 20, 600 + 54 * sin(1.9 * k + self.base % 7)
            d.caixa(x, y, 99, 400, AZUL)
            for z in (20, 62):
                d.caixa(x + z, y + 28, 18, 28, OURO, 3)
                if (k + z) % 3:
                    d.caixa(x + z, y + 84, 18, 28, "#2c4966", 3)
        self._piso_calmo(d, "#8795a3" if neve else "#344656", "#6f7f8e" if neve else "#293a48")

    def _interno(self, d, c, parede, rodape, piso, ceu, noite, neve):
        if noite:
            parede, rodape, piso = (escurecer(x, 0.62) for x in (parede, rodape, piso))
        if c.cenario == "hospital":
            parede, rodape = ("#6f9c9c", "#4c7f84") if noite else ("#bfe3dd", "#7fc0ba")
        d.caixa(-90, 300, 900, 610, parede)
        d.caixa(-90, 742, 900, 200, rodape)
        d.caixa(-90, 936, 900, 500, piso)
        risco = escurecer(piso, 0.85)
        for k in range(-3, 15):  # tábuas em fuga para um ponto só
            d.linha([(360 + (k * 70 - 385) * 0.86, 938), (360 + (k * 70 - 385) * 1.75, 1430)], risco, 3, True)
        for y in (962, 1002, 1060, 1138, 1238, 1360):
            d.linha([(-90, y), (810, y)], risco, 3, True)
        d.caixa(-90, 917, 900, 23, PAPEL, 0, TINTA)
        esquerda = c.posicao > 0.5 or c.objeto == "nenhum"
        x = 56 if esquerda else 500
        if c.placa and c.placa.pt in ("ÓTICA", "ARMAZÉM"):
            for x in (40, 410):
                d.caixa(x, 584, 265, 284, "#94614c", 14, TINTA)
                for j in range(3):
                    y = 602 + 87*j
                    d.caixa(x+9, y, 247, 73, "#ffedc5", 6)
                    for k in range(2):
                        cx = x+71+122*k
                        cor = ("#348891", "#ca5077", "#614481")[(j+k)%3]
                        if c.placa.pt == "ÓTICA":
                            d.linha([(cx-8,y+35),(cx+8,y+35)], cor, 6)
                            for lado in (-1,1):
                                d.oval(cx+lado*24,y+36,22,20,"#c2e6eb",cor,6)
                        else:
                            d.caixa(cx-31,y+18,62,54,cor,9,TINTA)
                            d.caixa(cx-32,y+10,64,13,OURO,3,TINTA)
                            d.oval(cx,y+45,17,12,PAPEL)
        elif c.cenario == "escola" and c.placa and c.placa.pt.upper() == "BIBLIOTECA":
            cores = ("#d58163", "#6da39a", "#f2c66c", "#8695b7", "#ab6d73")
            for x in (24, 374):
                d.caixa(x, 450, 322, 466, "#80523f", 12, TINTA)
                for j in range(4):
                    y = 557 + 109*j
                    d.caixa(x+10, y-95, 302, 95, "#523b39", 4)
                    for k in range(10):
                        h = 60 + (k*17 + j*13 + x) % 32
                        u = x+13+k*30
                        d.caixa(u, y-h, 27, h, cores[(k*3+j+x)%5], 4)
                        d.caixa(u+4, y-h+11, 19, 5, PAPEL, 2)
                    d.caixa(x+6, y, 310, 10, "#c89164", 3)
        elif c.cenario == "escola":
            d.caixa(40 if esquerda else 330, 470, 350, 200, "#8a5a3a", 8, TINTA)
            d.caixa(54 if esquerda else 344, 484, 322, 172, "#2f6a57", 4)
            for k, w in enumerate((190, 240, 150)):
                d.linha([(80 + (0 if esquerda else 290), 520 + 42 * k), (80 + w + (0 if esquerda else 290), 520 + 42 * k)],
                        "#cfe6d8", 5)
        elif not c.placa:
            d.caixa(x, 470, 166, 176, PAPEL, 6, TINTA)
            d.caixa(x + 11, 481, 144, 154, ceu)
            self._astro(d, x + 104, 532, 25, noite, ceu)
            d.linha([(x + 83, 478), (x + 83, 638)], PAPEL, 7, True)
            d.linha([(x + 8, 560), (x + 158, 560)], PAPEL, 7, True)
        if c.cenario == "casa":
            ocupado = c.objeto.startswith("porta")
            lx = 610 if esquerda else 100
            if not ocupado:
                d.linha([(lx, 600), (lx, 926)], TINTA, 9)
                d.oval(lx, 934, 42, 9, TINTA)
                d.pol([(lx - 34, 512), (lx + 34, 512), (lx + 60, 606), (lx - 60, 606)], OURO, TINTA)
            d.oval(360, 1054, 330, 84, ("#d9694f", "#f0b84f", "#5f9fa4", "#b48ac2")[self.base % 4], TINTA)
        elif c.cenario == "hospital":
            cx = 600 if esquerda else 110
            d.caixa(cx - 58, 470, 116, 116, BRANCO, 16, TINTA)
            d.caixa(cx - 14, 488, 28, 80, VERMELHO, 4)
            d.caixa(cx - 40, 514, 80, 28, VERMELHO, 4)
        elif c.cenario == "abrigo" and not c.objeto.startswith("porta"):
            cx = 545 if esquerda else 60
            for k in range(2):
                d.caixa(cx - 60, 676 + 112 * k, 190, 104, "#8fb0ad", 8, TINTA)
                for g in range(1, 6):
                    d.linha([(cx - 60 + g * 32, 678 + 112 * k), (cx - 60 + g * 32, 778 + 112 * k)], "#567a78", 4)

    def _externo(self, d, c, parede, rodape, piso, ceu, noite, neve):
        d.caixa(-90, 300, 900, 660, ceu)
        self._astro(d, 575, 500, 50, noite, ceu)
        if not noite:
            for x, y, k in ((120, 500, 1), (380, 462, 0.7)):
                for a, b, r in ((-46, 8, 30), (0, -6, 42), (46, 8, 30)):
                    d.oval(x + a * k, y + b * k, r * 1.3 * k, r * 0.7 * k, "#c3d0d6" if ceu == "#93acb9" else PAPEL)
        chao = "#eef4f4" if neve else piso
        if noite:
            chao = escurecer(chao, 0.7)
        if c.cenario == "parque":
            mato = "#4f8a6d" if not noite else "#2f5a52"
            for k in range(-1, 7):
                d.oval(k * 150 - 10, 940, 130, 150 + 34 * ((k + self.base) % 3), mato)
            for x in (62, 662):
                self.arvore(d, x, 940, 1.15, noite)
            if not neve:
                chao = "#86b56a" if not noite else "#4c7a58"
        else:
            cores = [VERMELHO, "#46889a", "#e8a14f", "#7c6aa5", "#5d9a78"]
            for j in range(-1, 6):
                x, h = j * 156 - 40, 250 + 46 * ((j * 7 + self.base) % 4)
                cor = cores[(j + self.base) % 5]
                cor = escurecer(cor, 0.6) if noite else cor
                d.caixa(x, 940 - h, 150, h + 10, cor, 4, TINTA)
                d.pol([(x - 8, 940 - h), (x + 158, 940 - h), (x + 75, 876 - h)], PAPEL if neve else escurecer(cor, 0.6), TINTA)
                for a in (24, 86):
                    for b in range(2):
                        d.caixa(x + a, 968 - h + b * 78, 40, 50, OURO if noite else "#bfe3ea", 4, TINTA, 3)
            if c.cenario == "estacao":
                d.caixa(-90, 560, 900, 42, VERDE, 6, TINTA)
                for x in (70, 650):
                    d.caixa(x - 12, 600, 24, 340, VERDE, 3, TINTA)
                d.oval(360, 620, 52, 52, PAPEL, TINTA, 6)
                d.linha([(360, 588), (360, 620), (384, 632)], TINTA, 6)
        d.caixa(-90, 936, 900, 500, chao)
        d.linha([(-90, 936), (810, 936)], TINTA, 4)
        if c.cenario != "parque":
            for k in range(5):
                y, y2 = (962, 1004, 1066, 1150, 1262, 1410)[k:k + 2]
                d.linha([(-90, y), (810, y)], escurecer(chao, 0.88), 3, True)
                for j in range(-5, 6):  # calçada em fuga
                    x = (j + 0.5 * (k % 2)) * 150
                    d.linha([(360 + x * (0.8 + 0.0021 * (y - 940)), y), (360 + x * (0.8 + 0.0021 * (y2 - 940)), y2)],
                            escurecer(chao, 0.88), 3, True)
        else:
            for k in range(30):
                x, y = (k * 173 + self.base % 97) % 800 - 40, 965 + (k * 71) % 320
                t = 0.6 + (y - 940) / 400  # tufos crescem ao chegar perto
                d.linha([(x - 7 * t, y - 12 * t), (x, y), (x + 7 * t, y - 12 * t)], escurecer(chao, 0.8), 3)

    def arvore(self, d, x, y, k=1.0, noite=False, t=0.0):
        v, balanco = "#2f5a52" if noite else VERDE, 3 * sin(1.3 * t)
        d.pol([(x - 19 * k, y), (x - 12 * k, y - 170 * k), (x + 12 * k, y - 170 * k), (x + 19 * k, y)], "#7a4a35", TINTA)
        copa = ((0, -270, 74), (-46, -205, 62), (46, -205, 62))
        for a, b, r in copa:
            d.oval(x + a * k + balanco * b / -270, y + b * k, r * k, r * k, v, TINTA)
        for a, b, r in copa:
            d.oval(x + a * k + balanco * b / -270, y + b * k, (r - 3) * k, (r - 3) * k, v)

    def placa(self, d, texto, c):
        x = 40 if c.posicao > 0.5 or c.objeto == "nenhum" else 430
        d.caixa(x, 470, 232, 92, AZUL, 14, TINTA)
        d.pata(x + 40, 526, 0.8, PAPEL)
        d.texto(x + 142, 516, texto.upper(), 32, PAPEL, 144)

    # Objetos: "atrás" fica entre o cenário e os atores; "frente", depois deles.
    # Medidas reais em centímetros vezes PX_CM, no plano em que o objeto se apoia.
    ATRAS = ("arvore", "banco", "ambulancia", "cama", "trem", "porta_fechada", "porta_aberta", "porta_abrindo",
             "bueiro", "caminhao", "bueiro_fechado", "caminhao_bueiro", "portao_abrindo")

    def objeto(self, d, c, local, dur, abertura=0.0, puxado=0.0):
        x, o, cm = 720 * c.posicao, c.objeto, PX_CM
        if o == "arvore":
            self.arvore(d, x, 966, 1.45, c.clima == "noite", local)
        elif o == "banco" and c.cenario == "casa":
            x = min(510, max(210, x))
            for j in (-1, 1):
                d.caixa(x+j*147-14, 910, 28, 132, "#784534", 10, TINTA)
            d.caixa(x-180, 660, 360, 298, "#995139", 70, TINTA)
            d.caixa(x-160, 682, 320, 246, "#218079", 56, TINTA)
            for j in range(-2,3):
                d.oval(x+j*53, 760+20*(j%2), 8, 8, OURO, TINTA)
            d.caixa(x-184, 895, 368, 70, "#62b5a0", 30, TINTA)
            for j in (-1,1):
                d.caixa(x+j*171-32, 824, 64, 144, "#338d84", 30, TINTA)
        elif o == "banco":  # 130 cm de largura, assento a 45 e encosto a 85
            y, w = 966, 130 * cm
            for j in (-1, 1):
                d.caixa(x + j * (w / 2 - 26) - 8, y - 82 * cm, 16, 82 * cm, TINTA, 5)
            d.caixa(x - w / 2 + 6, y - 85 * cm, w - 12, 17 * cm, "#b97255", 9, TINTA)
            d.caixa(x - w / 2 + 6, y - 65 * cm, w - 12, 10 * cm, "#b97255", 8, TINTA)
            d.caixa(x - w / 2, y - 45 * cm, w, 11 * cm, "#c98564", 8, TINTA)
        elif o == "cama":  # 190 cm, colchão a 55, cabeceira a 105
            y, w = 972, 180 * cm
            x = min(max(x, w / 2 + 10), 710 - w / 2)
            d.caixa(x - w / 2, y - 105 * cm, 15 * cm, 105 * cm, "#8a5a3a", 14, TINTA)
            d.caixa(x + w / 2 - 9 * cm, y - 66 * cm, 9 * cm, 66 * cm, "#8a5a3a", 9, TINTA)
            d.caixa(x - w / 2 + 14 * cm, y - 38 * cm, w - 22 * cm, 22 * cm, "#6d4630", 5, TINTA)
            d.caixa(x - w / 2 + 12 * cm, y - 58 * cm, w - 20 * cm, 26 * cm, BRANCO, 16, TINTA)
            d.caixa(x - w / 2 + 17 * cm, y - 72 * cm, 44 * cm, 20 * cm, BRANCO, 22, TINTA)
            d.caixa(x - w / 2 + 66 * cm, y - 60 * cm, w - 74 * cm, 34 * cm, VERDE, 18, TINTA)
        elif o in ("bueiro", "bueiro_fechado"):
            self.bueiro(d, c)
        elif o == "caminhao_bueiro":  # o caminhão para antes da grade
            self.caminhao(d, -30 - 330 * (1 - ease(local / 1.5)) + 60, local)
            self.bueiro(d, c)
        elif o == "portao_abrindo":
            self.portao(d, 0.34 + 0.66 * ease((local - 0.1) / 1.4))
        elif o == "tigela":  # comida servida no chão
            y, w = CHAO + 12, 36 * cm
            d.oval(x, y, w * 0.62, 7, "#00000030")
            for k, (a, b) in enumerate(((-26, 0), (24, 1), (0, -9), (-9, 3), (12, 2))):
                d.oval(x + a, y - 15 * cm + b, 17, 13, ("#c9702c", "#d9833a")[k % 2], TINTA, 3)
            d.pol([(x - w / 2, y - 14 * cm), (x + w / 2, y - 14 * cm), (x + w * 0.38, y), (x - w * 0.38, y)], VERMELHO, TINTA)
            d.pata(x, y - 12, 0.42, PAPEL)
        elif o == "caminhao":
            # Entra de frente, pela esquerda. Com a turma toda em cena, já está estacionado.
            self.caminhao(d, x - (0 if len(c.elenco) > 2 else 760 * (1 - ease(local / 1.5))), local)
        elif o in ("ambulancia", "trem"):
            self.veiculo(d, x + 700 * (1 - ease(local / 1.5)), o, local)
        elif o.startswith("porta"):
            self.porta(d, Porta(min(max(x, 150), 575)), abertura, puxado, c)
        elif o == "balcao":  # 98 cm de altura
            d.caixa(x - 280, 958 - 90 * cm, 560, 90 * cm, "#975732", 9, TINTA)
            d.caixa(x - 304, 958 - 98 * cm, 608, 15 * cm, "#f4b453", 9, TINTA)
            d.pata(x, 870, 1.6, PAPEL)
        elif o == "caixa" and c.placa and c.placa.pt == "BIBLIOTECA":
            d.caixa(x-94, 935, 188, 138, "#397c79", 12, TINTA)
            d.caixa(x-100, 921, 200, 36, "#67b7a6", 9, TINTA)
            d.caixa(x-74, 930, 148, 17, TINTA, 6)
            d.texto(x, 994, "LIVROS" if self.idioma == "pt" else "BOOKS", 30, PAPEL, 156)
            d.pata(x, 1050, .6, PAPEL)
        elif o == "caixa":
            for j in (-1, 1):  # abas abertas
                d.pol([(x + 96 * j, 968), (x + 142 * j, 938), (x + 130 * j, 922), (x + 70 * j, 958)], "#efab62", TINTA)
            d.caixa(x - 98, 962, 196, 122, "#c07e50", 6, TINTA)
            d.caixa(x - 15, 964, 30, 118, "#ffda94")
        elif o == "bola":
            r, quique = 14.5 * cm, max(0, 1 - local / 1.9)
            alto = 92 * abs(cos(4.1 * local)) * quique**2
            amassa = 1 - 0.13 * quique * max(0, 1 - alto / 16)
            d.oval(x, CHAO + 30, r * (1 - alto / 260), 7, "#00000038")
            d.c.save()
            d.c.translate(x, CHAO + 28 - alto)
            d.c.scale(1 / amassa, amassa)
            d.oval(0, -r, r, r, "#e3404d", TINTA)
            d.arco(0, -r - 20, r - 3, r - 3, 25, 155, 6, PAPEL)
            d.oval(-12, -r - 14, 6, 4, "#ffb0a0")
            d.c.restore()

    def carta(self, d, x, y, giro=0.0):
        """Envelope de 46 × 31 cm (maior que o real, para ser lido no celular)."""
        d.c.save()
        d.c.translate(x, y)
        d.c.rotate(giro)
        d.caixa(-55, -37, 110, 74, PAPEL, 8, TINTA)
        d.linha([(-52, -34), (0, 7), (52, -34)], TINTA, 4)
        d.coracao(0, 3, 12)
        d.c.restore()

    @staticmethod
    def centro_do_bueiro(c):
        return min(max(720 * c.posicao, 250), 440)

    def bueiro(self, d, c):
        x, y, a, b = self.centro_do_bueiro(c), BUEIRO_Y, BUEIRO_A, BUEIRO_B
        d.oval(x, y, a + 28, b + 17, "#aec1cb", TINTA, 5)
        d.oval(x, y, a, b, "#171d30", TINTA, 5)
        d.c.save()
        d.c.clipPath(sk.Path().addOval(sk.Rect.MakeLTRB(x - a, y - b, x + a, y + b)), sk.ClipOp.kIntersect, True)
        d.oval(x, y - 26, a, b, "#2a3450")  # parede do fundo da galeria
        d.oval(x, y + 10, a - 6, b - 8, "#0f1424")
        if c.objeto != "bueiro":  # grade
            for k in range(-4, 5):
                gx = x + 48 * k
                d.linha([(gx, y - b), (gx, y + b)], TINTA, 18)
                d.linha([(gx, y - b), (gx, y + b)], "#8299a4", 11)
        d.c.restore()
        if c.objeto != "bueiro":
            d.oval(x, y, a, b, None, TINTA, 5)

    def portao(self, d, f):
        """O portão do quartel sobe e mostra a manhã lá fora."""
        d.c.save()
        d.c.clipRect(sk.Rect.MakeXYWH(76, 526, 568, 386), sk.ClipOp.kIntersect, True)
        d.caixa(70, 520, 580, 400, "#95d9e3")
        d.oval(533, 632, 58, 58, OURO)
        for k in range(6):
            d.oval(96 + 106 * k, 890, 92, 84, VERDE)
        base = 912 - 330 * f
        d.caixa(74, 200, 572, base - 200, AZUL, 0, TINTA, 5)
        for k in range(30):
            y = base - 24 - 35 * k
            if y > 526:
                d.linha([(78, y), (642, y)], "#708090", 4, True)
        d.c.restore()

    def dentro_do_bueiro(self, c):
        """Recorte de quem está no vão: livre para cima, cortado pela curva da borda da frente."""
        x, y, a, b = self.centro_do_bueiro(c), BUEIRO_Y, BUEIRO_A - 4, BUEIRO_B - 4
        p = sk.Path().moveTo(x - a, y).lineTo(x - a, 300).lineTo(x + a, 300).lineTo(x + a, y)
        return p.arcTo(sk.Rect.MakeLTRB(x - a, y - b, x + a, y + b), 0, 180, False).close()

    def caminhao(self, d, x, local):
        """Caminhão de bombeiros com escada. As rodas giram com o deslocamento."""
        y, w = 960, 600
        treme = 1.2 * sin(26 * local) * max(0, 1 - local / 1.6)
        e, t = x - w / 2, y + treme
        for k in range(12):
            d.linha([(e + 26 + 32 * k, t - 262), (e + 26 + 32 * k, t - 226)], OURO, 6)
        for h in (262, 226):
            d.linha([(e + 10, t - h), (e + 392, t - h)], OURO, 10)
        d.caixa(e, t - 212, 420, 178, VERMELHO, 16, TINTA, 5)
        d.caixa(e + 384, t - 282, 216, 248, VERMELHO, 26, TINTA, 5)
        d.caixa(e + 408, t - 258, 168, 96, "#bfe3ea", 14, TINTA)
        d.linha([(e + 490, t - 256), (e + 490, t - 164)], TINTA, 5)
        for k in range(3):
            d.caixa(e + 28 + 116 * k, t - 192, 98, 88, PAPEL, 8, TINTA)
            for h in range(3):
                d.linha([(e + 40 + 116 * k, t - 168 + 21 * h), (e + 114 + 116 * k, t - 168 + 21 * h)], "#adb8bc", 5)
        d.caixa(e + 3, t - 92, w - 6, 20, OURO)
        d.oval(e + 578, t - 62, 14, 15, PAPEL, TINTA)
        luz = 0.5 + 0.5 * sin(9 * local)
        d.caixa(e + 446, t - 310, 88, 30, VERMELHO, 12, TINTA)
        d.oval(e + 470 + 40 * luz, t - 295, 15, 9, "#ffd9d0")
        self.rodas(d, (x - w * 0.31, x + w * 0.31), y, x)

    def rodas(self, d, centros, y, x):
        giro = (x / 44) % (2 * pi)
        for rx in centros:
            d.oval(rx, y - 32, 46, 46, TINTA)
            d.oval(rx, y - 32, 24, 24, PAPEL)
            for q in range(4):  # raios giram com o deslocamento
                a = giro + q * pi / 2
                d.linha([(rx, y - 32), (rx + 21 * cos(a), y - 32 + 21 * sin(a))], TINTA, 4)
            d.oval(rx, y - 32, 7, 7, TINTA)

    def veiculo(self, d, x, o, local):
        amb = o == "ambulancia"
        w, h, y = (590, 300, 960) if amb else (820, 350, 960)
        treme = 1.2 * sin(26 * local) * max(0, 1 - local / 1.6)
        d.caixa(x - w / 2, y - 34 - h + treme, w, h, BRANCO if amb else VERDE, 42, TINTA, 5)
        d.caixa(x - w / 2 + 2, y - 112 + treme, w - 4, 26, VERMELHO, 0, TINTA)
        n = 3 if amb else 4
        for k in range(n):
            px = x - w / 2 + 34 + k * (w - 60) / n
            d.caixa(px, y - h + 16 + treme, (w - 60) / n - 22, 96, "#bfe3ea", 14, TINTA)
        self.rodas(d, (x - w * 0.31, x + w * 0.31), y, x)
        if amb:
            luz = 0.5 + 0.5 * sin(9 * local)
            d.caixa(x - 44, y - 58 - h + treme, 88, 30, VERMELHO, 12, TINTA)
            d.oval(x - 20 + 40 * luz, y - 43 - h + treme, 15, 9, "#ffd9d0")
            for a, b in ((22, 78), (78, 22)):
                d.caixa(x - a / 2, y - 190 - b / 2 + treme, a, b, VERMELHO, 4)

    def porta(self, d, p, abertura, puxado, c):
        """Folha com perspectiva: gira na dobradiça, em vez de só encolher."""
        p.conferir()
        f, noite, dentro = p.folha(), c.clima == "noite", c.cenario in self.INTERNOS
        x, y, w, h = f.x, f.y, f.largura, f.altura
        d.caixa(x - 17, y - 17, w + 34, h + 19, PAPEL, 6, TINTA)
        d.c.save()
        d.c.clipRect(sk.Rect.MakeXYWH(x, y, w, h), sk.ClipOp.kIntersect, True)
        d.caixa(x, y, w, h, ("#30445c" if noite else "#8bccdf") if dentro else "#f0c98f")
        if dentro:
            for a, b, k in ((60, 100, 1), (150, 170, 0.8)):  # nuvens: o sol já está na janela
                d.oval(x + a, y + b, 34 * k, 12 * k, "#4a5f80" if noite else PAPEL)
                d.oval(x + a - 6, y + b - 9 * k, 18 * k, 13 * k, "#4a5f80" if noite else PAPEL)
            d.oval(x + 34, y + h - 20, 130, 96, "#3f6a50" if noite else "#79ab5f")
            d.oval(x + 190, y + h - 6, 120, 92, "#4c7a58" if noite else "#8fb963")
        d.c.restore()
        d.caixa(x, y, w, h, "#00000000", 0, TINTA)

        def quadro(r0, h0, r1, h1):
            return [p.ponto(r0, h0, abertura), p.ponto(r1, h0, abertura), p.ponto(r1, h1, abertura), p.ponto(r0, h1, abertura)]

        d.pol(quadro(0, 210, 90, 0), "#45837b", TINTA)
        d.pol(quadro(14, 194, 78, 122), "#2f625d", TINTA, 3)
        d.pol(quadro(18, 190, 74, 126), "#abd6d9")
        for r in (45.5,):
            d.pol(quadro(r - 1.6, 190, r + 1.6, 126), PAPEL)
        d.pol(quadro(18, 159.6, 74, 156.4), PAPEL)
        d.pol(quadro(14, 78, 78, 14), "#346563", TINTA, 3)
        for alt in (182, 105, 28):
            d.pol(quadro(86.5, alt + 6, 90, alt - 6), OURO, TINTA, 2)
        k = max(0.35, cos(1.32 * abertura))
        mx, my = p.ponto(p.recuo, p.macaneta, abertura)
        fx, fy = p.ponto(p.recuo, p.fechadura, abertura)
        d.oval(fx, fy, 8.4 * k, 8.4, OURO, TINTA, 3)
        d.linha([(fx, fy - 2), (fx, fy + 3)], TINTA, 3)
        d.oval(mx, my, 10 * k, 10, OURO, TINTA, 3)
        a = 0.6 * puxado  # a alavanca desce com a pata
        d.tubo(caminho([(mx, my), (mx + 31 * k * cos(a), my + 31 * sin(a))]), 8, OURO, 3)

    MOVEL = 88  # cm: altura do tampo em que o gato sobe para alcançar a maçaneta

    def movel(self, d, direita, piso=944):
        cm, w = PX_CM, 250
        y = piso - self.MOVEL * cm
        d.caixa(direita - w + 6, y + 6, w - 12, self.MOVEL * cm - 4, "#ab5b39", 5, TINTA)
        for k in range(3):
            g = y + 24 + 61 * k
            d.caixa(direita - w + 20, g, w - 40, 53, "#e59653", 8, TINTA, 3)
            d.caixa(direita - w / 2 - 24, g + 21, 48, 11, OURO, 5, TINTA, 3)
        d.caixa(direita - w, y, w, 18, OURO, 6, TINTA)

    def clima(self, d, c, t):
        if c.clima not in ("chuva", "neve") or c.cenario in self.INTERNOS:
            return
        for i in range(80):
            perto = 0.6 + 0.4 * ((i * 7) % 5) / 4  # três profundidades de queda
            y = 380 + (i * 137 + t * perto * (780 if c.clima == "chuva" else 110)) % 920
            x = (i * 97 + (-0.22 * y if c.clima == "chuva" else 24 * sin(0.9 * t + i))) % 760 - 20
            if c.clima == "chuva":
                d.linha([(x, y), (x - 7 * perto, y + 32 * perto)], "#dcecf2b0", 3 * perto)
            else:
                d.oval(x, y, 6 * perto, 6 * perto, "#fffdf2e0")


# Texto na tela --------------------------------------------------------------------------
def chamada(cena, idioma):
    """Duas linhas do topo. Sem ``chamada``, usa a própria legenda."""
    s = getattr(cena.chamada or cena.texto, idioma)
    if "|" in s:
        a, b = (p.strip() for p in s.split("|", 1))
    else:
        p = s.split()
        corte = min(range(1, len(p)), key=lambda i: abs(len(" ".join(p[:i])) - len(s) * 0.5)) if len(p) > 1 else 1
        a, b = " ".join(p[:corte]), " ".join(p[corte:])
    if not b:
        a, b = "", a
    return a.upper(), b.upper()


def blocos(texto, limite=30):
    """Divide a fala em pedaços de uma linha, de preferência na pontuação e nunca depois de "os" ou "que"."""
    def dividir(p):
        if len(" ".join(p)) <= limite or len(p) < 2:
            return [" ".join(p)]

        def custo(i):
            a, b = len(" ".join(p[:i])), len(" ".join(p[i:]))
            solta = len(p[i - 1].strip(",.!?")) <= 3 and p[i - 1][-1] not in ",.!?:"
            return abs(a - b) + 14 * solta - 12 * (p[i - 1][-1] in ",:") - 40 * (p[i - 1][-1] in ".!?") + 8 * (max(a, b) > limite)

        i = min(range(1, len(p)), key=custo)
        return dividir(p[:i]) + dividir(p[i:])

    return dividir(texto.replace("|", " ").split())


def processos():
    """Quantos quadros desenhar ao mesmo tempo. ESTUDIO_PROCESSOS muda o padrão."""
    return max(1, int(os.getenv("ESTUDIO_PROCESSOS") or min(4, (os.cpu_count() or 2) // 2 + 1)))


def _iniciar(roteiro, tl, largura, fator=1):
    global _diretor
    from .episodio import Episodio

    _diretor = DiretorScarlett(Episodio.model_validate_json(roteiro), tl, largura, fator)


def _quadro(q):
    return _diretor.quadro(q)


VOO_S = 0.66  # salto do animal para fora do colo


def soltura(dur):
    """Segundo em que o animal resgatado salta das mãos."""
    return min(1.9, 0.54 * dur)


def entrada_pela_porta(cena):
    return cena.objeto == "porta_abrindo" and any(m.acao == "entrar" for m in cena.elenco)


def tempos_entrada(dur):
    """Instantes locais de destravar, abrir, liberar o vão e terminar a caminhada."""
    return (0.07 * dur, 0.11 * dur, 0.39 * dur, 0.93 * dur)


def abertura_entrada(local, dur):
    _, inicio, livre, _ = tempos_entrada(dur)
    return ease((local - inicio) / (livre - inicio))


def contato(cena, dur):
    """Segundo em que a pata ou a mão encosta no alvo. No resgate, o alto do salto."""
    if entrada_pela_porta(cena):
        return tempos_entrada(dur)[0]
    if any(m.acao == "resgatar" for m in cena.elenco):
        return soltura(dur) + VOO_S / 2
    if any(m.acao == "pular" for m in cena.elenco):
        janela = min(dur, 1.16)
        return (dur - janela) / 2 + 0.48 * janela  # alto do salto
    return min(1.36, 0.5 * dur)


class DiretorScarlett:
    def __init__(self, ep, tl, largura=1080, fator=1):
        """``fator`` 2 desenha no dobro do tamanho e reduz, para tirar o serrilhado e as emendas."""
        self.ep, self.tl, self.saida, self.fator = ep, tl, largura // 2 * 2, fator
        self.largura = self.saida * fator  # largura em que os traços são pintados
        self.idioma, self.fps = tl["idioma"], tl["fps"]
        self.cen = Cenario(ep, self.idioma)
        self.atores = {k: criar(v, i) for i, (k, v) in enumerate(ep.personagens.items())}
        if ep.id == "strawberry":
            self.atores["g"].tartaruga = True
        if ep.id == "victor":
            self.atores["g"].ragdoll = True
        if ep.id == "winnie":
            from .winnie import familia
            self.atores['g'].winnie = True
            self.filhotes = familia(ep.personagens['g'])
        if ep.id == "chamine":
            visitante = self.atores["g"]
            visitante.fumaca = True
            visitante.patas = "#999295"
        self.fim = tl.get("quadro_encerramento", tl["quadros"])
        self.sup = sk.Surface(self.largura, self.largura * 16 // 9)
        self.reduzida = sk.Surface(self.saida, self.saida * 16 // 9) if fator > 1 else self.sup
        self.c = self.sup.getCanvas()
        self.c.scale(self.largura / 720, self.largura / 720)
        self.fundos, self.topos, self.anterior = {}, {}, (None, None)
        like = ep.cena_do_like()
        self.like = next((c["quadro_inicio"] + round(0.3 * self.fps) for c in tl["cenas"] if c["id"] == like), None)
        self.pata = next((v.cor for v in ep.personagens.values() if v.tipo == "gato"), None) or cor_da_pata(ep)
        self.trechos = [self._trechos(c) for c in tl["cenas"]]

    def _trechos(self, c):
        if c.get("trechos"):  # tempos marcados à mão, para fala com pausa no meio
            return [tuple(x) for x in c["trechos"]]
        partes = blocos(c["legenda"])
        total, pos, saida = sum(map(len, partes)), c["voz_inicio_s"], []
        for p in partes:
            fim = pos + (c["voz_fim_s"] - c["voz_inicio_s"]) * len(p) / total
            saida.append((pos, fim, p))
            pos = fim
        saida[-1] = (saida[-1][0], c["voz_fim_s"] + 0.12, saida[-1][2])
        return saida

    def no_like(self, q):
        s = None if self.like is None else (q - self.like) / self.fps
        return s if s is not None and 0 <= s < DURACAO_LIKE_S and q < self.fim else None

    # Camadas paradas
    def fundo(self, i):
        if i not in self.fundos:
            self.fundos[i] = self.cen.desenhar(self.ep.cenas[i])
        return self.fundos[i]

    def topo(self, i):
        if i not in self.topos:
            gravador = sk.PictureRecorder()
            d = Pincel(gravador.beginRecording(sk.Rect.MakeWH(720, 408)))
            d.caixa(0, 0, 720, 408, self.cen.paleta(self.ep.cenas[i])[0])
            d.caixa(57, 101, 225, 51, PAPEL)
            d.texto(169, 126, PERFIL[self.idioma], 26, TINTA, 208)
            d.caixa(453, 101, 211, 51, TINTA)
            d.texto(558, 126, SELO[self.idioma, self.ep.genero], 27, PAPEL, 192)
            a, b = chamada(self.ep.cenas[i], self.idioma)
            if a:
                d.texto(360, 236, a, 48, PAPEL, 560, 5)
            n = min(60, 60 * 545 / max(1, largura_do_texto(b, 60)))
            w = largura_do_texto(b, n) + 58
            x = 360 - w / 2
            d.pol([(x, 296), (720 - x, 292), (714 - x, 340), (720 - x, 389), (x, 396), (x + 6, 345)], VERMELHO)
            d.texto(360, 342, b, n, PAPEL, w, 1)
            self.topos[i] = gravador.finishRecordingAsPicture()
        return self.topos[i]

    # Direção
    def escala(self, m, cena):
        """Proporção estável: adulto de 1,74 m; gato perto de 60% do adulto quando dividem a cena."""
        tipo, n = self.ep.personagens[m.ator].tipo, len(cena.elenco)
        tipos = {self.ep.personagens[o.ator].tipo for o in cena.elenco}
        com_gente = bool(tipos & {"adulto", "crianca"})
        if tipo == "gato":
            k = 0.52 if com_gente and n < 4 else (1.0, 0.76, 0.6, 0.5, 0.44)[n - 1]
            if cena.objeto == "bueiro":
                return 0.62 if m.acao == "preso" else 0.46
            if self.no_movel(m, cena):
                k = 0.56
            elif n == 1 and cena.objeto != "nenhum":
                k = 0.7 if cena.objeto.startswith("porta") else 0.84
        elif tipo == "cao":
            k = 0.86 if com_gente and n < 4 else (1.35, 1.06, 0.86, 0.74, 0.64)[n - 1]
            if n == 1 and cena.objeto.startswith("porta"):
                k = 1.0
        else:
            k = (1.24, 1.16, 1.02, 0.9, 0.8)[n - 1]
            if n == 1 and cena.objeto == "nenhum":
                k = 1.4
            k *= {"crianca": 0.76, "bebe": 0.46}.get(tipo, 1)
        return k * (0.88 if m.plano == "fundo" else 1)

    def chao(self, m, cena):
        if cena.objeto == "banco" and cena.cenario == "casa" and m.acao == "dormir":
            return 908
        if cena.objeto == "bueiro" and m.acao not in ("preso", "resgatar", "pular"):
            return 942  # quem acompanha fica atrás do vão
        if m.plano == "fundo":
            return 852 if cena.objeto == "balcao" else 966
        if self.na_cama(m, cena):
            return 972 - 57 * PX_CM
        if self.no_movel(m, cena):
            return 944 - Cenario.MOVEL * PX_CM + 11
        if cena.objeto in ("porta_abrindo", "porta_fechada") and m.acao in ("alcançar", "pular"):
            return CHAO_PORTA if self.ep.personagens[m.ator].tipo in ("gato", "cao") else 954
        return CHAO

    def na_cama(self, m, cena):
        return cena.objeto == "cama" and m.acao == "dormir" and self.ep.personagens[m.ator].tipo in ("gato", "cao")

    def lugar(self, m, cena):
        """Onde o ator termina a cena."""
        return min(max(720 * cena.posicao, 226), 494) + 20 if self.na_cama(m, cena) else 720 * m.ate

    def no_movel(self, m, cena):
        """Do chão, o gato não alcança a maçaneta a 100 cm: ele usa um móvel de apoio."""
        return (cena.objeto in ("porta_abrindo", "porta_fechada") and m.acao == "alcançar"
                and m.plano == "frente" and self.ep.personagens[m.ator].tipo == "gato")

    def alvo(self, m, cena, x, k, chao, virado):
        """Ponto do palco que a pata ou a mão procura, ou None."""
        if cena.objeto.startswith("porta") and cena.objeto != "porta_aberta" and not virado:
            p = Porta(min(max(720 * cena.posicao, 150), 575))
            if self.ep.personagens[m.ator].tipo in ("gato", "cao"):
                mx, my = p.ponto(p.recuo, p.macaneta)
                return mx + 13, my - 9
            return p.ponto(4, 60)  # gente apoia a mão na folha, sem cobrir a maçaneta nem o rosto
        outros = [o for o in cena.elenco if o is not m]
        if cena.objeto == "tigela":
            lado = 1 if virado else -1
            return 720 * cena.posicao + lado * 15 * PX_CM, CHAO + 12 - 15 * PX_CM
        if outros:
            o = min(outros, key=lambda o: abs(o.ate - m.ate))
            obj, ko = self.atores[o.ator], self.escala(o, cena)
            lado = 1 if o.ate < m.ate else -1
            tipos = {self.ep.personagens[a.ator].tipo in ("gato", "cao") for a in (m, o)}
            if m.acao == o.acao == "alcançar" and len(tipos) == 2:
                return 360 * (m.ate + o.ate), CHAO - 108  # mão e pata se encontram no meio
            alto = {"gato": 0.4, "cao": 0.34}.get(self.ep.personagens[o.ator].tipo, 0.4)
            larg = {"gato": 112, "cao": 76}.get(self.ep.personagens[o.ator].tipo, 84)
            if m.acao == "abraçar":  # abraço mais baixo, para não cobrir os rostos
                alto, larg = (0.29, 140) if isinstance(obj, Gato) else (0.37, 106)
            return self.lugar(o, cena) + lado * larg * ko, self.chao(o, cena) - alto * obj.altura * ko
        if cena.objeto == "bola":
            return 720 * cena.posicao, CHAO - 14.5 * PX_CM
        if cena.objeto == "caixa":
            return 720 * cena.posicao - (-1 if virado else 1) * 96, 975
        return None

    def sombra(self, x, y, largura):
        self.c.drawOval(sk.Rect.MakeLTRB(x - largura, y - 0.09 * largura, x + largura, y + 0.13 * largura), tinta("#2a1c1440"))

    @contextmanager
    def lugar_do_ator(self, obj, x, y, kx, ky):
        self.c.save()
        self.c.translate(x, y)
        self.c.scale(kx, ky)
        self.c.translate(-obj.pes[0], -obj.pes[1])
        yield
        self.c.restore()

    def preso(self, m, i, t, local, dur, boca, fase):
        """O animal espia pela borda do vão, com as duas patas apoiadas nela."""
        cena, obj, c = self.ep.cenas[i], self.atores[m.ator], self.c
        k, x = self.escala(m, cena), self.cen.centro_do_bueiro(cena)
        q = replace(pose("parar", m.emocao, t + fase, local, dur), compressao=0.0)
        frente = 1 if m.ate >= m.de - 0.005 else -1
        extra = dict(alcance=0.0, abraco=0.0, atraso=0.0, alvo=(0, 0), olhar=9 * sin(1.7 * t), cauda=0.0)
        sobe = ease((local + 0.25) / 0.7)
        y = BUEIRO_Y + BUEIRO_B + 0.25 * obj.altura * k + 60 * (1 - sobe) + 4 * sin(2.6 * t)
        c.save()
        c.clipPath(self.cen.dentro_do_bueiro(cena), sk.ClipOp.kIntersect, True)
        with self.lugar_do_ator(obj, x, y, frente * k, k):
            obj.desenhar(c, t + fase, m, q, boca, extra, local, dur)
        c.restore()
        d = Pincel(c)
        for j in (-1, 1):  # as patas seguem a curva da borda
            dx = j * 80 * k + 26 * j
            py = BUEIRO_Y + BUEIRO_B * (1 - (dx / BUEIRO_A) ** 2) ** 0.5 + 2 + 26 * (1 - sobe)
            if sobe > 0.4:
                d.oval(x + dx, py, 24, 17, BRANCO, TINTA)
                for h in (-6, 6):
                    d.linha([(x + dx + h, py + 5), (x + dx + h, py + 12)], TINTA, 2.5)
        return x, y, k, frente

    def colo(self, gente, bicho, i, t, local, dur, boca, fase):
        """Uma pessoa com o animal nas mãos. No resgate, ela sobe pelo vão e ele salta para o chão."""
        cena, c = self.ep.cenas[i], self.c
        h, g = self.atores[gente.ator], self.atores[bicho.ator]
        resgate = gente.acao == "resgatar"
        kh = self.escala(gente, cena) if not resgate else 1.12 * (0.8 if h.a.tipo == "crianca" else 1)
        kg = CARGA * kh / 1.12 * (Gato.altura / g.altura) * (1 if g.altura > 400 else 0.92)
        lado = 1 if bicho.ate * 720 >= (self.cen.centro_do_bueiro(cena) if resgate else 720 * gente.ate) else -1
        solta, colo = 1e9, 0.0
        if resgate:
            solta = soltura(dur)
            x = self.cen.centro_do_bueiro(cena)
            y = BUEIRO_Y + BUEIRO_B + 34 * kh + 215 * (1 - ease((local - 0.05) / (0.72 * solta)))
            colo = ease((local - solta) / 0.6)
            y += 14 * colo + 2 * sin(2.4 * t)
        else:
            x, y = 720 * (gente.de + (gente.ate - gente.de) * ease(local / (0.8 * dur))), self.chao(gente, cena)
            self.sombra(x, y, 84 * kh)
        qh = pose("parar", gente.emocao, t + fase, local, dur)
        eh = dict(alcance=0.0, abraco=0.0, atraso=0.0, alvo=(0, 0), olhar=lado * 13 * colo, cauda=0.0, colo=colo)
        c.save()
        if resgate:
            c.clipPath(self.cen.dentro_do_bueiro(cena), sk.ClipOp.kIntersect, True)
        with self.lugar_do_ator(h, x, y, kh, kh):
            h.desenhar(c, t + fase, gente, qh, 0.0, eh, local, dur)
        voo = max(0.0, min(1.0, (local - solta) / VOO_S))
        # No colo, os pés do animal ficam junto da barra da roupa e o rosto da pessoa aparece.
        px, py = x, y + (366 - h.pes[1]) * kh
        qg = replace(pose("parar" if bicho.acao == "pular" else bicho.acao, bicho.emocao, t + fase + 0.4, local, dur))
        eg = dict(alcance=0.0, abraco=0.0, atraso=0.0, alvo=(0, 0), olhar=11 * ease((local - 0.7 * solta) / 0.4), cauda=0.0)
        if voo > 0 or not resgate:
            c.restore()
        if resgate:
            prepara, pouso = pulso(local, solta - 0.1, 0.16), pulso(local, solta + VOO_S + 0.09, 0.14)
            qg = replace(qg, recolher=sin(pi * voo), compressao=0.09 * prepara + 0.12 * pouso,
                         inclinacao=qg.inclinacao - 6 * sin(2 * pi * voo))
            x1 = min(max(720 * bicho.ate, 110), 590)
            x1 = max(x1, x + 205) if lado > 0 else min(x1, x - 205)
            y1 = CHAO + 34
            if voo > 0:
                y0 = y + (366 - h.pes[1]) * kh - 14 * colo
                self.sombra(px + (x1 - px) * voo, y1, 150 * kg * (0.45 + 0.55 * voo))
                px, py = px + (x1 - px) * voo, y0 + (y1 - y0) * voo - 4 * 74 * voo * (1 - voo)
        amassa = 1 - 0.55 * qg.compressao + 0.05 * qg.recolher
        with self.lugar_do_ator(g, px, py, lado * kg / amassa**0.6, kg * amassa):
            g.desenhar(c, t + fase + 0.4, bicho, qg, boca, eg, local, dur)
        if colo < 0.05:
            with self.lugar_do_ator(h, x, y, kh, kh):
                h.maos(Pincel(c), t + fase, gente, local, eh, qh)
        if resgate and voo == 0:
            c.restore()
        if resgate and voo == 1:
            f = ease((local - solta - VOO_S - 0.05) / 0.4)
            Pincel(c).coracao(px + lado * 8, py - 470 * kg * g.altura / Gato.altura - 34 + 5 * sin(4 * t), 20 * f + 0.1)
        return {gente.ator: (x, y, kh, 1), bicho.ator: (px, py, kg, lado)}

    def lanterna(self, d, cena, m, x, chao, k, frente, t, local):
        """Facho da mão até o vão, ou à frente de quem segura."""
        obj = self.atores[m.ator]
        q = pose("parar", m.emocao, t, local, 9)
        _, cot, mao = obj.juntas(1, *obj.gesto(t, m, local, {}, q)[1])
        hx, hy = (x + frente * (mao[0] - obj.pes[0]) * k, chao + (mao[1] - obj.pes[1]) * k)
        dx, dy = frente * (mao[0] - cot[0]) / 44, (mao[1] - cot[1]) / 44
        f = ease((local - 0.75) / 0.4)
        ax, ay = (self.cen.centro_do_bueiro(cena), BUEIRO_Y) if cena.objeto == "bueiro" else (hx + frente * 270, CHAO)
        ux, uy = hx + 34 * k * dx, hy + 34 * k * dy
        if f > 0:
            feixe = caminho([(ux, uy), (ax - 104, ay + 8), (ax + 104, ay + 8)]).close()
            p = sk.Paint(AntiAlias=True, Shader=sk.GradientShader.MakeLinear(
                [sk.Point(ux, uy), sk.Point(ax, ay)], [sk.ColorSetARGB(round(190 * f), 255, 224, 130), sk.ColorSetARGB(round(40 * f), 255, 224, 130)]))
            d.c.drawPath(feixe, p)
        d.tubo(caminho([(hx - 6 * k * dx, hy - 6 * k * dy), (ux, uy)]), 15 * k, AZUL, 3)
        d.oval(ux, uy, 11 * k, 11 * k, OURO, TINTA, 3)
        d.oval(hx, hy, 18.5 * k, 17.5 * k, obj.a.cor, TINTA, 3)

    def ator(self, m, i, t, local, dur, boca, fase):
        c, obj, cena = self.c, self.atores[m.ator], self.ep.cenas[i]
        k, chao = self.escala(m, cena), self.chao(m, cena)
        toque, x0, x1 = contato(cena, dur), 720 * m.de, 720 * m.ate
        longe = 0.0
        passagem = m.acao == "entrar" and entrada_pela_porta(cena)
        if m.acao == "entrar":  # vem do fundo: cresce e desce o piso enquanto anda
            if passagem:
                _, _, livre, fim = tempos_entrada(dur)
                progresso = (local - livre) / (fim - livre)
                longe = 1 - ease(progresso)
                porta = Porta(min(max(720 * cena.posicao, 150), 575))
                folha = porta.folha()
                limite = porta.ponto(0, 0, abertura_entrada(local, dur))[0]
                x0 = (folha.x + porta.ponto(0, 0, 1)[0]) / 2
            else:
                longe = 1 - ease((local - 0.45) / max(0.8, 0.72 * dur - 0.45))
            fundo, k = chao, k * (1 - 0.46 * longe)
            chao = fundo - (fundo - 926) * longe
        if self.na_cama(m, cena):
            x0 = x1 = self.lugar(m, cena)
        outros = [o for o in cena.elenco if o is not m]
        virado = m.ate < m.de - 0.005
        if abs(m.ate - m.de) <= 0.005:
            foco = (sum(o.ate for o in outros) / len(outros)) if outros else (
                cena.posicao if cena.objeto != "nenhum" else 1)
            virado = foco < m.de - 0.02
        frente = -1 if virado else 1

        # O corpo se aproxima até o alvo caber no alcance curto da pata.
        extra = dict(alcance=0.0, abraco=0.0, atraso=0.0, alvo=(70, -20), olhar=0.0, cauda=1.0)
        gesto, salto = m.acao in ("alcançar", "abraçar"), 70 * 1.7 * k
        alvo = self.alvo(m, cena, x1, k, chao, virado) if gesto or m.acao == "pular" else None
        ox, oy = obj.OMBRO[0] - obj.pes[0], obj.OMBRO[1] - obj.pes[1]
        if alvo:
            if m.acao == "pular" and cena.objeto == "porta_abrindo":
                salto = max(salto, chao + (oy - 34) * k - alvo[1])
                x1 = alvo[0] - frente * (ox + 34) * k
            elif gesto:
                sobe = min(0.9 * obj.ALCANCE, abs((alvo[1] - chao) / k - oy))
                chega_a = max(0.3 * obj.ALCANCE, ((0.92 * obj.ALCANCE) ** 2 - sobe**2) ** 0.5)
                falta = frente * (alvo[0] - x1) - (ox + chega_a) * k
                if self.no_movel(m, cena):
                    x1 += frente * falta
                    x0 = x1 - frente * 58
                else:
                    # Gente quase não sai do lugar para tocar um animal: ele ficaria escondido atrás dela.
                    perto_de_bicho = obj.altura == 360 and any(self.ep.personagens[o.ator].tipo in ("gato", "cao") for o in outros)
                    x1 += frente * max(-90, min(30 if perto_de_bicho and m.acao == "alcançar" else 130, falta))
        passo = levantar = 0.0
        if m.acao == "pular":
            janela = min(dur, 1.16)
            voo = ((local - (dur - janela) / 2) / janela - 0.2) / 0.56
            u = max(0.0, min(1.0, voo))
            if alvo and cena.objeto == "porta_abrindo":
                u = sin(pi / 2 * min(1.0, 2 * u))  # perde velocidade até a maçaneta e cai em pé
            x = x0 + (x1 - x0) * u  # só anda enquanto está no ar
        else:
            chega = 0.92 * toque if gesto else {"correr": 0.9, "deitar": 0.55}.get(m.acao, 0.8) * dur
            x = x0 + (x1 - x0) * ease(local / chega)
            if passagem:
                # Primeiro atravessa a soleira, depois vira para dentro da sala.
                x = x0 + (x1 - x0) * ease((progresso - 0.22) / 0.78)
            # As patas giram com a distância andada, então não patinam no chão.
            anda, raio = abs(x1 - x0) + (170 if m.acao == "entrar" else 0), 34 * k if obj.altura > 330 else 26 * k
            if anda > 6:
                vel = anda * (ease((local + 0.02) / chega) - ease((local - 0.02) / chega)) / 0.04
                f, forca = (abs(x - x0) + 170 * (1 - longe) * (m.acao == "entrar")) / raio, min(1.0, vel / 60)
                if m.acao == "entrar":
                    forca = min(1.0, 5 * longe * (1 - longe))
                passo, levantar = sin(f) * forca, cos(f) * forca
        q = pose("parar" if m.acao in ("andar", "correr", "abraçar", "alcançar", "iluminar", "entrar", "deitar") else m.acao, m.emocao, t + fase, local, dur)
        inclina = 3.2 * passo + (5 if m.acao == "correr" else 0) * min(1, abs(levantar) + abs(passo))
        q = replace(q, passo=passo, levantar=levantar, inclinacao=q.inclinacao + inclina)
        if m.acao == "deitar":  # chega andando e se acomoda no chão, de olhos abertos
            q = replace(q, compressao=q.compressao + 0.32 * ease((local / dur - 0.55) / 0.36))
        altura = q.altura / 70 * salto + (2.4 * passo * passo * (2 if m.acao == "correr" else 1)) * k
        if gesto or (m.acao == "pular" and alvo and cena.objeto == "porta_abrindo"):
            volta = min(dur - 0.1, max(toque + 0.55, 0.76 * dur))
            ida = ease((local - toque + 0.52) / 0.52) if m.acao != "pular" else ease((local - toque + 0.26) / 0.26)
            solta = 0 if m.acao == "abraçar" else ease((local - volta) / 0.5)
            f = ida * (1 - solta)
            extra["abraco" if m.acao == "abraçar" else "alcance"] = f
            extra["atraso"] = ease((local - toque + 0.42) / 0.5) * (1 - solta)
            if alvo:
                extra["alvo"] = limitar(frente * (alvo[0] - x) / k - ox, (alvo[1] - chao + altura) / k - oy, obj.ALCANCE)
            extra["cauda"] = 1 - 0.75 * f
        if outros or cena.objeto != "nenhum" or anda_muito(m):
            extra["olhar"] = 13 * ease((local - 0.1) / 0.5)

        amassa = 1 - 0.55 * q.compressao + 0.05 * q.recolher + 0.006 * sin(2.3 * (t + fase))
        largura = (150 if obj.altura > 380 else 84 if obj.altura == 360 else 100) * k
        if passagem:
            extra["cauda"] = ease((progresso - 0.38) / 0.45)
        if passagem and progresso <= 0:
            # O batente e a folha escondem o ator e a sombra até a abertura.
            c.save()
            c.clipRect(sk.Rect.MakeLTRB(folha.x + 2, folha.y, max(folha.x + 2, limite - 3), porta.piso))
        c.drawOval(sk.Rect.MakeLTRB(x - largura * (1 - altura / 420), chao - 9 * k, x + largura * (1 - altura / 420),
                                    chao + 19 * k), tinta("#2a1c1440"))
        c.save()
        c.translate(x, chao - altura)
        c.scale(frente * k / amassa**0.6, k * amassa)
        c.translate(-obj.pes[0], -obj.pes[1])
        obj.desenhar(c, t + fase, m, q, boca, extra, local, dur)
        c.restore()
        if passagem and progresso <= 0:
            c.restore()
        return x, chao, k, frente

    def palco(self, q, i, p):
        c, cena, faixa = self.c, self.ep.cenas[i], self.tl["cenas"][i]
        t = q / self.fps
        local, dur = t - faixa["inicio_s"], faixa["fim_s"] - faixa["inicio_s"]
        d, boca = Pincel(c), self.tl["boca"][min(q, len(self.tl["boca"]) - 1)]
        c.save()
        c.clipRect(sk.Rect.MakeLTRB(0, 408, 720, 1280))
        if self.ep.id == "winnie":
            from .winnie import cena as cena_winnie
            cena_winnie(self,d,cena,local,dur,p,ease((q-self.fim)/self.fps/.4),t)
            c.restore()
            return
        if self.ep.id == "chamine":
            from .chamine import cena as palco_chamine
            palco_chamine(self, d, cena, local, dur, p, ease((q-self.fim)/self.fps/.4), t)
            c.restore()
            return
        if self.ep.id == "victor":
            from .victor import cena as natal_victor
            natal_victor(self,d,cena,local,dur,p,ease((q-self.fim)/self.fps/.4),t)
            c.restore()
            return
        if self.ep.id == "presepio":
            from .presepio import cena as pres
            pres(self,d,cena,local,dur,p,ease((q-self.fim)/self.fps/.4))
            c.restore()
            return
        zoom = {"aproximar": 1 + 0.09 * p, "afastar": 1.09 - 0.09 * p, "seguir": 1.06, "fixa": 1}[cena.camera]
        foco = 360
        if cena.camera == "seguir" and cena.elenco:
            m = cena.elenco[0]
            foco = 720 * (m.de + (m.ate - m.de) * ease(p))
        c.translate(360 - 0.12 * (foco - 360), 900)
        c.scale(zoom, zoom)
        c.translate(-360, -900)
        if q >= self.fim:  # sobe a cena para abrir espaço ao convite, sem encolher o gato
            c.translate(0, -128 * ease((q - self.fim) / self.fps / 0.4))
        c.drawPicture(self.fundo(i))
        if self.ep.id == "strawberry":
            from .natal import fundo
            fundo(d, cena.id, local)
        toque = contato(cena, dur)
        abertura = {"porta_aberta": 1.0, "porta_fechada": 0.0}.get(cena.objeto, ease((local - toque - 0.12) / 0.95))
        if entrada_pela_porta(cena):
            abertura = abertura_entrada(local, dur)
        aperta = 0.0
        if any(m.acao in ("alcançar", "pular") and self.ep.personagens[m.ator].tipo in ("gato", "cao") for m in cena.elenco):
            aperta = ease((local - toque + 0.06) / 0.16) * (1 - ease((local - toque - 0.45) / 0.3))
        atras = cena.objeto in Cenario.ATRAS
        if atras:
            self.cen.objeto(d, cena, local, dur, abertura, aperta)
        if any(self.no_movel(m, cena) for m in cena.elenco):
            self.cen.movel(d, Porta(min(max(720 * cena.posicao, 150), 575)).folha().x - 24)
        ordem = {m.ator: k for k, m in enumerate(cena.elenco)}
        gente = next((m for m in cena.elenco if m.acao in ("resgatar", "segurar")), None)
        bicho = gente and next(m for m in cena.elenco if self.ep.personagens[m.ator].tipo in ("gato", "cao"))
        onde = {}
        for plano in ("fundo", "frente"):
            # Quem pisa mais perto da câmera fica na frente. No mesmo plano, quem gesticula, para a mão aparecer.
            for m in sorted(cena.elenco, key=lambda m: (self.chao(m, cena), m.acao in ("alcançar", "abraçar"))):
                fase = 0.32 * ordem[m.ator]
                if m is bicho or m.plano != plano:
                    continue
                if m is gente:
                    onde.update(self.colo(gente, bicho, i, t, local, dur, boca, fase))
                elif m.acao == "preso":
                    onde[m.ator] = self.preso(m, i, t, local, dur, boca, fase)
                else:
                    onde[m.ator] = self.ator(m, i, t, local, dur, boca, fase)
                if m.acao == "iluminar":
                    self.lanterna(d, cena, m, *onde[m.ator], t + fase, local)
            if plano == "fundo" and cena.objeto == "balcao":
                self.cen.objeto(d, cena, local, dur)
        if cena.objeto == "carta" and cena.elenco:
            x, chao, k, frente = onde[cena.elenco[0].ator]  # quem abre o elenco leva a carta
            self.cen.carta(d, x + frente * 74 * k, chao - 150 * k + 4 * sin(3 * t), 5 * sin(2 * t) * frente)
        elif not atras and cena.objeto not in ("nenhum", "balcao"):
            self.cen.objeto(d, cena, local, dur)
        n = len(cena.elenco)
        if any(m.acao in ("abraçar", "segurar") for m in cena.elenco) or (gente is None and n > 1 and all(m.emocao == "feliz" for m in cena.elenco)):
            recebido = ease((local - tempos_entrada(dur)[2]) / 0.32) if entrada_pela_porta(cena) else 1
            for k in range(3):
                f = (local * 0.5 + k / 3) % 1
                r = recebido * 21 * ease(min(1, 4 * f)) * (1 - ease((f - 0.6) / 0.4))
                if r > 0.5:
                    d.coracao(360 + (k - 1) * 150 + 16 * sin(4 * t + k), 730 - 160 * f, r)
        if not cena.elenco and "?" in faixa["legenda"]:
            d.texto(588, 770 + 10 * sin(4 * t), "?", 138 * ease(local / 0.4) + 0.1, OURO, 200, 4)
        if any(m.acao == "preso" for m in cena.elenco):  # o miado vindo do bueiro
            x = self.cen.centro_do_bueiro(cena)
            for k in range(3):
                f = ease((local - 0.35 - 0.08 * k) / 0.25) * (0.75 + 0.25 * sin(7 * t + k))
                a = (0.35 + 0.42 * k)
                x0, y0 = x + 116 + 14 * k, 868 + 26 * k
                d.linha([(x0, y0), (x0 + 38 * f * sin(a) + 14 * f, y0 - 40 * f * cos(a) - 1)], OURO, 7)
        if any(m.emocao == "curioso" for m in cena.elenco) and "?" in faixa["legenda"]:
            m = next(m for m in cena.elenco if m.emocao == "curioso")
            d.texto(min(600, max(120, 720 * m.ate)), 520 + 10 * sin(3 * t), "?", 96 * ease(local / 0.4) + 0.1,
                    VERMELHO, 200, 4)
        self.cen.clima(d, cena, t)
        if self.ep.id == "strawberry":
            from .natal import frente
            frente(d, cena.id, local, dur, onde)
        c.restore()

    def pintar(self, q):
        c, (i, p) = self.c, cena_no_quadro(self.tl, q)
        t, faixa = q / self.fps, self.tl["cenas"][i]
        if q >= self.fim:
            i, p = len(self.ep.cenas) - 1, 1.0
        n = round(0.16 * self.fps)
        delta = q - faixa["quadro_inicio"]
        funde = i and q < self.fim and delta < n
        if funde and self.anterior[0] != i:
            # O último quadro da cena anterior é refeito aqui, então cada quadro independe dos outros.
            self.palco(faixa["quadro_inicio"] - 1, i - 1, 1.0)
            self.anterior = i, self.sup.makeImageSnapshot()
        self.palco(q, i, p)
        if funde:
            c.save()
            c.clipRect(sk.Rect.MakeLTRB(0, 408, 720, 1280))
            c.scale(720 / self.largura, 720 / self.largura)
            c.drawImage(self.anterior[1], 0, 0, sk.SamplingOptions(), sk.Paint(Alphaf=1 - ease((delta + 1) / (n + 1))))
            c.restore()
        c.drawPicture(self.topo(i))
        d = Pincel(c)
        if q >= self.fim:
            self.encerrar(d, (q - self.fim) / self.fps)
        elif self.ep.legenda_na_tela:
            for ini, fim, s in self.trechos[i]:
                if ini - 0.05 <= t < fim:
                    self.legenda(d, s)
                    break
        if i == len(self.ep.cenas) - 1 and self.ep.credito:
            y = 1262 - 290 * ease((q - self.fim) / self.fps / 0.4) if q >= self.fim else 1212
            d.caixa(150, y - 21, 420, 42, TINTA, 9)
            d.texto(360, y, ("Fonte: " if self.idioma == "pt" else "Source: ") + self.ep.credito, 24, PAPEL, 396)
        if self.no_like(q) is not None:
            self.no_palco_do_app(lambda tela: convite_curtir(tela, self.no_like(q), self.pata))

    def quadro(self, q):
        """Quadro RGB pronto."""
        self.pintar(q)
        if self.fator > 1:
            self.reduzida.getCanvas().drawImageRect(
                self.sup.makeImageSnapshot(), sk.Rect.MakeWH(self.saida, self.saida * 16 // 9),
                sk.SamplingOptions(sk.FilterMode.kLinear))
        return self.reduzida.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]

    def legenda(self, d, s):
        w = min(500, largura_do_texto(s, 37)) + 44  # os botões do Shorts começam em x = 620
        d.caixa(360 - w / 2, 1112, w, 61, "#342831e6", 16)
        d.texto(360, 1142, s, 37, PAPEL, w - 40)

    def encerrar(self, d, s):
        e = ease(s / 0.4)
        y = 1290 - 290 * e
        d.caixa(-10, y, 740, 310, AZUL, 34, TINTA, 5)
        a, b = CONVITE[self.idioma]
        d.texto(360, y + 40, a, 36, PAPEL, 560)
        d.texto(360, y + 86, b, 52, OURO, 560)
        toque = sum(ease(pulso(s, x, 0.16)) for x in (0.6, 1.0, 1.7, 2.1))
        self.no_palco_do_app(lambda tela: patinha(tela, 180, (y + 222) / 2 + 6 * toque, 90, e * 0.95, self.pata))

    def no_palco_do_app(self, pintar):
        """Os convites usam as coordenadas de 360 × 640 do print do app."""
        self.c.save()
        self.c.scale(2, 2)
        pintar(Tela(self.c))
        self.c.restore()

    def quadros(self):
        """Quadros em ordem, desenhados em paralelo."""
        total, n = self.tl["quadros"], processos()
        if n == 1 or total < 120:
            yield from map(self.quadro, range(total))
            return
        with get_context("spawn").Pool(n, _iniciar, (self.ep.model_dump_json(), self.tl, self.saida, self.fator)) as pool:
            yield from pool.imap(_quadro, range(total), chunksize=6)

    def exportar(self, pasta):
        with av.open(str(Path(pasta) / "silencioso.mp4"), "w") as out:
            st = out.add_stream("libx264", rate=self.fps)
            ctx = st.codec_context
            ctx.width, ctx.height, ctx.pix_fmt = self.saida, self.saida * 16 // 9, "yuv420p"
            ctx.options = {"preset": "veryfast", "crf": "17", "threads": "4"}
            capa = min(self.fim - 1, self.tl["cenas"][0]["quadro_fim"] * 2 // 3)
            for q, a in enumerate(self.quadros()):
                a = np.ascontiguousarray(a)
                if q == capa:
                    sk.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]),
                                       colorType=sk.kRGBA_8888_ColorType).save(str(Path(pasta) / "capa.png"))
                frame = av.VideoFrame.from_ndarray(a, format="rgb24")
                frame.pts = q
                for pacote in st.encode(frame):
                    out.mux(pacote)
            for pacote in st.encode():
                out.mux(pacote)


def anda_muito(m):
    return abs(m.ate - m.de) > 0.02
