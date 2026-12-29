"""Cenas do episódio "Oito gatos que foram heróis", no palco de 1280 × 720 de longo_base.py.

Reaproveita objetos e cenários de bebes_arte.py. Smudge, Pwditat, Billy, Thula e Faith seguem a pelagem descrita ou
fotografada nas reportagens. As pessoas são ilustrativas. O tamanho de cada personagem é o mesmo em cenas vizinhas.
"""
from contextlib import contextmanager

import bebes_arte as base
from bebes_arte import *  # noqa: F403
from bebes_arte import _m, casa_kansas  # noqa: F401
from longo_base import CHAPEUS, ROUPAS
from zebby_arte import telefone, trofeu

AD, CR, GA, CAO = 1.14, .8, .36, .72  # adulto, criança, gato e cachorro no mesmo plano


def cao(cor, orelha, **k):
    return dict(tipo="cao", cor=cor, cor2=orelha, **k)


def gente(*a, marca=None, **k):  # noqa: F811
    v = base.gente(*a, **k)
    return dict(v, marca=marca) if marca else v


def crianca(pele, roupa, corte="curto", cabelo="#5a3b2c"):
    return gente(pele, roupa, corte, cabelo, tipo="crianca")


ELENCO = {
    "homer": gato("#2b2836", marca="cego"), "smudge": gato("#a08058", "#5f4a35", "rajado"),
    "pwditat": gato("#83786c", "#4c453f", "malhado"), "billy": gato("#a5794f", "#5b4433", "malhado"),
    "simon": gato("#33303f", "#33303f", "bicolor"), "tommy": gato("#e0944c", "#c9b08a", "rajado"),
    "thula": gato("#9a7d5a", "#5e4a36", "rajado", marca="peluda"), "faith": gato("#9b8f80", "#5f564d", "rajado"),
    "panda": gato("#2b2836", "#2b2836", "bicolor", marca="panda"), "adotado": gato("#e9dccb", "#c9a985"),
    "terfel": cao("#6b4030", "#4e2d22", marca="catarata"), "cao1": cao("#d9b27c", "#a97b45"), "cao2": cao("#8b8f98", "#5d616b"),
    "gwen": gente("#f0c8a8", "#5f8f9a", "longo", "#4a2c28"), "ladrao": gente("#e3b594", "#3d4454", "curto", "#2a2224", marca="ladrao"),
    "vet": gente("#c98f68", None, "coque", "#3a2430", "jaleco"), "medico": gente("#eec3a0", None, "curto", "#5a4030", "jaleco"),
    "ethan": crianca("#f2c9ac", "#3f6fb5", "curto", "#8a5a34"), "irmaozinho": crianca("#f2c9ac", "#d79a3a", "curto", "#a8763e"),
    "v1": crianca("#eec3a0", "#7c4a5a", "curto", "#3a2a2c"), "v2": crianca("#e0ab85", "#4d6a58", "cachos", "#2a2224"), "v3": crianca("#f2c9ac", "#6a6478", "curto", "#a5602f"),
    "mae_e": gente("#f2c9ac", "#b8605f", "longo", "#8a5a34"),
    "judy": gente("#f2c9ac", "#6f7fb5", "coque", "#b9a89a", "oculos"),
    "sam": gente("#f2c9ac", "#c2708a", "longo", "#5a3428"), "mae_s": gente("#f2c9ac", "#5d8a7a", "coque", "#b9b4b8"),
    "george": gente("#eec3a0", "#f4f1e8", "curto", "#8a5a34", marca="marujo"), "mar2": gente("#e0ab85", "#f4f1e8", "curto", "#3a2a2c", marca="marujo"),
    "mar3": gente("#f2c9ac", "#f4f1e8", "curto", "#a5602f", marca="marujo"), "capitao": gente("#eec3a0", "#2f4a78", "curto", "#8a7a70", "quepe"),
    "policial": gente("#eec3a0", "#3a5c8c", "curto", "#5a4030", "quepe"), "central": gente("#c98f68", "#3a5c8c", "coque", "#2a2224", "quepe"),
    "gary": gente("#f0c8a8", "#5d8a5a", "curto", "#b9b4b8", "oculos"),
    "iris": crianca("#f6d5bd", "#5f9fd0", "longo", "#5a3428"), "mae_i": gente("#f2c9ac", "#a8688a", "longo", "#8a5a34"), "pai_i": gente("#eec3a0", "#4d7a8a", "curto", "#5a4030"),
    "padre": gente("#f0c8a8", "#2c2b36", "curto", "#8a8088", marca="padre"), "sacristao": gente("#eec3a0", "#7a5a44", "curto", "#b9b4b8"),
    "bombeiro": gente("#eabf9c", "#2f3f5e", "curto", "#3a2a2c", marca="bombeiro"), "bispo": gente("#f2c9ac", "#7a3a6a", "curto", "#e6e0da", marca="bispo"),
    "senhora": gente("#f2c9ac", "#4d7a8a", "coque", "#d9d0c8", "oculos"), "moca": gente("#c98f68", "#e0a23c", "cachos", "#2a2224"),
    "coro1": crianca("#f2c9ac", "#f4f1e8", "curto", "#8a5a34"), "coro2": crianca("#eec3a0", "#f4f1e8", "cachos", "#5a3428"),
}


# Trajes ---------------------------------------------------------------------------------------
def _marujo(d, o):
    v = getattr(o, "volume", 0)
    if v > .02:  # o gato escondido estufa a camisa
        d.oval(230, 304 + 8 * (1 - v), 47 * v, 36 * v, "#f4f1e8", TINTA, 3)
    d.pol([(178, 232), (282, 232), (262, 262), (230, 300), (198, 262)], "#33517f", TINTA, 3)
    d.pol([(208, 236), (252, 236), (230, 272)], "#f4f1e8", TINTA, 2.5)
    d.pol([(222, 296), (238, 296), (246, 330), (230, 322), (214, 330)], "#22314f", TINTA, 2.5)


def _padre(d, o):
    d.caixa(212, 236, 36, 16, BRANCO, 4, TINTA, 2.5)
    for y in (276, 298, 320):
        d.oval(230, y, 4, 4, "#6d6a7c")


def _bombeiro(d, o):
    for y in (262, 290, 318):
        d.oval(214, y, 5, 5, OURO, TINTA, 2)
        d.oval(246, y, 5, 5, OURO, TINTA, 2)
    d.caixa(168, 330, 124, 13, "#c9c2b0", 3, TINTA, 2.5)


def _bispo(d, o):
    d.caixa(206, 236, 48, 104, "#f4f1e8", 6, TINTA, 2.5)
    d.linha([(230, 262), (230, 312)], OURO, 7)
    d.linha([(214, 280), (246, 280)], OURO, 7)


ROUPAS.update(marujo=_marujo, padre=_padre, bombeiro=_bombeiro, bispo=_bispo)


def _gorro(d, o, x, v):
    d.caixa(x - 104, 34, 208, 88, "#2f3546", 44, TINTA, 3)
    d.caixa(x - 110, 98, 220, 28, "#434b60", 12, TINTA, 3)


def _bone(d, o, x, v):
    d.caixa(x - 92, 26, 184, 58, "#f4f1e8", 26, TINTA, 3)
    d.caixa(x - 104, 72, 208, 32, "#22314f", 8, TINTA, 3)


def _capacete(d, o, x, v):
    d.caixa(x - 100, 22, 200, 84, "#3f4654", 44, TINTA, 3)
    d.caixa(x - 122, 92, 244, 20, "#3f4654", 10, TINTA, 3)
    d.oval(x + .6 * v, 66, 15, 17, "#c9c2b0", TINTA, 2.5)


def _mitra(d, o, x, v):
    d.caixa(x - 58, 28, 116, 26, "#7a3a6a", 12, TINTA, 3)


CHAPEUS.update(ladrao=_gorro, marujo=_bone, bombeiro=_capacete, bispo=_mitra)

SALAS.update({
    "gwen": ("#c9d8d2", "#bfcfc8", "#7a6a9a", "#b98a63"), "ethan": ("#f0dcae", "#e9d29c", "#5f8a6a", "#b98a63"),
    "gales": ("#dfe0c4", "#d6d7b6", "#7a8f5f", "#b5835a"), "sam": ("#e6cfd2", "#ddc4c8", "#6d7fa8", "#b98f6c"),
    "gary": ("#d6cfe0", "#cbc3d8", "#5f7f86", "#b08a68"), "iris": ("#d3e6ea", "#c7dde2", "#8aa86a", "#c79c6e"),
    "banho": ("#d8eef0", "#cbe6e9", "#8cc3cc", "#cfd8d6"), "policia": ("#cfd6df", "#c4ccd7", "#4f6486", "#a9a298"),
    "abrigo": ("#f0dfc0", "#e8d4b0", "#c9774a", "#c0a080"),
})


# Ajudas ---------------------------------------------------------------------------------------
@contextmanager
def camada(d, f):
    d.c.saveLayerAlpha(None, round(255 * min(1, max(0, f))))
    try:
        yield
    finally:
        d.c.restore()


@contextmanager
def silhueta(d, cor="#121a30"):
    p = sk.Paint()
    p.setColorFilter(sk.ColorFilters.Blend(sk.Color(*(int(cor[i:i + 2], 16) for i in (1, 3, 5))), sk.BlendMode.kSrcIn))
    d.c.saveLayer(None, p)
    try:
        yield
    finally:
        d.c.restore()


def troca(q, f, a, b):
    """Passa da cena ``a`` para a ``b`` conforme ``f`` vai de 0 a 1."""
    if f < 1:
        a()
    if f > .01:
        with camada(q.d, f):
            b()


def escuro(d, forca):
    if forca > .01:
        d.caixa(-160, -120, 1600, 960, "#0c1430%02x" % round(255 * forca))


def perto(d, fundo, x=560, zoom=1.5):
    """Fundo ampliado: a câmera chegou perto de alguém."""
    with plano(d, 640, 420, zoom, x, 420):
        fundo()


ABRACO = (("ang", 24, -80), ("ang", 24, -80))


def segura(q, ator, x, y, k, bicho, kg, cara="feliz", emo="feliz", **kw):
    """Pessoa com um gato no colo: cotovelos para fora e as duas mãos em volta do corpo dele."""
    q.h(ator, x, y, k, cara, maos=ABRACO, **kw)
    q.g(bicho, x, y - 62 * k, kg * k, emo, sombra=False, cauda=.5)
    for j in (-1, 1):
        q.d.oval(x + j * 42 * k, y - 106 * k, 18 * k, 17 * k, q.dr.atores[ator].a.cor, TINTA, 3)


def no_chao(q, ator, x, k, cara, **kw):
    sentado(q, ator, x, PISO + 40 * k, k, cara, **kw)


def mesa(d, x, y, w=420, h=150, cor="#c98352", pano=None):
    d.oval(x, y + 4, w * .56, 14, "#2a1c1440")
    for j in (-1, 1):
        d.caixa(x + j * (w / 2 - 26) - 12, y - h, 24, h, escurecer(cor, .7), 4, TINTA)
    if pano:
        d.caixa(x - w / 2 + 8, y - h, w - 16, h * .55, pano, 8, TINTA)
    d.caixa(x - w / 2 - 8, y - h - 6, w + 16, 26, cor, 9, TINTA)


def cadeira_simples(d, x, y, cor="#a5663f"):
    d.caixa(x - 42, y - 232, 84, 150, cor, 12, TINTA)
    d.caixa(x - 26, y - 212, 52, 60, escurecer(cor, .8), 8)
    d.caixa(x - 54, y - 104, 108, 24, "#c98352", 8, TINTA)
    for j in (-1, 1):
        d.caixa(x + j * 42 - 8, y - 82, 16, 84, cor, 4, TINTA)


def abajur(d, x, y, aceso):
    d.caixa(x - 58, y - 128, 116, 130, "#8a5a3a", 8, TINTA)
    d.caixa(x - 46, y - 104, 92, 42, "#a5714a", 6, TINTA, 3)
    d.oval(x, y - 84, 7, 7, OURO, TINTA, 2)
    d.caixa(x - 7, y - 196, 14, 70, OURO, 3, TINTA, 3)
    d.pol([(x - 34, y - 262), (x + 34, y - 262), (x + 56, y - 190), (x - 56, y - 190)], "#ffe9a8" if aceso > .5 else "#8a86a0", TINTA)
    if aceso > .02:
        d.oval(x, y - 220, 230, 190, "#ffe08a%02x" % round(56 * aceso))


def cesto(d, x, y, k=1.0, frente=False, cor="#b98352"):
    """Cesto redondo em duas camadas, para quem está dentro ficar no meio."""
    with plano(d, x, y, k):
        if not frente:
            d.oval(0, 4, 190, 20, "#2a1c1440")
            d.oval(0, -62, 176, 46, escurecer(cor, .6), TINTA, 5)
            d.oval(0, -52, 150, 32, "#d9c8e0")
            return
        c = sk.Path().moveTo(-176, -62).cubicTo(-120, -10, 120, -10, 176, -62).lineTo(150, -6).cubicTo(90, 16, -90, 16, -150, -6).close()
        d.c.drawPath(c, tinta(cor))
        d.c.drawPath(c, tinta(TINTA, 5))
        for n in range(9):
            a = -128 + 32 * n
            b = -62 + 38 * (1 - (a / 176) ** 2) ** .5
            d.linha([(a, b + 8), (a * .9, 0)], escurecer(cor, .72), 5)


def no_cesto(q, ator, x, y, kc, k, emo, sobe=0.0, **kw):
    cesto(q.d, x, y, kc)
    q.g(ator, x, y - 34 * kc - sobe, k, emo, sombra=False, **kw)
    cesto(q.d, x, y, kc, True)


def rato(d, x, y, k, t, frente=1, pulo=0.0, come=None):
    """``pulo`` de 0 a 1 é a altura do pulinho. ``come`` é a fase, de 0 a 1: abaixa, pega um grão, sobe e mastiga."""
    baixa = sobe = 0.0
    if come is not None:
        baixa = ease(come / .16) * (1 - ease((come - .26) / .16))
        sobe = ease((come - .3) / .16) * (1 - ease((come - .92) / .08))
    masca = sobe * sin(26 * t)
    with plano(d, x, y - 26 * k * pulo, k):
        d.c.scale(frente, 1)
        rabo = sk.Path().moveTo(-44, -20).cubicTo(-90, -4, -96, -52, -132, -30 + 6 * sin(3 * t))
        d.tracado(rabo, TINTA, 13)
        d.tracado(rabo, "#d9a0a0", 6)

        def cabeca(p):
            p.c.save()
            p.c.rotate(26 * baixa - 12 * sobe, 24, -34)
            p.oval(40, -76, 19, 20, "#b9a0a8", TINTA, 4)
            p.oval(54, -40, 32, 26 + .8 * masca, "#8d8792", TINTA, 5)
            p.c.restore()

        def corpo(p):
            p.oval(-6, -30, 56, 32, "#8d8792", TINTA, 5)
            cabeca(p)
            for a in (-28, 18):
                if a < 0 or sobe < .3:
                    p.oval(a + 7 * pulo, -3 + 5 * pulo, 14, 8, "#d9a0a0", TINTA, 3)
        adesivo(d.c, corpo, 5)
        d.c.save()
        d.c.rotate(26 * baixa - 12 * sobe, 24, -34)
        d.oval(62, -48, 5, 6, TINTA)
        d.oval(86, -38, 6, 5, "#d4756a", TINTA, 2)
        d.c.restore()
        if come is not None and come > .2 and sobe > .02 or .2 < (come or 0) < .4:
            r = 1 - .75 * ease((come - .5) / .4)
            gx, gy = 80, -4 - 20 * sobe
            d.oval(gx, gy, 11 * r + 2, 8 * r + 2, "#f0dfb8", TINTA, 3)
            for j in (-1, 1):
                d.oval(gx - 7 + 10 * j * .6, gy + 9, 8, 7, "#d9a0a0", TINTA, 3)


def estrelas(d, x, y, t, r=90):
    """Impacto: riscos curtos que abrem e somem."""
    if 0 < t < .6:
        a, some = ease(t / .4), 1 - ease((t - .3) / .3)
        for n in range(9):
            g = n * 2 * pi / 9 + .3
            d.linha([(x + r * (.4 + .4 * a) * cos(g), y + r * (.4 + .4 * a) * sin(g)), (x + r * (.6 + .7 * a) * cos(g), y + r * (.6 + .7 * a) * sin(g))], OURO, 10 * some + .1)


def fala_balao(d, x, y, s, f, lado=-1, n=40, cor=PAPEL):
    """Balão de fala com o biquinho para o lado de quem fala."""
    if f > .02:
        w = largura_do_texto(s, n) + 60
        with plano(d, x, y, f):
            corpo = sk.Path().addRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(-w / 2, -38, w, 76), 32, 32))
            bico = sk.Path().moveTo(lado * w * .18, 20).lineTo(lado * w * .34, 20).lineTo(lado * w * .42, 74).close()
            forma = sk.Op(corpo, bico, sk.PathOp.kUnion_PathOp)  # uma silhueta só, sem linha entre o bico e o balão
            d.c.drawPath(forma, tinta(cor))
            d.c.drawPath(forma, tinta(TINTA, 5))
            d.texto(0, 0, s, n, TINTA, w)


def porta_aberta(d, x, f, fora="#93d3e0"):
    """Porta de casa: batente fixo e folha que abre para dentro."""
    d.caixa(x - 116, 96, 232, 410, PAPEL, 6, TINTA, 5)
    d.caixa(x - 98, 114, 196, 390, fora, 2, TINTA)
    if fora == "#93d3e0":
        d.c.save()
        d.c.clipRect(sk.Rect.MakeLTRB(x - 96, 116, x + 96, 502))
        d.oval(x - 30, 520, 170, 90, "#7fb069")
        d.oval(x + 50, 190, 34, 14, PAPEL)
        d.c.restore()
    w = 196 * (1 - .84 * f)
    d.pol([(x + 98, 114), (x + 98 - w, 114 + 16 * f), (x + 98 - w, 504 + 14 * f), (x + 98, 504)], "#a5543f", TINTA, 5)
    if f < .5:
        d.oval(x + 98 - w + 24, 320, 10, 10, OURO, TINTA, 3)


def arvore(d, x, y, k=1.0, cor="#5f9a58"):
    with plano(d, x, y, k):
        d.caixa(-20, -170, 40, 174, "#7a4a35", 6, TINTA)
        for a, b, r in ((-62, -210, 74), (62, -210, 74), (0, -270, 92)):
            d.oval(a, b, r, r * .84, cor, TINTA, 5)
        d.oval(0, -218, 92, 60, cor)


def flores(d, xs, y=PISO + 20, cor="#7f7fd0"):
    for n, x in enumerate(xs):
        yy = y - 16 * (n % 3)
        d.linha([(x, yy), (x + 4, yy - 38)], "#4b8b5f", 5)
        for a in range(5):
            d.oval(x + 4 + 9 * cos(a * 1.257), yy - 42 + 9 * sin(a * 1.257), 7, 7, cor if n % 3 else "#f0e3f5")
        d.oval(x + 4, yy - 42, 5, 5, OURO)


def jardim(d, t):
    ceu(d, False)
    for x, r in ((160, 260), (620, 330), (1120, 280)):
        d.oval(x, 540, r, 150, "#8fbf72", TINTA)
    d.caixa(-160, 470, 1600, 500, "#7fb069", 0, TINTA)
    for n in range(26):
        x, y = -40 + 54 * n, 500 + (n * 61) % 190
        d.linha([(x, y), (x + 6, y - 14), (x + 12, y)], "#5f9a58", 4)


# Abertura e 1. Homer --------------------------------------------------------------------------
CONTINUA.update(("h_vulto", "h_telefone", "h_ataca", "b_empurra", "b_salta", "t_encontro", "y_mia", "y_percebe", "a_pula", "i_cacada"))
XC, YC = 560, PISO + 10  # a cama da Gwen fica sempre aqui


def coberta_baixa(d, x, y, k, cor):
    """A coberta de quem está sentado na cama: vai até a cintura."""
    with plano(d, x, y, k):
        c = sk.Path().moveTo(-150, -60).lineTo(-150, -150).cubicTo(-120, -196, -20, -196, 60, -192)
        c.cubicTo(130, -192, 200, -190, 250, -186).cubicTo(284, -180, 288, -160, 288, -120).lineTo(288, -60).close()
        d.c.drawPath(c, tinta(cor))
        d.c.drawPath(c, tinta(TINTA, 5))
        for n in range(6):
            d.oval(-60 + 58 * n, -120 + 22 * (n % 2), 9, 9, "#dfe6ee")
        d.caixa(276, -156, 32, 158, "#8a5a3a", 12, TINTA, 5)


def quarto_gwen(q, luz):
    d = q.d
    sala(d, "gwen", luz < .5)
    janela(d, 700, 80, 190, 180, True, q.t)
    abajur(d, 84, PISO + 4, luz)
    quadro_parede(d, 520, 170, "#7a6a9a")


def ladrao(q, x, emo="curioso", **kw):
    q.h("ladrao", x, PISO + 4, 1.14, emo, **kw)


def h_vulto0(q):
    d = q.d
    quarto_gwen(q, 0)
    dormindo(q, "gwen", x=XC, cor="#5f8f9a")
    zzz(q, 400, 260)
    f = q.f(0, 1.0, .8)
    escuro(d, .25)
    if f > .02:
        with camada(d, f):
            with silhueta(d):
                ladrao(q, 1110 + 60 * (1 - f), olhar=-12, maos=(None, None))
            for j in (-1, 1):  # só os olhos aparecem no escuro
                d.oval(1101 + j * 44, PISO - 265, 9, 11, PAPEL)
                d.oval(1097 + j * 44, PISO - 265, 4, 6, TINTA)
    texto(d, 1110, 120, "!", 110, OURO, 200, 6, q.f(1) * (1 + .06 * sin(8 * q.t)), 6)


def h_alerta(q):
    d = q.d
    perto(d, lambda: quarto_gwen(q, 0), 640)
    escuro(d, .2)
    b = q.f(1)
    d.caixa(-100, PISO - 20, 1500, 300, "#5f8f9a", 40, TINTA, 6)
    for n in range(9):
        d.oval(60 + 150 * n, PISO + 26 + 18 * (n % 2), 10, 10, "#dfe6ee")
    q.g("homer", 640, PISO + 34, .86, "curioso" if b < .5 else "bravo", olhar=11 * q.f(0, .5), giro=5 * q.f(0, .5), sombra=False)
    texto(d, 960, 230, "CEGO", 84, OURO, 400, 6, q.f(1, 1.5), 5)


def h_filhote(q):
    d = q.d

    def rua():
        ceu(d)
        casas(d, KANSAS, True, 2)
        chao(d, "#5a6474")
        caixa_papelao(d, 820, PISO + 6, 220, 96)
        caixa_papelao(d, 820, PISO + 6, 220, 96, True)
        q.g("homer", 600, PISO + 14, .24, "triste" if q.t % 9 > 99 else "preocupado", olhar=8 * sin(1.5 * q.t))

    def clinica():
        hospital(d, q.t)
        n = q.f(2, 1.6)
        q.h("vet", 640, PISO - 16, AD, "preocupado" if q.f(2) < .5 else "feliz", olhar=-6, maos=(("ang", 30, -40), None))
        mesa(d, 560, PISO + 6, 440, 140, "#8fb4ba")
        q.g("homer", 500, PISO - 138, .22, "preocupado" if q.f(2) < .5 else "feliz", sombra=False)
        texto(d, 420, 180, "?", 120, OURO, 200, 6, n, 6 * sin(2 * q.t))
    troca(q, q.f(1, -.1, .4), rua, clinica)


def h_adota(q):
    d = q.d
    hospital(d, q.t)
    f = q.f(1, .1, .5)
    q.h("vet", 880, PISO, AD, "feliz", olhar=-10)
    if f < .5:
        x, a, p = q.anda(200, 520, 0, 1.5)
        q.h("gwen", x, PISO, 1.12, "curioso" if q.t < 1.3 else "feliz", olhar=12, andou=a, forca=p)
        q.g("homer", 690, PISO + 14, .22, "feliz", olhar=-9, frente=-1)
    else:
        segura(q, "gwen", 520, PISO, 1.12, "homer", .215)
        coracoes(d, q.t, ((420, 230), (620, 230), (520, 150)))


def h_estante(q):
    """Do chão ao sofá, do sofá ao alto da estante. O Homer tem sempre a mesma medida."""
    d = q.d
    sala(d, "gwen")
    janela(d, 100, 80, 190, 180, t=q.t)
    x0, topo = 900, 262
    d.oval(x0 + 135, 548, 150, 12, "#2a1c1440")
    for j in (0, 1):
        d.caixa(x0 + 8 + 228 * j, 530, 26, 18, "#7c4a34", 3, TINTA, 4)
    d.caixa(x0, topo, 270, 276, "#a5663f", 6, TINTA, 5)
    for j in range(3):
        y = topo + 12 + 88 * j
        d.caixa(x0 + 14, y, 242, 76, "#7c4a34", 3, TINTA, 3)
        for n in range(8):
            h = 46 + 7 * ((3 * n + j) % 4)
            d.caixa(x0 + 20 + 27 * n, y + 76 - h, 25, h, ("#57759b", "#cd6345", "#4d8078", OURO, "#7c6aa5")[(n + 2 * j) % 5], 3, TINTA, 2.5)
    sofa(d, 560, PISO - 10, 440, "#c97e63")
    s1, s2 = q.f(1, .2, .7), q.f(1, 1.4, .8)
    x = 200 + 360 * s1 + 475 * s2
    y = PISO + 14 - 118 * s1 - (PISO + 14 - 118 - topo - 6) * s2 - 130 * sin(pi * s1) - 110 * sin(pi * s2)
    q.g("homer", x, y, GA, "curioso" if s1 <= 0 else "feliz", olhar=10 if s2 < 1 else -8, giro=-6 * sin(2 * pi * s1) - 6 * sin(2 * pi * s2), sombra=s1 <= 0)
    if s1 <= 0:
        for lado in (-1, 1):
            ondas(d, 200 + 80 * lado, 430, q.t, lado, .8)
    if q.f(2) > .5:
        coracoes(d, q.t, ((940, 90), (1130, 90)))


def h_dorme(q):
    d = q.d
    quarto_gwen(q, 0)
    a = q.f(0, 1.2, .5)
    dormindo(q, "gwen", "curioso", XC, a, "#5f8f9a")
    q.g("homer", 770, PISO - 244, GA, "bravo", olhar=12, sombra=False, giro=3 * sin(9 * q.t) * q.f(1))
    ondas(d, 850, PISO - 330, q.t, 1, .9, forca=q.f(0, .3))
    texto(d, 960, 180, "GRRR", 74, OURO, 300, 6, q.f(1, .5) * (1 + .04 * sin(16 * q.t)), 6)
    texto(d, 390, 140, "?", 110, PAPEL, 200, 6, q.f(2), 6 * sin(2 * q.t))


def h_vulto(q):
    d = q.d
    luz = q.f(0, .5, .15)
    quarto_gwen(q, luz)
    dormindo(q, "gwen", "assustado" if q.f(1) > .3 else "curioso", XC, 1, "#5f8f9a")
    f = q.f(1, 0, .3)
    if luz > .5:
        ladrao(q, 1110, "assustado" if q.f(0, .5) < 1 else "curioso", olhar=-12, maos=(None, None))
    else:
        with silhueta(d):
            ladrao(q, 1110, olhar=-12, maos=(None, None))
    q.g("homer", 770, PISO - 244, GA, "bravo", olhar=12, sombra=False)
    texto(d, 960, 150, "!", 150, OURO, 200, 6, f, 8)


def gwen_sentada(q, emo, fone):
    """Sentada na cama, com a coberta até a cintura."""
    d = q.d
    cama(d, XC, YC, 1.3)
    b = ("ang", 30, 168) if fone else ("ang", 0, 0)
    q.h("gwen", XC - 150, YC - 146, 1.0, emo, olhar=11, maos=(("ang", 0, 0), b), sombra=False)
    if fone:
        mx, my = q.dr.atores["gwen"].juntas(1, 30, 168)[2]
        d.caixa(XC - 150 + mx - 230 - 12, YC - 146 + my - 400 - 44, 24, 58, "#2f3546", 7, TINTA, 3)
        d.oval(XC - 150 + mx - 230, YC - 146 + my - 400 + 4, 18, 15, q.dr.atores["gwen"].a.cor, TINTA, 3)
    coberta_baixa(d, XC, YC, 1.3, "#5f8f9a")


def h_telefone(q):
    d = q.d
    quarto_gwen(q, 1)
    gwen_sentada(q, "assustado", True)
    f, e = q.f(1), q.f(2)
    ladrao(q, 1110, "bravo", olhar=-12, maos=(None, None))
    q.g("homer", 770, PISO - 244, GA, "bravo", olhar=12, sombra=False, giro=-6 * e)
    fala_balao(d, 1010, 120, "Não faz isso!", f * (1 - e), 1, 44)
    texto(d, 770, 160, "!", 130, OURO, 200, 6, e, 6)


def h_ouve(q):
    d = q.d
    perto(d, lambda: quarto_gwen(q, 1), 640)
    d.caixa(-100, PISO - 20, 1500, 300, "#5f8f9a", 40, TINTA, 6)
    for n in range(9):
        d.oval(60 + 150 * n, PISO + 26 + 18 * (n % 2), 10, 10, "#dfe6ee")
    q.g("homer", 560, PISO + 34, .86, "bravo", olhar=13, giro=6, sombra=False)
    for n in range(4):  # a voz chega até a orelha
        f = (q.t * .7 + n / 4) % 1
        r = 60 + 330 * f
        d.arco(1230, 300, r, r, 150, 210, 11 * sin(pi * f) + .1, OURO)


def h_ataca(q):
    d = q.d
    quarto_gwen(q, 1)
    gwen_sentada(q, "assustado", True)
    t0 = q.falas[1] + .1 if len(q.falas) > 1 else 1.5
    p, c = ease((q.t - t0) / .5), ease((q.t - t0 - .95) / .4)
    ladrao(q, 1105 + 8 * ease((q.t - t0 - .45) / .3), "bravo" if p < .8 else "assustado", olhar=-12, giro=9 * ease((q.t - t0 - .4) / .3), maos=(None, None) if p < .8 else (("ang", 46, 166),) * 2)
    agacha = pulso(q.t, t0 - .12, .2)
    x, y = 770 + 300 * p - 60 * c, PISO - 244 - 110 * sin(pi * p) + 34 * p + (244 - 34 + 14) * c
    q.g("homer", x, y, GA, "bravo", alvo=(x + 66, y - 120), f=ease((q.t - t0) / .25) * (1 - c), olhar=12, giro=-12 * sin(pi * p), dobra=.12 * agacha, sombra=c >= 1)
    estrelas(d, 1110, PISO - 220, q.t - t0 - .45, 120)
    if p < .05:
        ondas(d, 1040, PISO - 250, q.t, -1, 1.0, forca=1 - q.f(1))


def h_foge(q):
    d = q.d
    desl = 430 * q.t
    corredor(q, "gwen", desl, False)
    q.h("ladrao", 900, PISO + 4 - 9 * abs(sin(desl / 40)), 1.14, "assustado", andou=desl, forca=1, olhar=-9, giro=7, maos=(("ang", 46, 166),) * 2)
    corre(q, "homer", 470, desl, GA, "bravo")
    texto(d, 470, 330, "?", 110, OURO, 200, 6, q.f(1, .5), 6 * sin(2 * q.t))


def h_fim(q):
    d = q.d
    raios(d, 640, 420, "#5a4f96", "#675ca6", q.t)
    f = q.f(1, 0, .5)
    with plano(d, 420, 340 + 6 * sin(1.5 * q.t), 1.0, giro=-4):  # o livro
        d.caixa(-196, -238, 410, 500, "#e9e0cc", 10, TINTA, 6)
        d.caixa(-206, -250, 404, 500, "#c0524a", 12, TINTA, 6)
        d.caixa(-206, -250, 34, 500, "#9a3d38", 8, TINTA, 4)
        d.oval(14, 40, 152, 152, "#f0d8a0", TINTA, 5)
        d.texto(14, -176, "HOMER", 66, PAPEL, 330, 5)
        d.c.save()
        d.c.clipPath(sk.Path().addOval(sk.Rect.MakeLTRB(-136, -110, 164, 190)), sk.ClipOp.kIntersect, True)
        q.g("homer", 14, 196, .52, "feliz", sombra=False)
        d.c.restore()
    q.h("gwen", 900, PISO + 6, 1.24, "feliz", olhar=-9, acao="acenar" if f > .5 else "parar")
    if f > .02:
        texto(d, 900, 110, "16 ANOS", 72, OURO, 400, 6, q.f(1, .4))
        coracoes(d, q.t, ((160, 340), (690, 330), (1120, 330), (700, 180)))


# 2. Smudge ------------------------------------------------------------------------------------
CARRO = 1010


def carro(d, x, y, cor="#4f8a9a", dentro=None):
    """Carro parado. Por baixo se vê a rua, com a sombra no chão. ``dentro`` desenha quem está embaixo dele."""
    d.oval(x, y + 2, 318, 17, "#2a1c1470")
    for j in (-1, 1):  # rodas do outro lado, só a parte de baixo aparece
        d.oval(x + j * 204 + 26, y - 40, 34, 36, "#3a3038")
    if dentro:
        dentro()
    y += 20
    d.pol([(x - 176, y - 214), (x - 116, y - 318), (x + 122, y - 318), (x + 196, y - 214)], cor, TINTA, 6)
    for a, b in (((x - 146, y - 218), (x - 102, y - 298)), ((x + 14, y - 218), (x + 14, y - 298))):
        w = 142 if a[0] > x else 100
        d.pol([a, b, (b[0] + w - (44 if a[0] > x else 0), b[1]), (a[0] + w, a[1])] if a[0] > x else [a, b, (x, b[1]), (x, a[1])], "#bfe3ea", TINTA, 4)
    d.caixa(x - 310, y - 222, 620, 126, cor, 40, TINTA, 6)
    d.linha([(x - 296, y - 142), (x + 296, y - 142)], escurecer(cor, .75), 6)
    d.linha([(x + 6, y - 214), (x + 6, y - 104)], escurecer(cor, .75), 4)
    d.caixa(x - 40, y - 184, 32, 9, PAPEL, 4, TINTA, 2)
    d.oval(x - 294, y - 178, 16, 20, OURO, TINTA)
    d.caixa(x + 288, y - 196, 20, 34, VERMELHO, 6, TINTA, 3)
    y -= 20
    for j in (-1, 1):
        d.c.save()  # vão da roda na lataria
        d.c.clipRect(sk.Rect.MakeLTRB(x - 306, y - 190, x + 306, y - 77))
        d.oval(x + j * 204, y - 42, 54, 54, "#241d26")
        d.c.restore()
        d.oval(x + j * 204, y - 42, 42, 42, TINTA)
        d.oval(x + j * 204, y - 42, 22, 22, "#c9d0d8")
        d.oval(x + j * 204, y - 42, 7, 7, "#8a949e")


def rua_ingl(d, t):
    ceu(d, False)
    for j in range(3):  # casas geminadas de tijolo
        x = -60 + 460 * j
        d.caixa(x, 130, 452, 376, "#b5694e", 0, TINTA, 5)
        for n in range(16):
            d.caixa(x + 12 + (n * 97) % 400, 150 + 34 * ((n * 3) % 10), 40, 14, "#a55c43", 3)
        d.pol([(x - 20, 132), (x + 472, 132), (x + 420, 40), (x + 32, 40)], "#6a5a62", TINTA, 5)
        d.caixa(x + 250, 262, 116, 242, ("#3f6f96", "#4d7a58", "#a5483f")[j], 6, TINTA, 5)
        d.caixa(x + 272, 286, 72, 66, "#bfe3ea", 5, TINTA, 3)
        d.oval(x + 348, 392, 8, 8, OURO, TINTA, 3)
        for y in (170, 316):
            d.caixa(x + 60, y, 130, 100, PAPEL, 5, TINTA)
            d.caixa(x + 70, y + 10, 110, 80, "#bfe3ea", 3, TINTA, 3)
            d.linha([(x + 125, y + 10), (x + 125, y + 90)], PAPEL, 7, True)
    d.caixa(-160, RODAPE - 20, 1600, 420, "#8fae6a", 0, TINTA)
    d.caixa(-160, 560, 1600, 400, "#b9b2a6", 0, TINTA)
    for n in range(9):
        d.linha([(60 + 160 * n - 40, 562), (60 + 160 * n * 1.02 - 90, 760)], "#a29b90", 3, True)


def bola(d, x, y, r=26, giro=0.0):
    with plano(d, x, y, giro=giro):
        d.oval(0, 0, r, r, PAPEL, TINTA)
        for n in range(5):
            a = n * 1.257
            d.oval(.62 * r * cos(a), .62 * r * sin(a), .2 * r, .2 * r, TINTA)
        d.oval(0, 0, .26 * r, .26 * r, TINTA)


def debaixo(q, acorda=0.0):
    return lambda: gatinho_dormindo(q, "smudge", CARRO - 6, PISO + 4, .3, acorda)


def b_casa(q):
    d = q.d
    sala(d, "ethan")
    janela(d, 110, 90, 200, 190, t=q.t)
    quadro_parede(d, 1130, 190, "#5f8a6a")
    sofa(d, 640, PISO - 20, 560, "#7c8ab0")
    q.g("smudge", 640, PISO + 14, GA, "feliz", acao="dormir" if q.f(1) < .3 else "parar")
    f, g = q.f(1, 0, .8), q.f(2, 0, .8)
    if f > .01:
        q.h("ethan", -120 + 530 * f, PISO + 8, CR, "feliz", olhar=11, andou=530 * f, forca=min(1, 3 * sin(pi * f)))
    if g > .01:
        q.h("irmaozinho", 1400 - 520 * g, PISO + 8, .64, "feliz", olhar=-11, andou=520 * g, forca=min(1, 3 * sin(pi * g)))
    if f > .9:
        coracoes(d, q.t, ((640, 380), (560, 340)))


def b_jardim(q):
    d = q.d
    rua_ingl(d, q.t)
    carro(d, CARRO, PISO, dentro=debaixo(q))
    u = .5 - .5 * cos(2 * pi * q.t / 2.4)
    chuta = lambda c: pulso(q.t % 2.4, c, .2)
    q.h("ethan", 170, PISO + 10, CR, "feliz", olhar=11, giro=4 * chuta(0))
    q.h("irmaozinho", 560, PISO + 10, .64, "feliz", olhar=-11, giro=-4 * chuta(1.2))
    bola(d, 250 + 235 * u, PISO + 6 - 46 * abs(sin(2 * pi * q.t / 2.4)), giro=240 * u)
    if q.f(1) > .3:
        for n in range(3):
            f = (q.t * .45 + n / 3) % 1
            d.texto(940 - 34 * f, PISO - 40 - 34 * f, "z", 20 + 14 * f, PAPEL, 90)


VX = (112, 238, 372)  # os três meninos maiores


def b_chegam(q):
    d = q.d
    rua_ingl(d, q.t)
    carro(d, CARRO, PISO, dentro=debaixo(q))
    f = ease((q.t - .1) / 1.5)
    for n, a in enumerate(("v3", "v2", "v1")):
        q.h(a, VX[n] - 520 * (1 - f), PISO + (2, -4, 8)[n], (.94, .92, 1.0)[n], "curioso" if f < 1 else "bravo", olhar=11, andou=520 * f, forca=min(1, 3 * sin(pi * f)))
    quieto = q.f(2)
    q.h("ethan", 580, PISO + 10, CR, "preocupado", olhar=-11 + 22 * quieto, maos=ABRACO)
    bola(d, 580, PISO + 10 - 92 * CR)
    for j in (-1, 1):
        d.oval(580 + j * 38 * CR, PISO + 10 - 100 * CR, 15, 14, q.dr.atores["ethan"].a.cor, TINTA, 3)
    q.h("irmaozinho", 735, PISO + 4, .64, "preocupado", olhar=-11, maos=(None, None))
    b = q.f(1) * (1 - quieto)
    fala_balao(d, 366, 130, "Ei, Ethan!", b, -1, 38)


def b_empurra(q):
    d = q.d
    rua_ingl(d, q.t)
    carro(d, CARRO, PISO, dentro=debaixo(q, q.f(0, 2.2)))
    t0 = q.falas[0] + 1.35
    p, cai = ease((q.t - .1) / 1.0), ease((q.t - t0) / .4)
    empurra = pulso(q.t, t0, .35)
    q.h("v3", VX[0], PISO + 2, .94, "bravo", olhar=11)
    q.h("v2", VX[1], PISO - 4, .92, "bravo", olhar=11)
    q.h("irmaozinho", 780, PISO + 4, .64, "assustado", olhar=-11)
    if cai < .5:
        q.h("ethan", 580 + 20 * cai, PISO + 10, CR, "preocupado", olhar=-9, giro=24 * cai, maos=(None, None))
    else:
        no_chao(q, "ethan", 640, CR, "assustado", olhar=-9)
    x = VX[2] + 62 * p
    lx, ly = 230 + 62 / 1.0 + 46 * empurra, 400 - 150
    q.h("v1", x, PISO + 8, 1.0, "bravo", olhar=11, andou=62 * p, forca=min(1, 3 * sin(pi * p)), giro=5 * empurra, maos=(None, ((lx, ly), empurra)))
    estrelas(d, 530, PISO - 140, q.t - t0, 60)
    rola = max(0, q.t - t0)
    bola(d, 700 + 190 * ease(rola / 1.4), PISO + 26, giro=300 * ease(rola / 1.4))


def b_carro(q):
    d = q.d
    d.caixa(-160, -120, 1600, 960, "#161b28")
    d.caixa(-160, PISO - 40, 1600, 400, "#8d877d", 0, TINTA)
    a = q.f(1, 0, .4)
    for x in (120, 1160):
        d.oval(x, PISO - 6, 170, 20, "#2a1c1460")
    q.g("smudge", 640, PISO + 34, .6, "curioso" if a < .5 else "bravo", olhar=-11, giro=-4 * a)
    cor = "#4f8a9a"
    d.caixa(-200, -140, 1700, 420, cor, 20, TINTA, 8)
    d.linha([(-160, 120), (1440, 120)], escurecer(cor, .75), 10)
    d.caixa(-200, 248, 1700, 32, escurecer(cor, .62), 6, TINTA, 5)
    d.linha([(640, -140), (640, 246)], escurecer(cor, .75), 7)
    d.caixa(500, 34, 92, 24, PAPEL, 10, TINTA, 4)
    for x in (120, 1160):
        d.c.save()
        d.c.clipRect(sk.Rect.MakeLTRB(-160, 0, 1440, 283))
        d.oval(x, 432, 194, 194, "#241d26", TINTA, 6)
        d.c.restore()
        d.oval(x, 432, 160, 160, TINTA)
        d.oval(x, 432, 138, 138, None, "#4a4048", 6)
        d.oval(x, 432, 86, 86, "#c9d0d8", "#8a949e", 6)
        for n in range(5):
            d.oval(x + 50 * cos(n * 1.257), 432 + 50 * sin(n * 1.257), 13, 13, "#8a949e")
        d.oval(x, 432, 20, 20, "#8a949e")
    texto(d, 800, 330, "!", 120, OURO, 200, 6, a, 8)


def b_salta(q):
    """O Smudge sai de baixo do carro, passa por cima do Ethan e bate com as patas no peito do menino maior."""
    d = q.d
    rua_ingl(d, q.t)
    t0 = q.falas[0] + .5
    sai, t1 = ease((q.t - t0) / .7), (q.falas[1] if len(q.falas) > 1 else 3) + .1
    p, c = ease((q.t - t1) / .55), ease((q.t - t1 - .9) / .4)
    carro(d, CARRO, PISO, dentro=debaixo(q, 1) if sai <= 0 else None)
    susto = q.t > t1 + .4
    q.h("v3", VX[0], PISO + 2, .94, "bravo" if not susto else "assustado", olhar=11)
    q.h("v2", VX[1], PISO - 4, .92, "bravo" if not susto else "assustado", olhar=11)
    tomba = ease((q.t - t1 - .42) / .3)
    q.h("v1", 434 - 40 * tomba, PISO + 8, 1.0, "bravo" if not susto else "assustado", olhar=11, giro=-10 * tomba)
    no_chao(q, "ethan", 640, CR, "assustado" if not susto else "curioso", olhar=-9)
    q.h("irmaozinho", 780, PISO + 4, .64, "assustado" if not susto else "curioso", olhar=-11)
    if sai > 0:
        cresce = .3 + (GA - .3) * sai  # ele vem para a frente ao sair de baixo do carro
        x = 970 - 90 * sai - 396 * p + 26 * c
        y = PISO + 12 - 24 * sin(pi * sai) - 120 * p - 130 * sin(pi * p) + 126 * c
        q.g("smudge", x, y, cresce, "bravo", frente=-1, olhar=-12, giro=9 * sin(pi * p), alvo=(x - 60, y - 110), f=ease((q.t - t1) / .25) * (1 - c), andou=90 * sai, forca=min(1, 3 * sin(pi * sai)), sombra=p <= 0 or c >= 1)
    estrelas(d, 440, PISO - 190, q.t - t1 - .45, 110)


def b_foge(q):
    d = q.d
    rua_ingl(d, q.t)
    carro(d, CARRO, PISO)
    a, b = q.t * 330, max(0, q.t - (q.falas[1] if len(q.falas) > 1 else 3)) * 330
    for n, (at, x, k, e) in enumerate((("v3", VX[0], .94, b), ("v2", VX[1], .92, b), ("v1", 412, 1.0, a))):
        if x - e > -200:
            q.h(at, x - e, PISO + (2, -4, 8)[n], k, "triste" if at == "v1" else "assustado", frente=-1 if e > 0 else 1, olhar=-10 if e > 0 else 11, andou=e, forca=1 if e > 0 else 0)
    q.h("ethan", 640, PISO + 10, CR, "curioso" if q.f(0, 1.8) < .5 else "feliz", olhar=-10)
    q.h("irmaozinho", 780, PISO + 4, .64, "feliz", olhar=-10)
    q.g("smudge", 510, PISO + 14, GA, "bravo", frente=-1, olhar=-12)


def b_mae(q):
    d = q.d
    f = q.f(1, 0, .5)

    def frente():
        rua_ingl(d, q.t)
        x, a, p = q.anda(720, 640, 0, .9)
        q.h("mae_e", x, PISO, AD, "assustado", olhar=-11, andou=a, forca=p)
        q.h("ethan", 300, PISO + 10, CR, "feliz", olhar=9)
        q.g("smudge", 440, PISO + 14, GA, "feliz", olhar=10)
        texto(d, 820, 170, "!", 130, OURO, 200, 6, q.f(0, .4), 8)

    def seguranca():
        raios(d, 640, 420, "#33506e", "#3d5d7e", q.t)
        o = q.dr.atores["smudge"]
        o.escuros = True
        q.g("smudge", 640, PISO + 20, .94, "bravo", olhar=7 * sin(1.4 * q.t))
        o.escuros = False
        d.caixa(520, PISO - 30, 240, 54, TINTA, 12, PAPEL, 4)
        d.texto(640, PISO - 3, "SEGURANÇA", 36, PAPEL, 230)
    troca(q, f, frente, seguranca)


def b_porta(q):
    d = q.d
    sala(d, "ethan", True)
    d.caixa(520, 84, 270, 422, PAPEL, 6, TINTA, 5)
    d.caixa(540, 104, 230, 402, "#7a9cc0", 4, TINTA, 4)
    d.caixa(566, 150, 178, 66, PAPEL, 12, TINTA)
    d.texto(655, 183, "ETHAN", 42, "#3f6fb5", 160)
    d.oval(748, 330, 11, 11, OURO, TINTA, 3)
    quadro_parede(d, 340, 210, "#5f8a6a", 1.2)
    quadro_parede(d, 980, 210, "#c97e63", 1.2)
    d.oval(655, PISO + 10, 190, 30, "#c0524a", TINTA)
    a = q.f(1, .3, .4)
    gatinho_dormindo(q, "smudge", 655, PISO + 6, .5, a)
    if a < .1:
        zzz(q, 720, 470)


def b_fim(q):
    d = q.d

    def palco():
        palco_premio(d, q.t)
        confete(d, q.t)
        capa_heroi(d, 520, PISO + 12, .86, q.t)
        q.g("smudge", 520, PISO + 14, .86, "feliz", olhar=8)
        trofeu(d, 880, PISO + 4, 1.6, 3 * sin(2.4 * q.t))
        texto(d, 640, 120, "GATO HERÓI", 80, OURO, 800, 6, q.f(0, .8))

    def irmaos():
        raios(d, 640, 420, "#4f8a6a", "#5b9977", q.t)
        q.h("ethan", 500, PISO + 10, 1.16, "feliz", olhar=10)
        q.h("irmaozinho", 960, PISO + 10, .92, "feliz", olhar=-10, acao="acenar")
        q.g("smudge", 735, PISO + 16, .5, "feliz")
        coracoes(d, q.t, ((735, 300), (630, 250), (850, 280)))
    troca(q, q.f(1, 0, .4), palco, irmaos)


# 3. Pwditat -----------------------------------------------------------------------------------
CESTO = (330, PISO + 12)


def sala_gales(q, noite=False):
    sala(q.d, "gales", noite)
    janela(q.d, 90, 90, 190, 180, noite, q.t)
    quadro_parede(q.d, 520, 180, "#7a8f5f")


def terfel_no_cesto(q, emo, x=CESTO[0], **kw):
    no_cesto(q, "terfel", x, CESTO[1], .92, CAO, emo, **kw)


def t_cesto(q):
    d = q.d
    sala_gales(q)
    no_cesto(q, "terfel", 640, PISO + 14, 1.5, 1.26, "curioso", olhar=7 * sin(1.1 * q.t))
    texto(d, 1000, 200, "8 ANOS", 66, PAPEL, 300, 5, q.f(1, .4) * (1 - q.f(2)))
    f = q.f(2, .2)
    if f > .02:  # como ele enxerga: tudo embaçado
        d.oval(1010, 250, 160 * f, 130 * f, PAPEL, TINTA, 6)
        d.oval(1010, 250, 140 * f, 112 * f, "#b7c6d0")
        for n in range(4):
            d.oval(960 + 34 * n, 230 + 24 * (n % 2), 34 * f, 26 * f, ("#a9bac5", "#c5d2da")[n % 2])


def t_bate(q):
    d = q.d
    sala_gales(q)
    mesa(d, 720, PISO - 6, 300, 170)
    d.caixa(690, PISO - 226, 50, 50, "#d9695f", 8, TINTA)
    cadeira_simples(d, 1080, PISO - 4)
    t1, t2 = q.falas[0] + 1.6, (q.falas[1] if len(q.falas) > 1 else 4) + 1.3
    p, volta, r = ease(q.t / t1), ease((q.t - t1 - .1) / .5), ease((q.t - t1 - .9) / max(.4, t2 - t1 - .9))
    x = 160 + 340 * p - 50 * volta + 470 * r
    anda_ = 340 * p + 470 * r
    treme = 6 * sin(40 * q.t) * (pulso(q.t, t1, .2) + pulso(q.t, t2, .2))
    q.g("terfel", x + treme, PISO + 22, CAO, "preocupado", olhar=9, andou=anda_, forca=1 if q.t < t1 or q.t > t1 + .9 and r < 1 else 0)
    for a, xx in ((t1, 575), (t2, 1000)):
        estrelas(d, xx, PISO - 130, q.t - a, 80)
        texto(d, xx, 270, "TUM!", 66, OURO, 260, 6, pulso(q.t, a + .3, .35), -6)


def t_triste(q):
    d = q.d
    sala_gales(q)
    relogio(d, 860, 190, 84, 9 + 9 * q.u, 0)
    terfel_no_cesto(q, "triste" if q.t % 7 > 9 else "preocupado", 420, acao="dormir" if q.f(1, .8) > .5 else "parar", olhar=-4)
    d.caixa(690, PISO - 6, 70, 24, "#7a9cc0", 8, TINTA)  # pote de água parado
    d.oval(850, PISO + 16, 22, 21, VERMELHO, TINTA)  # bolinha que ele não procura mais


def t_chega(q):
    d = q.d
    sala_gales(q)
    a = q.f(0, .1, .6)
    porta_aberta(d, 860, a)
    e = q.f(1, .5, 1.2)
    q.h("judy", 1090, PISO, 1.12, "curioso" if e < .3 else "feliz", olhar=-11)
    if a > .4:
        x = 830 - 250 * e
        q.g("pwditat", x, RODAPE + 12 + (PISO - RODAPE + 4) * e, .28 + (GA - .28) * e, "curioso", frente=-1, olhar=-10, andou=250 * e, forca=min(1, 3 * sin(pi * e)))
    terfel_no_cesto(q, "curioso", olhar=6 * q.f(0))


def t_encontro(q):
    d = q.d
    sala_gales(q)
    porta_aberta(d, 860, 1)
    q.h("judy", 1090, PISO, 1.12, "curioso" if q.f(3) < .5 else "feliz", olhar=-11)
    p = q.f(2, .1, 1.3)
    x = 580 - 86 * p
    terfel_no_cesto(q, "curioso" if q.f(3) < .5 else "feliz", olhar=9 * q.f(0))
    q.g("pwditat", x, PISO + 16, GA, "curioso" if q.f(3) < .5 else "feliz", frente=-1, olhar=-11, andou=86 * p, forca=min(1, 3 * sin(pi * p)))
    texto(d, 470, 200, "?", 140, OURO, 200, 6, q.f(1) * (1 - q.f(2)), 6 * sin(2 * q.t))
    if q.f(3, .5) > .5:
        coracoes(d, q.t, ((420, 330), (500, 330)))


def t_guia(q):
    d = q.d

    def tira():
        sala_gales(q)
        porta_aberta(d, 860, 1)
        toca = max(pulso(q.t, q.falas[0] + a, .3) for a in (.5, 1.2, 1.9))
        s = q.f(0, 1.5, .8)
        cesto(d, *CESTO, .92)
        dentro = s < .5
        x, y = CESTO[0] + 150 * s, CESTO[1] - 32 + 30 * s - 50 * sin(pi * s)
        if dentro:
            q.g("terfel", x, y, CAO, "curioso", olhar=9, sombra=False)
        cesto(d, *CESTO, .92, True)
        if not dentro:
            q.g("terfel", x, y, CAO, "feliz", olhar=9)
        q.g("pwditat", 494 + 130 * s, PISO + 16, GA, "feliz", frente=-1, olhar=-11, alvo=(430 + 130 * s, PISO - 86), f=toca, andou=130 * s, forca=min(1, 3 * sin(pi * s)))

    def leva():
        desl = 150 * max(0, q.t - q.falas[1] + .4)
        corredor(q, "gales", desl, False)
        q.g("terfel", 520, PISO + 14, CAO, "feliz", olhar=9, andou=desl, forca=.8)
        toca = .5 + .5 * sin(3.2 * q.t)
        q.g("pwditat", 690, PISO + 18, GA, "feliz", frente=-1, olhar=-10, andou=desl, forca=.8, alvo=(622, PISO - 80), f=toca)
        for n in range(4):  # rastro de patinhas
            d.pata(150 + (n * 90 - desl) % 360, PISO + 34 - 14 * (n % 2), .5, "#ffffff90")
    troca(q, q.f(1, -.1, .4) if len(q.falas) > 1 else 0, tira, leva)


def t_jardim(q):
    d = q.d
    jardim(d, q.t)
    arvore(d, 130, 520, 1.1)
    arvore(d, 1160, 510, .95, "#6aa35f")
    flores(d, (260, 330, 940, 1010, 1080), 560, "#e58fb0")
    x = 380 + 200 * ease(q.t / (q.dur * .55))
    f = 1 if x < 575 else 0
    q.g("terfel", x, PISO + 14, CAO, "feliz", olhar=8, andou=x, forca=.8 * f)
    q.g("pwditat", x + 160, PISO + 20, GA, "feliz", frente=-1, olhar=-9, andou=x, forca=.8 * f, alvo=(x + 100, PISO - 80), f=.5 + .5 * sin(3 * q.t) * f)
    borboleta = (900 + 90 * sin(.9 * q.t), 300 + 50 * sin(1.7 * q.t))
    for j in (-1, 1):
        d.oval(borboleta[0] + 15 * j * abs(sin(9 * q.t)), borboleta[1], 15, 20, OURO, TINTA, 3)
    d.linha([(borboleta[0], borboleta[1] - 16), (borboleta[0], borboleta[1] + 16)], TINTA, 5)
    texto(d, 640, 170, "GATA-GUIA!", 92, PAPEL, 800, 7, q.f(3, .2), -3)


def t_dorme(q):
    d = q.d
    sala_gales(q, True)
    cesto(d, 640, PISO + 14, 1.5)
    q.g("terfel", 560, PISO - 38, CAO, "feliz", acao="dormir", sombra=False)
    q.g("pwditat", 726, PISO - 34, GA, "feliz", acao="dormir", sombra=False)
    cesto(d, 640, PISO + 14, 1.5, True)
    zzz(q, 700, 330)
    coracoes(d, q.t, ((520, 300), (640, 260)))


def t_fim(q):
    d = q.d
    raios(d, 640, 430, "#4d7f6a", "#598d77", q.t)
    q.g("terfel", 480, PISO + 14, 1.3, "feliz", olhar=6)
    q.g("pwditat", 800, PISO + 18, .72, "feliz", frente=-1, olhar=-8, alvo=(700, PISO - 130), f=q.f(1))
    if q.f(1) > .3:
        coracoes(d, q.t, ((640, 260), (560, 190), (760, 200)))


# 4. Billy -------------------------------------------------------------------------------------
def sala_sam(q, noite=False):
    sala(q.d, "sam", noite)
    janela(q.d, 960, 80, 190, 180, noite, q.t)
    quadro_parede(q.d, 130, 180, "#6d7fa8")


def y_sofa(q):
    d = q.d
    sala_sam(q)
    sofa(d, 420, PISO - 14, 500, "#8a9a6a")
    sentado(q, "sam", 420, PISO + 4, 1.04, "feliz" if q.f(1) < .5 else "curioso", olhar=11)
    s = q.f(1, .1, .8)
    v = q.f(2, .1, 1.0)
    x = 620 + 130 * s + 230 * v
    tigela(d, 1080, PISO + 20, .8)
    q.g("billy", x, PISO + 14, GA, "bravo" if .1 < s < 1 else "feliz", frente=1 if s > 0 else -1, olhar=11 if s > 0 else -4, andou=130 * s + 230 * v, forca=min(1, 3 * sin(pi * s)) if s < 1 else min(1, 3 * sin(pi * v)))
    if v >= 1:
        coracoes(d, q.t, ((1080, 460), (1030, 430)))


def y_passeio(q):
    d = q.d

    def parque():
        jardim(d, q.t)
        desl = 90 * q.t
        for n in range(5):
            arvore(d, (120 + 330 * n - .7 * desl) % 1650 - 160, 510, .8 + .1 * (n % 3), ("#5f9a58", "#6aa35f")[n % 2])
        q.h("sam", 460, PISO, 1.12, "feliz", olhar=10, andou=desl, forca=.8, maos=(None, ("ang", 24, 50)))
        mx, my = q.dr.atores["sam"].juntas(1, 24, 50)[2]
        hx, hy = 460 + (mx - 230) * 1.12, PISO + (my - 400) * 1.12
        for a, x, k in (("cao1", 720, .62), ("cao2", 900, .5)):
            d.tracado(sk.Path().moveTo(hx, hy).quadTo((hx + x) / 2, hy + 90, x, PISO - 130 * k), VERMELHO, 6)
            q.g(a, x, PISO + 14, k, "feliz", olhar=8, andou=desl, forca=.8)
        d.oval(hx, hy, 20, 19, q.dr.atores["sam"].a.cor, TINTA, 3)

    def cama_():
        sala_sam(q, True)
        dormindo(q, "sam", x=XC, cor="#8a6a9a")
        zzz(q, 400, 260)
    troca(q, q.f(1, .6, .5), parque, cama_)


def cama_sam(q, rosto, acorda, bx=700, suor=False, **kw):
    sala_sam(q, True)
    dormindo(q, "sam", rosto, XC, acorda, "#8a6a9a")
    if suor:
        for n in range(5):
            g = (q.t * .6 + n / 5) % 1
            q.d.oval(XC - 330 + 34 * n, 300 - 20 * (n % 2) + 60 * g, 6 * sin(pi * g) + .1, 9 * sin(pi * g) + .1, "#7cc9ee", TINTA, 2)
    q.g("billy", bx, PISO - 266 + 20 * (bx > 720), GA, sombra=False, **kw)


def y_peito(q):
    d = q.d
    a = q.f(0, 1.6, .5)
    sala_sam(q, True)
    dormindo(q, "sam", "curioso", XC, a, "#8a6a9a")
    p = ease((q.t - q.falas[0] - .5) / .7)
    x, y = 1080 - 460 * p, PISO + 14 - 280 * p - 120 * sin(pi * p)
    q.g("billy", x, y, GA, "preocupado", frente=-1, olhar=-11, sombra=p <= 0, giro=4 * sin(5 * q.t) * (p >= 1))
    estrelas(d, 620, PISO - 260, q.t - q.falas[0] - 1.2, 80)


def y_mia(q):
    d = q.d
    m = q.mia("billy")
    cama_sam(q, "curioso", 1, 560, emo="preocupado", frente=-1, olhar=-12, giro=6 * m)
    ondas(d, 480, 300, q.t, -1, .9, forca=m)
    texto(d, 640, 130, "MIAU!", 92, PAPEL, 400, 6, (q.f(0, .5) if q.f(2) < .5 else 0) * (1 + .04 * sin(9 * q.t)), -5)


def y_percebe(q):
    d = q.d
    cama_sam(q, "preocupado", 1, 560, True, emo="preocupado", frente=-1, olhar=-12)
    texto(d, 760, 160, "?", 130, OURO, 200, 6, q.f(1), 6 * sin(2 * q.t))


def fachada_hospital(d, t):
    ceu(d)
    d.caixa(180, 60, 920, 446, "#dfe6ea", 4, TINTA, 5)
    for j in range(6):
        for i in range(2):
            if not (j in (2, 3) and i == 1):
                d.caixa(222 + 146 * j, 170 + 128 * i, 100, 84, OURO if (i + j) % 3 else "#93b8cc", 4, TINTA)
    d.caixa(560, 70, 160, 84, BRANCO, 8, TINTA)
    d.caixa(628, 80, 24, 64, VERMELHO, 3)
    d.caixa(608, 100, 64, 24, VERMELHO, 3)
    d.caixa(510, 296, 260, 210, "#bfe3ea", 4, TINTA, 5)
    d.linha([(640, 298), (640, 504)], TINTA, 5, True)
    d.pol([(480, 298), (800, 298), (770, 262), (510, 262)], "#5f9fa8", TINTA)
    chao(d, "#6a7484")


def y_mae(q):
    d = q.d

    def quarto():
        cama_sam(q, "preocupado", 1, 640, True, emo="preocupado", frente=-1, olhar=-10)
        x, a, p = q.anda(1340, 1080, 0, .9)
        q.h("mae_s", x, PISO + 4, 1.1, "assustado", olhar=-12, andou=a, forca=p)

    def rua():
        fachada_hospital(d, q.t)
        x, a, p = q.anda(150, 480, q.falas[0] + 1.3, q.dur + .4)
        q.h("sam", x, PISO, 1.12, "preocupado", olhar=9, andou=a, forca=p, maos=(None, ("ang", 20, -60)))
        q.h("mae_s", x + 215, PISO + 4, 1.1, "preocupado", olhar=-8, andou=a, forca=p, maos=(("ang", 40, 60), None))
    troca(q, q.f(0, 1.3, .4), quarto, rua)


def monitor(d, x, y, t):
    d.caixa(x - 92, y - 70, 184, 140, "#3a3f4d", 14, TINTA, 5)
    d.caixa(x - 78, y - 56, 156, 104, "#14302c", 6)
    pts = []
    for n in range(40):
        u = n / 39
        s = (u * 2 - t * .8) % 1
        pts.append((x - 74 + 148 * u, y - 4 - (44 * pulso(s, .5, .06) - 18 * pulso(s, .58, .05))))
    d.linha(pts, "#6fe0a0", 5)
    d.coracao(x + 56, y - 38, 10 + 3 * pulso((t * .8) % 1, .5, .3))


def y_hospital(q):
    d = q.d
    hospital(d, q.t)
    bom = q.f(1)
    monitor(d, 660, 330, q.t)
    d.linha([(660, 400), (660, 470)], "#8a98a2", 12)
    dormindo(q, "sam", "preocupado" if bom < .5 else "curioso", 460, 1, "#8cc3cc")
    q.h("medico", 1010, PISO, 1.16, "preocupado" if bom < .5 else "feliz", olhar=-11)
    if bom > .5:
        coracoes(d, q.t, ((420, 200), (520, 170)))


def y_volta(q):
    d = q.d
    sala_sam(q)
    sofa(d, 420, PISO - 14, 500, "#8a9a6a")
    x, a, p = q.anda(1400, 850, 0, 1.6)
    q.h("sam", x, PISO, 1.12, "feliz" if q.f(1, 1.4) < .5 else "curioso", olhar=-10, andou=a, forca=p)
    q.h("mae_s", x + 225, PISO + 4, 1.1, "feliz", olhar=-10, andou=a, forca=p)
    f = q.f(1, .2)  # o Billy vira o rosto
    q.g("billy", 420, PISO - 96, GA, "curioso" if f < .5 else "bravo", olhar=11 - 24 * f, sombra=False)
    texto(d, 420, 230, "...", 90, PAPEL, 200, 6, q.f(1, 1.2))


def y_fim(q):
    d = q.d
    sala_sam(q)
    f = q.f(1)
    relogio(d, 640, 150, 74, 5 + ease(q.t / q.dur), 0)
    q.h("sam", 300, PISO, 1.12, "feliz", olhar=10)
    q.g("billy", 650, PISO + 16, GA, "feliz" if f < .5 else "preocupado", olhar=8 * f, giro=5 * q.mia("billy"))
    tigela(d, 850, PISO + 22, .8)
    ondas(d, 740, 500, q.t, 1, 1.0, forca=q.mia("billy"))
    coracoes(d, q.t, ((850, 470), (910, 440)) if f > .5 else ((400, 200),))


# 5. Simon -------------------------------------------------------------------------------------
def mar(d, t, y=430, cor="#3f7a96"):
    d.caixa(-160, y, 1600, 600, cor, 0, TINTA)
    for j in range(5):
        for n in range(9):
            x = (n * 190 + 70 * j + 14 * t * (1 + j % 2)) % 1700 - 200
            d.arco(x, y + 40 + 52 * j, 44, 10, 200, 340, 5, "#7fb5cc")


def onda_grande(d, t, y, alt, larg, vel, cor, espuma="#d9ecf4", fase=0.0):
    """Uma faixa de mar agitado, com a crista clara. Devolve a função da altura da água."""
    agua = lambda x: y - alt * (sin(2 * pi * x / larg - vel * t + fase) + .3 * sin(4 * pi * x / larg - 1.6 * vel * t + 2 * fase))
    c = sk.Path().moveTo(-170, 900)
    crista = sk.Path()
    for n, x in enumerate(range(-170, 1460, 14)):
        c.lineTo(x, agua(x))
        crista.lineTo(x, agua(x) + 9) if n else crista.moveTo(x, agua(x) + 9)
    c.lineTo(1450, 900).close()
    d.c.drawPath(c, tinta(cor))
    d.tracado(crista, espuma, 9)
    d.c.drawPath(c, tinta(TINTA, 5))
    return agua


def jorro(d, x, y, s, k=1.0):
    """Pequena explosão de água: a espuma abre e as gotas sobem e caem. ``s`` vai de 0 a 1."""
    if not 0 < s < 1:
        return
    a, some = ease(s / .3), 1 - ease((s - .6) / .4)
    for n in range(9):  # gotas
        g = -pi * (n + 1) / 10
        r = (70 + 26 * (n % 3)) * k * s ** .7
        tam = (5 + 3 * (n % 3)) * k * some
        if tam > 2.4:
            d.oval(x + r * cos(g), y + 1.5 * r * sin(g) + 120 * k * s * s, tam, 1.25 * tam, "#e6f4fa", TINTA, 2.5)
    for dx, r in ((-30, 19), (0, 28), (30, 19), (-14, 23), (15, 23)):  # espuma arredondada
        if r * a * some > 6:
            d.oval(x + dx * k * a, y - 10 * k * a, r * k * a * some, r * k * a * some, "#f4fafc", "#9cc6d8", 3)


def navio(d, x, y, k, t, noite=False, giro=0.0):
    """Navio de perfil, com a proa à direita."""
    c = lambda s: escurecer(s, .7) if noite else s
    with plano(d, x, y + 4 * sin(1.3 * t), k, giro=giro):
        d.caixa(-150, -230, 260, 92, c("#b9c2ca"), 6, TINTA, 5)
        d.caixa(-60, -300, 130, 76, c("#d3dae0"), 6, TINTA, 5)
        for n in range(4):
            d.oval(-120 + 66 * n, -184, 13, 13, OURO if noite else "#bfe3ea", TINTA, 3)
        d.caixa(-46, -282, 102, 26, OURO if noite else "#bfe3ea", 4, TINTA, 3)
        d.caixa(-160, -314, 64, 90, c("#8a949e"), 8, TINTA, 5)
        d.caixa(-160, -314, 64, 20, c("#4a5058"), 6, TINTA, 4)
        d.linha([(5, -300), (5, -420)], TINTA, 9)
        d.linha([(-34, -376), (44, -376)], TINTA, 7)
        for a in (-250, 190):
            d.oval(a, -140, 40, 30, c("#8a949e"), TINTA, 5)
        d.pol([(-370, -144), (430, -160), (350, -8), (-330, -8)], c("#9aa6b0"), TINTA, 6)
        d.pol([(-348, -52), (374, -56), (350, -8), (-330, -8)], c("#7a4448"), TINTA, 4)
        for n in range(8):
            d.oval(-270 + 72 * n, -104, 11, 11, OURO if noite else "#dfe8ee", TINTA, 3)
        for n in range(6):
            a = -360 + 124 * n + 30 * sin(1.4 * t + n)
            d.arco(a, 0, 60, 14, 190, 350, 7, "#d9ecf4")


def conves(d, t, noite=False):
    ceu(d, noite)
    mar(d, t, 330, "#2c4f70" if noite else "#4a88a4")
    for y in (300, 372, 444):
        d.linha([(-160, y), (1440, y)], "#eef2f4", 9, True)
    for n in range(9):
        d.linha([(-40 + 170 * n, 292), (-40 + 170 * n, 506)], "#eef2f4", 11, True)
    d.oval(1060, 390, 62, 62, VERMELHO, TINTA, 5)
    d.oval(1060, 390, 34, 34, "#4a88a4", TINTA, 5)
    for n in range(4):
        with plano(d, 1060, 390, giro=45 + 90 * n):
            d.caixa(33, -12, 29, 24, PAPEL)
    d.caixa(-160, RODAPE, 1600, 400, "#c0986a", 0, TINTA)
    for y in (530, 566, 612, 680):
        d.linha([(-160, y), (1440, y)], "#a37f55", 4, True)


def cabine(d, t, noite=False, manha=0.0):
    """Interior do navio: chapas de aço, rebites e escotilhas."""
    c = "#5d6d7c" if noite else "#9fb0bc"
    d.caixa(-160, -120, 1600, 960, c)
    for x in range(-100, 1500, 230):
        d.linha([(x, -120), (x, RODAPE)], escurecer(c, .85), 6, True)
        for y in range(-60, 480, 80):
            d.oval(x + 16, y, 5, 5, escurecer(c, .75))
    for x in (250, 1030):
        d.oval(x, 180, 82, 82, "#c9a24a", TINTA, 6)
        d.oval(x, 180, 60, 60, "#93d3e0" if not noite or manha > .5 else "#27375c", TINTA, 5)
        d.arco(x, 200, 40, 10, 200, 340, 5, "#eef6f8")
    d.caixa(-160, RODAPE, 1600, 400, escurecer(c, .62), 0, TINTA)
    for y in (540, 600):
        d.linha([(-160, y), (1440, y)], escurecer(c, .52), 4, True)


def sacos(d, x, y, n=3, roidos=0.0):
    for i in range(n):
        a = x + 104 * i
        d.oval(a, y - 56, 60, 62, "#d9bf8c", TINTA, 5)
        d.pol([(a - 20, y - 110), (a + 20, y - 110), (a + 30, y - 138), (a - 30, y - 138)], "#d9bf8c", TINTA, 4)
        d.caixa(a - 26, y - 78, 52, 34, PAPEL, 4, TINTA, 3)
        d.texto(a, y - 61, ("ARROZ", "CHÁ", "PÃO", "FARINHA")[i % 4], 17, TINTA, 48)
        if roidos and i % 2 == 0:
            d.oval(a + 30, y - 26, 15, 13, "#5a3d2a", TINTA, 3)
            for m in range(5):
                d.oval(a + 34 + 13 * m, y + 2 - 4 * (m % 2), 6, 5, "#f0dfb8", TINTA, 2)


def curativo(q, x, y, k, frente=1):
    """Faixa na cabeça do Simon, presa ao mesmo ponto da testa."""
    with plano(q.d, x, y, k, 246, 532):
        q.d.c.translate(246, 0)
        q.d.c.scale(frente, 1)
        q.d.c.translate(-246, 0)
        q.d.c.save()
        q.d.c.clipPath(sk.Path().addOval(sk.Rect.MakeLTRB(62, 88, 430, 373)), sk.ClipOp.kIntersect, True)
        q.d.linha([(50, 210), (150, 134), (330, 96)], TINTA, 42)
        q.d.linha([(50, 210), (150, 134), (330, 96)], "#f6f0e2", 32)
        q.d.c.restore()


def simon(q, x, y, k, emo="feliz", faixa=False, **kw):
    q.g("simon", x, y, k, emo, **kw)
    if faixa:
        with plano(q.d, x, y, 1, giro=kw.get("giro", 0) * .1):
            curativo(q, 0, 0, k, kw.get("frente", 1))


def _cabeca_na_gola(q, x, y, k, s):
    """Só a cabeça do Simon. Ela sobe por dentro da camisa e, no fim, descansa por cima da gola."""
    d, o = q.d, q.dr.atores["simon"]
    if s <= .02:
        return
    px, py = lambda a: x + (a - 230) * k, lambda b: y + (b - 400) * k
    borda, passa = 272, ease((s - .62) / .3)
    d.oval(px(230), py(258), 40 * k * min(1, 4 * s), 13 * k * min(1, 4 * s), "#22314f", TINTA, 3)  # a gola aberta
    d.c.save()
    if passa < 1:
        c = sk.Path().moveTo(px(120), py(100)).lineTo(px(340), py(100)).lineTo(px(340), py(255 + 60 * passa))
        c.quadTo(px(230), py(borda + 12 + 60 * passa), px(120), py(255 + 60 * passa)).close()
        d.c.clipPath(c, sk.ClipOp.kIntersect, True)
    m, p = Movimento(ator="simon", de=.5, ate=.5, acao="parar", emocao="feliz"), pose("parar", "feliz", q.t, q.t, 99)
    o.mia = 0.0
    with plano(d, px(230), py(330 - 62 * ease(s / .8)), .2 * k, 246, 229, giro=5 * sin(2.2 * q.t) * passa):
        adesivo(d.c, lambda c: o.cabeca(c, q.t, m, p, 0, dict(olhar=6 * sin(1.7 * q.t), alcance=0, abraco=0, atraso=0, alvo=(0, 0), cauda=0), q.t, 99), 9)
    d.c.restore()


def i_porto(q):
    d = q.d
    ceu(d, False)
    for n in range(7):  # morros e prédios do porto
        d.oval(120 + 200 * n, 420, 190, 130 + 40 * (n % 3), "#7fa08a", TINTA)
    for n in range(8):
        h = 70 + 34 * (n % 3)
        d.caixa(60 + 160 * n, 420 - h, 100, h, INDIA[n % 5], 3, TINTA)
        for m in range(3):
            d.caixa(72 + 160 * n + 28 * m, 434 - h, 16, 20, "#fff2c8", 2, TINTA, 2)
    mar(d, q.t, 418, "#4a93a0")
    navio(d, 990, 500, .62, q.t)
    d.caixa(-160, 512, 1600, 400, "#b3a489", 0, TINTA)
    for n in range(9):
        d.linha([(-60 + 170 * n, 514), (-120 + 180 * n, 740)], "#988a70", 4, True)
    for a, b, w in ((60, 0, 130), (196, 0, 110), (120, 102, 116)):
        d.caixa(a, PISO - 100 - b, w, 100, "#b87843", 5, TINTA)
        d.linha([(a + 8, PISO - 92 - b), (a + w - 8, PISO - 8 - b)], "#8d5a37", 6)
    o = q.dr.atores["george"]
    x, a, p = q.anda(900, 640, q.falas[1] - .4 if len(q.falas) > 1 else 2, (q.falas[1] if len(q.falas) > 1 else 2) + 1.0)

    def encontro():
        q.h("george", x, PISO, AD, "preocupado" if q.f(1, .8) > .5 else "feliz", olhar=-11, andou=a, forca=p)
        simon(q, 440, PISO + 14, .3, "preocupado", olhar=10)

    def escondido():
        s = q.f(2, 1.0, .8)  # primeiro só o volume na camisa; depois a cabeça sai pela gola
        o.volume = 1 + .05 * sin(5 * q.t)
        q.h("george", 640, PISO, AD, "feliz", olhar=7 * sin(2 * q.t), maos=(("ang", 26, -52),) * 2)
        o.volume = 0
        _cabeca_na_gola(q, 640, PISO, AD, s)
        texto(d, 860, 200, "PSIU!", 70, OURO, 300, 6, q.f(2, 1.5), 6)
    troca(q, q.f(2, .1, .4), encontro, escondido)


def i_navio(q):
    d = q.d
    conves(d, q.t)
    q.h("george", 280, PISO, AD, "feliz", olhar=10)
    q.h("mar2", 980, PISO, 1.12, "feliz", olhar=-10)
    f = q.f(1, .9, 1.0)
    simon(q, 600, PISO + 14, GA, "feliz" if f < .1 else "curioso", olhar=11)
    s = max(0, q.t - (q.falas[1] if len(q.falas) > 1 else 9) - .3)
    if s > 0:  # o ratinho passa em pulinhos curtos, um a cada 0,38 s
        n, u = divmod(s / .38, 1)
        rato(d, 712 + 42 * (n + ease(u / .7)), PISO + 16, .46, q.t, 1, sin(pi * min(1, u / .7)))


def i_quepe(q):
    d = q.d
    cabine(d, q.t, q.f(1) > .5)
    f = q.f(1, -.1, .4)
    d.caixa(560, 150, 170, 120, "#e6d6a8", 5, TINTA)  # mapa na parede
    d.linha([(580, 240), (620, 190), (660, 222), (710, 176)], VERMELHO, 5)
    q.h("capitao", 330, PISO, 1.16, "feliz", olhar=11)
    if f < .5:
        mesa(d, 800, PISO, 420, 140, "#a5663f")
        simon(q, 800, PISO - 138, GA, "feliz", sombra=False, olhar=-9)
        coracoes(d, q.t, ((760, 260), (860, 270)))
    else:
        d.caixa(560, PISO - 150, 560, 150, "#7a4c32", 10, TINTA, 5)
        d.caixa(576, PISO - 178, 528, 70, PAPEL, 22, TINTA, 5)
        d.caixa(700, PISO - 182, 410, 90, "#33517f", 20, TINTA, 5)
        gatinho_dormindo(q, "simon", 860, PISO - 180, .46)
        zzz(q, 960, 300)


def i_ataque(q):
    d = q.d
    f = q.f(1, -.1, .4)

    def rio():
        ceu(d, False)
        d.caixa(-160, -120, 1600, 560, "#8a8f9e70")
        for x in (100, 560, 1130):
            d.oval(x, 430, 300, 90, "#7a9068", TINTA)
        d.caixa(-160, 430, 1600, 600, "#54788a")
        onda_grande(d, q.t, 446, 13, 420, 1.5, "#5f8798", fase=.6)
        sobe = sin(1.75 * q.t)
        for n, x in enumerate((236, 1062)):  # atrás do navio
            jorro(d, x, 470, (q.t * .62 + .15 + .48 * n) % 1.25, .8)
        navio(d, 640, 566 + 24 * sobe, .9, 0, giro=6.5 * cos(1.75 * q.t))
        onda_grande(d, q.t, 556, 25, 560, 1.75, "#4a7288")
        for n, x in enumerate((332, 936, 640)):  # na frente, perto do casco
            jorro(d, x, 566, (q.t * .62 + .36 * n) % 1.25, 1.0)
        onda_grande(d, q.t, 632, 20, 470, -1.4, "#3d6278", fase=1.8)
        fumaca(d, q.t, .4, -40)

    def ferido():
        cabine(d, q.t, True)
        escuro(d, .25)
        simon(q, 640, PISO + 16, .66, "triste", olhar=-4, giro=3)
        for n in range(5):
            d.oval((530, 742, 590, 700, 652)[n], (430, 410, 500, 520, 330)[n], 15, 9, "#4a454f90")
        fumaca(d, q.t, .35)
    troca(q, f, rio, ferido)


def enfermaria(q, noite, manha=0.0):
    d = q.d
    cabine(d, q.t, noite, manha)
    d.caixa(590, 90, 110, 110, BRANCO, 12, TINTA, 5)
    d.caixa(633, 104, 24, 82, VERMELHO, 3)
    d.caixa(604, 133, 82, 24, VERMELHO, 3)


def i_cama(q):
    d = q.d
    m = q.f(1, .1, .6)
    enfermaria(q, m < .5, m)
    q.h("george", 300, PISO, AD, "preocupado" if m < .5 else "feliz", olhar=11)
    d.caixa(560, PISO - 116, 480, 120, "#b87843", 8, TINTA, 5)
    d.caixa(576, PISO - 146, 448, 54, PAPEL, 20, TINTA, 5)
    gatinho_dormindo(q, "simon", 800, PISO - 140, .48, m)
    k = .48 * .78  # a faixa acompanha a cabeça do gatinho deitado
    cx, cy = 800 - 118 * .48, PISO - 140 + (-112 - 22 * m) * .48
    with plano(d, cx, cy, k, 246, 229, giro=-5 + 5 * m):
        d.c.save()
        d.c.clipPath(sk.Path().addOval(sk.Rect.MakeLTRB(62, 88, 430, 373)), sk.ClipOp.kIntersect, True)
        d.linha([(50, 210), (150, 134), (330, 96)], TINTA, 42)
        d.linha([(50, 210), (150, 134), (330, 96)], "#f6f0e2", 32)
        d.c.restore()
    escuro(d, .22 * (1 - m))
    if m > .5:
        coracoes(d, q.t, ((700, 300), (820, 280)))


def despensa(q):
    d = q.d
    cabine(d, q.t, True, 0)
    for y in (300, 410):
        d.caixa(420, y, 440, 14, "#a5663f", 3, TINTA)
        for n in range(7):
            d.caixa(436 + 60 * n, y - 58, 46, 58, ("#cd6345", "#c9c2b0", "#5f8a9a")[(n + y) % 3], 6, TINTA, 3)
            d.caixa(440 + 60 * n, y - 40, 38, 20, PAPEL, 2)


def i_ratos(q):
    d = q.d

    def preso():
        ceu(d, False)
        for x in (100, 560, 1130):
            d.oval(x, 430, 300, 90, "#7a9068", TINTA)
        mar(d, q.t, 430, "#7a8a78")
        navio(d, 640, 580, .92, 0, giro=-4)
        d.oval(700, 610, 460, 40, "#b59f70", TINTA)

    def comendo():
        despensa(q)
        sacos(d, 170, PISO + 10, 4, 1)
        sacos(d, 800, PISO + 10, 3, 1)
        for x in (292, 418, 560, 668, 912, 1100):  # grãos no chão
            for m in range(4):
                d.oval(x - 26 + 17 * m, PISO + 17 - 5 * (m % 2), 6, 5, "#f0dfb8", TINTA, 2)
        # Uns comem, cada um no seu tempo; os outros passeiam em pulinhos.
        for n, (x, l) in enumerate(((262, 1), (392, 1), (570, -1), (884, 1), (1134, -1))):
            rato(d, x, PISO + 19 - 5 * (n % 2), .48, q.t + n, l, come=(q.t / 2.3 + .29 * n) % 1)
        for x, l, fase in ((650, 1, 0), (1080, -1, .2)):
            n, u = divmod(max(0, q.t - q.falas[1]) / .5 + fase, 1)
            rato(d, x + l * 18 * (n + ease(u / .6)), PISO + 22, .48, q.t, l, sin(pi * min(1, u / .6)))
        rato(d, 520, 300, .42, q.t, 1, come=(q.t / 2.3 + .5) % 1)
        rato(d, 760, 410, .42, q.t + 2, -1)
    troca(q, q.f(1, -.1, .4) if len(q.falas) > 1 else 0, preso, comendo)


def i_cacada(q):
    d = q.d
    despensa(q)
    f = q.f(2)
    sacos(d, 170, PISO - 2, 2, 1 - f)
    sacos(d, 980, PISO - 2, 2, 1 - f)
    if q.f(1) < .3:
        s = q.f(0, .2, .6)
        simon(q, 640, PISO + 14, .44, "bravo" if s > .5 else "curioso", True, olhar=9)
        for n, x in enumerate((330, 930)):
            rato(d, x + (n * 2 - 1) * 26 * s, PISO + 18, .48, q.t, n * 2 - 1)
    elif f < .5:
        s = q.t - q.falas[1]
        x = -130 + 390 * s
        for n in range(3):
            rato(d, x + 210 + 86 * n, PISO + 18 - 5 * (n % 2), .48, q.t + n, 1, abs(sin(8 * q.t + n)))
        simon(q, x, PISO + 14 - 10 * abs(sin(7 * q.t)), .44, "bravo", True, olhar=11, andou=390 * s, forca=1)
    else:
        simon(q, 640, PISO + 14, .44, "feliz", True, olhar=5 * sin(1.6 * q.t))
        texto(d, 640, 130, "COMIDA SALVA!", 70, OURO, 800, 6, q.f(2, .5))


def i_visita(q):
    d = q.d
    enfermaria(q, False)
    s = q.f(1, 0, .7)
    q.dr.atores["mar3"].veste = None  # deitado, sem o boné
    dormindo(q, "mar3", "preocupado" if s < .9 else "feliz", 480, 1, "#8a9a6a")
    q.h("mar2", 1060, PISO, 1.12, "feliz", olhar=-11)
    x, y = 860 - 230 * s, PISO + 14 - 278 * s - 100 * sin(pi * s)
    simon(q, x, y, GA, "feliz", True, frente=-1, olhar=-10, sombra=s <= 0)
    if s >= 1:
        coracoes(d, q.t, ((400, 230), (560, 200), (680, 230)))


def i_foge(q):
    d = q.d
    ceu(d)
    mar(d, q.t, 420, "#2c4f70")
    d.oval(1090, 500, 60, 12, "#e9e0b8")
    x = 380 + 420 * ease(q.t / (q.dur + .4))
    navio(d, x, 560, .92, q.t, True)
    for n in range(7):
        g = (q.t * .7 + n / 7) % 1
        d.oval(x - 330 - 210 * g, 566 + 10 * sin(n), 34 * (1 - g) + 6, 12, "#d9ecf4a0")


def i_medalha(q):
    d = q.d
    raios(d, 640, 420, "#2f5478", "#38618a", q.t)
    f = q.f(1)
    simon(q, 420, PISO + 16, .92, "feliz", olhar=9)
    with plano(d, 950, 360 + 6 * sin(1.6 * q.t), 1.35 * q.f(0, .3) + .01, giro=3 * sin(1.4 * q.t)):
        for n, c in enumerate(("#5f9a58", "#8a5a3a", "#8cc3e0")):
            d.caixa(-54 + 36 * n, -170, 36, 130, c, 0, TINTA, 3)
        d.oval(0, 30, 82, 82, "#c98a4a", TINTA, 6)
        d.oval(0, 30, 64, 64, None, "#8a5a2c", 5)
        d.pata(0, 42, 1.5, "#6f4520")
    texto(d, 500, 96, "O ÚNICO GATO", 72, OURO, 900, 6, f)


def i_fim(q):
    d = q.d

    q.dr.atores["mar3"].veste = "marujo"

    def mar_():
        d.caixa(-160, -120, 1600, 700, "#e8a878")
        d.oval(640, 392, 130, 130, "#ffd98a")
        for n in range(6):
            d.oval(140 + 210 * n + 8 * q.t, 120 + 50 * (n % 3), 110, 18, "#f5c9a0")
        mar(d, q.t, 392, "#6a6f96")
        navio(d, 440, 440, .4, q.t)
        d.caixa(-160, 520, 1600, 400, "#8d7a68", 0, TINTA)
        for n, (a, x) in enumerate((("mar2", 240), ("george", 640), ("mar3", 1040))):
            q.h(a, x, PISO + 14, 1.1, "triste" if n == 9 else "preocupado", olhar=(6, 0, -6)[n], maos=ABRACO)
        g = q.f(1, 0, .5)
        for n in range(12):  # flores para a despedida
            d.oval(60 + 106 * n, PISO + 30 + 8 * (n % 2), 15 * g + .1, 15 * g + .1, ("#f0e3f5", "#e58fb0", OURO)[n % 3], TINTA, 3)

    def retrato():
        raios(d, 640, 400, "#33517f", "#3d5e90", q.t)
        d.caixa(420, 40, 440, 560, "#c9a24a", 14, TINTA, 7)
        d.caixa(450, 70, 380, 500, "#93c3d8", 6, TINTA, 5)
        d.c.save()
        d.c.clipRect(sk.Rect.MakeLTRB(454, 74, 826, 566))
        simon(q, 640, 590, .84, "feliz", sombra=False)
        with plano(d, 640, 590, .84, 246, 532):  # boné de marinheiro entre as orelhas
            d.caixa(160, 42, 172, 62, "#f4f1e8", 28, TINTA, 5)
            d.caixa(150, 88, 192, 34, "#22314f", 8, TINTA, 5)
        d.c.restore()
        medalha(d, 640, 500, 1.1)
        coracoes(d, q.t, ((300, 380), (980, 380), (340, 220), (940, 220)))
    troca(q, q.f(2, -.1, .5), mar_, retrato)


# 6. Tommy -------------------------------------------------------------------------------------
def fone_chao(d, x, y, k, t=0.0, aperta=0.0, brilha=0.0):
    """Telefone de teclas, com um botão vermelho de emergência."""
    with plano(d, x, y, k):
        d.oval(0, 4, 128, 14, "#2a1c1440")

        def corpo(p):
            p.pol([(-104, -92), (104, -92), (126, 0), (-126, 0)], "#e9e2d0", TINTA, 5)
        adesivo(d.c, corpo, 6)
        d.caixa(-100, -124, 60, 118, "#3a3f4d", 22, TINTA, 5)
        for i in range(3):
            for j in range(4):
                d.caixa(-24 + 32 * i, -82 + 19 * j, 25, 14, PAPEL, 4, TINTA, 2)
        if brilha > .02:
            d.oval(96, -46, 34 + 6 * sin(6 * t), 34 + 6 * sin(6 * t), "#ff6a5a%02x" % round(120 * brilha))
        d.oval(96, -46 + 4 * aperta, 17, 17 - 4 * aperta, VERMELHO, TINTA, 4)


def cadeira_rodas(d, x, y, k, frente=False, giro=0.0):
    with plano(d, x, y, k, giro=giro):
        if not frente:
            for j in (-1, 1):
                d.caixa(j * 92 - 8, -262, 16, 70, "#5d6675", 6, TINTA, 4)
            d.caixa(-92, -238, 184, 158, "#33405a", 16, TINTA, 5)
            d.caixa(-92, -108, 184, 44, "#445472", 10, TINTA, 5)
            return
        for j in (-1, 1):
            d.caixa(j * 104 - 13, -146, 26, 146, "#23262f", 13, TINTA, 4)
            d.linha([(j * 104, -130), (j * 104, -16)], "#aab2ba", 6)
            d.caixa(j * 96 - 22, -146, 44, 20, "#5d6675", 8, TINTA, 4)
            d.oval(j * 58, -12, 13, 13, "#23262f", TINTA, 3)
        d.linha([(-88, -62), (88, -62)], "#aab2ba", 10)


def gary_na_cadeira(q, x, emo="feliz", k=1.04, **kw):
    cadeira_rodas(q.d, x, PISO + 8, k * 1.12)
    sentado(q, "gary", x, PISO - 18, k, emo, **kw)
    cadeira_rodas(q.d, x, PISO + 8, k * 1.12, True)


def sala_gary(q, noite=True):
    sala(q.d, "gary", noite)
    janela(q.d, 960, 80, 190, 180, noite, q.t)
    quadro_parede(q.d, 500, 180, "#5f7f86")


def arquivo_aco(d, x, y, w=104, h=190):
    d.caixa(x, y - h, w, h, "#7d8a99", 5, TINTA, 5)
    for n in range(3):
        yy = y - h + 10 + (h - 14) / 3 * n
        d.caixa(x + 9, yy, w - 18, (h - 14) / 3 - 8, "#94a1af", 3, TINTA, 3)
        d.caixa(x + w / 2 - 15, yy + 18, 30, 8, "#4a5563", 3)
        d.caixa(x + w / 2 - 17, yy + 5, 34, 9, PAPEL, 1, TINTA, 1.5)


def delegacia(d, t):
    """Sala da polícia à noite: mural, brasão, arquivos, bandeira, mesa com computador e planta."""
    sala(d, "policia", True)
    d.caixa(60, 96, 214, 150, "#b98a63", 6, TINTA, 5)  # mural de avisos
    for n, (x, y, c) in enumerate(((78, 112, PAPEL), (142, 120, "#ffe9a8"), (206, 110, PAPEL), (84, 178, "#cfe3ea"), (150, 186, PAPEL), (210, 176, "#f2c9b8"))):
        d.caixa(x, y, 48, 54, c, 2, TINTA, 2)
        for m in range(3):
            d.linha([(x + 7, y + 18 + 11 * m), (x + 40 - 7 * (m == 2), y + 18 + 11 * m)], "#8a8f9a", 3)
        d.oval(x + 24, y + 5, 4, 4, VERMELHO)
    d.pol([(764, 82), (822, 102), (814, 166), (764, 202), (714, 166), (706, 102)], "#213953", TINTA, 5)  # brasão
    d.pol([(764 + (34 if m % 2 == 0 else 15) * sin(m * pi / 5), 140 - (34 if m % 2 == 0 else 15) * cos(m * pi / 5)) for m in range(10)], OURO, TINTA, 3)
    relogio(d, 620, 130, 54, 9)
    d.caixa(880, 90, 270, 170, "#e6d6a8", 6, TINTA, 5)  # mapa da cidade
    for n in range(4):
        d.linha([(890, 120 + 36 * n), (1140, 104 + 40 * n)], "#c0a878", 6)
        d.linha([(920 + 60 * n, 96), (900 + 66 * n, 254)], "#c0a878", 6)
    d.oval(1010, 170, 11, 11, VERMELHO, TINTA, 3)
    arquivo_aco(d, 40, RODAPE + 20)
    arquivo_aco(d, 148, RODAPE + 20)
    d.caixa(66, RODAPE - 196, 58, 26, "#a5714a", 3, TINTA, 3)  # caixa em cima do arquivo
    d.caixa(780, RODAPE - 96, 118, 24, "#8a6a4a", 5, TINTA, 4)  # mesa do fundo, com computador
    d.caixa(790, RODAPE - 74, 98, 92, "#75583c", 4, TINTA, 4)
    d.caixa(806, RODAPE - 168, 78, 58, "#2f3546", 6, TINTA, 4)
    d.caixa(813, RODAPE - 161, 64, 44, "#7fc3d6", 3)
    d.caixa(838, RODAPE - 112, 14, 16, "#2f3546", 0, TINTA, 3)
    d.linha([(1216, 240), (1216, RODAPE + 22)], "#8a5a3a", 9)  # bandeira
    d.oval(1216, 236, 9, 9, OURO, TINTA, 3)
    d.pol([(1212, 252), (1160, 266 + 4 * sin(1.5 * t)), (1166, 372 + 4 * sin(1.5 * t)), (1212, 356)], "#3a5c8c", TINTA, 4)
    d.oval(1216, RODAPE + 24, 34, 9, "#6a5a48", TINTA, 3)


def o_central(q):
    d = q.d
    delegacia(d, q.t)
    calada, volta = q.f(1), q.f(2)
    fone = calada > .3
    q.h("central", 460, PISO - 12, AD, "curioso", olhar=8, maos=(None, ("ang", 30, 168)) if fone else (None, None))
    if fone:
        o = q.dr.atores["central"]
        mx, my = o.juntas(1, 30, 168)[2]
        monx, mony = 460 + (mx - 230) * AD, PISO - 12 + (my - 400) * AD
        d.caixa(monx - 13, mony - 62, 26, 84, VERMELHO, 12, TINTA, 4)
        d.oval(monx, mony, 20, 19, o.a.cor, TINTA, 3)
    q.h("policial", 1040, PISO, 1.16, "curioso", olhar=-10, maos=(None, None))
    mesa(d, 640, PISO + 14, 560, 150, "#8a6a4a")
    telefone(d, 720, PISO - 142, .9, q.t, not fone)
    for n in range(3):  # papéis e xícara na mesa
        d.caixa(560 + 3 * n, PISO - 150 - 7 * n, 66, 9, PAPEL, 2, TINTA, 2.5)
    d.caixa(842, PISO - 174, 30, 32, "#d9695f", 5, TINTA, 3)
    d.arco(874, PISO - 158, 10, 10, 270, 180, 5)
    fala_balao(d, 760, 262, "Alô?", calada * (1 - volta), -1, 46)
    fala_balao(d, 760, 262, "Ninguém atende...", volta, -1, 40)


def viatura(d, x, y, t):
    with plano(d, x, y):
        d.caixa(-270, -160, 540, 126, "#e9ecef", 30, TINTA, 5)
        d.pol([(-160, -156), (-112, -250), (104, -250), (160, -156)], "#bfe3ea", TINTA, 5)
        d.linha([(-4, -248), (-4, -160)], TINTA, 6, True)
        d.caixa(-270, -108, 540, 28, "#3a5c8c", 0, TINTA, 3)
        d.texto(0, -94, "POLÍCIA", 24, PAPEL, 200)
        d.caixa(-50, -276, 100, 26, VERMELHO if sin(9 * t) > 0 else "#4a90c8", 10, TINTA)
        for j in (-1, 1):
            d.oval(j * 168, -30, 44, 44, TINTA)
            d.oval(j * 168, -30, 21, 21, PAPEL)


def o_predio(q):
    d = q.d
    ceu(d)
    d.caixa(120, -40, 700, 546, "#a5695a", 0, TINTA, 5)
    for j in range(4):
        for i in range(2):
            d.caixa(170 + 160 * j, 50 + 130 * i, 96, 84, OURO if (i, j) == (1, 2) else "#35466a", 4, TINTA)
    d.caixa(400, 330, 140, 174, "#4d3a34", 5, TINTA, 5)
    d.caixa(380, 306, 180, 26, PAPEL, 5, TINTA)
    chao(d, "#5a6474")
    viatura(d, 990, PISO, q.t)
    x, a, p = q.anda(700, 500, .2, q.dur)
    q.h("policial", x, PISO + 8, 1.16, "preocupado", olhar=-11, andou=a, forca=p, frente=1)


def o_acha(q):
    d = q.d
    sala(d, "gary", True)
    janela(d, 120, 80, 190, 180, True, q.t)
    d.caixa(120, PISO - 190, 480, 150, "#7a4c32", 10, TINTA, 5)  # a cama, com a cabeceira à esquerda
    d.caixa(104, PISO - 296, 34, 296, "#8a5a3a", 12, TINTA, 5)
    d.caixa(134, PISO - 214, 460, 64, PAPEL, 22, TINTA, 5)
    d.caixa(280, PISO - 224, 320, 110, "#5f7f86", 22, TINTA, 5)
    cadeira_rodas(d, 800, PISO - 8, .98, giro=0)
    cadeira_rodas(d, 800, PISO - 8, .98, True)
    no_chao(q, "gary", 520, 1.04, "preocupado", olhar=11)
    x, a, p = q.anda(1400, 1080, 0, 1.1)
    q.h("policial", x, PISO, 1.16, "assustado" if q.f(1) < .5 else "preocupado", olhar=-12, andou=a, forca=p)
    f = q.f(2, .1)
    balao(d, 640, 170, 170, 112, f, ((560, 300, 14), (586, 278, 20)))
    if f > .9:
        fone_chao(d, 640, 222, .84, q.t)


def o_quem(q):
    d = q.d
    perto(d, lambda: sala_gary(q), 700)
    q.h("policial", 640, PISO + 190, 1.75, "curioso", olhar=10 * sin(1.6 * q.t))
    for n, x in enumerate((260, 1020)):
        texto(d, x, 260 + 10 * sin(3 * q.t + n), "?", 170, OURO, 200, 7, q.f(0, .2 + .2 * n), 8 * sin(2 * q.t + n))


def o_gato(q):
    d = q.d
    f = q.f(2, -.1, .4)

    def sala_():
        sala_gary(q)
        sofa(d, 660, PISO - 24, 460, "#a8683c")
        x, a, p = q.anda(-120, 190, 0, 1.0)
        q.h("policial", x, PISO, 1.16, "curioso", olhar=12, andou=a, forca=p)
        g = q.f(1)
        d.oval(800, PISO + 12, 280 * g + .1, 40 * g + .1, "#ffe9a850")
        fone_chao(d, 700, PISO + 22, .62, q.t)
        q.g("tommy", 880, PISO + 16, GA, "curioso", olhar=-6)
        texto(d, 880, 340, "!", 100, OURO, 200, 6, q.f(1, .9), 6)

    def anjinho():
        perto(d, lambda: sala_gary(q), 700)
        q.g("tommy", 640, PISO + 40, .84, "feliz", olhar=8 * sin(1.3 * q.t))
        with plano(d, 640, 152 + 7 * sin(2 * q.t), q.f(2, .7) + .001):  # auréola
            d.oval(0, 0, 96, 24, None, TINTA, 22)
            d.oval(0, 0, 96, 24, None, OURO, 13)
    troca(q, f, sala_, anjinho)


def o_treino(q):
    d = q.d
    f = q.f(2, -.1, .4) * (1 - q.f(3, -.1, .4))

    def aula():
        sala_gary(q, False)
        gary_na_cadeira(q, 400, "feliz" if q.f(3) < .5 else "curioso", olhar=10, acena=.5 < q.f(1) and q.f(3) < .5)
        fone_chao(d, 700, PISO + 22, .62, q.t, brilha=q.f(1))
        dorme = q.f(3, .5) > .5
        q.g("tommy", 890, PISO + 16, GA, "feliz" if dorme else "curioso", olhar=-9 * (not dorme), acao="dormir" if dorme else "parar", frente=-1)
        if dorme:
            zzz(q, 930, 460)
        texto(d, 700, 330, "?", 110, OURO, 200, 6, q.f(3, 1.0), 6 * sin(2 * q.t))

    def botao():
        d.caixa(-160, -120, 1600, 960, "#b08a68")
        for n in range(8):
            d.linha([(-60 + 190 * n, -20), (-120 + 200 * n, 760)], "#97745a", 5, True)
        fone_chao(d, 600, 560, 3.4, q.t, brilha=1)
        with plano(d, 1130, 250 + 8 * sin(4 * q.t), giro=135):
            d.pol([(-70, -14), (10, -14), (10, -40), (64, 0), (10, 40), (10, 14), (-70, 14)], OURO, TINTA, 6)
    troca(q, f, aula, botao)


def o_aperta(q):
    d = q.d
    d.caixa(-160, -120, 1600, 960, "#6a5a78")
    for n in range(8):
        d.linha([(-60 + 190 * n, -20), (-120 + 200 * n, 760)], "#5c4d6a", 5, True)
    p = q.f(0, .3, .9)
    ap = pulso(q.t, q.falas[0] + 1.35, .18)
    fone_chao(d, 600, 560, 3.4, q.t, ap, 1)
    some = q.f(1)
    if some < 1:
        with camada(d, 1 - some):
            patinha(d, 1220 - 280 * p, 60 + 300 * p + 16 * ap, 1.5, ap)
    for n, x in enumerate((780, 900, 1020)):
        texto(d, x, 96 + 40 * (n % 2), "?", 120, OURO, 200, 7, q.f(1, .15 * n), 8 * sin(2 * q.t + n))


def o_policial(q):
    d = q.d
    sala_gary(q)
    q.h("policial", 420, PISO, 1.2, "curioso", olhar=9 if q.f(1) < .5 else 12)
    d.caixa(340, PISO - 116, 62, 80, PAPEL, 5, TINTA)  # bloquinho na mão livre
    for n in range(4):
        d.linha([(350, PISO - 98 + 15 * n), (392, PISO - 98 + 15 * n)], "#a89c86", 4)
    fone_chao(d, 760, PISO + 22, .62, q.t)
    q.g("tommy", 940, PISO + 16, GA, "feliz", olhar=-9)
    f = q.f(1)
    balao(d, 760, 200, 210, 128, f, ((560, 330, 15), (596, 300, 24)))
    if f > .9:
        q.g("tommy", 700, 300, .3, "feliz", sombra=False)
        fone_chao(d, 850, 262, .62, q.t, pulso(q.t % 1.2, .6, .2), 1)


def o_fim(q):
    d = q.d
    raios(d, 640, 420, "#b56a3a", "#c27745", q.t)
    f = q.f(1, 0, .4)

    def heroi():
        gary_na_cadeira(q, 460, "feliz", 1.16, olhar=9)
        capa_heroi(d, 850, PISO + 14, .6, q.t)
        q.g("tommy", 850, PISO + 16, .6, "feliz", olhar=-7)
        coracoes(d, q.t, ((650, 300), (850, 230), (740, 220)))

    def pergunta():
        raios(d, 640, 420, "#b56a3a", "#c27745", q.t)
        fone_chao(d, 380, PISO + 20, 1.5, q.t, pulso(q.t % 1.6, .8, .2), 1)
        q.g("tommy", 790, PISO + 20, .9, "curioso", frente=-1, olhar=-9, alvo=(640, PISO - 90), f=pulso(q.t % 1.6, .8, .5))
        texto(d, 1100, 220, "?", 170, OURO, 200, 7, q.f(1, .4), 7 * sin(2 * q.t))
    troca(q, f, heroi, pergunta)


# 7. Thula -------------------------------------------------------------------------------------
CI, FIL = .84, .22  # Iris e a Thula ainda filhote; depois ela fica com GA


def tela(d, x, y, k, f=1.0):
    """Cavalete com a pintura da Iris, em manchas de cor."""
    with plano(d, x, y, k):
        for a in (-66, 66):
            d.linha([(a * .4, -300), (a, 0)], "#8a5a3a", 11)
        d.caixa(-110, -270, 220, 180, BRANCO, 5, TINTA, 5)
        for n in range(int(34 * f)):
            d.oval(-88 + (n * 53) % 176, -250 + (n * 37) % 142, 14 + n % 7, 9 + n % 4, ("#7fb5d0", "#8fbf72", "#e58fb0", "#f0d070", "#7f7fd0")[n % 5])
        d.caixa(-120, -94, 240, 14, "#a5714a", 4, TINTA)


def quarto_iris(q, noite=False):
    sala(q.d, "iris", noite)
    janela(q.d, 100, 80, 200, 190, noite, q.t)


def iris_pinta(q, x, emo="feliz", mexe=1.0):
    g = 14 * sin(3 * q.t) * mexe
    q.h("iris", x, PISO + 6, CI, emo, olhar=10, maos=(None, ("ang", 62, 104 + g)))
    mx, my = q.dr.atores["iris"].juntas(1, 62, 104 + g)[2]
    hx, hy = x + (mx - 230) * CI, PISO + 6 + (my - 400) * CI
    q.d.linha([(hx - 14, hy + 10), (hx + 46, hy - 22)], "#a5663f", 8)
    q.d.oval(hx + 48, hy - 23, 9, 8, "#7f7fd0", TINTA, 2)
    q.d.oval(hx, hy, 15, 14, q.dr.atores["iris"].a.cor, TINTA, 3)


def a_pinta(q):
    d = q.d
    quarto_iris(q)
    tapete(d, "#8aa86a")
    tela(d, 740, PISO + 2, 1.1, .3 + .7 * q.u)
    iris_pinta(q, 500, "feliz" if q.f(1) < .5 else "curioso")
    f = q.f(1) * (1 - q.f(2))
    fala_balao(d, 360, 170, "...", f, 1, 50)
    for n in range(4):  # sons e luzes que incomodam
        a = q.f(2, .2 * n)
        x, y = ((250, 260), (1010, 210), (1080, 360), (380, 150))[n]
        if a > .02:
            with plano(d, x, y, a, giro=30 * n + 6 * sin(9 * q.t + n)):
                d.pol([(52 * (1 if m % 2 == 0 else .5) * cos(m * pi / 6), 52 * (1 if m % 2 == 0 else .5) * sin(m * pi / 6)) for m in range(12)], ("#e58f7a", OURO)[n % 2], TINTA)


def cavalo(d, x, y, k, t):
    with plano(d, x, y, k):
        def corpo(p):
            p.pol([(-50, -20), (50, -20), (74, 130), (-74, 130)], "#a5714a", TINTA, 5)
            for j in (-1, 1):
                p.pol([(j * 26, -150), (j * 62, -196), (j * 58, -130)], "#a5714a", TINTA, 5)
            p.oval(0, -88, 62, 76, "#a5714a", TINTA, 5)
            p.oval(0, -14, 50, 46, "#d9b08a", TINTA, 5)
        adesivo(d.c, corpo, 7)
        d.pol([(-24, -164), (24, -164), (12, -100), (-8, -112)], "#4a2c28", TINTA, 4)
        d.pol([(-10, -120), (10, -120), (5, -52), (-5, -52)], PAPEL)
        for j in (-1, 1):
            d.oval(j * 40, -96, 10, 13 * (1 - piscar(t)) + 1, TINTA)
            d.oval(j * 18, -10, 7, 9, "#7a4a35")


def a_procura(q):
    d = q.d
    quarto_iris(q)
    q.h("iris", 330, PISO + 6, CI, "preocupado" if q.f(1) > .5 else "curioso", olhar=8, maos=(None, None))
    q.h("mae_i", 560, PISO, 1.12, "curioso", olhar=9)
    for n, x in enumerate((830, 1080)):
        f = q.f(1, .1 + 1.2 * n)
        balao(d, x, 260, 116, 130, f)
        if f > .9:
            if n == 0:
                cavalo(d, x, 270, .62, q.t)
            else:
                q.g("cao1", x, 356, .56, "feliz", sombra=False)
        x_ = q.f(1, .8 + 1.2 * n, .25)
        if x_ > .02:
            for j in (-1, 1):
                d.linha([(x - 70 * x_, 260 - 70 * j * x_), (x + 70 * x_, 260 + 70 * j * x_)], VERMELHO, 16)


def caixinha(d, x, y, k, aberta):
    with plano(d, x, y, k):
        d.oval(0, 4, 150, 14, "#2a1c1440")
        d.caixa(-130, -170, 260, 172, "#7f9fc0", 30, TINTA, 5)
        d.arco(0, -166, 46, 34, 180, 360, 11)
        d.caixa(-86, -140, 172, 130, "#23262f", 16, TINTA, 4)


def grade_caixinha(d, x, y, k, f):
    with plano(d, x, y, k):
        d.c.translate(-86, 0)
        d.c.scale(max(.12, 1 - .88 * f), 1)
        for n in range(6):
            d.linha([(8 + 31 * n, -138), (8 + 31 * n, -12)], "#dfe6ee", 7)
        for yy in (-136, -76, -14):
            d.linha([(6, yy), (166, yy)], "#dfe6ee", 7)


def a_caixa(q):
    d = q.d
    quarto_iris(q)
    tapete(d, "#8aa86a")
    f = q.f(1, .2, .5)
    q.h("iris", 380, PISO + 6, CI, "curioso", olhar=11)
    q.h("mae_i", 1040, PISO, 1.12, "feliz", olhar=-11)
    caixinha(d, 690, PISO + 8, 1.05, f)
    q.g("thula", 690, PISO - 4, FIL, "curioso" if f < .5 else "feliz", sombra=False, cauda=0, olhar=-6)
    grade_caixinha(d, 690, PISO + 8, 1.05, f)
    if f > .9:
        coracoes(d, q.t, ((690, 350), (620, 330)))


def a_colo(q):
    d = q.d

    def tarde():
        quarto_iris(q)
        tapete(d, "#8aa86a")
        q.h("mae_i", 1040, PISO, 1.12, "feliz", olhar=-11)
        caixinha(d, 760, PISO + 4, 1.05, 1)
        p, s = q.f(0, .3, 1.0), q.f(0, 1.5, .5)
        no_chao(q, "iris", 480, CI, "curioso" if s < .5 else "feliz", olhar=9 * (1 - s))
        x, y = 720 - 150 * p - 88 * s, PISO + 16 - 30 * s - 46 * sin(pi * s)
        q.g("thula", x, y, FIL, "feliz", frente=-1 if s < 1 else 1, olhar=-10 * (s < 1), andou=150 * p, forca=min(1, 3 * sin(pi * p)), sombra=s <= 0)
        if s >= 1:
            coracoes(d, q.t, ((400, 330), (560, 330)))

    def noite():
        quarto_iris(q, True)
        dormindo(q, "iris", x=XC, cor="#d79ab5")
        q.g("thula", 470, PISO - 292, FIL, "feliz", acao="dormir", sombra=False)
        zzz(q, 520, 240)
    troca(q, q.f(1, -.1, .4), tarde, noite)


def a_tintas(q):
    d = q.d
    quarto_iris(q)
    tapete(d, "#8aa86a")
    tela(d, 740, PISO + 2, 1.1, 1)
    n_, bom = q.f(1), q.f(1, 1.5)
    iris_pinta(q, 500, "feliz" if n_ < .5 or bom > .5 else "preocupado", 1 - n_)
    x = 330 + 60 * n_
    q.g("thula", x, PISO + 16, GA * .86, "feliz", olhar=10, giro=7 * n_ * sin(3 * q.t) * (1 - .5 * bom))
    if bom > .5 or n_ < .3:
        coracoes(d, q.t, ((410, 320), (340, 330)))


def banheiro(q):
    d = q.d
    sala(d, "banho")
    for j in range(-1, 12):
        for i in range(4):
            d.caixa(j * 112, 100 + 70 * i, 108, 66, ("#e6f4f5", "#d8ecee")[(i + j) % 2], 4)
    janela(d, 100, 60, 170, 160, t=q.t)
    d.linha([(1120, 90), (1120, 300)], "#aab8c0", 12)
    d.oval(1120, 88, 46, 16, "#c9d4da", TINTA)


def banheira(d, x, y, t, frente=False):
    if not frente:
        d.oval(x, y + 6, 300, 16, "#2a1c1440")
        d.caixa(x - 280, y - 170, 560, 60, "#cfe0e4", 28, TINTA, 5)
        d.oval(x, y - 142, 252, 24, "#8cc9e0", TINTA, 3)
        return
    for n in range(11):
        d.oval(x - 236 + 47 * n, y - 146 - 9 * sin(1.6 * t + n) * .4 - 7 * (n % 2), 34, 27, "#ffffff", "#b9d4dc", 3)
    c = sk.Path().moveTo(x - 280, y - 140).lineTo(x + 280, y - 140).cubicTo(x + 276, y - 20, x + 210, y - 14, x + 180, y - 14)
    c.lineTo(x - 180, y - 14).cubicTo(x - 210, y - 14, x - 276, y - 20, x - 280, y - 140).close()
    d.c.drawPath(c, tinta("#f4f8f9"))
    d.c.drawPath(c, tinta(TINTA, 6))
    d.caixa(x - 294, y - 156, 588, 26, "#ffffff", 13, TINTA, 5)
    for j in (-1, 1):
        d.oval(x + j * 180, y - 4, 24, 13, OURO, TINTA)


BX = 800


def a_banho(q):
    d = q.d
    banheiro(q)
    banheira(d, BX, PISO + 6, q.t)
    banheira(d, BX, PISO + 6, q.t, True)
    q.h("mae_i", 180, PISO, 1.12, "curioso", olhar=10, maos=(None, None))
    q.h("iris", 410, PISO + 8, CI, "curioso" if q.f(1) < .5 else "bravo", olhar=10 - 20 * q.f(1), giro=4 * sin(6 * q.t) * q.f(1) * (1 - q.f(2)))
    q.g("thula", 290, PISO + 22, GA * .86, "curioso", olhar=11)
    fala_balao(d, 520, 210, "Não!", q.f(1, .3) * (1 - q.f(2)), -1, 48)
    texto(d, 560, 230, "?", 130, OURO, 200, 6, q.f(2), 6 * sin(2 * q.t))


def a_pula(q):
    d = q.d
    banheiro(q)
    p = q.f(0, .1, .8)
    bom = q.f(2)
    banheira(d, BX, PISO + 6, q.t)
    q.h("mae_i", 180, PISO, 1.12, "assustado" if q.f(1) < .5 else "feliz", olhar=10)
    if p >= .55:
        x, y = 290 + 510 * p, PISO + 22 - 186 * p - 230 * sin(pi * p)
        q.g("thula", x, y + 16 * (p >= 1) + 3 * sin(2 * q.t), GA * .86, "feliz", olhar=-9, sombra=False, cauda=0)
    banheira(d, BX, PISO + 6, q.t, True)
    q.h("iris", 410 + 30 * bom, PISO + 10, CI, "curioso" if q.f(0, .9) < .5 else "feliz", olhar=11, andou=30 * bom, forca=min(1, 3 * sin(pi * bom)))
    if p < .55:
        x, y = 290 + 510 * p, PISO + 22 - 186 * p - 230 * sin(pi * p)
        q.g("thula", x, y, GA * .86, "feliz", olhar=11, sombra=p <= 0, giro=-7 * sin(2 * pi * p))
    s = q.t - q.falas[0] - .85
    if 0 < s < .9:
        for n in range(11):
            a = -pi * (n + .5) / 11
            r = 230 * s
            d.oval(BX + r * cos(a), PISO - 150 + r * sin(a) * 1.1 + 330 * s * s, 11 * (1 - s) + 2, 14 * (1 - s) + 2, "#8cc9e0", TINTA, 3)
    for n in range(6):
        g = (q.t * .35 + n / 6) % 1
        if q.f(1) > .2:
            d.oval(620 + 70 * n + 14 * sin(3 * q.t + n), 430 - 300 * g, 14 + 4 * (n % 3), 14 + 4 * (n % 3), "#ffffff60", "#ffffff", 3)
    if bom > .5:
        coracoes(d, q.t, ((560, 260), (690, 240)))


def a_senta(q):
    d = q.d
    quarto_iris(q)
    sofa(d, 640, PISO - 14, 560, "#d79ab5")
    f, s = q.f(1), q.f(2, .1, .4)
    sentado(q, "iris", 520, PISO - 14, CI, "curioso" if s < .5 else "feliz", olhar=11)
    pula = 16 * abs(sin(5 * q.t)) * (1 - s)
    q.g("thula", 770, PISO - 88 - pula, GA * .94, "curioso" if s < .5 else "feliz", frente=-1, olhar=-10, sombra=False, dobra=.1 * pulso(q.t, (q.falas[2] if len(q.falas) > 2 else 99) + .35, .3))
    fala_balao(d, 560, 150, "Senta, gata.", f, -1, 48)
    if s > .9:
        coracoes(d, q.t, ((770, 260), (860, 290)))


def a_fala(q):
    d = q.d
    quarto_iris(q)
    q.h("iris", 480, PISO + 6, CI, "feliz", olhar=9)
    q.g("thula", 330, PISO + 16, GA, "feliz", olhar=10)
    f = q.f(1, 0, .8)
    q.h("mae_i", 1450 - 700 * f, PISO, 1.12, "feliz", olhar=-10, andou=700 * f, forca=min(1, 3 * sin(pi * f)))
    q.h("pai_i", 1650 - 650 * f, PISO, 1.16, "feliz", olhar=-10, andou=650 * f, forca=min(1, 3 * sin(pi * f)))
    for n, (s, x, y) in enumerate((("Quero suco!", 400, 150), ("Vamos brincar?", 800, 90))):
        fala_balao(d, x, y, s, q.f(n, .5 - .1 * n), -1, 38)


def a_fim(q):
    d = q.d
    jardim(d, q.t)
    arvore(d, 140, 510, 1.1)
    arvore(d, 1150, 520, 1.2)
    flores(d, range(40, 1280, 74), 560)
    q.h("iris", 520, PISO + 8, 1.04, "feliz", olhar=9)
    q.g("thula", 740, PISO + 14, .48, "feliz", frente=-1, olhar=-8)
    flores(d, range(70, 1280, 92), PISO + 60)
    coracoes(d, q.t, ((630, 300), (560, 220), (740, 270)))


# 8. Faith -------------------------------------------------------------------------------------
def igreja(d, t, noite=False, fogo=0.0, ruina=0.0):
    """Igreja de pedra com torre. ``fogo`` acende as janelas; ``ruina`` tira o telhado e escurece as pedras."""
    c = escurecer("#c3b8a5", (.62 if noite else 1) * (1 - .34 * ruina))
    e = escurecer(c, .8)
    d.caixa(300, 210, 540, 296, c, 0, TINTA, 5)
    if ruina < 1:
        d.pol([(276, 212), (864, 212), (804, 100), (336, 100)], escurecer("#6a6470", .7 if noite else 1), TINTA, 5)
    else:
        d.pol([(300, 214), (330, 168), (384, 200), (440, 176), (498, 206), (560, 184), (640, 208), (700, 170), (780, 204), (840, 186), (840, 214)], c, TINTA, 5)
    d.caixa(840, 60, 190, 446, c, 0, TINTA, 5)
    d.pol([(826, 62), (1044, 62), (935, -110)], escurecer("#6a6470", .7 if noite else 1), TINTA, 5)
    d.oval(935, 140, 40, 40, PAPEL, TINTA, 5)
    d.linha([(935, 140), (935, 114)], TINTA, 5)
    d.linha([(935, 140), (952, 148)], TINTA, 5)
    for n in range(4):
        x = 350 + 118 * n
        v = sk.Path().moveTo(x, 420).lineTo(x, 300).quadTo(x + 32, 236, x + 64, 300).lineTo(x + 64, 420).close()
        cor = "#ff9a3c" if fogo > .3 else "#1d2030" if ruina else (OURO if noite else ("#7fb5d0", "#c97e9a", "#8fbf72", "#e0b050")[n])
        d.c.drawPath(v, tinta(cor))
        d.c.drawPath(v, tinta(TINTA, 5))
        d.linha([(x + 32, 268), (x + 32, 420)], TINTA, 4, True)
    p = sk.Path().moveTo(880, 506).lineTo(880, 380).quadTo(935, 306, 990, 380).lineTo(990, 506).close()
    d.c.drawPath(p, tinta("#7a4c32" if not ruina else "#1d2030"))
    d.c.drawPath(p, tinta(TINTA, 5))
    for n in range(18):
        d.caixa(312 + (n * 131) % 500, 440 + 18 * (n % 3), 36, 12, e, 3)
    if fogo > .02:
        for n in range(9):
            h = (70 + 36 * (n % 3)) * fogo * (1 + .18 * sin(9 * t + n))
            x = 330 + 58 * n
            f = sk.Path().moveTo(x - 30, 110).cubicTo(x - 30, 110 - .5 * h, x - 6, 110 - .6 * h, x + 6 * sin(7 * t + n), 110 - h).cubicTo(x + 10, 110 - .5 * h, x + 30, 110 - .4 * h, x + 30, 110).close()
            d.c.drawPath(f, tinta(("#ff9a3c", "#ffd367")[n % 2]))


def chuva(d, t):
    for i in range(70):
        x, y = (i * 97 - 60 * t) % 1400 - 60, (i * 137 + 720 * t) % 760 - 20
        d.linha([(x, y), (x - 7, y + 26)], "#cfe3f0a0", 4)


def nave(d, t, noite=False):
    """Por dentro da igreja: colunas, vitrais e bancos."""
    c = "#6a6274" if noite else "#d9cdb8"
    d.caixa(-160, -120, 1600, 960, c)
    for n in range(5):
        x = -20 + 290 * n
        v = sk.Path().moveTo(x, 330).lineTo(x, 120).quadTo(x + 70, -20, x + 140, 120).lineTo(x + 140, 330).close()
        d.c.drawPath(v, tinta("#27375c" if noite else "#9fd0dc"))
        d.c.save()
        d.c.clipPath(v, sk.ClipOp.kIntersect, True)
        for m in range(10):
            d.pol([(x + (m * 47) % 140 - 30, 40 + 30 * m), (x + (m * 47) % 140 + 30, 60 + 30 * m), (x + (m * 47) % 140, 104 + 30 * m)],
                  (("#c97e9a", "#e0b050", "#7f9fd0", "#8fbf72")[m % 4]) + ("70" if noite else "ff"), TINTA, 3)
        d.c.restore()
        d.c.drawPath(v, tinta(TINTA, 6))
    for n in range(6):
        x = -110 + 290 * n
        d.caixa(x, -120, 54, 626, escurecer(c, .86), 0, TINTA, 4)
        d.caixa(x - 12, 470, 78, 36, escurecer(c, .8), 4, TINTA, 4)
    d.caixa(-160, RODAPE, 1600, 400, "#6f6470" if noite else "#b39c86", 0, TINTA)
    for y in (540, 600):
        d.linha([(-160, y), (1440, y)], "#00000030", 4, True)


def banco(d, x, y):
    d.caixa(x - 130, y - 150, 260, 74, "#8a5a3a", 8, TINTA, 4)
    d.caixa(x - 140, y - 84, 280, 24, "#a5714a", 6, TINTA, 4)
    for j in (-1, 1):
        d.caixa(x + j * 126 - 12, y - 160, 24, 162, "#7a4c32", 6, TINTA, 4)


def porao(d, luz=0.0, ruina=0.0):
    """Porão da igreja, com arcos de pedra e livros antigos."""
    d.caixa(-160, -120, 1600, 960, "#4a4654")
    for n in range(40):
        d.caixa(-140 + (n * 173) % 1560, -40 + 48 * ((n * 7) % 11), 74, 26, ("#55505f", "#423e4b")[n % 2], 5)
    for x in (60, 480, 900):
        v = sk.Path().moveTo(x, RODAPE).lineTo(x, 240).quadTo(x + 160, 40, x + 320, 240).lineTo(x + 320, RODAPE).close()
        d.c.drawPath(v, tinta("#383440"))
        d.c.drawPath(v, tinta("#6a6474", 16))
        d.c.drawPath(v, tinta(TINTA, 4))
    d.caixa(-160, RODAPE, 1600, 400, "#5a5360", 0, TINTA)
    for a, n in ((190, 4), (1090, 5)):  # pilhas de livros
        for m in range(n):
            d.caixa(a - 52 + 7 * (m % 2), 540 - 26 * m, 104, 24, ("#8a4a44", "#4d6a80", "#7a6a3a")[m % 3], 4, TINTA, 3)
    if luz > .02:
        d.pol([(760, -40), (980, -40), (840, 700), (380, 700)], "#fff0b8%02x" % round(70 * luz))
    if ruina:
        for n in range(16):
            x = (n * 211) % 1340 - 30
            if not 420 < x < 860:
                with plano(d, x, 540 + (n * 31) % 100, giro=n * 37 % 60 - 30):
                    d.caixa(-46, -26, 92, 50, ("#7a7482", "#5d5866", "#8d8790")[n % 3], 6, TINTA, 4)


def cestinho(d, x, y, k, frente=False):
    cesto(d, x, y, k, frente, "#a5714a")


def e_chuva(q):
    d = q.d

    def rua():
        ceu(d)
        d.caixa(-160, -120, 1600, 700, "#39456490")
        igreja(d, q.t, True)
        chao(d, "#4f5a6c")
        x, a, p = q.anda(300, 820, .2, q.dur * .55)
        q.g("faith", x, PISO + 10, .33, "preocupado", olhar=11, andou=a, forca=p)
        chuva(d, q.t)

    def dentro():
        nave(d, q.t, True)
        banco(d, 260, PISO - 6)
        banco(d, 1030, PISO - 6)
        for n, x in enumerate((560, 600, 640, 680, 720)):  # velas acesas
            d.caixa(x - 7, 420 - 14 * (n % 2), 14, 86 + 14 * (n % 2), PAPEL, 3, TINTA, 3)
            d.oval(x, 408 - 14 * (n % 2), 8, 13 + 2 * sin(9 * q.t + n), "#ffc04a", TINTA, 2)
        d.oval(640, 430, 260, 170, "#ffd36726")
        q.g("faith", 640, PISO + 14, .4, "feliz", acao="dormir")
    troca(q, q.f(1, -.1, .4), rua, dentro)


def porta_igreja(d, noite=False):
    c = "#8d8494" if noite else "#c3b8a5"
    d.caixa(-160, -120, 1600, 960, c)
    for n in range(46):
        d.caixa(-140 + (n * 173) % 1560, -90 + 46 * ((n * 5) % 13), 84, 28, escurecer(c, (.94, .88)[n % 2]), 5)
    v = sk.Path().moveTo(300, RODAPE).lineTo(300, 200).quadTo(460, 10, 620, 200).lineTo(620, RODAPE).close()
    d.c.drawPath(v, tinta("#f5cf8a"))
    d.c.drawPath(v, tinta("#e6dcc8", 30))
    d.c.drawPath(v, tinta(TINTA, 5))
    for a, b in ((286, 214), (634, 706)):
        d.pol([(a, 180), (b, 160), (b, 530), (a, RODAPE)], "#7a4c32", TINTA, 5)
    chao(d, "#8d877d")
    d.caixa(270, RODAPE - 6, 380, 34, "#b3a894", 6, TINTA)


def e_fora(q):
    """O sacristão põe a gata para fora. Ela dá a volta e entra de novo, nas duas vezes."""
    d = q.d
    porta_igreja(d)
    n = 1 if len(q.falas) > 1 and q.t >= q.falas[1] - .1 else 0
    s = q.t - (q.falas[n] if len(q.falas) > n else 0)
    fim = (q.falas[1] if n == 0 and len(q.falas) > 1 else q.dur) - (q.falas[n] if len(q.falas) > n else 0)
    vai, volta = ease((s - .1) / .8), ease((s - fim * .52) / (fim * .42))
    q.h("sacristao", 400, PISO - 30, 1.1, "bravo" if volta < .6 else "assustado", olhar=11, maos=(None, ("ang", 60, 84)) if volta < .3 else (None, None))
    x = 560 + 470 * vai - 470 * volta
    lado = 1 if volta <= 0 else -1
    q.g("faith", x, PISO + 12, GA, "preocupado" if volta < .5 else "feliz", frente=lado, olhar=10 * lado, andou=470 * (vai + volta), forca=min(1, 3 * sin(pi * (vai if volta <= 0 else volta))))
    texto(d, 1010, 230, ("1ª VEZ", "2ª VEZ")[n], 66, PAPEL, 400, 6, ease(s / .4))


def e_padre(q):
    d = q.d
    nave(d, q.t)
    banco(d, 1080, PISO - 6)
    q.h("padre", 480, PISO, 1.16, "feliz", olhar=10)
    q.g("faith", 720, PISO + 14, GA, "feliz", frente=-1, olhar=-10)
    f = q.f(1)
    texto(d, 900, 170, "FAITH = FÉ", 80, PAPEL, 900, 7, f)
    coracoes(d, q.t, ((600, 350), (720, 380)))


def panda(q, x, y, k, emo="feliz", **kw):
    q.g("panda", x, y, k, emo, **kw)


def e_filhote(q):
    d = q.d
    nave(d, q.t)
    f = q.f(1)
    x, y, k = 640, PISO + 14, 1.7
    cestinho(d, x, y, k)
    q.g("faith", x - 70, y - 54, .62, "feliz", olhar=10, sombra=False)
    s = q.f(0, .8, .5)
    if s > .02:
        panda(q, x + 128, y - 52 + 60 * (1 - s), .33, "curioso" if f < .5 else "feliz", olhar=-7, sombra=False)
    cestinho(d, x, y, k, True)
    texto(d, 930, 200, "PANDA", 84, PAPEL, 500, 6, q.f(1, 1.2), 4)
    if f > .5:
        coracoes(d, q.t, ((560, 230), (800, 280)))


ESC = [(330 + 92 * n, 250 + 54 * n) for n in range(7)]  # degraus que descem para o porão


def corte_escada(q):
    """Corte de lado: a igreja em cima, à esquerda, e o porão embaixo, à direita."""
    d = q.d
    d.caixa(-160, -120, 1600, 960, "#4a4654")
    d.caixa(-160, -120, 1600, 370, "#d9cdb8", 0, TINTA)
    for x in (60, 620, 900):
        v = sk.Path().moveTo(x, 150).lineTo(x, 60).quadTo(x + 50, -30, x + 100, 60).lineTo(x + 100, 150).close()
        d.c.drawPath(v, tinta("#9fd0dc"))
        d.c.drawPath(v, tinta(TINTA, 5))
    d.caixa(-160, 250, 490, 700, "#6a6070", 0, TINTA)
    d.caixa(1040, 232, 400, 24, "#8d7a68", 0, TINTA)
    d.caixa(-160, 244, 490, 18, "#b39c86", 0, TINTA)
    for n, (x, y) in enumerate(ESC):
        d.caixa(x, y + 40, 94, 700, ("#8d8494", "#7d7584")[n % 2], 0, TINTA)
    d.caixa(970, 610, 480, 400, "#5a5360", 0, TINTA)


def na_escada(u):
    """Ponto do caminho: 0 em cima, 1 no porão, seguindo os degraus."""
    if u < 0:  # o piso da igreja, à esquerda da escada
        return 150 + 1100 * u, 250
    if u < .16:
        return 150 + 180 * u / .16, 250
    if u > .86:
        return 974 + 130 * (u - .86) / .14, 612
    p = (u - .16) / .70 * 7
    n = min(6, int(p))
    return ESC[n][0] + 92 * (p - n), ESC[n][1] + 40 + 4


def e_desce(q):
    """Três descidas da gata e duas subidas do padre, uma viagem por fala, sem pressa."""
    d = q.d
    corte_escada(q)
    f = q.falas + [q.dur + 9] * 7
    cest, t = (120, 246), q.t
    passo = lambda a, b: ease((t - a) / max(.2, b - a))
    # Descidas da gata: começo e fim. O padre desce no fim de cada uma e volta com o filhote na fala seguinte.
    desce = ((f[1] + .4, f[2] - 1.5), (f[3] + .8, f[4] - 1.3), (f[6] + .3, min(q.dur, 1e3) - .7))
    sobe = ((f[2] + .5, f[3] - .1), (f[4] + .5, f[5] - .1))
    cestinho(d, *cest, .56)
    # Onde está a gata, e com quem está o filhote
    u, leva, vezes = .06 + .035 * sin(1.6 * t), None, 0
    for n, (a, b) in enumerate(desce):
        if t >= a:
            u, leva, vezes = (.12 if n else .06) + (.88 if n else .94) * passo(a, b), "gata", n + 1
        if n < 2 and t >= sobe[n][0]:
            v = passo(*sobe[n])
            u, leva = max(.12, 1 - .88 * ease((t - sobe[n][0] - .5) / (sobe[n][1] - sobe[n][0] - .5))), "padre" if v < 1 else None
    if leva is None:
        panda(q, cest[0], cest[1] - 20, .13, "feliz", sombra=False)
    cestinho(d, *cest, .56, True)
    # O padre entra pela esquerda, desce, sobe com o filhote e sai
    p, com = None, False
    for (a, b), (c, e) in zip(desce, sobe):
        if t >= b - .1:
            p, com = -.25 + 1.13 * passo(b - .1, c), False
        if t >= c:
            p, com = .88 - .94 * passo(c, e), t < e
        if t >= e:
            p, com = -.06 - .21 * passo(e, e + 1.0), False
    parado = lambda a: any(i <= t <= j for i, j in a)
    gata_anda = parado(desce) or parado(sobe)
    x, y = na_escada(u)
    lado = -1 if parado(sobe) else 1
    if p is not None and p > -.26:
        px, py = na_escada(p)
        anda = parado([(b - .1, c) for (_, b), (c, _) in zip(desce, sobe)] + list(sobe) + [(e, e + 1.0) for _, e in sobe])
        if com:
            segura(q, "padre", px, py, .62, "panda", .2, "curioso", olhar=-8, andou=700 * p, forca=.7 * anda, sombra=False)
        else:
            q.h("padre", px, py, .62, "curioso", olhar=8 if t < sobe[0][0] or desce[1][1] - .1 < t < sobe[1][0] else -8, andou=700 * p, forca=.7 * anda, sombra=False)
    q.g("faith", x, y, .27, "bravo" if f[5] <= t < desce[2][0] else "preocupado", frente=lado, olhar=10 * lado, andou=700 * u, forca=.8 * gata_anda, sombra=False)
    if leva == "gata":  # o filhote pendurado pela nuca, logo abaixo do queixo
        panda(q, x + 27, y - 4, .13, "feliz", sombra=False, cauda=.6, giro=4 * sin(4 * t))
    if vezes:
        novo = pulso(t, desce[vezes - 1][0] + .3, .5)
        texto(d, 1130, 130, f"{vezes}ª VEZ", 70, VERMELHO, 300, 0, 1.0 + .16 * novo)


def e_porao(q):
    d = q.d
    porao(d, .5)
    f = q.f(1, .1, .8)
    if f < .02:
        q.g("faith", 600, PISO + 14, .5, "preocupado", olhar=9 * sin(1.4 * q.t))
        panda(q, 760, PISO + 20, .22, "curioso", olhar=-8)
        texto(d, 640, 170, "?", 140, OURO, 200, 6, q.f(0, .3), 6 * sin(2 * q.t))
        return
    q.h("padre", 330, PISO, 1.16, "feliz", olhar=11)
    y = PISO + 14 - 120 * (1 - f)
    cestinho(d, 680, y, 1.2)
    q.g("faith", 630, y - 36, GA, "feliz", olhar=6, sombra=False)
    panda(q, 760, y - 32, .19, "feliz", olhar=-8, sombra=False)
    cestinho(d, 680, y, 1.2, True)
    if f >= 1:
        coracoes(d, q.t, ((630, 320), (740, 350)))


def e_ceu(q):
    d = q.d
    fogo = q.f(1, 0, .8)
    ceu(d)
    d.caixa(-160, -120, 1600, 700, "#1a2240a0")
    for n, x in enumerate((120, 560, 1180)):  # holofotes no céu
        g = -pi / 2 + .5 * sin(.7 * q.t + 2 * n)
        d.pol([(x, 520), (x + 900 * cos(g - .05), 520 + 900 * sin(g - .05)), (x + 900 * cos(g + .05), 520 + 900 * sin(g + .05))], "#fff0b840")
    for n in range(9):  # silhueta da cidade
        h = 70 + 44 * ((n * 5) % 4)
        d.caixa(-80 + 165 * n, RODAPE - h, 160, h, "#232b45", 0, TINTA)
    d.oval(160, 500, 300, 120, "#ff8a3c%02x" % round(50 + 30 * sin(5 * q.t)))
    d.oval(1180, 500, 300, 130, "#ff8a3c%02x" % round(60 + 30 * sin(4 * q.t + 1)))
    for n in range(5):  # clarões ao longe
        s = (q.t * .8 + n * .23) % 1
        if s < .35:
            d.oval(80 + 280 * n, 440 + 20 * (n % 2), 90 * ease(s / .15), 60 * ease(s / .15), "#ffd98a%02x" % round(200 * (1 - s / .35)))
    igreja(d, q.t, True, fogo)
    chao(d, "#3a4254")
    fumaca(d, q.t, .25 + .3 * fogo, -30)


def e_ruina(q):
    d = q.d
    d.caixa(-160, -120, 1600, 760, "#c9c2c4")
    d.oval(1120, 130, 60, 60, "#f0d8a8")
    igreja(d, q.t, False, 0, 1)
    chao(d, "#8d877d")
    fumaca(d, q.t, .3, 30)
    for n in range(13):
        with plano(d, 40 + 100 * n, 536 + 14 * (n % 3), giro=n * 41 % 50 - 25):
            d.caixa(-34, -18, 68, 36, ("#8d8790", "#6a6474")[n % 2], 6, TINTA, 4)
    x, a, p = q.anda(-120, 300, 0, 1.3)
    vai = q.f(2, .4, 1.6)
    q.h("bombeiro", 640, PISO + 4, 1.14, "preocupado" if q.f(1) > .3 else "curioso", olhar=-10 + 20 * vai)
    q.h("padre", x + 640 * vai, PISO + 12, 1.16, "preocupado" if q.f(1) < .5 or vai > 0 else "triste", olhar=11, andou=a + 640 * vai, forca=p if vai <= 0 else min(1, 3 * sin(pi * vai)))


def e_ouve(q):
    d = q.d
    porao(d, .7, 1)
    m = q.mia("faith")
    q.h("padre", 330, PISO, 1.16, "curioso", olhar=12, maos=(None, ("ang", 30, 168)))
    for n in range(5):  # entulho que esconde o canto
        with plano(d, 860 + 74 * n, PISO - 30 - 34 * (n % 2), giro=(n * 47) % 50 - 25):
            d.caixa(-62, -46, 124, 92, ("#7a7482", "#5d5866", "#8d8790")[n % 3], 8, TINTA, 5)
    ondas(d, 800, 480, q.t, -1, 1.2, forca=max(m, .35 * q.f(0, .8)))
    texto(d, 700, 330, "miau...", 54, PAPEL, 300, 5, q.f(0, .9) * (1 + .03 * sin(6 * q.t)), -5)


def poeira(q, x, y, k):
    for n in range(7):
        a, b = ((-120, 150), (96, 128), (-40, 118), (138, 210), (-70, 400), (60, 430), (10, 350))[n]
        q.d.oval(x + a * k, y + (b - 532) * k, 20 * k, 11 * k, "#b9b0a8b0")


def e_acha(q):
    d = q.d
    porao(d, 1, 1)
    r = q.f(1, 0, .5)
    x, y, k = 640, PISO + 16, .62
    f, livre = q.f(1, .8), q.f(2)
    q.g("faith", x, y, k, "preocupado" if livre < .5 else "feliz", olhar=5 * sin(1.2 * q.t))
    poeira(q, x, y, k)
    if r > .02:  # o Panda aparece entre as patas dela
        panda(q, x + 8, y + 12 + 20 * (1 - r), .25 * (.6 + .4 * r), "curioso" if livre < .5 else "feliz", olhar=-5, cauda=0, sombra=False)
    if livre > .02:
        q.h("padre", 1420 - 390 * livre, PISO, 1.16, "feliz", olhar=-11, andou=390 * livre, forca=min(1, 3 * sin(pi * livre)))
    if livre > .5:
        coracoes(d, q.t, ((500, 330), (790, 330), (640, 230)))


def e_salva(q):
    d = q.d
    cai = q.f(0, 1.7, .7)
    treme = 8 * sin(47 * q.t) * pulso(q.t, q.falas[0] + 2.2, .6)
    d.caixa(-160, -120, 1600, 760, "#c9c2c4")
    with plano(d, treme, 0):
        igreja(d, q.t, False, 0, 1)
        if cai > .02:  # as paredes de cima descem numa nuvem de pó
            d.caixa(280, 150, 570, 60 + 150 * cai, "#c9c2c4")
            for n in range(16):
                d.oval(290 + 37 * n + 8 * sin(3 * q.t + n), 330 + 60 * cai + 24 * (n % 3), 70, 48, "#d9d0c8e8")
            for n in range(9):
                with plano(d, 310 + 62 * n, 230 + 220 * cai + 18 * (n % 2), giro=120 * cai + 30 * n):
                    d.caixa(-22, -16, 44, 32, "#8d8790", 5, TINTA, 4)
    chao(d, "#8d877d")
    x, a, p = q.anda(700, 330, 0, 1.9)
    q.h("bombeiro", 1090, PISO + 4, 1.14, "assustado", olhar=-10)
    segura(q, "padre", x, PISO + 12, 1.2, "faith", .245, "preocupado" if cai < .9 else "feliz", olhar=-9, andou=a, forca=p)
    panda(q, x + 44, PISO + 12 - 88 * 1.2, .13, "feliz", sombra=False, cauda=0)
    d.oval(x + 50, PISO + 12 - 92 * 1.2, 20, 19, q.dr.atores["padre"].a.cor, TINTA, 3)


def medalha_prata(d, x, y, k):
    with plano(d, x, y, k):
        d.pol([(-17, -44), (17, -44), (9, 0), (-9, 0)], "#33517f", TINTA)
        d.oval(0, 16, 27, 27, "#dfe6ee", TINTA)
        d.pata(0, 22, .56, "#7a8694")


def e_medalha(q):
    d = q.d
    nave(d, q.t)
    confete(d, q.t)
    q.h("bispo", 330, PISO, 1.16, "feliz", olhar=10)
    q.h("senhora", 900, PISO, 1.1, "feliz", olhar=-10)
    q.h("padre", 1110, PISO + 4, 1.14, "feliz", olhar=-10)
    d.caixa(530, PISO - 66, 240, 84, "#8a3a5a", 20, TINTA, 5)
    q.g("faith", 650, PISO - 52, .56, "feliz", olhar=5 * sin(1.4 * q.t), sombra=False)
    m = q.f(0, 1.4)
    if m > .02:
        medalha_prata(d, 686, PISO - 112, .56 * m)
    texto(d, 650, 110, "CORAGEM", 84, OURO, 700, 6, q.f(1, .3))


def e_fim(q):
    d = q.d
    nave(d, q.t)
    d.pol([(300, -40), (560, -40), (980, 720), (420, 720)], "#fff0b840")
    q.h("coro1", 130, PISO + 2, .84, "feliz", olhar=9)
    q.h("coro2", 1090, PISO + 2, .84, "feliz", olhar=-9)
    q.h("padre", 370, PISO - 8, 1.16, "feliz", olhar=9)
    q.g("faith", 640, PISO + 16, .66, "feliz", olhar=5)
    medalha_prata(d, 682, PISO - 82, .6)
    panda(q, 850, PISO + 20, .4, "feliz", olhar=-7)
    coracoes(d, q.t, ((640, 230), (760, 260), (860, 330), (520, 260)))


# Aberturas e encerramento ---------------------------------------------------------------------
base.TURMA = tuple((g, 104 + 153 * n, k) for n, (g, k) in enumerate((("simon", .39), ("billy", .39), ("faith", .4), ("homer", .44), ("smudge", .44), ("pwditat", .4), ("tommy", .39), ("thula", .39))))


def p_turma(q):
    turma(q)
    texto(q.d, 640, 160, "8 GATOS HERÓIS", 92, PAPEL, 1000, 6, q.f(0, .4))
    texto(q.d, 640, 256, "histórias reais", 58, OURO, 1000, 5, q.f(1) if len(q.falas) > 1 else q.f(0, .8))


def p_previa(q):
    d, t = q.d, q.t
    d.caixa(-160, -120, 1600, 960, TINTA)
    for n, f in enumerate((q.f(0), q.f(0, 1.5), q.f(1, .3))):
        if f < .02:
            continue
        x = 24 + 414 * n
        d.c.save()
        d.c.clipRect(sk.Rect.MakeXYWH(x, 90 + 600 * (1 - f), 402, 530))
        if n == 0:
            with plano(d, x + 200, 0, 1, 640, 0):
                conves(d, t)
            simon(q, x + 201, 604, .74, "feliz", olhar=6 * sin(2 * t))
        elif n == 1:
            with plano(d, x + 200, 0, 1, 640, 0):
                jardim(d, t)
            q.g("terfel", x + 126, 596, .92, "feliz", olhar=6)
            q.g("pwditat", x + 304, 604, .46, "feliz", frente=-1, olhar=-9, alvo=(x + 226, 500), f=.5 + .5 * sin(3 * t))
        else:
            d.caixa(x, 0, 402, 800, "#5a4a80")
            d.oval(x + 200, 640, 270, 100, "#48396a")
            q.g("tommy", x + 250, 604, .64, "curioso", frente=-1, olhar=-8)
            fone_chao(d, x + 104, 610, .7, t, brilha=1)
        d.c.restore()


def p_galeria(q):
    d = q.d
    raios(d, 640, 380, "#355f7a", "#3d6c89", q.t)
    nomes = ("homer", "smudge", "pwditat", "billy", "simon", "tommy", "thula", "faith")
    fortes, a, b = {"homer", "smudge", "simon"}, q.f(1, .2) * (1 - q.f(2)), q.f(2, .2)
    for n, g in enumerate(nomes):
        s = ease((q.t - .2 - .14 * n) / .35)
        if s < .02:
            continue
        aceso = 1 + .1 * (a if g in fortes else 0) + .1 * (b if g not in fortes else 0)
        with plano(d, 190 + 300 * (n % 4), 196 + 290 * (n // 4), s * aceso, giro=(-3, 2, -2, 3)[n % 4]):
            d.caixa(-128, -134, 256, 268, OURO if aceso > 1.02 else "#c9a24a", 12, TINTA, 6)
            d.caixa(-110, -116, 220, 188, CORES[g][0], 6, TINTA, 4)
            d.c.save()
            d.c.clipRect(sk.Rect.MakeLTRB(-108, -114, 108, 70))
            q.g(g, 0, 118, .44, "feliz", sombra=False, cauda=0)
            d.c.restore()
            d.texto(0, 102, g.upper(), 34, TINTA, 230)


def p_turma2(q):
    turma(q)
    texto(q.d, 640, 170, "METADE VEIO DA RUA", 76, PAPEL, 1100, 6, q.f(0, .3) * (1 - q.f(1)))
    texto(q.d, 640, 170, "SÓ PRECISAVAM DE UMA CHANCE", 62, OURO, 1200, 6, q.f(1, .2))


def p_adote(q):
    d = q.d
    sala(d, "abrigo")
    d.caixa(430, 60, 420, 84, PAPEL, 12, TINTA, 5)
    d.texto(640, 102, "ADOTE UM AMIGO", 44, VERMELHO, 390)
    for x in (960, 1120):  # casinhas vazias ao fundo
        d.caixa(x, 300, 140, 206, "#a5714a", 8, TINTA, 5)
        d.caixa(x + 16, 330, 108, 130, "#5a3d30", 6, TINTA, 3)
    f = q.f(1)
    x, a, p = q.anda(-120, 400, 0, 1.6)
    q.h("moca", x, PISO, 1.14, "curioso" if f < .5 else "feliz", olhar=11, andou=a, forca=p)
    h = q.f(2, .3, .5)
    d.caixa(640, PISO - 44, 220, 62, "#c0524a", 18, TINTA, 5)
    if h > .02:
        capa_heroi(d, 750, PISO - 26, .3 * h + .01, q.t)
    q.g("adotado", 750, PISO - 26, .3, "preocupado" if f < .5 else "feliz", olhar=-9, frente=-1, sombra=False)
    if h > .5:
        coracoes(d, q.t, ((660, 330), (750, 300), (840, 340)))


def p_turma3(q):
    turma(q, True)
    d = q.d
    texto(d, 640, 170, "QUAL VOCÊ LEVARIA PARA CASA?", 66, PAPEL, 1180, 6, q.f(0) * (1 - q.f(2)))
    b = q.f(2)
    if b > .02:
        toque = 1 - .07 * max(pulso(q.t, q.falas[2] + s, .16) for s in (1.5, 2.6))
        with plano(d, 640, 180, b * toque):
            d.caixa(-300, -56, 600, 112, VERMELHO, 34, TINTA, 6)
            d.pata(-226, 10, 1.25, PAPEL)
            d.texto(40, 0, "INSCREVA-SE", 66, PAPEL, 460)


MIADOS = [
    _m("t_encontro", 3, .15, "pwditat", "E", .75), _m("y_mia", 0, .12, "billy", "G3", .9), _m("y_mia", 0, 1.15, "billy", "G1", .95),
    _m("y_fim", 1, .15, "billy", "G1", .8), _m("i_navio", 0, .12, "simon", "F", .7), _m("o_gato", 2, .15, "tommy", "H1", .75),
    _m("a_senta", 2, .2, "thula", "G2", .7), _m("e_padre", 0, .15, "faith", "G2", .7), _m("e_ouve", 0, .2, "faith", "G2", .55, "parede"),
]
RESPIRO = {("t_encontro", 3): .5, ("y_mia", 0): 1.7, ("y_fim", 1): .5, ("i_navio", 0): .4, ("o_gato", 2): .6, ("a_senta", 2): .5, ("e_padre", 0): .4, ("e_ouve", 0): 1.0,
           ("e_desce", 1): 2.3, ("e_desce", 2): 2.0, ("e_desce", 3): 2.5, ("e_desce", 4): 2.0, ("e_desce", 5): .3, ("e_desce", 6): 1.9}

PLANOS = {k: v for k, v in globals().items() if k[:2] in ("h_", "b_", "t_", "y_", "i_", "o_", "a_", "e_") and getattr(v, "__module__", "") == __name__}
PLANOS.update(turma=p_turma, previa=p_previa, cartao=p_cartao, galeria=p_galeria, turma2=p_turma2, adote=p_adote, turma3=p_turma3, segue=f_segue, curte=f_curte)
CORES = {"homer": ("#5a4f96", "#675ca6"), "smudge": ("#4f8a6a", "#5b9977"), "pwditat": ("#a8683c", "#b57548"), "billy": ("#8a5a8a", "#976797"),
         "simon": ("#2f5478", "#38618a"), "tommy": ("#3f7a86", "#4a8794"), "thula": ("#b8607f", "#c46c8b"), "faith": ("#6a5a86", "#776794")}


def capitulos(lista):
    return {c["id"]: dict(nome=c["nome"], lugar=c["lugar"], numero=n, cores=CORES.get(c["id"], ("#355f7a", "#3d6c89")), gatos=(c["id"],)) for n, c in enumerate(lista)}
