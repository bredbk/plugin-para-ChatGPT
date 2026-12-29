"""Capas horizontais do compilado dos sete gatos, com o elenco e os cenários do próprio vídeo.
Uso na raiz, com PYTHONPATH=".;episodios/sete-gatos;episodios/zebby": python episodios/sete-gatos/bebes_capas.py PASTA [largura] [nomes]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import bebes as b
from bebes_arte import *  # noqa: F403
from longo_base import Quadro


def fita(d, x, y, s, n, larg):
    """Faixa vermelha das capas do canal, um pouco torta."""
    a, h = larg / 2, n * .72
    d.pol([(x - a, y - h + 5), (x + a, y - h - 5), (x + a - 12, y), (x + a, y + h - 6), (x - a, y + h + 4), (x - a + 12, y)], VERMELHO)
    d.texto(x, y, s, n, PAPEL, larg - 56, 3)


def coluna(d, cor):
    """Título na esquerda. O canto de baixo, à direita, fica livre para o tempo que o YouTube escreve."""
    d.caixa(-10, -10, 480, 740, cor)
    d.caixa(464, -10, 7, 740, TINTA)
    d.texto(232, 138, "7 GATOS", 128, PAPEL, 420, 8)
    d.texto(232, 268, "SALVARAM", 96, PAPEL, 420, 7)
    fita(d, 232, 430, "BEBÊS", 128, 420)
    d.texto(232, 590, "HISTÓRIAS REAIS", 44, PAPEL, 400, 5)


def capa_a(q):
    """Masha aquece o bebê na caixa, na neve."""
    d = q.d
    with plano(d, 875, 690, 1.28, 640, PISO + 24):
        with plano(d, 0, 0, 1, 330, 0):
            entrada(d, q.t)
            neve(d, q.t)
            neve(d, q.t + 7.3)  # a neve fica atrás, para não cair em cima dos rostos
        caixa_papelao(d, 640, PISO + 14, 560, 210)
        with plano(d, 722, PISO - 74, giro=-10):
            q.g("masha", 0, 0, .74, "feliz", frente=-1, olhar=-13, sombra=False)
        bebe(d, 535, PISO - 92, 1.2, "enrolado", ROUPA["masha"], "dorme", q.t, sombra=False, frente=-1)
        caixa_papelao(d, 640, PISO + 14, 560, 132, True)
    coluna(d, "#27395f")


def capa_b(q):
    """Gatúbela para o Samuel antes da escada."""
    d = q.d
    with plano(d, 875, 640, 1.52, 722, PISO):
        escada(d, q.t)
        bebe(d, 585, PISO + 6, 1.0, "engatinha", emo="feliz", t=q.t, andou=20, forca=1, **SAMUEL)
        q.g("gatubela", 806, PISO + 10, .56, "bravo", frente=-1, olhar=-13)
    coluna(d, "#2f5d50")


def capa_c(q):
    """Os sete gatos em volta de um bebê que dorme."""
    d = q.d
    raios(d, 640, 470, "#355f7a", "#3d6c89", 0)
    d.oval(640, 700, 780, 130, "#2a4c63")
    for a, x, y, k, l in (("pixie", 640, 535, .58, 0), ("u1", 388, 535, .58, 8), ("midnight", 892, 535, .58, -8), ("colonia", 136, 535, .58, 12),
                          ("spuds", 1144, 535, .58, -12), ("masha", 262, 706, .56, 12), ("gatubela", 1018, 706, .56, -12)):
        q.g(a, x, y, k, "feliz" if a in ("u1", "spuds", "pixie") else "curioso", olhar=l, frente=1 if x <= 640 else -1)
    d.oval(640, 690, 230, 34, "#e8b04f", TINTA)
    bebe(d, 640, 690, 1.35, "enrolado", ROUPA["stacey"], "dorme", 0, sombra=False)
    d.caixa(-10, -10, 1300, 196, "#27395f")
    d.caixa(-10, 184, 1300, 7, TINTA)
    d.texto(270, 92, "7 GATOS", 122, PAPEL, 440, 8)
    fita(d, 880, 92, "SALVARAM BEBÊS", 100, 720)


FOTOS = Path("saidas/Sete-Gatos/Fotos-livres/originais")


def foto(d, arquivo, cantos, rosto, centro, zoom):
    """Foto dentro de um quadrilátero torto, com borda clara. ``rosto`` (fração da foto) cai em ``centro``; ``zoom`` é a largura da foto."""
    im = sk.Image.open(str(FOTOS / arquivo))
    k = zoom / im.width()
    x, y = centro[0] - rosto[0] * zoom, centro[1] - rosto[1] * im.height() * k
    xs, ys = [c[0] for c in cantos], [c[1] for c in cantos]
    assert x <= max(0, min(xs)) and y <= min(ys) and x + zoom >= min(1280, max(xs)) and y + im.height() * k >= min(720, max(ys)), arquivo
    p = sk.Path()
    p.addPoly([sk.Point(*c) for c in cantos], True)
    d.c.save()
    d.c.clipPath(p, True)
    d.c.drawImageRect(im, sk.Rect.MakeXYWH(x, y, zoom, im.height() * k), sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear))
    d.c.restore()
    for cor, n in ((TINTA, 20), (PAPEL, 12)):
        d.c.drawPath(p, sk.Paint(Color=sk.Color(*bytes.fromhex(cor[1:7])), Style=sk.Paint.kStroke_Style, StrokeWidth=n, AntiAlias=True, StrokeJoin=sk.Paint.kMiter_Join))


def desenhos(q, x, y, k):
    """Masha, o bebê e a Gatúbela, juntos, na frente das fotos."""
    with plano(q.d, x, y, k):
        q.g("masha", -196, 0, .72, "feliz", olhar=10, sombra=False)
        q.g("gatubela", 196, 0, .72, "feliz", frente=-1, olhar=-10, sombra=False)
        bebe(q.d, 0, 12, 1.25, "enrolado", ROUPA["samuel"], "dorme", 0, sombra=False)


def capa_d(q):
    """Título em cima; duas fotos tortas lado a lado."""
    d = q.d
    d.caixa(-10, -10, 1300, 740, "#27395f")
    foto(d, "1-masha-brunno-tozzo.jpg", ((22, 196), (600, 172), (690, 700), (22, 700)), (.505, .291), (318, 340), 780)
    foto(d, "3-gatubela-anna.jpg", ((632, 172), (1258, 204), (1258, 700), (722, 700)), (.494, .53), (985, 368), 1080)
    desenhos(q, 655, 698, .82)
    d.texto(270, 88, "7 GATOS", 122, PAPEL, 440, 8)
    fita(d, 880, 88, "SALVARAM BEBÊS", 100, 720)


def capa_e(q):
    """Título na esquerda; fotos de tamanhos diferentes, uma sobre a outra."""
    d = q.d
    d.caixa(-10, -10, 1300, 740, "#27395f")
    foto(d, "3-gatubela-anna.jpg", ((872, 34), (1256, 14), (1256, 470), (936, 500)), (.494, .53), (1078, 235), 900)
    foto(d, "1-masha-brunno-tozzo.jpg", ((468, 18), (850, 40), (912, 560), (452, 590)), (.505, .291), (664, 215), 700)
    desenhos(q, 862, 696, .88)
    d.texto(228, 150, "7 GATOS", 122, PAPEL, 400, 8)
    d.texto(228, 280, "SALVARAM", 92, PAPEL, 400, 7)
    fita(d, 228, 442, "BEBÊS", 124, 400)


if __name__ == "__main__":
    pasta, larg = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 3840
    pasta.mkdir(parents=True, exist_ok=True)
    dr = b.diretor(b.linha_do_tempo("saidas/Sete-Gatos/V7/pt"), larg)
    dr.miados = ()
    for nome, f in (("A-Masha", capa_a), ("B-Gatubela", capa_b), ("C-Turma", capa_c), ("D-Fotos", capa_d), ("E-Fotos", capa_e)):
        if sys.argv[3:] and nome not in sys.argv[3:]:
            continue
        dr.c.clear(0xFF342831)
        f(Quadro(dr, Pincel(dr.c), 1.1, 4, [0], {}, 0))
        Image.fromarray(np.asarray(dr.sup.toarray(colorType=sk.kRGBA_8888_ColorType))[:, :, :3].copy()).save(pasta / f"{nome}.png")
