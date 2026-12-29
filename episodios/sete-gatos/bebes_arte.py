"""Cenas do episódio "Sete gatos que salvaram bebês", no palco de 1280 × 720 de longo_base.py.

Gatúbela, Spuds, Pixie e Midnight seguem a pelagem das fotos da imprensa. O gato de Colônia não teve foto
encontrada, e a turma de Mumbai é ilustrativa.
"""
from math import cos, pi, sin

from estudio.geometria import ease
from estudio.episodio import Movimento
from estudio.poses import pose, pulso
from miados import PADRAO, duracao
from longo_base import *  # noqa: F403
from zebby_arte import trofeu

RUIVO, CINZA = "#c8643c", "#b9b4b8"


def gato(cor, cor2=None, pelo="liso", **k):
    return dict(tipo="gato", cor=cor, cor2=cor2, pelagem=pelo, **k)


def gente(pele, roupa, corte="curto", cabelo="#3a2a2c", acessorio="nenhum", tipo="adulto"):
    return dict(tipo=tipo, cor=pele, cor2=roupa, corte=corte, cabelo=cabelo, acessorio=acessorio)


ELENCO = {
    "gatubela": gato("#e9dccb", "#94817a", "bicolor", marca="ragdoll"),
    "masha": gato("#b08457", "#6f4a30", "rajado"), "colonia": gato("#8f97a8", "#6c7485", "bicolor"),
    "spuds": gato("#8d6f52", "#6b5039", "malhado"), "midnight": gato("#2b2836"),
    "pixie": gato("#8d9099", "#5d616b", "malhado"),
    "u1": gato("#d98a45", "#b5652c", "rajado"), "u2": gato("#f0e3cc", "#c9a985"), "u3": gato("#8f939e", "#6b7080", "rajado"),
    "u4": gato("#c9793e", "#4a3a3a", "malhado"), "u5": gato("#3b3a46", "#5a5868", "bicolor"), "u6": gato("#a9845f", "#7b5b40", "rajado"),
    "mae_g": gente("#e0ab85", "#c25a7c", "longo", "#4a2c28"), "pai_g": gente("#d29b74", "#4d8078", "curto", "#2a2224"),
    "irmao": gente("#d9a27c", "#e0a23c", "curto", "#2a2224", tipo="crianca"),
    "vizinha": gente("#f0c8a8", "#7a6bb0", "coque", CINZA), "vizinho": gente("#eabf9c", "#4a7a8a", "curto", "#8a7a70", "oculos"),
    "socorro": gente("#eec3a0", "#d0463c", "curto", "#5a3b2c"), "medica": gente("#c98f68", None, "coque", "#3a2430", "jaleco"),
    "dono": gente("#f0c8a8", "#5a7fae", "curto", "#a8763e"), "policial": gente("#eec3a0", "#3a5c8c", "curto", "#5a4030", "quepe"),
    "brendan": gente("#f2c9ac", "#6f86b8", "curto", "#ebe6e2"), "s1": gente("#f2c9ac", "#b8503f", "longo", RUIVO),
    "s2": gente("#eec3a0", "#4d7a58", "curto", "#5a3b2c"), "s3": gente("#f2c9ac", "#d79a3a", "coque", "#d9d0c8"),
    "s4": gente("#f2c9ac", "#7a5aa0", "cachos", RUIVO, tipo="crianca"),
    "u_a": gente("#a9714d", "#d9793f", "longo", "#241a20"), "u_b": gente("#9c6643", "#4d8a8a", "curto", "#241a20"),
    "u_c": gente("#b27a54", "#8a5a9a", "coque", "#8a8088"),
    "pol1": gente("#a9714d", "#3a5c8c", "coque", "#241a20", "quepe"), "pol2": gente("#9c6643", "#3a5c8c", "longo", "#241a20", "quepe"),
    "mae_n": gente("#f2c9ac", "#7a4aa0", "longo", RUIVO), "pai_n": gente("#eabf9c", "#4a6a8a", "curto", "#5a4030"),
    "avo_n": gente("#f2c9ac", "#4d8a7a", "coque", CINZA, "oculos"), "avo2_n": gente("#eabf9c", "#a8683c", "curto", "#e2dcd8"),
    "mae_p": gente("#f2c9ac", "#4a88a8", "longo", "#d9a552"), "pai_p": gente("#eec3a0", "#5d8a5a", "curto", "#6a4630"),
}
ROUPA = {"samuel": "#6fb7d6", "masha": "#9cc08a", "colonia": "#e8dcc0", "spuds": "#f0b0a0", "mumbai": "#f3ead8",
         "stacey": "#f2a9bd", "april": "#5fc0c0"}
SAMUEL = dict(roupa=ROUPA["samuel"], pele="#dda680", cab="#2a2224")
APRIL = dict(roupa=ROUPA["april"], pele="#f4cdb2", cab="#e0b060")


def pega(q, ator, x, y, k, cara="feliz", **kw):
    """Pessoa com o bebê no colo: cotovelos para fora, mãos por baixo da manta e a cabeça do bebê mais alta."""
    q.h(ator, x, y, k, cara, maos=COLO, olhar=5)
    kw["mao"] = q.dr.atores[ator].a.cor
    bebe(q.d, x - 4 * k, y - 84 * k, 0.62 * k, "enrolado", t=q.t, sombra=False, giro=9, **{a: b for a, b in kw.items() if a != "mao"})
    for j in (-1, 1):
        q.d.oval(x + j * 57 * k, y - 82 * k, 18 * k, 17 * k, kw["mao"], TINTA, 3)


def sentado(q, ator, x, y, k, cara="feliz", acena=False, **kw):
    """Pessoa sentada de frente no sofá. Só aparece o começo das pernas, apoiado no assento; nada de canelas nem pés."""
    d, o, base = q.d, q.dr.atores[ator], y - 40 * k

    def pernas(p):
        for j in (-1, 1):
            p.caixa(230 + j * 35 - 32, 330, 64, 62, o.calca, 26, TINTA, 3)

    with plano(d, x, base, k, 230, 400):
        pernas(Pincel(d.c, 7))
    if acena:
        kw["acao"] = "acenar"
    else:
        kw["maos"] = (("ang", 14, -14),) * 2
    q.h(ator, x, base, k, cara, sombra=False, **kw)
    with plano(d, x, base, k, 230, 400):
        pernas(Pincel(d.c))
        if not acena:
            for j in (-1, 1):
                d.oval(*o.juntas(j, 14, -14)[2], 18.5, 17.5, o.a.cor, TINTA, 3)


def carinho(q, ator, x, y, k, lado, alvo):
    """O braço de novo, por cima do gato, com a mão em ``alvo``. Use com ``maos`` apontando para o mesmo ponto."""
    o = q.dr.atores[ator]
    lx, ly = 230 + (alvo[0] - x) / k, 400 + (alvo[1] - y) / k
    o.so_braco = True
    with plano(q.d, x, y, k, 230, 400):
        o.braco(Pincel(q.d.c), *o.juntas(lado, *braco(lado * (lx - 230) - 56, ly - 244)))
    o.so_braco = False
    return lx, ly


TURMA = (("masha", 126, .42), ("u1", 292, .4), ("spuds", 462, .43), ("gatubela", 640, .47), ("pixie", 818, .43), ("midnight", 988, .42), ("colonia", 1154, .4))


def turma(q, acao=None, corac=True):
    raios(q.d, 640, 470, "#355f7a", "#3d6c89", q.t)
    q.d.oval(640, 640, 780, 110, "#2a4c63")
    for n, (a, x, k) in enumerate(TURMA):
        s = ease((q.t + 0.15 - 0.1 * n) / 0.4)
        if s > 0.02:
            q.g(a, x, PISO + 14 * (n % 2) + 50 * (1 - s) - 7 * abs(sin(2.4 * q.t + n)), k * (0.7 + 0.3 * s), "feliz", olhar=6 * sin(q.t + n),
                acao="acenar" if acao and n % 2 else "parar")


def p_turma(q):
    turma(q)
    texto(q.d, 640, 160, "7 HISTÓRIAS REAIS", 84, PAPEL, 1000, 6, q.f(0, .4))
    texto(q.d, 640, 256, "gatos que salvaram bebês", 54, OURO, 1000, 5, q.f(1) if len(q.falas) > 1 else q.f(0, .8))


def p_previa(q):
    d, t = q.d, q.t
    d.caixa(-160, -120, 1600, 960, TINTA)
    cenas = (("#6f8db0", "masha", q.f(0)), ("#7c7480", "spuds", q.f(0, 1.5)), ("#5a4a80", "midnight", q.f(1, .3)))
    for n, (cor, a, f) in enumerate(cenas):
        if f < 0.02:
            continue
        x = 24 + 414 * n
        d.c.save()
        d.c.clipRect(sk.Rect.MakeXYWH(x, 90 + 600 * (1 - f), 402, 530))
        d.caixa(x, 0, 402, 800, cor)
        d.oval(x + 200, 660, 260, 90, escurecer(cor, .8))
        if n == 0:
            neve(d, t)
        if n == 2:
            baba(d, x + 88, 590, 1.0, t, True)
        q.g(a, x + (201 if n < 2 else 268), 600, .74 if n < 2 else .6, ("preocupado", "assustado", "preocupado")[n], frente=1 if n < 2 else -1, olhar=6 * sin(2 * t))
        if n == 1:
            fumaca(d, t, .8, 60)
        d.c.restore()


def p_cartao(q):
    d, c = q.d, q.cap
    raios(d, 930, 420, *c["cores"], q.t)
    d.oval(930, 660, 420, 80, escurecer(c["cores"][0], .75))
    for n, a in enumerate(c["gatos"]):
        x, k = (930, 1.02) if len(c["gatos"]) == 1 else ((760, .62), (1100, .62), (930, .8))[n]
        q.g(a, x, PISO + 34, k * (0.85 + 0.15 * q.f(0, -.1)), "feliz", olhar=-7, acao="acenar" if n == len(c["gatos"]) - 1 else "parar")
    f = q.f(0, -.1)
    d.oval(200, 170, 82 * f, 82 * f, VERMELHO, TINTA, 6)
    texto(d, 200, 172, str(c["numero"]), 112, PAPEL, 120, 4, f)
    texto(d, 340, 346, c["nome"].upper(), 92, PAPEL, 560, 7, q.f(0, .5))
    w = min(520, largura_do_texto(c["lugar"], 30)) + 40
    if q.f(0, .9) > .02:
        with plano(d, 340, 446, q.f(0, .9)):
            d.caixa(-w / 2, -29, w, 58, PAPEL, 12, TINTA)
            d.texto(0, 0, c["lugar"], 30, TINTA, w - 30)


# 1. Gatúbela ---------------------------------------------------------------------------------
CONTINUA.update(("g_cercado", "g_foge", "g_salto", "g_empurra", "m_abraco", "m_vizinha", "m_acha"))
BORDA = 860  # onde o chão acaba e a escada começa


def escada(d, t):
    """Corte de lado: o vão da escada fica à direita, com o corrimão ao fundo."""
    sala(d, "bogota", True)
    d.caixa(BORDA + 40, 60, 420, 470, "#1d2436", 6, TINTA, 6)
    d.caixa(BORDA + 24, 44, 452, 24, PAPEL, 5, TINTA)
    d.caixa(BORDA + 24, 44, 24, 460, PAPEL, 5, TINTA)
    d.pol([(BORDA, RODAPE), (1440, RODAPE), (1440, 900), (BORDA - 30, 900)], "#a8714a", TINTA, 5)
    d.linha([(BORDA + 6, RODAPE + 26), (1440, RODAPE + 26)], "#956240", 3)
    d.linha([(BORDA - 2, RODAPE + 56), (1440, RODAPE + 56)], "#956240", 3)
    for n in range(7):
        x, y = BORDA - 10 + 74 * n, 582 + 40 * n
        d.caixa(x, y, 640, 300, ("#a8714a", "#956240")[n % 2], 0, TINTA)
        d.caixa(x, y, 640, 12, "#d29a68", 0, TINTA, 3)
    d.linha([(BORDA + 66, 300), (1440, 690)], "#8a5a3a", 16)
    for n in range(5):
        x = BORDA + 90 + 84 * n
        d.linha([(x, 312 + 56 * n), (x, 640 + 46 * n)], "#8a5a3a", 8)


def g_escada0(q):
    escada(q.d, q.t)
    x = 330 + 300 * ease(q.t / (q.dur + .5))
    bebe(q.d, x, PISO, .92, "engatinha", emo="curioso", t=q.t, andou=x - 330, forca=1, **SAMUEL)
    texto(q.d, 1080, 250, "!", 150, OURO, 200, 6, q.f(1) * (1 + .06 * sin(8 * q.t)), 6)


def g_olho(q):
    sala(q.d, "bogota", True)
    janela(q.d, 160, 90, 200, 190, True, q.t)
    sofa(q.d, 640, PISO + 6, 620)
    alerta = q.f(len(q.falas) - 1, .2) if len(q.falas) > 1 else q.f(0, 1.0)
    q.g("gatubela", 640, PISO - 84, .42 + .03 * q.u, "curioso" if alerta < .5 else "preocupado", olhar=13 * alerta - 6 * (1 - alerta), giro=4 * alerta, sombra=False)
    texto(q.d, 810, 290, "!", 110, OURO, 200, 6, alerta, 8)


def g_familia(q):
    sala(q.d, "bogota")
    janela(q.d, 150, 90, 200, 190, t=q.t)
    quadro_parede(q.d, 1080, 200, "#c97e63")
    q.h("pai_g", 300, k=1.14)
    q.h("irmao", 520, k=.86, acao="acenar")
    q.h("mae_g", 900, k=1.12, olhar=-8)
    q.g("gatubela", 712, PISO + 14, .33, "feliz", olhar=6)
    coracoes(q.d, q.t, ((712, 410), (780, 330), (620, 330)))


def g_berco(q):
    d = q.d
    sala(d, "bebe")
    janela(d, 130, 90, 200, 190, True, q.t)
    for n in range(3):
        d.linha([(640 + 70 * (n - 1), -40), (640 + 70 * (n - 1), 120 + 20 * (n % 2) + 5 * sin(2 * q.t + n))], TINTA, 3)
        d.pata(640 + 70 * (n - 1), 146 + 20 * (n % 2) + 5 * sin(2 * q.t + n), 1.0, ("#e8a14f", "#7c6aa5", "#4b8078")[n])
    # Primeiro a gata salta para a grade, para um instante, e só depois desce para o colchão.
    grade_y, colchao = PISO - 198, PISO - 62
    p, s = q.f(2, .1, .65), q.f(2, 1.25, .65)
    x = 290 + 500 * p + 22 * s
    y = PISO + 8 + (grade_y - PISO - 8) * p - 120 * sin(pi * p) if s <= 0 else grade_y + (colchao - grade_y) * s - 70 * sin(pi * s)
    k = .36 - .06 * s
    dentro = s > .45
    berco(d, 680, PISO, 520, 260)
    if s >= 1:
        q.g("gatubela", 812, colchao, .3, "feliz", acao="dormir", sombra=False)
    elif dentro:
        q.g("gatubela", x, y, k, "feliz", sombra=False)
    bebe(d, 600, PISO - 62, .86, "enrolado", ROUPA["samuel"], "dorme", q.t, pele=SAMUEL["pele"], cab=SAMUEL["cab"], sombra=False)
    berco(d, 680, PISO, 520, 260, frente=True, rosto_x=(552, 812) if dentro else 552, vao=44)
    if not dentro:
        chega = pulso(q.t, q.falas[2] + .8, .16) if len(q.falas) > 2 else 0
        olha = 12 if p < 1 else -9
        q.g("gatubela", x, y, k, "feliz" if q.f(1) < .5 or p > 0 else "curioso", olhar=olha, giro=3 * (p <= 0) - 7 * sin(2 * pi * p), dobra=.12 * chega, sombra=p <= 0)
    for n in range(3):
        f = (q.t * .4 + n / 3) % 1
        d.texto(520 - 40 * f, 370 - 110 * f, "z", 28 + 30 * f, AZUL, 90)
    if s >= 1:
        coracoes(d, q.t, ((760, 330), (840, 300)))


def g_festa(q):
    d = q.d
    sala(d, "bogota")
    for n in range(13):
        x = -40 + 112 * n
        d.pol([(x, 70 + 14 * (n % 2)), (x + 74, 70 + 14 * (n % 2)), (x + 37, 138)], (VERMELHO, OURO, "#7cc3b8", "#7c6aa5")[n % 4], TINTA, 3)
    for n, x in enumerate((120, 210, 1130)):
        y = 250 + 34 * (n % 2) + 7 * sin(1.6 * q.t + n)
        d.linha([(x, y + 50), (x + 8, 470)], TINTA, 3)
        d.oval(x, y, 42, 52, ("#ef8fa0", OURO, "#7cc3e0")[n], TINTA)
    p = q.f(1, .1, .8)
    urso(d, 1420 - 500 * p, PISO + 4, 1.02, q.t)
    bebe(d, 560, PISO + 4, 1.0, "senta", emo="feliz", t=q.t, olhar=10 * p, **SAMUEL)
    d.caixa(276, 510, 150, 84, PAPEL, 10, TINTA)
    d.caixa(276, 510, 150, 26, "#ef8fa0", 10, TINTA)
    d.caixa(344, 452, 14, 58, "#7cc3e0", 4, TINTA, 3)
    d.oval(351, 440 + 2 * sin(9 * q.t), 9, 14, OURO, TINTA, 3)
    texto(d, 640, 230, "1 ANO!", 96, PAPEL, 500, 6, q.f(0, .5), -4)


def estantes(d, xs):
    for x in xs:
        d.caixa(x, 110, 240, 392, "#5d6675", 4, TINTA)
        for j in range(3):
            y = 232 + 128 * j
            d.caixa(x + 8, y - 112, 224, 112, "#444c59", 2)
            for n in range(3):
                h = 60 + 17 * ((n + j) % 3)
                d.caixa(x + 16 + 72 * n, y - h, 64, h, ("#c98a52", "#b87843", "#d9a066")[(n + j) % 3], 4, TINTA, 3)
            d.caixa(x, y, 240, 12, "#8a93a5", 2, TINTA, 3)


def g_deposito(q):
    d = q.d
    sala(d, "deposito")
    estantes(d, (40, 1000))
    relogio(d, 640, 160, 72, 4)
    p = q.f(1)
    q.h("pai_g", 330, k=1.14, emo="curioso", olhar=8)
    q.h("mae_g", 960, k=1.12, olhar=-10 * p)
    cercado(d, 645, .001 + p, q, "dorme") if p > .02 else None


def cercado(d, x, k, q, emo, com_urso=False, sobe=1.0):
    """O cercadinho tem sempre a mesma medida e a mesma grade. Acordado, o Samuel fica em pé e segura a borda."""
    with plano(d, x, PISO, k):
        berco(d, 0, 0, 300, 214, "#6fa6b8")
        if com_urso:
            urso(d, 74, -44, .47, q.t)
        if emo:
            if emo == "dorme":
                bebe(d, -62, -56, .58, "enrolado", ROUPA["samuel"], "dorme", q.t, pele=SAMUEL["pele"], cab=SAMUEL["cab"], sombra=False)
            else:
                bebe(d, -74, -52, .58 * (.5 + .5 * sobe), "em_pe", emo=emo, t=q.t, olhar=11, sombra=False, **SAMUEL)
        berco(d, 0, 0, 300, 214, "#6fa6b8", frente=True, rosto_x=-96)
        if emo and emo != "dorme" and sobe > .9:
            maos_na_borda(d, -74, -52, .58, SAMUEL["pele"])


def g_cercado(q):
    d = q.d
    sala(d, "deposito", True)
    estantes(d, (40, 1000))
    relogio(d, 640, 160, 72, 4)
    acorda = q.f(0, 1.7)
    cercado(d, 645, 1, q, "dorme" if acorda < .5 else "curioso", True, ease(2 * acorda - 1))
    texto(d, 860, 330, "?", 150, OURO, 200, 6, q.f(1, .2), 7 * sin(2 * q.t))


def g_foge(q):
    """Mesmo cercado, mesmo lugar: o Samuel sobe no boneco, passa por cima da grade e sai engatinhando."""
    d = q.d
    sala(d, "deposito", True)
    estantes(d, (40, 1000))
    relogio(d, 640, 160, 72, 4)
    desce = q.f(1, 0, .9)
    berco(d, 645, PISO, 300, 214, "#6fa6b8")
    urso(d, 719, PISO - 44, .47, q.t)
    berco(d, 645, PISO, 300, 214, "#6fa6b8", frente=True, rosto_x=645 - 96)
    if desce < 1:
        x, y = 742 + 130 * desce, PISO - 196 + 200 * desce ** 1.5
        bebe(d, x, y - 30 * sin(pi * desce), .6, "engatinha", emo="feliz", t=q.t, andou=20 * q.t, forca=1, sombra=False, giro=-8 * (1 - desce), **SAMUEL)
    else:
        ini = q.falas[1] + .9
        x = 872 + 250 * ease((q.t - ini) / (q.dur - ini + .4))
        bebe(d, x, PISO + 4, .6, "engatinha", emo="feliz", t=q.t, andou=20 * ini + x - 872, forca=1, **SAMUEL)


def g_escada(q):
    escada(q.d, q.t)
    x = 230 + 420 * ease(q.t / (q.dur + .3))
    bebe(q.d, x, PISO, .92, "engatinha", emo="feliz", t=q.t, andou=x - 230, forca=1, **SAMUEL)
    texto(q.d, 1100, 160, "12", 140, OURO, 260, 6, q.f(1))
    texto(q.d, 1100, 250, "DEGRAUS", 46, PAPEL, 300, 4, q.f(1, .2))


def g_salto(q):
    escada(q.d, q.t)
    sofa(q.d, 130, PISO - 20, 360)
    p = ease((q.t - .35) / .75)
    muda = q.f(1, 1.6, .6)
    vai = 24 * ease(q.t / .9)
    bx = 636 + vai - 40 * q.f(1, .2, .4)
    gx, gy = 150 + 330 * p + 316 * muda, PISO - 90 * (1 - p) - 230 * sin(pi * p) - 84 * sin(pi * muda)
    if muda < .5:
        q.g("gatubela", gx, gy, .44, "preocupado", alvo=(bx - 50, PISO - 90), f=q.f(1, .1, .3) * (1 - muda), olhar=12, giro=-8 * sin(2 * pi * p), sombra=p >= 1 and muda <= 0)
    bebe(q.d, bx, PISO, .92, "engatinha", emo="curioso", t=q.t, andou=406 + vai, forca=1 - ease((q.t - .5) / .5), **SAMUEL)
    if muda >= .5:
        q.g("gatubela", gx, gy, .44, "bravo", frente=-1, alvo=(bx + 80, PISO - 110), f=q.f(1, 2.3, .3), olhar=-12, sombra=muda >= 1)


def g_empurra(q):
    escada(q.d, q.t)
    p = 0
    for n in range(4):
        p += ease((q.t - .35 - .62 * n) / .42) / 4
    bx = 620 - 330 * p
    # O Samuel se vira para o outro lado e engatinha para longe da escada, com a gata empurrando por trás.
    bebe(q.d, bx, PISO, .92, "senta" if p > .95 or q.t < .3 else "engatinha", emo="curioso", t=q.t, andou=620 - bx, forca=1, frente=-1, **SAMUEL)
    q.g("gatubela", bx + 160, PISO, .44, "preocupado" if p < .9 else "feliz", frente=-1, alvo=(bx + 78, PISO - 72), f=.65 + .35 * abs(sin(5 * q.t)) if p < .98 else 0,
        olhar=-12, andou=620 - bx, forca=1 if p < .98 else 0)


def escritorio(q):
    """Escritório do depósito: arquivo, quadro de recados, prateleira com pastas e relógio."""
    d = q.d
    sala(d, "deposito")
    relogio(d, 640, 96, 46, 9)
    d.caixa(66, 70, 190, 128, "#c98a52", 8, TINTA)  # quadro de recados
    d.caixa(76, 80, 170, 108, "#e6c79a", 4)
    for n, (x, y, c) in enumerate(((92, 92, PAPEL), (150, 98, "#ffd367"), (200, 90, "#7cc3b8"), (102, 140, "#ef8fa0"), (164, 146, PAPEL))):
        d.caixa(x, y, 38, 34, c, 3, TINTA, 2)
        d.oval(x + 19, y + 3, 4, 4, VERMELHO)
    d.caixa(1004, 176, 236, 14, "#a5663f", 4, TINTA)  # prateleira
    for n, (c, h) in enumerate((("#57759b", 84), ("#cd6345", 78), ("#4d8078", 88), ("#e8a14f", 80), ("#7c6aa5", 84))):
        d.caixa(1016 + 30 * n, 176 - h, 28, h, c, 4, TINTA, 3)
        d.caixa(1022 + 30 * n, 176 - h + 16, 16, 22, PAPEL, 2)
    d.caixa(1186, 142, 34, 34, "#c97e63", 5, TINTA, 3)
    for g in (-24, 0, 24):
        with plano(d, 1203, 142, giro=g):
            d.oval(0, -18, 8, 20, "#4b8b5f", TINTA, 3)
    d.caixa(-60, 330, 150, 236, "#8a93a5", 6, TINTA)  # arquivo de aço
    for n in range(3):
        d.caixa(-48, 344 + 72 * n, 126, 60, "#a3abbb", 4, TINTA, 3)
        d.caixa(0, 366 + 72 * n, 32, 9, "#5d6675", 4, TINTA, 2)


def g_camera(q):
    """Os pais, um de cada lado da mesa, veem a gravação no computador do escritório."""
    d = q.d
    escritorio(q)
    m = q.f(1)
    q.h("pai_g", 246, PISO - 22, 1.14, "assustado" if m < .5 else "feliz", olhar=14)
    q.h("mae_g", 1034, PISO - 22, 1.12, "assustado" if m < .5 else "feliz", olhar=-14)
    tampo = PISO - 158
    d.oval(640, PISO + 6, 330, 16, "#2a1c1440")
    for j in (-1, 1):  # gaveteiros da mesa
        d.caixa(640 + j * 190 - 74, tampo + 10, 148, 150, "#a5663f", 6, TINTA)
        for n in range(2):
            d.caixa(640 + j * 190 - 62, tampo + 28 + 62 * n, 124, 52, "#c98352", 5, TINTA, 3)
            d.caixa(640 + j * 190 - 18, tampo + 48 + 62 * n, 36, 9, OURO, 4, TINTA, 2)
    d.caixa(560, tampo + 14, 160, 96, "#7c4a34", 0, TINTA)
    d.caixa(352, tampo, 576, 26, "#e0a064", 8, TINTA)
    d.caixa(612, tampo - 34, 56, 30, "#3a3f4d", 0, TINTA)  # pé do monitor
    d.caixa(566, tampo - 12, 148, 14, "#3a3f4d", 6, TINTA)
    x0, y0, w, h = 456, tampo - 268, 368, 238
    d.caixa(x0, y0, w, h, "#3a3f4d", 14, TINTA, 5)
    d.c.save()
    d.c.clipRect(sk.Rect.MakeXYWH(x0 + 13, y0 + 13, w - 26, h - 26), sk.ClipOp.kIntersect, True)
    with plano(d, 648, y0 + 128, .37, 720, 420):
        escada(d, q.t)
        z = (q.t % 2.6) / 2.6
        bx = 640 - 220 * ease(z)
        bebe(d, bx, PISO, .92, "engatinha", emo="curioso", t=q.t, andou=640 - bx, forca=1, frente=-1, **SAMUEL)
        q.g("gatubela", bx + 160, PISO, .44, "preocupado", frente=-1, olhar=-10, andou=640 - bx, forca=1)
    d.c.restore()
    d.oval(x0 + 32, y0 + 32, 7, 7, VERMELHO if q.t % 1 < .6 else "#5a2a2a")
    d.texto(x0 + 66, y0 + 32, "REC", 20, PAPEL, 60)
    d.caixa(392, tampo - 34, 36, 34, "#ef8fa0", 7, TINTA)  # caneca
    d.arco(392, tampo - 17, 11, 10, 90, 270, 5)
    for n in range(3):  # papéis
        d.caixa(842 - 3 * n, tampo - 8 - 7 * n, 66, 8, PAPEL, 2, TINTA, 2)
    if m > .02:
        q.g("gatubela", 640, PISO + 18, .34 * m + .01, "feliz")
        coracoes(d, q.t, ((548, 520), (736, 520)))


def capa_heroi(d, x, y, k, t):
    v = 14 * sin(3.1 * t)
    with plano(d, x, y, k):
        p = sk.Path().moveTo(-60, -230).lineTo(60, -230).cubicTo(170, -150, 210 + v, -80, 236 + v, 0)
        p.quadTo(110 + v, -26, 0, 4).quadTo(-110 + v, -26, -236 + v, 0).cubicTo(-190 + v, -80, -160, -150, -60, -230).close()
        d.c.drawPath(p, tinta(BRANCO, 18))
        d.c.drawPath(p, tinta(VERMELHO))
        d.c.drawPath(p, tinta(TINTA, 6))


def g_fim(q):
    raios(q.d, 640, 420, "#c0567a", "#cc6688", q.t)
    capa_heroi(q.d, 640, PISO + 10, .95, q.t)
    q.g("gatubela", 640, PISO + 14, .92, "feliz", olhar=6 * sin(1.8 * q.t))
    for n, x in enumerate((200, 1080)):
        with plano(q.d, x, 330 + 8 * sin(2 * q.t + n), q.f(0, .2 + .3 * n) + .001, giro=(-8, 8)[n]):
            q.d.caixa(-86, -150, 172, 300, TINTA, 22)
            q.d.caixa(-74, -126, 148, 252, "#7cc3e0", 6)
            q.d.pol([(-24, -34), (-24, 34), (36, 0)], PAPEL)
            q.d.coracao(0, 88, 20)
    coracoes(q.d, q.t, ((330, 380), (430, 300), (850, 300), (950, 380)))


# 2. Masha ------------------------------------------------------------------------------------
def predio(d, t, noite=True):
    ceu(d, noite)
    d.caixa(200, -60, 880, 564, "#6f7f8e" if noite else "#c9b8a0", 0, TINTA, 5)
    for j in range(5):
        for i in range(2):
            d.caixa(250 + 170 * j, 60 + 130 * i, 100, 84, OURO if (i + j) % 3 else "#35466a", 4, TINTA)
    d.caixa(540, 320, 200, 184, "#e8d6a8", 4, TINTA, 5)
    d.caixa(560, 340, 78, 162, "#8a5a3a", 3, TINTA)
    d.caixa(642, 340, 78, 162, "#8a5a3a", 3, TINTA)
    d.pol([(510, 322), (770, 322), (740, 286), (540, 286)], "#a5483f", TINTA)
    chao(d, "#dfe8f0")
    monte(d, 90, RODAPE + 40, 300, 96)
    monte(d, 1200, RODAPE + 44, 320, 104)
    monte(d, 440, RODAPE + 22, 130, 42)
    monte(d, 836, RODAPE + 22, 130, 42)
    if noite:
        capa_de_neve(d, 536, 290, 208, 20)


def entrada(d, t, aberta=0.0, dentro=None):
    """Entrada do prédio de perto, do lado de fora: porta dupla, toldo, neve no chão e montinhos dos lados.

    ``dentro`` desenha quem ainda está atrás da porta. A neve que cai é desenhada no fim da cena, com ``neve``.
    """
    d.caixa(-160, -120, 1600, 960, "#6f7f8e")
    for n in range(34):  # alguns tijolos aparentes
        x, y = -120 + (n * 211) % 1500, -20 + 36 * ((n * 5) % 14)
        d.caixa(x, y, 54, 18, "#667585", 4)
    d.caixa(-160, 440, 1600, 64, "#566472", 0, TINTA)
    for x in (110, 470):  # janelas acesas, com neve no peitoril
        d.caixa(x, 120, 170, 176, "#e8d6a8", 8, TINTA, 5)
        d.caixa(x + 12, 132, 146, 152, OURO, 4, TINTA)
        d.linha([(x + 85, 134), (x + 85, 282)], "#e8d6a8", 9, True)
        d.linha([(x + 14, 208), (x + 156, 208)], "#e8d6a8", 9, True)
        d.caixa(x - 12, 292, 194, 16, "#d8dee4", 4, TINTA)
        capa_de_neve(d, x - 8, 294, 186, 15)
    d.caixa(764, 250, 46, 84, "#c3ccd6", 7, TINTA)  # interfone
    for n in range(6):
        d.oval(777 + 20 * (n % 2), 270 + 22 * (n // 2), 5, 5, "#4a5666")
    d.caixa(840, 78, 340, 430, "#e8d6a8", 5, TINTA, 5)
    d.caixa(862, 100, 296, 408, "#f5cf8a" if aberta > .02 else "#4a3022", 2, TINTA)
    if aberta > .02:
        d.caixa(864, 396, 292, 110, "#d9a066")
        d.linha([(864, 396), (1156, 396)], TINTA, 3, True)
    if dentro:
        d.c.save()
        d.c.clipRect(sk.Rect.MakeLTRB(864, 102, 1156, 720))
        dentro()
        d.c.restore()
    for j in (-1, 1):  # as duas folhas abrem para dentro
        a, w = 1010 + j * 148, 148 * (1 - .84 * aberta)
        b = a - j * w
        d.pol([(a, 100), (b, 100 + 14 * aberta), (b, 506 - 14 * aberta), (a, 506)], "#8a5a3a", TINTA)
        if aberta < .6:
            m, l = (a + b) / 2, w * .56
            d.caixa(m - l / 2, 130, l, 150, "#27375c", 5, TINTA)
            d.caixa(m - l / 2, 312, l, 150, "#79492f", 5, TINTA, 3)
            d.oval(b + j * 15, 312, 8, 8, OURO, TINTA, 3)
    d.pol([(812, 80), (1208, 80), (1182, 40), (838, 40)], "#a5483f", TINTA)  # toldo
    capa_de_neve(d, 832, 44, 356, 24)
    d.caixa(1206, 170, 44, 62, OURO, 9, TINTA)
    d.oval(1228, 200, 120, 120, "#ffd36722")
    capa_de_neve(d, 1202, 172, 52, 14)
    chao(d, "#dfe8f0")
    d.caixa(808, RODAPE - 4, 404, 32, "#b4bcc6", 6, TINTA)
    capa_de_neve(d, 812, RODAPE + 2, 60, 12)
    capa_de_neve(d, 1148, RODAPE + 2, 60, 12)
    if aberta > .02:
        d.pol([(862, 530), (1158, 530), (1270, 720), (760, 720)], "#ffd36730")
    monte(d, 40, RODAPE + 44, 300, 104)
    monte(d, 236, RODAPE + 36, 150, 50)
    monte(d, 742, RODAPE + 28, 120, 48)
    monte(d, 1290, RODAPE + 54, 210, 96)


def hall(d, t, noite=True):
    sala(d, "russia")
    janela(d, 90, 90, 190, 180, noite, t, True)
    for n in range(8):
        d.caixa(900 + 44 * n, RODAPE - 38 * (n + 1), 520, 38 * (n + 1) + 4, ("#a9a196", "#989083")[n % 2], 0, TINTA)
    d.linha([(890, 380), (1250, 60)], "#7a4a35", 14)
    for n in range(4):
        d.linha([(912 + 88 * n, 366 - 78 * n), (912 + 88 * n, 470 - 76 * n)], "#7a4a35", 7)
    for n in range(6):
        d.caixa(380 + 62 * (n % 3), 130 + 62 * (n // 3), 56, 56, "#8a93a5", 4, TINTA)
        d.texto(408 + 62 * (n % 3), 158 + 62 * (n // 3), str(n + 1), 24, PAPEL, 40)


def m_predio(q):
    predio(q.d, q.t)
    q.g("masha", 640, PISO + 8, .72, "feliz" if q.f(0, 1.8) > .5 else "curioso", olhar=8 * sin(1.6 * q.t))
    neve(q.d, q.t)


def tigela(d, x, y, k=1.0):
    with plano(d, x, y, k):
        for a, b in ((-22, 0), (20, 1), (0, -8)):
            d.oval(a, -34 + b, 16, 12, "#c9702c", TINTA, 3)
        d.pol([(-46, -34), (46, -34), (34, 0), (-34, 0)], VERMELHO, TINTA)
        d.pata(0, -12, .42, PAPEL)


def m_vizinhos(q):
    hall(q.d, q.t, False)
    q.h("vizinha", 300, k=1.12, olhar=10)
    q.h("vizinho", 1010, k=1.14, olhar=-10, acao="acenar")
    q.g("masha", 620, PISO + 10, .37, "feliz", olhar=8)
    tigela(q.d, 740, PISO + 20, .72 * (q.f(0, .6) + .001))
    coracoes(q.d, q.t, ((620, 400), (500, 330), (800, 330)))


def m_noite(q):
    predio(q.d, q.t)
    q.g("masha", 640, PISO + 4, .5, "preocupado")
    neve(q.d, q.t)
    termometro(q.d, 1030, 420, 1.25, .8 - .72 * q.f(1, .2, 1.4))
    texto(q.d, 1030, 510, "ABAIXO DE ZERO", 34, PAPEL, 340, 4, q.f(1, 1.2))


def m_caixa(q):
    entrada(q.d, q.t)
    caixa_papelao(q.d, 800, PISO + 10, 280, 120)
    caixa_papelao(q.d, 800, PISO + 10, 280, 120, True)
    x, a, f = q.anda(120, 500, q.falas[1] - .5, q.dur - .3)
    q.g("masha", x, PISO + 8, .58, "curioso", olhar=12, andou=a, forca=f)
    texto(q.d, 800, 330, "?", 120, OURO, 200, 6, q.f(0, .8), 6 * sin(2 * q.t))
    neve(q.d, q.t)


def m_dentro(q):
    d = q.d
    d.caixa(-160, -120, 1600, 960, "#dfe8f0")  # a caixa está na neve
    for n in range(12):
        x, y = (n * 331) % 1280, 30 + (n * 197) % 700
        d.linha([(x - 34, y), (x, y - 9), (x + 34, y)], "#c3d0dd", 6)
    d.c.save()
    d.c.clipRect(sk.Rect.MakeLTRB(170, 20, 1110, 640), sk.ClipOp.kDifference, True)
    neve(d, q.t)
    d.c.restore()
    d.caixa(170, 20, 940, 620, "#8d5a37", 12, TINTA, 7)
    d.caixa(224, 74, 832, 512, "#c98a52", 8, TINTA, 5)
    d.caixa(268, 112, 744, 436, "#e8dcc6", 60)
    bebe(d, 512, 430, 1.65, "enrolado", ROUPA["masha"], "curioso" if q.f(1) < .5 else "feliz", q.t, olhar=4 * sin(q.t), sombra=False, de_cima=True, alcanca=1.0)
    f = q.f(1, 1.2)
    if f > .02:
        with plano(d, 890, 262, 1.4 * f, giro=5):
            for n in range(3):
                d.caixa(-86, 26 - 34 * n, 150, 38, BRANCO, 12, TINTA)
                d.linha([(-60, 45 - 34 * n), (40, 45 - 34 * n)], "#7cc3e0", 6)
        with plano(d, 880, 480, 1.75 * f, giro=-12):
            d.caixa(-26, -70, 52, 96, "#dff0f4", 16, TINTA)
            d.caixa(-26, -30, 52, 56, PAPEL, 14, TINTA)
            d.caixa(-20, -88, 40, 22, "#ef8fa0", 6, TINTA)
            d.oval(0, -96, 11, 13, "#e6b97f", TINTA, 3)


def m_pensa(q):
    entrada(q.d, q.t)
    q.g("masha", 640, PISO + 26, 1.0 + .05 * q.u, "preocupado", olhar=9 * sin(1.5 * q.t))
    for n, (x, y) in enumerate(((300, 260), (985, 220), (1080, 380))):
        texto(q.d, x, y + 8 * sin(3 * q.t + n), "?", 130 - 24 * n, OURO, 200, 6, q.f(0, .2 + .2 * n), 8 * sin(2 * q.t + n))
    neve(q.d, q.t)


def m_abraco(q):
    """A Masha entra na caixa, deita junto da cabeça do bebê, lambe a bochecha dele e mia."""
    d = q.d
    entrada(d, q.t)
    entra, deita = q.f(0, .1, .8), q.f(1, 0, .6)
    perto = q.f(2, .1, .4) * (1 - q.f(3, .1, .4))
    mia = q.mia("masha")
    ciclo = (.5 - .5 * cos(2 * pi * 1.35 * q.t)) * (1 - mia)
    caixa_papelao(d, 640, PISO + 14, 640, 210)
    x, y = 180 + 640 * entra - 14 * deita, PISO - 30 * entra - 150 * sin(pi * entra)
    # A cabeça da gata fica encostada na do bebê, por trás; a língua curta alcança a bochecha.
    pos = (x - 146 * perto, y - 22 * (1 - deita) - (63 - 9 * ciclo + 6 * mia) * perto)
    if entra > .55:
        with plano(d, *pos, giro=-(5 * deita + (9 + 3 * ciclo - 5 * mia) * perto)):
            q.g("masha", 0, 0, .66, "feliz" if mia < .04 else "curioso", frente=-1, olhar=-13, sombra=False)
    bebe(d, 522, PISO - 90, 1.16, "enrolado", ROUPA["masha"], "curioso" if deita < .8 else ("feliz" if q.f(2) > .5 else "dorme"), q.t, sombra=False, frente=-1)
    if perto > .3:
        q.dr.atores["masha"].lambe(d, perto * (.15 + .85 * ciclo) * (mia < .04), mia)
    caixa_papelao(d, 640, PISO + 14, 640, 150, True)
    if entra <= .55:
        q.g("masha", x, y, .5 + .16 * entra, "curioso", olhar=12, sombra=entra <= 0)
    ondas(d, 880, 330, q.t, 1, 1.0, forca=mia)
    if deita > .5:
        coracoes(d, q.t, ((420, 330), (520, 280)))
    neve(d, q.t)


def saco_lixo(d, x, y, k=1.0):
    with plano(d, x, y, k):
        d.oval(0, 0, 44, 50, "#3b4a44", TINTA)
        d.pol([(-14, -44), (14, -44), (24, -70), (-24, -70)], "#3b4a44", TINTA)
        d.linha([(-20, -14), (-10, 20)], "#5d7068", 6)


def m_vizinha(q):
    """A porta abre, a vizinha sai do prédio com o lixo e ouve a gata do lado de fora."""
    para, abre = q.f(1), ease((q.t - .15) / .5)
    ini, fim = .75, q.falas[1]
    p = ease((q.t - ini) / (fim - ini))
    x, y, k = 1010 - 130 * p, RODAPE + 16 + (PISO - RODAPE - 16) * p, .96 + .2 * p

    def ela():
        q.h("vizinha", x, y, k, "feliz" if para < .5 else "curioso", olhar=-12 * p, andou=170 * p, forca=min(1, 3 * sin(pi * p)))
        saco_lixo(q.d, x + 90 * k, y - 90 * k + 3 * sin(14 * p), .86 * k)

    entrada(q.d, q.t, abre, ela if p <= .04 else None)
    if p > .04:
        ela()
    caixa_papelao(q.d, 350, PISO + 10, 250, 100)
    q.g("masha", 385, PISO - 18, .36, "preocupado", olhar=12, sombra=False)
    caixa_papelao(q.d, 350, PISO + 10, 250, 80, True)
    ondas(q.d, 470, 480, q.t, 1, 1.2, forca=q.mia())
    texto(q.d, 640, 250, "MIAU!", 78, PAPEL, 400, 6, q.f(1, .3) * (1 + .05 * sin(8 * q.t)), -6)
    neve(q.d, q.t)


def m_acha(q):
    d = q.d
    entrada(d, q.t, 1)
    q.h("vizinha", 960, PISO, 1.16, "assustado", olhar=-12)
    caixa_papelao(d, 560, PISO + 12, 360, 126)
    bebe(d, 494, PISO - 50, .74, "enrolado", ROUPA["masha"], "feliz", q.t, sombra=False)
    q.g("masha", 640, PISO - 16, .42, "feliz", frente=-1, olhar=-10, sombra=False)
    caixa_papelao(d, 560, PISO + 12, 360, 90, True)
    texto(d, 810, 200, "!", 140, OURO, 200, 6, q.f(0, .9), 8)
    if q.f(1) > .5:
        coracoes(d, q.t, ((480, 400), (600, 360)))
    neve(d, q.t)


def m_ambulancia(q):
    predio(q.d, q.t)
    x, a, f = q.anda(640, 800, 0, q.falas[1])
    ambulancia(q.d, 1040, PISO - 6, q.t, 1.0)
    pega(q, "socorro", x, PISO + 6, 1.1, roupa=ROUPA["masha"], emo="feliz")
    gx, a, f = q.anda(200, 520, q.falas[1] - .6, q.dur - .4)
    q.g("masha", gx, PISO + 14, .35, "preocupado", olhar=12, andou=a, forca=f)
    neve(q.d, q.t)


def m_medico(q):
    hospital(q.d, q.t)
    pega(q, "medica", 560, PISO, 1.16, roupa=ROUPA["masha"], emo="feliz")
    q.h("socorro", 220, PISO, 1.1, olhar=8)
    coracoes(q.d, q.t, ((520, 170), (640, 260), (420, 260)))
    f = q.f(1, .3)
    balao(q.d, 960, 330, 190, 170, f, ((740, 470, 18), (776, 440, 26)))
    if f > .9:
        q.g("masha", 960, 460, .5, "feliz", sombra=False)
        q.d.coracao(1090, 250, 22 + 3 * sin(5 * q.t))


def m_fim(q):
    hall(q.d, q.t, False)
    q.h("vizinha", 240, k=1.1, olhar=10)
    q.h("vizinho", 1080, k=1.12, olhar=-10)
    q.g("masha", 650, PISO + 14, .44, "feliz", olhar=6 * sin(1.6 * q.t))
    for n, x in enumerate((470, 545, 755, 830)):
        tigela(q.d, x, PISO + 24, .72 * q.f(0, .5 + .25 * n, .3) + .001)
    coracoes(q.d, q.t, ((540, 380), (650, 320), (760, 380)))


# 3. Colônia ----------------------------------------------------------------------------------
ALEMAS = ("#f0dfbf", "#e8c9a0", "#efe6d2", "#d9b48f")


def rua_alema(d, t):
    ceu(d)
    for j in (-1, 1):  # as torres da catedral, ao longe
        d.pol([(700 + j * 46 - 32, 330), (700 + j * 46 + 32, 330), (700 + j * 46 + 26, 170), (700 + j * 46, 50), (700 + j * 46 - 26, 170)], "#23314f")
    casas(d, ALEMAS, True, 1, True, True)
    chao(d, "#d3dfeb")
    for x, w, h in ((60, 280, 92), (300, 130, 42), (980, 150, 48), (1220, 300, 100)):
        monte(d, x, RODAPE + 38, w, h)


def soleira(d, t, aberta=0.0):
    """Fachada de perto: porta, degrau e luz da rua."""
    d.caixa(-160, -120, 1600, 960, "#b59f7f")
    for x in (90, 420, 1010, 1250):
        d.linha([(x, -100), (x, RODAPE)], "#4a3328", 26, True)
    for y in (90, 330):
        d.linha([(-160, y), (420, y)], "#4a3328", 26, True)
        d.linha([(1010, y), (1440, y)], "#4a3328", 26, True)
    d.linha([(104, 318), (408, 102)], "#4a3328", 20, True)
    d.caixa(560, 30, 330, 476, PAPEL, 6, TINTA, 5)
    d.caixa(586, 56, 278, 450, "#f5cf8a" if aberta > .02 else "#2f5a52", 3, TINTA)
    w = 278 * (1 - .82 * aberta)
    d.pol([(864, 56), (864 - w, 56 + 16 * aberta), (864 - w, 506 + 20 * aberta), (864, 506)], "#3f7a6c", TINTA, 5)
    if aberta < .5:
        d.caixa(864 - w + 26, 92, w - 52, 120, "#27375c", 5, TINTA)
        d.oval(864 - w + 26, 300, 12, 12, OURO, TINTA, 3)
    capa_de_neve(d, 556, 36, 338, 20)
    chao(d, "#d3dfeb")
    d.caixa(500, RODAPE - 4, 450, 44, "#a9a196", 6, TINTA)
    capa_de_neve(d, 504, RODAPE + 2, 78, 13)
    capa_de_neve(d, 868, RODAPE + 2, 78, 13)
    d.caixa(1090, 150, 70, 100, OURO, 12, TINTA)
    capa_de_neve(d, 1084, 154, 82, 17)
    monte(d, 60, RODAPE + 44, 320, 104)
    monte(d, 400, RODAPE + 32, 150, 48)
    monte(d, 1236, RODAPE + 48, 330, 116)
    d.oval(1125, 200, 150, 150, "#ffd36722")
    if aberta > .02:
        d.pol([(586, 540), (864, 540), (980, 720), (480, 720)], "#ffd36738")


def trouxa(q, x, y, k=1.15, emo="triste"):
    """Cesto com o bebê na manta."""
    d = q.d
    bebe(d, x, y - 26 * k, .92 * k, "enrolado", ROUPA["colonia"], emo, q.t, sombra=False)
    with plano(d, x + 14 * k, y, k):
        d.pol([(-136, -44), (142, -44), (120, 4), (-114, 4)], "#c98a52", TINTA)
        for n in range(8):
            d.linha([(-108 + 32 * n, -38), (-100 + 30 * n, -2)], "#9a6336", 4)
        d.linha([(-142, -44), (148, -44)], "#e0a064", 13)


def c_nome(q):
    d = q.d
    raios(d, 640, 380, "#4d6f7c", "#577c8a", q.t)

    def silhueta():
        with plano(d, 0, 60, .46):
            for j in (-1, 1):
                d.pol([(j * 160, -300), (j * 140, -440), (j * 60, -350)], "#4a4152")
            d.oval(0, -260, 184, 144, "#4a4152")
            d.oval(0, -60, 118, 130, "#4a4152")
        d.texto(0, -56, "?", 130, OURO, 100, 4)
    jornal(d, 640, 350 + 6 * sin(1.4 * q.t), 1.12, "GATO SALVA BEBÊ", -4, silhueta)


def c_rua(q):
    rua_alema(q.d, q.t)
    f = q.f(1, 1.2)
    texto(q.d, 640, 190, "COLÔNIA, 2006", 72, PAPEL, 700, 6, q.f(0, .5) * (1 - q.f(1)))
    d = q.d
    d.caixa(579, 366, 86, 138, PAPEL, 3, TINTA)  # porta entre as vigas da casa do meio
    d.caixa(587, 374, 70, 130, "#3f7a6c", 3, TINTA)
    d.caixa(597, 386, 50, 40, "#27375c", 3, TINTA, 3)
    d.oval(647, 444, 5, 5, OURO, TINTA, 2)
    d.caixa(566, RODAPE - 4, 112, 18, "#a9a196", 5, TINTA)
    if f > .02:
        with plano(d, 622, RODAPE + 26, .62 * f):
            bebe(d, 0, -14, .56, "enrolado", ROUPA["colonia"], "dorme", q.t, sombra=False)
            d.pol([(-70, -26), (84, -26), (70, 4), (-56, 4)], "#c98a52", TINTA)
    neve(q.d, q.t)


def c_porta(q):
    soleira(q.d, q.t)
    trouxa(q, 700, PISO + 4, .8)
    if len(q.falas) and any(p in q.dr.tl["cenas"][q.ordem]["legenda"] for p in ("sozinho", "alone")):
        f = q.f(0, 1.5, .6)
        q.g("colonia", 1470 - 480 * f, PISO + 14, .42, "curioso", frente=-1, olhar=-12, andou=480 * f, forca=min(1, 3 * sin(pi * f)))
    else:
        termometro(q.d, 230, 440, 1.2, .8 - .66 * ease(q.t / 1.6))
        texto(q.d, 230, 520, "0 °C", 44, PAPEL, 240, 4, q.f(0, .8))
    neve(q.d, q.t)


def zzz(q, x, y):
    for n in range(3):
        f = (q.t * .45 + n / 3) % 1
        q.d.texto(x + 60 * f, y - 120 * f, "z", 34 + 36 * f, PAPEL, 90)


def dormindo(q, ator, cara="curioso", x=640, acorda=0.0, cor="#6f86b8"):
    """Pessoa deitada, com a coberta até o queixo. Com ``acorda``, só abre os olhos: continua deitada."""
    d = q.d
    cama(d, x, PISO + 10, 1.3, cor)
    d.c.save()
    d.c.clipRect(sk.Rect.MakeLTRB(-100, -100, x - 96, PISO - 98))
    aberto = acorda >= .5
    with plano(d, x - 262, PISO - 212, 1.0, giro=-80):
        figura(q.dr, d, ator, 0, 262, .94, q.t, q.dur + 9, cara if aberto else "feliz", "parar" if aberto else "dormir",
               maos=(("ang", 4, -4), ("ang", 4, -4)), sombra=False, olhar=8 * aberto)
    d.c.restore()
    cama(d, x, PISO + 10, 1.3, cor, True)


def c_dorme(q):
    sala(q.d, "colonia", True)
    janela(q.d, 900, 80, 220, 200, True, q.t, True)
    dormindo(q, "dono", x=600)
    zzz(q, 420, 280)


def c_mia(q):
    soleira(q.d, q.t)
    trouxa(q, 700, PISO + 4, .8, "curioso")
    forte = 1 + .5 * q.f(1, .2) + .5 * q.f(1, 1.3)
    q.g("colonia", 930, PISO + 12, .42, "preocupado", frente=-1, olhar=-8, giro=7 * q.mia())
    for x, lado in ((850, -1), (1010, 1)):
        ondas(q.d, x, 490, q.t, lado, .9 * forte, forca=q.mia())
    for n, (x, y, s) in enumerate(((300, 250, 62), (1050, 220, 84), (330, 420, 100))):
        texto(q.d, x, y, "MIAU!", s, PAPEL, 400, 6, (q.f(0, .6) if n == 0 else q.f(1, .1 + 1.2 * (n - 1))) * (1 + .04 * sin(9 * q.t + n)), -8 + 8 * n)
    neve(q.d, q.t)


def c_dorme2(q):
    sala(q.d, "colonia", True)
    janela(q.d, 900, 80, 220, 200, True, q.t, True)
    a = q.f(1, .1, .6)
    dormindo(q, "dono", "curioso", 600, a)
    for n in range(2):
        texto(q.d, 980 + 90 * n, 330 + 60 * n, "miau!", 48, OURO, 200, 4, (.7 + .3 * sin(5 * q.t + 2 * n)), 8)
    texto(q.d, 640, 170, "?", 140, OURO, 200, 6, q.f(0, .4) * (1 - a), 6 * sin(2 * q.t))


def c_abre(q):
    a = ease((q.t - .3) / .8)
    soleira(q.d, q.t, a)
    if a > .4:
        q.d.c.save()
        q.d.c.clipRect(sk.Rect.MakeLTRB(590, 60, 864 - 278 * (1 - .82 * a) if a < 1 else 814, 512))
        q.h("dono", 700, PISO - 86, 1.0, "curioso" if q.f(1) < .5 else "assustado", olhar=-8, sombra=False)
        q.d.c.restore()
    trouxa(q, 600, PISO + 16, .8, "curioso")
    q.g("colonia", 905, PISO + 18, .4, "feliz" if q.f(1) > .5 else "curioso", frente=-1, olhar=-12)
    texto(q.d, 940, 160, "!", 140, OURO, 200, 6, q.f(1, .2), 8)
    neve(q.d, q.t)


def c_hospital(q):
    hospital(q.d, q.t, 5)
    pega(q, "medica", 440, PISO, 1.18, roupa=ROUPA["colonia"], emo="feliz" if q.f(1) > .5 else "dorme")
    if q.f(1) > .5:
        coracoes(q.d, q.t, ((300, 260), (580, 260), (640, 360)))


def medalha(d, x, y, k):
    """Fita curta presa ao peito, para não subir na cabeça do gato."""
    with plano(d, x, y, k):
        d.pol([(-17, -44), (17, -44), (9, 0), (-9, 0)], VERMELHO, TINTA)
        d.oval(0, 16, 27, 27, OURO, TINTA)
        d.pata(0, 22, .56, "#a86a1a")


def c_fim(q):
    rua_alema(q.d, q.t)
    gx, k = 672, .46
    alvo = (gx - 34 + 15 * sin(3.4 * q.t), PISO + 10 - 398 * k - 5 * abs(cos(3.4 * q.t)))
    lx, ly = 230 + (alvo[0] - 500) / 1.2, 400 + (alvo[1] - PISO) / 1.2
    q.h("policial", 500, PISO, 1.2, "feliz", olhar=9, maos=(None, ((lx, ly), 1)))
    q.g("colonia", gx, PISO + 10, k, "feliz", olhar=-6)
    medalha(q.d, gx + 21, PISO - 40, .5 * q.f(0, 1.4) + .001)
    carinho(q, "policial", 500, PISO, 1.2, 1, alvo)
    texto(q.d, 800, 180, "HERÓI!", 90, OURO, 500, 6, q.f(0, 1.9), -4)
    coracoes(q.d, q.t, ((690, 380), (780, 340)))
    neve(q.d, q.t)


# 4. Spuds ------------------------------------------------------------------------------------
IRLANDA = ("#b8503f", "#5d8a7a", "#c99a4a", "#6f86b8")


def s_rua(q):
    ceu(q.d)
    casas(q.d, IRLANDA, True, 2)
    chao(q.d, "#5a6474")
    f = q.f(0, 1.5, .8)
    q.h("brendan", 1500 - 560 * f, PISO, 1.16, "feliz", olhar=-10, andou=560 * f, forca=min(1, 3 * sin(pi * f)))
    q.g("spuds", 640, PISO + 12, .42, "curioso" if f < .8 else "feliz", olhar=12 * f)
    if f > .9:
        coracoes(q.d, q.t, ((680, 400), (760, 340)))


def sala_natal(q, noite=False):
    sala(q.d, "natal", noite)
    janela(q.d, 90, 90, 190, 180, True, q.t, True)
    for n in range(20):
        x = -40 + 70 * n
        q.d.oval(x, 46 + 18 * sin(n * 1.1), 9, 11, (VERMELHO, OURO, "#7cc3e0", "#7fb069")[n % 4] if sin(3 * q.t + n) > -.5 else PAPEL, TINTA, 3)
    pinheiro(q.d, 1130, PISO - 16, 1.18, q.t)
    presente(q.d, 1010, PISO + 6, 88, 70, "#5d8a7a")
    presente(q.d, 1220, PISO + 12, 100, 84, "#7c6aa5")


def s_natal(q):
    sala_natal(q)
    q.h("s3", 120, PISO - 6, .9)
    q.h("s2", 312, PISO - 6, .94)
    q.h("brendan", 716, PISO - 6, .94)
    q.h("s4", 890, PISO + 4, .74, acao="acenar")
    pega(q, "s1", 514, PISO, .94, roupa=ROUPA["spuds"], emo="dorme")
    q.g("spuds", 616, PISO + 30, .32, "feliz")
    texto(q.d, 514, 210, "1 semana", 44, PAPEL, 260, 4, q.f(1, 1.2), -4)


def cozinha(q, noite=True):
    """O fogão ocupa o vão de 452 a 870, na mesma altura da bancada, com a coifa em cima."""
    d = q.d
    sala(d, "cozinha", noite)
    e = .62 if noite else 1
    for x in (-60, 920):
        d.caixa(x, 60, 420, 150, escurecer("#c9774a", e), 6, TINTA)
        for n in range(3):
            d.caixa(x + 14 + 134 * n, 74, 122, 122, escurecer("#dc8d5c", e), 5, TINTA, 3)
            d.oval(x + 122 + 134 * n, 170, 6, 6, OURO, TINTA, 2)
    for i in range(7):  # azulejos atrás do fogão
        for j in range(3):
            d.caixa(452 + 54 * i, 218 + 33 * j, 52, 31, escurecer(("#e9f0ea", "#cfe0da")[(i + j) % 2], e), 3)
    d.caixa(596, -40, 88, 130, escurecer("#b9c0c8", e), 0, TINTA)
    d.pol([(560, 90), (720, 90), (780, 160), (500, 160)], escurecer("#cfd4da", e), TINTA, 5)
    d.caixa(494, 156, 292, 20, escurecer("#aab2ba", e), 4, TINTA)
    d.caixa(-80, 330, 1500, 236, escurecer("#c9774a", e), 4, TINTA)
    for x in (-40, 130, 300, 830, 1000, 1170):
        d.caixa(x, 372, 152, 180, escurecer("#dc8d5c", e), 6, TINTA, 3)
        d.oval(x + 132, 420, 6, 6, OURO, TINTA, 2)
    d.caixa(-100, 312, 1540, 30, escurecer("#e9dcc0", e), 4, TINTA)
    for n, x in enumerate((180, 232, 284)):  # potes
        d.caixa(x, 262 + 8 * n, 44, 50 - 8 * n, escurecer(("#d9695f", "#5fa8a0", "#e8cf7a")[n], e), 8, TINTA, 3)
        d.caixa(x + 4, 252 + 8 * n, 36, 12, escurecer("#f0e3cc", e), 4, TINTA, 2.5)
    d.pol([(950, 270), (1040, 270), (1030, 312), (960, 312)], escurecer("#f0e3cc", e), TINTA)  # fruteira
    for n in range(3):
        d.oval(970 + 25 * n, 262 - 6 * (n % 2), 17, 16, escurecer(("#d9695f", "#e8a14f", "#7fb069")[n], e), TINTA, 3)


FOGAO = dict(x=640, y=PISO - 32, k=.65)


def forno(q, x, y, k, pinga=0.0):
    d = q.d
    with plano(d, x, y, k):
        d.caixa(-190, -400, 380, 404, "#cfd4da", 12, TINTA, 5)
        for n in range(4):
            d.oval(-126 + 84 * n, -366, 16, 16, TINTA)
        d.caixa(-160, -330, 320, 250, "#4a2a26", 12, TINTA, 5)
        brilho = .5 + .5 * sin(3 * q.t)
        d.oval(0, -110, 140, 34, "#ff9a3c%02x" % round(90 + 60 * brilho))
        d.linha([(-146, -138), (146, -138)], "#8a93a5", 6)
        d.oval(0, -190, 96, 62, "#c9773a", TINTA, 5)
        for j in (-1, 1):
            d.oval(j * 84, -168, 34, 25, "#b8662e", TINTA)
            d.oval(j * 116, -154, 12, 12, PAPEL, TINTA, 3)
        d.oval(-30, -214, 30, 13, "#e09a5a")
        if pinga:
            for n in range(3):
                f = (q.t * .9 + n / 3) % 1
                d.oval(-50 + 50 * n, -134 + 38 * f * f, 6, 9, OURO, TINTA, 2)
        d.caixa(-120, -66, 240, 14, "#8a93a5", 7, TINTA, 3)


def s_forno(q):
    cozinha(q, False)
    forno(q, **FOGAO)
    q.d.caixa(690, 276, 70, 34, "#7c9fd0", 8, TINTA, 3)
    q.d.linha([(756, 290), (790, 284)], TINTA, 8)
    for n in range(3):
        f = (q.t * .4 + n / 3) % 1
        q.d.tracado(sk.Path().moveTo(600 + 40 * n, 290 - 70 * f).quadTo(616 + 40 * n, 272 - 70 * f, 600 + 40 * n, 250 - 70 * f), "#ffffff88", 9 * sin(pi * f) + .1)


def s_casa(q):
    ceu(q.d)
    d = q.d
    casas(d, IRLANDA, True, 1, neva=True)
    chao(d, "#dfe8f0")
    d.caixa(400, 170, 480, 340, "#8a4438", 4, TINTA, 5)
    d.pol([(360, 172), (920, 172), (800, 30), (480, 30)], "#eef4f8", TINTA, 5)
    d.caixa(590, 340, 100, 168, "#2f5a52", 5, TINTA)
    for n, x in enumerate((440, 740)):
        for m, y in enumerate((210, 370)):
            liga = q.t < q.falas[0] + .3 + .35 * (n + 2 * m)
            d.caixa(x, y, 100, 92, OURO if liga else "#2c3a5c", 4, TINTA, 5)
            d.linha([(x + 50, y), (x + 50, y + 92)], TINTA, 4)
    neve(d, q.t)


def s_fumaca(q):
    cozinha(q)
    forno(q, pinga=1, **FOGAO)
    fumaca(q.d, q.t, .1 + .9 * q.f(1, 0, 2.2))


def s_percebe(q):
    with plano(q.d, 560, 400, 1.42, 520, 400):  # fundo ampliado: a câmera está perto do gato
        sala_natal(q, True)
    q.g("spuds", 560, PISO + 40, .76, "curioso" if q.f(1, 1) < .5 else "assustado", olhar=11 * q.f(1, .6), giro=5 * q.f(1, .8))
    fumaca(q.d, q.t, .35 * q.f(1) + .12)
    texto(q.d, 800, 260, "!", 150, OURO, 200, 6, q.f(1, 1.1), 8)


def corredor(q, nome, desl, noite=True):
    sala(q.d, nome, noite, desl)
    for n in range(6):
        x = 200 + 520 * n - desl
        if n % 2:
            q.d.caixa(x, 120, 190, 384, "#6a4a3a", 5, TINTA, 5)
            q.d.caixa(x + 24, 146, 142, 140, "#5a3d30", 5, TINTA, 3)
            q.d.oval(x + 166, 320, 10, 10, OURO, TINTA, 3)
        else:
            quadro_parede(q.d, x + 90, 220, ("#c97e63", "#4b8078", "#8a5f95")[n // 2], 1.2)


def corre(q, ator, x, desl, k=.72, emo="assustado", frente=1):
    p = 12 * abs(sin(desl / 46))
    q.g(ator, x, PISO + 14 - p, k, emo, andou=desl, forca=1, olhar=12, giro=5, frente=frente)
    for n in range(3):
        y = 430 + 50 * n
        a = (q.t * 3 + n * .4) % 1
        q.d.linha([(x - frente * (210 + 70 * a), y), (x - frente * (270 + 70 * a), y)], "#fff5da90", 7)


def s_corre(q):
    desl = 420 * q.t
    corredor(q, "natal", desl)
    corre(q, "spuds", 600, desl)
    fumaca(q.d, q.t, .3)


def s_pula(q):
    d = q.d
    sala(d, "natal", True)
    janela(d, 940, 70, 200, 190, True, q.t, True)
    acorda = q.f(2, .2, .5)
    dormindo(q, "brendan", "assustado", 620, acorda, "#5d8a7a")
    ini = q.falas[0]
    sobe = ease((q.t - ini) / .7)
    saltos = [q.falas[0] + 1.35] + [q.falas[1] + a for a in (.1, 1.15, 2.1)]
    alto = max(max(0, 1 - ((q.t - s - .28) / .28) ** 2) for s in saltos)
    x = 1180 - 520 * sobe
    y = PISO + 14 - 282 * sobe - 120 * sin(pi * sobe) * (sobe < 1) - 84 * alto * (acorda < .5)
    q.g("spuds", x, y, .4, "preocupado", frente=-1, olhar=-11, sombra=False, giro=4 * alto)
    for s in saltos:
        z = pulso(q.t, s + .58, .18)
        if z > .05 and acorda < .5:
            texto(d, 880, 250, "TUM!", 70, OURO, 300, 6, z, -8)
    texto(d, 400, 150, "?", 120, OURO, 200, 6, acorda, 6 * sin(2 * q.t))
    fumaca(d, q.t, .22)


def s_ve(q):
    cozinha(q)
    forno(q, pinga=1, **FOGAO)
    fumaca(q.d, q.t, 1)
    x, a, f = q.anda(1330, 1030, 0, 1.4)
    q.h("brendan", x, PISO + 6, 1.18, "assustado", olhar=-12, andou=a, forca=f)
    q.g("spuds", x - 170, PISO + 20, .35, "preocupado", olhar=-8, frente=-1)
    fumaca(q.d, q.t + 9, .4)


def s_fora(q):
    d = q.d
    ceu(d)
    casas(d, IRLANDA, True, 1, neva=True)
    chao(d, "#dfe8f0")
    q.h("s3", 110, PISO - 4, .92)
    q.h("s2", 304, PISO - 6, .96)
    q.h("brendan", 712, PISO - 4, .96)
    q.h("s4", 888, PISO + 4, .76)
    f = q.f(1, .2)
    pega(q, "s1", 508, PISO + 2, .96 + .04 * f, roupa=ROUPA["spuds"], emo="dorme" if f < .5 else "feliz")
    g = q.f(2) if len(q.falas) > 2 else 0
    q.g("spuds", 1080, PISO + 18, .36 + .05 * g, "feliz")
    if g > .02:
        ondas(d, 1150, 500, q.t, 1, 1.0, OURO, g)
        ondas(d, 1010, 500, q.t, -1, 1.0, OURO, g)
    if f > .4:
        coracoes(d, q.t, ((508, 190), (620, 240)))
    neve(d, q.t)


def s_premio(q):
    palco_premio(q.d, q.t)
    confete(q.d, q.t)
    q.g("spuds", 480, PISO + 14, .86, "feliz", olhar=8)
    trofeu(q.d, 850, PISO + 4, 1.6 * q.f(0, .5) + .02, 3 * sin(2.4 * q.t))
    texto(q.d, 640, 130, "FINALISTA", 84, OURO, 700, 6, q.f(0, 1))


def s_fim(q):
    """O Spuds escondido no presente: primeiro as orelhas, depois a cabeça."""
    d = q.d
    sala_natal(q)
    q.h("brendan", 860, PISO, 1.12, "curioso" if q.f(0, 1.5) < .5 else "feliz", olhar=-10)
    p = (q.t - q.falas[0] - 1.5) / .55
    sobe = 0 if p <= 0 else ease(p) + .13 * sin(pi * min(1, max(0, p - .55) / .9))
    treme = 5 * sin(26 * q.t) * pulso(q.t, q.falas[0] + .7, .3)
    d.caixa(400, PISO - 150, 250, 60, "#7f2c30")
    d.c.save()
    d.c.clipRect(sk.Rect.MakeLTRB(0, -100, 1280, PISO - 20))
    q.g("spuds", 525 + treme, PISO + 64 - 112 * sobe, .52, "feliz", olhar=6 * sin(1.7 * q.t), sombra=False, cauda=0)
    d.c.restore()
    d.caixa(400, PISO - 132, 250, 150, VERMELHO, 5, TINTA)
    d.caixa(501, PISO - 132, 48, 148, OURO)
    d.caixa(388, PISO - 142, 274, 26, "#cf4a40", 6, TINTA)
    d.caixa(501, PISO - 139, 48, 20, OURO)
    with plano(d, 330, PISO + 12, giro=-68):  # a tampa, encostada
        d.caixa(0, -16, 150, 30, "#cf4a40", 6, TINTA)
        d.caixa(60, -13, 30, 24, OURO)
    if sobe > .8:
        coracoes(d, q.t, ((430, 300), (620, 300), (740, 200)))


# 5. Mumbai -----------------------------------------------------------------------------------
INDIA = ("#e8a14f", "#d9695f", "#5fa8a0", "#c97ba8", "#e8cf7a")


def rua_india(d, t):
    ceu(d, False)
    casas(d, INDIA, False, 1)
    for n in range(22):  # bandeirinhas
        x = -80 + 66 * n
        d.pol([(x, 150 + 26 * sin(n * .7)), (x + 40, 150 + 26 * sin(n * .7)), (x + 20, 196 + 26 * sin(n * .7))], INDIA[n % 5], TINTA, 3)
    for x in (60, 1220):
        d.caixa(x - 14, 240, 28, 264, "#7a5a3a", 4, TINTA)
        for n in range(7):
            a = -pi / 2 + (n - 3) * .5
            d.pol([(x, 244), (x + 130 * cos(a), 244 + 92 * sin(a) + 26), (x + 96 * cos(a + .16), 244 + 74 * sin(a + .16) + 30)], "#4f8a5d", TINTA, 3)
    chao(d, "#c7ab8c")


def grade(d, x, y, k=1.0):
    with plano(d, x, y, k):
        d.oval(0, 0, 158, 46, "#9aa5ab", TINTA, 5)
        d.oval(0, 0, 134, 35, "#171d30", TINTA, 5)
        for n in range(-3, 4):
            h = 33 * (1 - (n * 34 / 134) ** 2) ** .5
            d.linha([(n * 34, -h), (n * 34, h)], "#8299a4", 9)


def bueiro_aberto(d, x, y, frente=False):
    """O buraco sem a tampa. Com ``frente``, só a beirada de baixo, que passa por cima de quem sai de dentro."""
    if not frente:
        d.oval(x, y, 178, 52, "#9aa5ab", TINTA, 5)
        d.oval(x, y, 150, 38, "#171d30", TINTA, 5)
        return
    aro = sk.Path().addOval(sk.Rect.MakeLTRB(x - 178, y - 52, x + 178, y + 52)).addOval(sk.Rect.MakeLTRB(x - 150, y - 38, x + 150, y + 38))
    aro.setFillType(sk.PathFillType.kEvenOdd)
    d.c.save()
    d.c.clipRect(sk.Rect.MakeLTRB(x - 200, y, x + 200, y + 80))
    d.c.drawPath(aro, tinta("#9aa5ab"))
    d.oval(x, y, 178, 52, None, TINTA, 5)
    d.oval(x, y, 150, 38, None, TINTA, 5)
    d.c.restore()


POSTOS = ((100, .4, 1), (262, .42, 1), (420, .38, 1), (866, .38, -1), (1022, .42, -1), (1182, .4, -1))


def u_turma(q):
    raios(q.d, 640, 460, "#c9793e", "#d4874c", q.t)
    q.d.oval(640, 650, 760, 100, "#a9622e")
    for n in range(6):
        s = ease((q.t - .5 * (n > 0) - .28 * n) / .35)
        if s > .02:
            q.g(f"u{n + 1}", (545, 325, 760, 120, 965, 1160)[n], PISO + 16 * (n % 2) + 60 * (1 - s), (.56, .5, .5, .46, .48, .44)[n], "feliz", olhar=6 * sin(q.t + n))


def u_rua(q):
    rua_india(q.d, q.t)
    f = q.f(1, 0, 2.0)
    texto(q.d, 640, 250, "MUMBAI, 2021", 80, PAPEL, 700, 6, q.f(0, .3) * (1 - q.f(1)))
    grade(q.d, 645, PISO + 4)
    for n, (x, k, lado) in enumerate(POSTOS):
        de = x - lado * 700
        p = ease(q.f(1, -.1 * n, 2.0))
        if p > .01:
            q.g(f"u{n + 1}", de + (x - de) * p, PISO + 10 + 14 * (n % 2), k, "curioso", frente=lado, andou=700 * p, forca=min(1, 3 * sin(pi * p)), olhar=10 * lado)


def turma_bueiro(q, emo="preocupado", mia=True, so=range(6)):
    grade(q.d, 645, PISO + 4)
    for n in so:
        x, k, lado = POSTOS[n]
        q.g(f"u{n + 1}", x, PISO + 10 + 14 * (n % 2), k, emo, frente=lado, olhar=12 * lado, giro=7 * q.mia(f"u{n + 1}") if mia else 0)


def u_bueiro(q):
    rua_india(q.d, q.t)
    turma_bueiro(q)
    for n, (x, y, s) in enumerate(((330, 280, 62), (930, 250, 78), (640, 190, 92))):
        texto(q.d, x, y, "MIAU!", s, PAPEL, 400, 6, ease((q.t - q.fins[0] - .1 - .55 * n) / .35) * (1 + .05 * sin(8 * q.t + 2 * n)), (-8, 7, 0)[n])


def u_gente(q):
    rua_india(q.d, q.t)
    q.h("u_a", 200, PISO - 10, 1.08, "curioso", olhar=10)
    q.h("u_b", 1080, PISO - 10, 1.12, "curioso", olhar=-10)
    grade(q.d, 645, PISO + 4)
    for n, x in ((1, 430), (4, 850)):
        lado = POSTOS[n][2]
        q.g(f"u{n + 1}", x, PISO + 18, .38, "preocupado", frente=lado, olhar=12 * lado)
    texto(q.d, 645, 300 + 8 * sin(2.5 * q.t), "?", 190, OURO, 200, 7, q.f(1, .1), 6 * sin(2 * q.t))


def u_choro(q):
    d = q.d
    d.caixa(-160, -120, 1600, 960, "#c7ab8c")
    for y in (90, 640):
        d.linha([(-160, y), (1440, y)], "#ab9276", 4, True)
    d.oval(640, 360, 520, 280, "#9aa5ab", TINTA, 7)
    d.oval(640, 360, 462, 234, "#171d30", TINTA, 6)
    f = q.f(1, 0, .8)
    if f > .02:
        d.oval(640, 390, 300 * f, 150 * f, "#2f4168")
        bebe(d, 620, 456, 1.7 * (.7 + .3 * f), "enrolado", ROUPA["mumbai"], "triste", q.t, pele="#b27a54", cab="#241a20", sombra=False)
    for n in range(3):
        a = (q.t * .8 + n / 3) % 1
        g = sin(pi * a) * (1 - .6 * f)
        if g > .06:
            d.arco(640, 360, 120 + 330 * a, 60 + 170 * a, 200, 340, 9 * g, OURO)
    texto(d, 640, 350, "BUÁ!", 96, PAPEL, 400, 6, q.f(0, .5) * (1 - f), -5)
    for x, n, lado in ((130, 2, 1), (1150, 5, -1)):
        q.g(f"u{n}", x, 690, .62, "preocupado", frente=lado, olhar=12 * lado, sombra=False)


def u_policia(q):
    d = q.d
    rua_india(d, q.t)
    f = q.f(1, -.3, .9)
    q.h("u_a", 170, PISO - 10, 1.06, "preocupado", olhar=10)
    x = 1500 - 560 * f
    with plano(d, x, PISO - 8):  # viatura
        d.caixa(-250, -160, 500, 126, "#e9ecef", 30, TINTA, 5)
        d.pol([(-150, -156), (-104, -250), (96, -250), (150, -156)], "#bfe3ea", TINTA, 5)
        d.caixa(-250, -106, 500, 24, "#d9a03a", 0, TINTA, 3)
        d.caixa(-46, -276, 92, 26, VERMELHO if sin(9 * q.t) > 0 else "#4a90c8", 10, TINTA)
        for j in (-1, 1):
            d.oval(j * 156, -30, 42, 42, TINTA)
            d.oval(j * 156, -30, 20, 20, PAPEL)
    grade(d, 560, PISO + 14)
    q.g("u2", 390, PISO + 20, .36, "preocupado", olhar=12)
    if f > .5:
        s = q.f(1, .5, .5)
        q.h("pol1", 740, PISO + 4, 1.12 * s + .01, "preocupado", olhar=-10)
        q.h("pol2", 960, PISO, 1.1 * s + .01, "preocupado", olhar=-10)


def u_resgate(q):
    """A tampa está ao lado. A policial se abaixa atrás do bueiro, põe os braços no buraco e tira a menina."""
    d = q.d
    rua_india(d, q.t)
    q.g("u3", 90, PISO - 6, .35, "curioso", olhar=12)
    q.g("u4", 1200, PISO + 6, .35, "curioso", frente=-1, olhar=-12)
    q.h("pol2", 960, PISO - 44, 1.08, "preocupado" if q.f(2) < .5 else "feliz", olhar=-10)
    d.oval(300, PISO + 26, 150, 34, "#2a1c1440")
    grade(d, 300, PISO + 12, .92)
    bx, by0 = 640, PISO - 12
    bueiro_aberto(d, bx, by0)
    desce, sobe = ease((q.t - .25) / .7), ease((q.t - 1.35) / 1.1)
    b, k, x, y = desce * (1 - sobe), 1.16, bx, PISO - 70
    dobra = .1 * b
    a = 1 - .55 * (dobra + .02)
    kx, ky = k / a ** .6, k * a
    baixo = y + 122 * b
    alcance = desce * (1 - sobe)
    ang = (22 - 14 * alcance, -42 + 18 * alcance)
    if q.t < .25:
        ang = (0, 0)
    elif q.t < .95:
        ang = (8 * desce, -24 * desce)
    # Quem está no buraco só aparece da beirada da frente para cima.
    boca = sk.Path().addRect(sk.Rect.MakeLTRB(-300, -300, 1600, by0)).addOval(sk.Rect.MakeLTRB(bx - 149, by0 - 37, bx + 149, by0 + 37))
    boca.setFillType(sk.PathFillType.kWinding)
    d.c.save()
    if b > .05:
        d.c.clipRect(sk.Rect.MakeLTRB(-200, -200, 1500, y + 18))
    q.h("pol1", x, baixo, k, "preocupado" if q.f(2) < .5 else "feliz", maos=(("ang", *ang),) * 2, olhar=-6 * b, dobra=dobra, sombra=b < .1)
    d.c.restore()
    if b > .5:  # as pernas dobradas passam na frente dos bolsos, do cinto e dos botões
        s = ease((b - .5) / .4)
        for j in (-1, 1):
            d.caixa(x + j * 35 - 35, y + 24 - 58 * s, 70, 58 * s + 8, q.dr.atores["pol1"].calca, 26, TINTA, 4)
    if b > .05:  # a beirada de trás e o escuro passam na frente dos joelhos
        d.c.save()
        d.c.clipRect(sk.Rect.MakeLTRB(-200, y + 18, 1500, 900))
        bueiro_aberto(d, bx, by0)
        d.c.restore()
    d.c.save()
    d.c.clipPath(boca, sk.ClipOp.kIntersect, True)
    fundo, colo_y = by0 + 56, y - 84 * k
    o = q.dr.atores["pol1"]
    if desce > .9 or sobe > 0:
        o.so_braco = True
        for j in (-1, 1):  # braços por cima da beirada
            with plano(d, x, baixo, 1, 0, 0):
                d.c.scale(kx, ky)
                d.c.translate(-230, -400)
                if sobe < .6:
                    o.braco(Pincel(d.c), *o.juntas(j, *ang))
        o.so_braco = False
    bebe(d, x - 4 * k, fundo + (colo_y - fundo) * sobe, .72, "enrolado", ROUPA["mumbai"], "triste" if q.f(2) < .5 else "curioso", q.t, pele="#b27a54", cab="#241a20", sombra=False, giro=9 * sobe)
    if desce > .9:
        for j in (-1, 1):
            mx, my = o.juntas(j, *ang)[2]
            d.oval(x + (mx - 230) * kx, baixo - (400 - my) * ky, 18 * k, 17 * k, o.a.cor, TINTA, 3)
    d.c.restore()
    if b > .05 or sobe < .5:
        bueiro_aberto(d, bx, by0, True)
    m = q.f(1)
    if m > .02:
        for n in range(4):
            g = (q.t * .7 + n / 4) % 1
            d.oval(580 + 40 * n, PISO - 120 + 70 * g * g, 6 * sin(pi * g) + .1, 9 * sin(pi * g) + .1, "#7cc9ee", TINTA, 2)
        termometro(d, 1160, 250, .8, .1)


def u_hospital(q):
    hospital(q.d, q.t)
    f = q.f(1, .3)
    pega(q, "medica", 480, PISO, 1.18, roupa=ROUPA["mumbai"] if f < .5 else "#f2a9bd", emo="dorme" if f < .5 else "feliz", pele="#b27a54", cab="#241a20")
    q.h("pol1", 800, PISO, 1.12, "feliz", olhar=-10)
    if f > .5:
        coracoes(q.d, q.t, ((480, 170), (620, 250), (360, 260), (800, 170)))


def u_fim(q):
    d = q.d
    if len(q.falas) > 1 and q.f(1) < 1:
        raios(d, 640, 380, "#7c5a8a", "#88669a", q.t)
        for n, (x, g) in enumerate(((330, -9), (960, 8), (640, -2))):
            s = ease((q.t - .2 - .3 * n) / .4)
            if s > .02:
                jornal(d, x, 340 + 30 * (n == 2), .92 * s, ("MUMBAI", "NEWS", "GATOS HERÓIS")[n], g,
                       lambda: [q.g(f"u{m}", -100 + 100 * (m - 1), 70, .3, "feliz", sombra=False) for m in (1, 2, 3)])
    if len(q.falas) < 2 or q.f(1) > .02:
        d.c.saveLayerAlpha(None, round(255 * (q.f(1) if len(q.falas) > 1 else 1)))
        rua_india(d, q.t)
        for n, (x, k) in enumerate(((130, .46), (356, .52), (640, .64), (924, .52), (1150, .46))):
            q.g(f"u{n + 1}", x, PISO + 16, k, "feliz", olhar=6 * sin(q.t + n), acao="acenar" if n == 2 else "parar")
        coracoes(d, q.t, ((280, 300), (500, 240), (780, 240), (1000, 300)))
        d.c.restore()


# 6. Midnight ---------------------------------------------------------------------------------
KANSAS = ("#8a6a5a", "#5d7a8a", "#9a7a4a", "#7a5a7a")


def n_rua(q):
    ceu(q.d)
    casas(q.d, KANSAS, True, 3)
    chao(q.d, "#4a5668")
    q.d.oval(640, PISO + 14, 330, 40, "#ffd36740")
    x, a, f = q.anda(300, 640, 0, q.dur * .7)
    q.g("midnight", x, PISO + 12, .78, "curioso", andou=a, forca=f, olhar=8)


def casa_kansas(q, noite=False):
    sala(q.d, "kansas", noite)
    janela(q.d, 110, 90, 200, 190, noite, q.t)
    quadro_parede(q.d, 1150, 190, "#7c6aa5")


def n_adota(q):
    casa_kansas(q)
    q.h("pai_n", 330, k=1.14, olhar=8)
    q.h("mae_n", 900, k=1.12, olhar=-8)
    q.g("midnight", 615, PISO + 12, .36, "feliz", olhar=5)
    f = q.f(1, .2)
    balao(q.d, 620, 170, 130, 110, f, ((790, 300, 16), (750, 272, 24)))
    if f > .9:
        bebe(q.d, 622, 228, .62, "senta", ROUPA["stacey"], "feliz", q.t, sombra=False)
    else:
        coracoes(q.d, q.t, ((615, 420),))


def n_bebe(q):
    d = q.d
    sala(d, "bebe")
    janela(d, 100, 90, 190, 180, False, q.t)
    berco(d, 700, PISO, 400, 240, "#e9dcd0")
    bebe(d, 690, PISO - 62, .86, "enrolado", ROUPA["stacey"], "feliz", q.t, sombra=False)
    berco(d, 700, PISO, 400, 240, "#e9dcd0", True, 642, 48)
    q.h("mae_n", 1060, k=1.14, olhar=-10)
    q.g("midnight", 370, PISO + 12, .36, "feliz", olhar=11)
    if q.f(1) > .3:
        with plano(d, 370, 350 + 6 * sin(2 * q.t), .8 * q.f(1, .5) + .001):  # trevo da sorte
            def trevo(p):  # uma peça só, sem contorno escuro
                p.tracado(sk.Path().moveTo(0, 0).quadTo(4, 40, 18, 66), "#4c9455", 9)
                for n in range(4):
                    a = n * pi / 2 + pi / 4
                    p.oval(27 * cos(a), 27 * sin(a), 26, 26, "#5fae62")
                p.oval(0, 0, 20, 20, "#5fae62")
            adesivo(d.c, trevo, 5)
            for n in range(4):
                a = n * pi / 2 + pi / 4
                d.linha([(9 * cos(a), 9 * sin(a)), (30 * cos(a), 30 * sin(a))], "#8fd08c", 4)
    coracoes(d, q.t, ((560, 280), (820, 280)))


def n_sala(q):
    casa_kansas(q)
    sofa(q.d, 440, PISO - 20, 520, "#7c8ab0")
    sentado(q, "avo_n", 330, PISO + 2, 1.02, olhar=8)
    sentado(q, "avo2_n", 552, PISO + 2, 1.04, acena=True, olhar=8)
    q.h("mae_n", 850, PISO + 4, 1.12, olhar=-10)
    q.h("pai_n", 1110, PISO, 1.14, olhar=-10)


def receptor(d, x, y, k, t, forca=0.0):
    with plano(d, x + 3 * sin(50 * t) * forca, y, k):
        d.linha([(34, -120), (48, -190)], TINTA, 9)
        adesivo(d.c, lambda p: p.caixa(-58, -130, 116, 132, "#dfe9f0", 24, TINTA, 5), 5)
        for n in range(3):
            d.linha([(-32, -100 + 16 * n), (32, -100 + 16 * n)], "#6b7a8c", 6)
        for n in range(4):
            d.oval(-30 + 20 * n, -34, 7, 7, ("#5fc070", "#5fc070", OURO, VERMELHO)[n] if forca * 4 > n else "#9aa8b8", TINTA, 2)


def baba(d, x, y, k, t, liga=True):
    receptor(d, x, y, k, t, .7 + .3 * sin(6 * t) if liga else .2)
    if liga:
        ondas(d, x + 70 * k, y - 80 * k, t, 1, .7 * k)


def n_quarto(q):
    d = q.d
    sala(d, "bebe", True)
    janela(d, 100, 90, 190, 180, True, q.t)
    berco(d, 640, PISO, 420, 240, "#e9dcd0")
    bebe(d, 630, PISO - 62, .82, "enrolado", ROUPA["stacey"], "dorme", q.t, sombra=False)
    berco(d, 640, PISO, 420, 240, "#e9dcd0", True, 580, 48)
    comoda(d, 1010, PISO - 10)
    receptor(d, 1010, PISO - 182, .5, q.t, .2)
    q.g("midnight", 330, PISO + 12, .35, "curioso", olhar=12)
    zzz(q, 560, 330)


def comoda(d, x, y):
    d.oval(x, y + 4, 130, 14, "#2a1c1440")
    d.caixa(x - 110, y - 160, 220, 160, "#a5663f", 6, TINTA)
    for n in range(2):
        d.caixa(x - 96, y - 146 + 72 * n, 192, 60, "#c98352", 6, TINTA, 3)
        d.caixa(x - 22, y - 120 + 72 * n, 44, 10, OURO, 5, TINTA, 2)
    d.caixa(x - 120, y - 174, 240, 20, "#e0a064", 6, TINTA)


def n_chama(q):
    casa_kansas(q)
    q.h("avo_n", 960, PISO, 1.08, "feliz", olhar=-8)
    q.h("mae_n", 640, PISO, 1.18, "feliz", olhar=11)
    f = max(pulso(q.t, x, .26) for x in (.8, 1.5, 2.2, 3.4, 4.2, 5.0))
    q.g("midnight", 470 + 14 * f, PISO + 14, .38, "preocupado", alvo=(566, PISO - 80), f=f, olhar=11, giro=3 * f)
    ondas(q.d, 400, 500, q.t, -1, .8, forca=q.mia())
    texto(q.d, 400, 350, "miau!", 58, OURO, 300, 5, q.f(0, .8) * (1 + .05 * sin(8 * q.t)), -8)


def n_corre(q):
    desl = 460 * q.t
    corredor(q, "kansas", desl, False)
    corre(q, "midnight", 600, desl, .74, "preocupado")


def n_baba(q):
    """O Midnight salta para cima da cômoda e mia bem perto da babá eletrônica."""
    d = q.d
    sala(d, "bebe", True)
    janela(d, 1000, 90, 180, 170, True, q.t)
    berco(d, 980, PISO, 420, 240, "#e9dcd0")
    bebe(d, 970, PISO - 62, .82, "enrolado", ROUPA["stacey"], "dorme", q.t, sombra=False)
    berco(d, 980, PISO, 420, 240, "#e9dcd0", True, 932, 44)
    with plano(d, 350, PISO + 4, giro=0):
        d.c.scale(1.55, 1.2)
        comoda(d, 0, 0)
    topo = PISO + 4 - 172 * 1.2
    p = ease((q.t - .3) / .6)
    ok = q.f(0, .75, .2) * (p >= 1)
    receptor(d, 238, topo, .62, q.t, q.mia())
    x, y = 720 - 300 * p, PISO + 14 + (topo + 4 - PISO - 14) * p - 130 * sin(pi * p)
    q.g("midnight", x, y, .4 * (1 + .05 * q.mia()), "preocupado", frente=-1, olhar=-13, giro=8 * q.mia() - 8 * sin(2 * pi * p),
        sombra=p <= 0 or p >= 1)
    if ok > .2:
        ondas(d, 345, topo - 92, q.t, -1, .8, forca=q.mia())
    texto(d, 560, 150, "MIAAAU!", 100, PAPEL, 700, 7, ease((q.t - q.fins[0] - .1) / .35) * (1 + .05 * sin(10 * q.t)), -4)


def n_som(q):
    d = q.d
    casa_kansas(q)
    comoda(d, 330, PISO)
    receptor(d, 330, PISO - 172, .55, q.t, q.mia())
    ondas(d, 385, 392, q.t, 1, .9, forca=q.mia())
    ondas(d, 275, 392, q.t, -1, .9, forca=q.mia())
    q.h("avo_n", 1080, PISO - 4, 1.06, "curioso", olhar=-10)
    q.h("mae_n", 800, PISO, 1.16, "curioso", olhar=-12)
    texto(d, 640, 170, "?", 150, OURO, 200, 6, q.f(1, .1), 7 * sin(2 * q.t))


def n_ve(q):
    d = q.d
    sala(d, "bebe", True)
    janela(d, 100, 90, 190, 180, True, q.t)
    berco(d, 560, PISO, 420, 240, "#e9dcd0")
    f = q.f(1)
    bebe(d, 550, PISO - 62, .82, "enrolado", ROUPA["stacey"], "aperto" if f > .5 else "dorme", q.t, pele="#dcc7cf" if f > .5 else "#f1c3a0", sombra=False)
    berco(d, 560, PISO, 420, 240, "#e9dcd0", True, 500, 48)
    q.g("midnight", 290, PISO + 14, .35, "preocupado", olhar=12)
    x, a, p = q.anda(1330, 920, 0, 1.0)
    q.h("mae_n", x, PISO, 1.18, "curioso" if f < .5 else "assustado", olhar=-12, andou=a, forca=p)
    texto(d, 720, 180, "!", 150, OURO, 200, 6, f, 8)


def n_hospital(q):
    hospital(q.d, q.t)
    ok = q.f(0, 1.9)
    x, a, f = q.anda(120, 430, 0, 1.6)
    pega(q, "mae_n", x, PISO, 1.16, "preocupado" if ok < .5 else "feliz", roupa=ROUPA["stacey"], emo="triste" if ok < .5 else "feliz")
    q.h("pai_n", x - 220, PISO, 1.14, "preocupado" if ok < .5 else "feliz", olhar=10, andou=a, forca=f)
    q.h("medica", 860, PISO, 1.18, "preocupado" if ok < .5 else "feliz", olhar=-10)
    if ok > .5:
        coracoes(q.d, q.t, ((430, 180), (600, 240), (860, 170)))


def n_tv(q):
    d = q.d
    d.caixa(-160, -120, 1600, 960, "#4a3560")
    for n in range(5):
        d.caixa(60 + 250 * n, 60, 170, 340, ("#5d4478", "#6a4f88")[n % 2], 12)
        for m in range(4):
            d.oval(145 + 250 * n, 100 + 80 * m, 9, 9, OURO if sin(4 * q.t + n + m) > -.3 else "#8a6a4a")
    d.caixa(-160, RODAPE, 1600, 400, "#7a5a8a", 0, TINTA)
    d.oval(640, PISO + 20, 520, 56, "#8f6da0", TINTA)
    sofa(d, 560, PISO - 14, 520, "#e8a14f")
    sentado(q, "mae_n", 462, PISO + 6, 1.08, "feliz", acena=True, olhar=8)
    q.g("midnight", 690, PISO - 88, .34, "feliz", sombra=False)
    with plano(d, 1060, PISO + 10):  # câmera do estúdio
        for a in (-70, 0, 70):
            d.linha([(0, -190), (a, 0)], TINTA, 11)
        d.caixa(-70, -300, 150, 112, "#3a3f4d", 14, TINTA, 5)
        d.caixa(-112, -278, 46, 64, "#5d6675", 8, TINTA, 5)
        d.oval(56, -324, 34, 34, "#5d6675", TINTA)
        d.oval(-30, -270, 9, 9, VERMELHO if q.t % 1 < .6 else "#5a2a2a")


def n_fim(q):
    raios(q.d, 640, 420, "#6a4f9a", "#785cab", q.t)
    capa_heroi(q.d, 640, PISO + 14, .98, q.t)
    q.g("midnight", 640, PISO + 18, .98, "feliz" if q.f(0, 1.8) > .5 else "curioso", olhar=8 * sin(1.8 * q.t))
    for n, (x, y) in enumerate(((210, 250), (1070, 230), (1130, 430), (160, 440))):
        texto(q.d, x, y + 8 * sin(3 * q.t + n), "?", 130, OURO, 200, 6, q.f(0, .3 + .2 * n), 8 * sin(2 * q.t + n))


# 7. Pixie ------------------------------------------------------------------------------------
def quarto_april(q, noite=False):
    sala(q.d, "pixie", noite)
    janela(q.d, 110, 90, 200, 190, noite, q.t)
    quadro_parede(q.d, 1120, 200, "#7d9cc0", 1.1)


def tapete(d, cor="#e8b04f"):
    d.oval(640, PISO + 14, 460, 52, cor, TINTA)
    d.oval(640, PISO + 14, 420, 40, "#f0c573")


def p_amigas(q):
    quarto_april(q)
    tapete(q.d)
    bebe(q.d, 520, PISO + 10, 1.25, "senta", emo="feliz", t=q.t, olhar=9, **APRIL)
    q.g("pixie", 790, PISO + 14, .72, "feliz", frente=-1, olhar=-9)
    coracoes(q.d, q.t, ((660, 300), (560, 220), (780, 200)))


def p_choro(q):
    quarto_april(q)
    tapete(q.d)
    f, bom = ease((q.t - .5) / 1.4), q.f(1, 1.2)
    bebe(q.d, 480, PISO + 10, 1.25, "senta", emo="choro" if bom < .5 else "feliz", t=q.t, olhar=9 * f, **APRIL)
    roca = q.f(1) * (1 - bom)
    q.g("pixie", 1350 - 620 * f - 46 * roca * (.5 + .5 * sin(4 * q.t)), PISO + 14, .7, "preocupado" if bom < .5 else "feliz", frente=-1, olhar=-12, andou=620 * f,
        forca=min(1, 3 * sin(pi * f)), giro=-9 * roca * sin(4 * q.t))
    if bom > .5:
        coracoes(q.d, q.t, ((590, 300), (480, 220)))


def berco_april(q, x, emo, w=440, atras=None, olhar=0.0):
    berco(q.d, x, PISO, w, 262, PAPEL)
    if emo == "deitada":
        bebe(q.d, x - 10, PISO - 62, .82, "enrolado", ROUPA["april"], "dorme", q.t, pele=APRIL["pele"], cab=APRIL["cab"], sombra=False)
    elif emo:
        bebe(q.d, x, PISO - 58, .74, "senta", emo=emo, t=q.t, olhar=olhar, sombra=False, **APRIL)
    berco(q.d, x, PISO, w, 262, PAPEL, True, x - 64 if emo == "deitada" else None, 50, 0 if emo == "deitada" else 84)


def p_noite(q):
    quarto_april(q, True)
    berco_april(q, 680, "deitada")
    q.g("pixie", 350, PISO + 12, .34, "feliz", acao="dormir")
    zzz(q, 600, 320)
    texto(q.d, 900, 250, "1 ano e 3 meses", 46, PAPEL, 420, 5, q.f(1, .3))


def p_corre(q):
    fase = q.t * 2 * pi / 2.3
    x = 640 - 390 * cos(fase)
    corredor(q, "pixie", 60)
    corre(q, "pixie", x, 390 * fase * .64, .66, "assustado", 1 if sin(fase) >= 0 else -1)
    texto(q.d, 640, 140, "!", 120, OURO, 200, 6, q.f(1), 8 * sin(5 * q.t))


def p_cama(q):
    """A mãe, deitada, faz carinho na Pixie. Quando ela para, a gata pula na cama e corre de volta para o quarto."""
    d = q.d
    sala(d, "pixie", True)
    janela(d, 940, 70, 200, 190, True, q.t)
    dormindo(q, "mae_p", "assustado", 590, 1, "#7d9cc0")
    ini = q.falas[1] if len(q.falas) > 1 else 99
    s = q.t - ini
    para = ease((s + .25) / .3)
    gx, gy, k = 326, PISO + 34, .36
    if s < .1:  # no chão, ao lado da cama, recebendo carinho
        mx, my = gx + 2 + 18 * sin(4.2 * q.t) * (1 - para) + 24 * para, gy - 408 * k - 2 - 34 * para
        d.tubo(caminho([(462, PISO - 150), (424, PISO - 142), (mx + 8, my - 6)]), 29, "#4a88a8", 3)
        cama(d, 590, PISO + 10, 1.3, "#7d9cc0", True)  # o braço sai de baixo da coberta
        q.g("pixie", gx, gy, k, "preocupado", olhar=10)
        d.oval(mx, my, 18, 16.5, "#f2c9ac", TINTA, 3)
        return
    topo = PISO + 14 - 278
    if s < .75:
        p = ease((s - .1) / .6)
        x, y, lado = gx + 330 * p, gy + (topo - gy) * p - 90 * sin(pi * p), 1
    elif s < 2.0:
        x, y, lado = gx + 330, topo - 12 * abs(sin(7 * s)), -1
    elif s < 2.7:
        p = ease((s - 2.0) / .65)
        x, y, lado = gx + 330 + 330 * p, topo + (PISO + 20 - topo) * p - 80 * sin(pi * p), 1
    else:
        fim = q.falas[2] - ini if len(q.falas) > 2 else 99
        if s < fim - .1:
            p = min(1, (s - 2.7) / .7)
            x, y, lado = gx + 660 + 420 * p, PISO + 20 - 10 * abs(sin(16 * p)), 1
        else:  # volta à porta e chama com o olhar
            p = ease((s - fim) / .7)
            x, y, lado = 1450 - 370 * p, PISO + 20, -1
    q.g("pixie", x, y, k, "assustado", frente=lado, olhar=11 * lado, sombra=y > PISO, giro=4 * abs(sin(5 * q.t)), andou=x, forca=1 if s > 2.7 and x > 1090 else 0)
    texto(d, 380, 130, "?", 120, OURO, 200, 6, q.f(2, .2), 7 * sin(2 * q.t))


def p_segue(q):
    desl = 300 * q.t
    corredor(q, "pixie", desl)
    q.g("pixie", 800, PISO + 16 - 8 * abs(sin(desl / 40)), .38, "preocupado", andou=desl, forca=1, olhar=12)
    q.h("mae_p", 480, PISO, 1.16, "curioso", andou=desl, forca=1, olhar=11)


def p_ve(q):
    quarto_april(q, True)
    berco_april(q, 560, "aperto")
    f = q.f(1)
    q.g("pixie", 280, PISO + 14, .36, "assustado", olhar=12)
    x, a, p = q.anda(1330, 910, 0, 1.1)
    q.h("mae_p", x, PISO, 1.18, "assustado", olhar=-12 if f < .5 else 12, andou=a, forca=p)
    texto(q.d, 730, 150, "!", 150, OURO, 200, 6, q.f(0, .5) * (1 - f), 8)
    texto(q.d, 1110, 130, "MIKE!", 84, PAPEL, 300, 6, f * (1 + .05 * sin(9 * q.t)), 7)


def p_pai(q):
    d = q.d
    quarto_april(q, True)
    q.h("mae_p", 1040, PISO, 1.12, "preocupado" if q.f(1, .8) < .5 else "feliz", olhar=-10)
    q.g("pixie", 236, PISO + 16, .35, "preocupado", olhar=12)
    sai = q.f(1, .3, .7)
    bate = max(pulso(q.t, q.falas[0] + a, .2) for a in (.5, 1.1, 1.7, 2.3)) * (sai < .1)
    # Um braço segura a menina por baixo; o outro, com o cotovelo para fora, bate nas costas dela.
    tapa = (30, -84 - 26 * (1 - bate))
    q.h("pai_p", 680, PISO, 1.2, "preocupado" if sai < .5 else "feliz", olhar=-9, maos=(COLO[0], ("ang", *tapa)))
    bebe(d, 672, PISO - 78 + 5 * bate, .7, "engatinha", emo="aperto" if sai < .5 else "curioso", t=q.t, frente=-1, giro=-8, sombra=False, **APRIL)
    d.oval(640, PISO - 96 + 5 * bate, 22, 20, "#eec3a0", TINTA, 3)
    o = q.dr.atores["pai_p"]
    with plano(d, 680, PISO, 1.2, 230, 400):
        o.braco(Pincel(d.c), *o.juntas(1, *tapa))
    if sai > .02:
        for n in range(3):
            x, y = 530 - (60 + 38 * n) * sai, PISO - 130 - 90 * sin(pi * sai) * (1 - .2 * n) + (128 + 8 * n) * sai
            d.oval(x, y, 17, 14, "#8a5a9a", TINTA, 3)
            d.oval(x - 5, y - 4, 4, 3, "#d9b8e0")


def p_alivio(q):
    quarto_april(q, True)
    q.h("pai_p", 1010, PISO, 1.16, "feliz", olhar=-10)
    q.h("mae_p", 330, PISO, 1.14, "feliz", olhar=10)
    bebe(q.d, 660, PISO + 10, .76, "senta", emo="feliz", t=q.t, **APRIL)
    f = q.f(1)
    q.g("pixie", 800 - 15 * f, PISO + 18, .35, "preocupado" if f < .5 else "feliz", frente=-1, olhar=-9)
    coracoes(q.d, q.t, ((660, 390), (560, 380), (780, 390)))


def p_vigia(q):
    quarto_april(q, True)
    berco_april(q, 640, "deitada")
    q.h("mae_p", 260, PISO, 1.14, "feliz" if q.f(1) < .5 else "curioso", olhar=11)
    q.h("pai_p", 1040, PISO, 1.18, "feliz" if q.f(1) < .5 else "curioso", olhar=-11)
    q.g("pixie", 770, PISO + 26, .32, "feliz", acao="dormir")
    relogio(q.d, 640, 160, 62, 2, 60 * ease(q.t / q.dur))


def p_premio(q):
    palco_premio(q.d, q.t)
    confete(q.d, q.t)
    q.g("pixie", 640, PISO + 14, .92, "feliz", olhar=5 * sin(1.8 * q.t), acao="acenar")
    trofeu(q.d, 340, PISO + 6, 1.5 * q.f(0, .4) + .02, 3 * sin(2.4 * q.t))


def p_fim(q):
    d = q.d
    raios(d, 640, 420, "#3f7a8a", "#4a8898", q.t)
    d.caixa(390, PISO - 70, 500, 104, "#8a3a5a", 44, TINTA, 6)
    for j in (-1, 1):
        d.oval(640 + j * 246, PISO + 28, 20, 20, OURO, TINTA)
    q.g("pixie", 640, PISO - 44, .82, "feliz", olhar=5 * sin(1.8 * q.t), sombra=False)
    with plano(d, 640 + 5 * sin(1.8 * q.t), PISO - 44 - 372, q.f(0, .8) * 1.0 + .001, giro=2 * sin(2 * q.t)):
        adesivo(d.c, lambda p: p.pol([(-70, 20), (-84, -58), (-38, -24), (0, -80), (38, -24), (84, -58), (70, 20)], OURO, TINTA, 5), 6)
        for n, c in enumerate((VERMELHO, "#7cc3e0", VERMELHO)):
            d.oval(-38 + 38 * n, 0, 8, 8, c, TINTA, 2)
    bebe(d, 230, PISO + 20, 1.05, "senta", emo="feliz", t=q.t, olhar=10, **APRIL)
    coracoes(d, q.t, ((400, 300), (900, 280), (1040, 380)))


# Encerramento --------------------------------------------------------------------------------
TERRA = (
    ((-165, 65), (-130, 70), (-95, 72), (-62, 60), (-56, 50), (-70, 43), (-81, 31), (-80, 25), (-97, 26), (-97, 18), (-83, 10), (-78, 8), (-105, 20), (-118, 33), (-125, 48), (-150, 60)),
    ((-78, 8), (-60, 10), (-35, -6), (-40, -22), (-58, -36), (-68, -54), (-74, -45), (-70, -18), (-81, -4)),
    ((-10, 36), (-9, 44), (0, 48), (8, 54), (12, 66), (28, 71), (60, 70), (100, 77), (140, 73), (178, 67), (160, 60), (140, 54), (128, 40), (120, 30), (108, 20), (104, 2), (98, 14), (88, 22), (78, 8), (72, 21), (58, 25), (56, 18), (44, 13), (34, 30), (36, 37), (22, 38), (12, 42), (2, 42)),
    ((-16, 15), (-8, 34), (10, 37), (32, 31), (43, 11), (51, 11), (40, -4), (36, -20), (20, -35), (12, -16), (8, 4), (-8, 5)),
    ((114, -22), (130, -12), (142, -11), (153, -27), (146, -38), (130, -32), (116, -34)),
    ((-10, 52), (-6, 55), (-6, 52)), ((-5, 50), (-3, 58), (1, 52)), ((-50, 61), (-22, 70), (-30, 82), (-60, 78)),
)
PINOS = ((-74, 4.7, "gatubela", -46, 70), (36.6, 55, "masha", 72, -70), (7, 51, "colonia", 6, -92), (-6.3, 54.2, "spuds", -84, -72), (72.9, 19, "u1", 66, 46),
         (-94.6, 39, "midnight", -30, -66), (-2.1, 51.4, "pixie", -66, 44))


def gatinho_dormindo(q, ator, x, y, k, acorda=0.0, pisca=False):
    """Gatinho deitado e enrolado, com a cauda na frente e a cabeça sobre as patas. ``acorda`` abre os olhos e ergue a cabeça."""
    d, o = q.d, q.dr.atores[ator]
    resp = 3 * sin(1.8 * q.t)
    d.oval(x, y + 6 * k, 250 * k, 22 * k, "#1a2c3850")
    with plano(d, x, y, k):
        def corpo(p):
            p.oval(60, -92 - resp, 190, 96 + resp, o.pelo, TINTA, 6)
            if not p.folga:
                for n in range(3):
                    p.pol([(70 + 52 * n, -186 - resp + 12 * n), (98 + 50 * n, -180 - resp + 14 * n), (82 + 54 * n, -128 - resp + 6 * n)], o.marca)
            rabo = sk.Path().moveTo(226, -60).cubicTo(250, 14, 120, 10, 20, -14)
            p.tracado(rabo, TINTA, 56)
            if not p.folga:
                p.tracado(rabo, o.pelo, 45)
            for j in (-1, 1):
                p.oval(-118 + 44 * j, -18, 40, 24, BRANCO, TINTA, 5)
        adesivo(d.c, corpo, 9)
        o.mia, o.pisca = 0.0, pisca
        with plano(d, -118, -112 + resp * (1 - acorda) - 22 * acorda, .78, 246, 229, giro=-5 + 5 * acorda + 7 * pisca):
            acao = "dormir" if acorda < .35 else "parar"
            m, p = Movimento(ator=ator, de=.5, ate=.5, acao=acao, emocao="feliz"), pose(acao, "feliz", 1.0 if acorda else q.t, 1.0 if acorda else q.t, 99)
            adesivo(d.c, lambda c: o.cabeca(c, 1.0 if acorda else q.t, m, p, 0, dict(olhar=0, alcance=0, abraco=0, atraso=0, alvo=(0, 0), cauda=0), 5, 99), 9)
        o.pisca = False


def p_mapa(q):
    d = q.d
    foco = q.f(1)
    if foco > .02:  # o mapa perde um pouco a nitidez e o coração salta
        borra = sk.Paint()
        borra.setImageFilter(sk.ImageFilters.Blur(5 * foco, 5 * foco, sk.TileMode.kClamp))
        d.c.saveLayer(None, borra)
    d.caixa(-160, -120, 1600, 960, "#3f7a96")
    pt = lambda a, b: (590 + a * 3.55, 396 - b * 4.1)
    for forma in TERRA:
        d.pol([pt(a, b) for a, b in forma], "#a8c686", TINTA, 5)
    for n, (a, b, g, dx, dy) in enumerate(PINOS):
        s = ease((q.t - .25 - .28 * n) / .3)
        if s < .02:
            continue
        x, y = pt(a, b)
        d.linha([(x, y), (x + dx * s, y + dy * s)], TINTA, 5)
        d.oval(x, y, 9, 9, VERMELHO, TINTA, 3)
        with plano(d, x + dx, y + dy, s):
            d.oval(0, 0, 44, 44, PAPEL, TINTA, 4)
            d.c.save()
            d.c.clipPath(sk.Path().addOval(sk.Rect.MakeLTRB(-41, -41, 41, 41)), sk.ClipOp.kIntersect, True)
            q.g(g, 0, 62, .195, "feliz", sombra=False)
            d.c.restore()
    if foco > .02:
        d.c.restore()
        d.caixa(-160, -120, 1600, 960, "#1f3f5230")
        s = q.f(1, .35)
        if s > .02:
            with plano(d, 640, 600, s):
                t0 = q.falas[2] + 1.75 if len(q.falas) > 2 else 1e9
                acorda = q.f(2, .55, .4)
                gatinho_dormindo(q, "u1", 0, 0, .5, acorda, t0 < q.t < t0 + .65)
            if acorda < .05:
                zzz(q, 760, 520)
            g = (q.t - t0) / .9
            if 0 < g < 1:  # coraçãozinho da piscada
                d.coracao(690 + 16 * g, 500 - 46 * g, 15 * sin(pi * g) + .1)
        with plano(d, 640, 290, foco):
            d.coracao(0, 0, 124 + 6 * sin(5 * q.t))
            d.pata(0, 24, 1.9, PAPEL)


def p_turma2(q):
    turma(q)
    texto(q.d, 640, 190, "ELES NÃO DESISTIRAM", 76, PAPEL, 1100, 6, q.f(1, .2))


def p_recado(q):
    sala(q.d, "bogota")
    janela(q.d, 120, 90, 200, 190, t=q.t)
    f = q.f(1)
    x, a, p = q.anda(1080, 860, q.falas[1] - .1, q.dur - .3) if len(q.falas) > 1 else (1080, 0, 0)
    q.h("dono", x, PISO, 1.18, "curioso", olhar=-12, andou=a, forca=p)
    q.g("u3", 510 + 30 * sin(1.6 * q.t), PISO + 14, .42, "preocupado", olhar=11, giro=4 * abs(sin(3 * q.t)))
    ondas(q.d, 620, 490, q.t, 1, .9)
    texto(q.d, 480, 330, "!", 110, OURO, 200, 6, q.f(0, .8), 7 * sin(4 * q.t))


def p_turma3(q):
    turma(q, True)
    d = q.d
    a = q.f(0) * (1 - q.f(2))
    texto(d, 640, 170, "QUAL FOI A SUA FAVORITA?", 72, PAPEL, 1100, 6, a)
    b = q.f(2)
    if b > .02:
        toque = 1 - .07 * max(pulso(q.t, q.falas[2] + s, .16) for s in (1.5, 2.6))
        with plano(d, 640, 180, b * toque):
            d.caixa(-300, -56, 600, 112, VERMELHO, 34, TINTA, 6)
            d.pata(-226, 10, 1.25, PAPEL)
            d.texto(40, 0, "INSCREVA-SE", 66, PAPEL, 460)


def joinha(d, x, y, k, f, giro=0.0):
    """Mão de curtir. ``f`` enche de azul depois do toque."""
    with plano(d, x, y, k, giro=giro):
        def mao(p):
            cor = "#3f8fe0" if f > .5 else PAPEL
            dedo = sk.Path().moveTo(-28, -6).cubicTo(-14, -26, -4, -44, -4, -66).cubicTo(-4, -86, 26, -86, 27, -60).cubicTo(28, -44, 24, -32, 19, -20)
            dedo.lineTo(56, -20).cubicTo(78, -20, 78, 8, 62, 11).cubicTo(76, 16, 72, 38, 58, 39).cubicTo(68, 46, 62, 64, 48, 64).cubicTo(52, 78, 42, 86, 30, 86)
            dedo.lineTo(-6, 86).cubicTo(-16, 86, -22, 80, -28, 78).close()
            if p.folga:
                p.c.drawPath(dedo, tinta(BRANCO))
                p.c.drawPath(dedo, tinta(BRANCO, 2 * p.folga))
            else:
                p.c.drawPath(dedo, tinta(cor))
                p.c.drawPath(dedo, tinta(TINTA, 6))
                for yy in (11, 39, 64):
                    p.linha([(40, yy), (60, yy)], TINTA, 5)
            p.caixa(-68, -14, 36, 104, "#2c5f9c" if f > .5 else "#cbbfa6", 9, TINTA, 6)
        adesivo(d.c, mao, 8)


def sininho(d, x, y, k, giro):
    with plano(d, x, y, k, 0, -44, giro=giro):
        d.oval(0, 34, 10, 10, OURO, TINTA, 5)
        c = sk.Path().moveTo(-40, 26).cubicTo(-26, 8, -32, -40, 0, -42).cubicTo(32, -40, 26, 8, 40, 26).close()
        d.c.drawPath(c, tinta(OURO))
        d.c.drawPath(c, tinta(TINTA, 5))


def patinha(d, x, y, k, aperta):
    """Só a patinha, vista pela sola, com a ponta em (x, y)."""
    with plano(d, x, y, k * (1 - .13 * aperta), giro=-12):
        def pata(p):
            for a, b in ((-46, 40), (-17, 14), (17, 14), (46, 40)):
                p.oval(a, b, 25, 28, BRANCO, TINTA, 6)
            p.oval(0, 74, 62, 54, BRANCO, TINTA, 6)
            if not p.folga:
                p.oval(0, 58, 46, 34, BRANCO)
                p.oval(0, 84, 30, 24, ROSA)
                for a, b in ((-45, 40), (-16, 15), (16, 15), (45, 40)):
                    p.oval(a, b, 11, 13, ROSA)
        adesivo(d.c, pata, 8)


def estouro(d, x, y, t, r=150, cores=(OURO, VERMELHO, "#7cc9ee")):
    """Risquinhos e corações que saltam do botão logo depois do toque."""
    if 0 < t < .7:
        a, some = ease(t / .5), 1 - ease((t - .35) / .35)
        for n in range(12):
            g = n * pi / 6 + .2
            r0, r1 = r * (.75 + .45 * a), r * (.85 + .75 * a)
            d.linha([(x + r0 * cos(g), y + r0 * sin(g) * .75), (x + r1 * cos(g), y + r1 * sin(g) * .75)], cores[n % 3], 9 * some + .1)


def f_segue(q):
    """A patinha toca em INSCREVA-SE, o sino balança, e depois ela toca no joinha."""
    d = q.d
    turma(q, True)
    t1, t2 = q.falas[0] + .85, q.falas[0] + 1.8
    s1, s2 = q.f(0, -.1, .4), q.f(0, .15, .4)
    toque = lambda t: pulso(q.t, t, .16)
    ok, gostei = q.t >= t1, q.t >= t2
    if s1 > .02:
        estouro(d, 490, 215, q.t - t1, 270)
        with plano(d, 490, 215, s1 * (1 - .08 * toque(t1))):
            adesivo(d.c, lambda p: p.caixa(-290, -66, 580, 132, "#6d7480" if ok else VERMELHO, 38, TINTA, 6), 8)
            d.texto(-34 if ok else 0, 0, "INSCRITO" if ok else "INSCREVA-SE", 74, PAPEL, 470)
        if ok:
            sininho(d, 700, 218, 1.15 * ease((q.t - t1) / .25) + .01, 20 * sin(17 * (q.t - t1)) * max(0, 1 - (q.t - t1) / 1.3))
    if s2 > .02:
        estouro(d, 960, 215, q.t - t2, 160)
        pula = 26 * pulso(q.t, t2 + .28, .26)
        joinha(d, 960, 212 - pula, 1.12 * s2 * (1 - .1 * toque(t2)), gostei, -14 * pulso(q.t, t2 + .28, .3))
    # Vai do canto ao botão, do botão ao joinha e sai por baixo.
    a, b, c = ease((q.t - t1 + .75) / .6), ease((q.t - t1 - .25) / .55), ease((q.t - t2 - .45) / .6)
    px = 760 - 180 * a + 400 * b + 60 * c
    py = 860 - 615 * a + 5 * b + 640 * c - 50 * sin(pi * b)
    if a > .01 and c < .99:
        patinha(d, px, py, .8, max(toque(t1), toque(t2)))


def f_curte(q):
    """O joinha grande no centro: a patinha toca, ele pula e solta corações."""
    d = q.d
    turma(q, True)
    t1 = q.falas[0] + .75
    s, gostei = q.f(0, -.15, .4), q.t >= t1
    if s < .02:
        return
    d.oval(640, 232, 158 * s, 158 * s, "#2a4c63", PAPEL, 7)
    estouro(d, 640, 232, q.t - t1, 190)
    u = max(0, q.t - t1)
    joinha(d, 640, 228 - 34 * pulso(q.t, t1 + .3, .28) - 5 * sin(3.2 * u) * gostei, 1.42 * s * (1 - .1 * pulso(q.t, t1, .16)), gostei, -16 * pulso(q.t, t1 + .3, .32) + 4 * sin(2.6 * u))
    if gostei:
        for n in range(9):  # corações sobem dos lados e somem
            g = (u * .42 + n / 9) % 1
            if u * .42 + n / 9 >= .12 * n or u > 2:
                lado = -1 if n % 2 else 1
                d.coracao(640 + lado * (215 + 45 * (n % 4)) + 16 * sin(4 * g + n), 390 - 330 * g, (20 + 4 * (n % 3)) * sin(pi * g) + .1)
    a, c = ease((q.t - t1 + .7) / .55), ease((q.t - t1 - .35) / .6)
    if a > .01 and c < .99:
        patinha(d, 760 - 80 * a + 90 * c, 860 - 590 * a + 620 * c, .82, pulso(q.t, t1, .16))


# Miados: a mesma tabela toca o som e abre a boca do gato. ``dt`` conta do fim da fala.
def _m(quadro, fala, dt, gato_, som=PADRAO, vol=.8, modo=""):
    return dict(quadro=quadro, fala=fala, dt=dt, gato=gato_, som=som, dur=duracao(som), vol=vol, modo=modo)


MIADOS = [
    _m("m_abraco", 2, .15, "masha"), _m("m_abraco", 2, 1.05, "masha", "G2", .7),
    _m("m_vizinha", 0, .15, "masha", "G3", .75),
    _m("c_mia", 0, .15, "colonia", vol=.7), _m("c_mia", 1, .1, "colonia", vol=.9), _m("c_mia", 1, 1.05, "colonia", "G3", 1.0),
    _m("c_dorme2", 0, .2, "colonia", "G1", .6, "parede"),
    _m("u_bueiro", 0, .05, "u2", "D", .7), _m("u_bueiro", 0, .5, "u5", "F", .75), _m("u_bueiro", 0, .95, "u3", "E", .7),
    _m("u_bueiro", 0, 1.2, "u6", "B", .7), _m("u_bueiro", 0, 1.5, "u4", "G1", .75), _m("u_bueiro", 0, 1.75, "u1", "C", .7),
    _m("u_bueiro", 1, .1, "u2", "D", .6), _m("u_bueiro", 1, .5, "u3", "E", .6),
    _m("n_chama", 0, .12, "midnight", "H1", .7),
    _m("n_baba", 0, .12, "midnight", "H1", 1.0), _m("n_baba", 0, 1.3, "midnight", "H2", 1.0),
    _m("n_som", 0, .15, "midnight", "H1", .8, "baba"), _m("n_som", 1, .2, "midnight", "H2", .65, "baba"),
]
RESPIRO = {("m_abraco", 2): 1.1, ("m_vizinha", 0): .4, ("c_mia", 0): .3, ("c_mia", 1): 1.2, ("c_dorme2", 0): .2, ("u_bueiro", 0): 2.1, ("u_bueiro", 1): .4,
           ("n_chama", 0): .2, ("n_baba", 0): 1.6, ("n_som", 0): .6, ("n_som", 1): .2}

PLANOS = {k: v for k, v in globals().items() if k[:2] in ("g_", "m_", "c_", "s_", "u_", "n_", "p_") and callable(v)}
PLANOS.update(turma=p_turma, previa=p_previa, cartao=p_cartao, mapa=p_mapa, turma2=p_turma2, turma3=p_turma3, recado=p_recado, segue=f_segue, curte=f_curte)
CORES = {"gatubela": ("#b8567a", "#c4648a"), "masha": ("#3f6f96", "#4b7da5"), "colonia": ("#4d7a68", "#588875"), "spuds": ("#a8443c", "#b5524a"),
         "mumbai": ("#c9793e", "#d4874c"), "midnight": ("#5a4488", "#674f98"), "pixie": ("#2f7a86", "#3b8894")}
GATOS = {"mumbai": ("u3", "u2", "u1")}


def capitulos(lista):
    return {c["id"]: dict(nome=c["nome"], lugar=c["lugar"], numero=n, cores=CORES.get(c["id"], ("#355f7a", "#3d6c89")), gatos=GATOS.get(c["id"], (c["id"],)))
            for n, c in enumerate(lista)}
