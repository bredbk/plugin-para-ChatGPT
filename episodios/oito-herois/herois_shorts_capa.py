"""Capas em pé dos oito shorts dos gatos heróis, no estilo das capas Scarlett: faixa com duas linhas e o gato grande.

Uso na raiz, com PYTHONPATH=motor e LONGO=herois:
  tts/Scripts/python.exe motor/herois_shorts_capa.py NOME IMAGEM [largura]
"""
import sys

import numpy as np
import skia as sk
from PIL import Image

import herois_arte as arte
from estudio.scarlett import PAPEL, TINTA, VERMELHO, Pincel, largura_do_texto
from herois_arte import PISO, plano
from longo_base import DiretorLongo, Quadro

ALTO, CHAO = 348, 1150  # fim da faixa e linha do chão, na tela de 720 x 1280


def manchete(d, cor, a, b):
    """A faixa das outras capas, com a segunda linha um pouco menor para o acento caber no vermelho."""
    d.caixa(0, 0, 720, ALTO, cor)
    d.texto(360, 102, a, 102, PAPEL, 600, 5)
    n = min(96, 96 * 556 / largura_do_texto(b, 96))
    x = 360 - (largura_do_texto(b, n) + 84) / 2
    d.pol([(x, 192), (720 - x, 185), (710 - x, 250), (720 - x, 315), (x, 321), (x + 10, 250)], VERMELHO)
    d.texto(360, 256, b, n, PAPEL, 563, 1)


def homer(q):
    arte.quarto_gwen(q, 1)
    arte.ladrao(q, 815, "assustado", olhar=-10, giro=5, maos=(("ang", 46, 166),) * 2)
    q.g("homer", 575, PISO + 30, .8, "bravo", olhar=10)


def smudge(q):
    arte.rua_ingl(q.d, q.t)
    q.h("ethan", 465, PISO - 4, 1.12, "feliz", olhar=10)
    o = q.dr.atores["smudge"]
    o.escuros = True
    q.g("smudge", 705, PISO + 30, .9, "bravo", olhar=0)
    o.escuros = False


def pwditat(q):
    d = q.d
    arte.jardim(d, q.t)
    arte.flores(d, range(330, 980, 74), 566, "#e58fb0")
    q.g("terfel", 510, PISO + 12, 1.12, "feliz", olhar=8)
    q.g("pwditat", 748, PISO + 30, .66, "feliz", frente=-1, olhar=-9, alvo=(655, PISO - 110), f=1)


def billy(q):
    d = q.d
    arte.sala_sam(q, True)
    arte.dormindo(q, "sam", x=arte.XC, cor="#8a6a9a")
    q.dr.atores["billy"].mia = 1
    arte.figura(q.dr, d, "billy", 625, PISO - 190, .8, q.t, q.dur, "bravo", frente=-1, olhar=-11, sombra=False)
    arte.ondas(d, 440, 290, q.t, -1, 1.1, forca=1)


def simon(q):
    d = q.d
    arte.conves(d, q.t)
    x, y, k = 640, PISO + 30, 1.02
    arte.simon(q, x, y, k, "feliz", olhar=0)
    with plano(d, x, y, k, 246, 532):  # boné de marinheiro entre as orelhas
        d.caixa(160, 42, 172, 62, "#f4f1e8", 28, TINTA, 5)
        d.caixa(150, 88, 192, 34, "#22314f", 8, TINTA, 5)
    arte.medalha(d, 640, PISO - 92, 1.35)


def tommy(q):
    d = q.d
    arte.sala_gary(q)
    arte.fone_chao(d, 508, PISO + 46, 1.05, q.t, 0, 1)
    q.g("tommy", 735, PISO + 30, .92, "curioso", frente=-1, olhar=-8, alvo=(606, PISO - 8), f=1)


def thula(q):
    d = q.d
    arte.jardim(d, q.t)
    arte.flores(d, range(330, 980, 74), 566)
    q.h("iris", 520, PISO + 8, 1.12, "feliz", olhar=9)
    q.g("thula", 755, PISO + 30, .74, "feliz", frente=-1, olhar=-6)
    arte.flores(d, range(370, 980, 92), PISO + 70)
    for x, y, r in ((650, 130, 22), (700, 72, 15)):
        d.coracao(x, y, r, VERMELHO)


def faith(q):
    d = q.d
    arte.porao(d, 1, 1)
    x, y, k = 640, PISO + 26, 1.04
    q.g("faith", x, y, k, "feliz", olhar=0)
    arte.poeira(q, x, y, k)
    arte.panda(q, x + 12, y + 18, .44, "curioso", olhar=-5, cauda=0, sombra=False)


# nome: linha 1, linha 2, desenho, centro x, tamanho
CAPAS = {
    "homer": ("LADRÃO NA", "CASA ERRADA!", homer, 680, 1.3), "smudge": ("O GATO", "SEGURANÇA", smudge, 610, 1.3),
    "pwditat": ("UMA", "GATA-GUIA?", pwditat, 645, 1.3), "billy": ("ELE NÃO DEIXOU", "ELA DORMIR", billy, 540, 1.12),
    "simon": ("O GATO", "MARINHEIRO", simon, 640, 1.3), "tommy": ("ELE LIGOU PRA", "POLÍCIA?", tommy, 655, 1.3),
    "thula": ("A MELHOR", "AMIGA", thula, 650, 1.3), "faith": ("CORAGEM", "DE MÃE", faith, 640, 1.3),
}


def capa(nome, largura=2160):
    a, b, desenho, x, k = CAPAS[nome]
    tl = dict(fps=60, quadros=600, cenas=[dict(capitulo=nome, quadro="b_casa", legenda="", quadro_inicio=0, quadro_fim=600, inicio_s=0, fim_s=10,
                                               voz_inicio_s=0, voz_fim_s=1)])
    dr = DiretorLongo(tl, arte.ELENCO, arte.PLANOS, {}, 64, 1, ())
    dr.sup = sk.Surface(largura, largura * 16 // 9)
    c = dr.c = dr.sup.getCanvas()
    c.scale(largura / 720, largura / 720)
    d = Pincel(c)
    c.save()
    c.clipRect(sk.Rect.MakeLTRB(0, ALTO - 1, 720, 1280))
    c.translate(360 - x * k, CHAO - PISO * k)
    c.scale(k, k)
    desenho(Quadro(dr, d, 1.1, 10, [0], {}, 0))
    c.restore()
    manchete(d, arte.CORES[nome][0], a, b)
    return Image.fromarray(np.asarray(dr.sup.toarray(colorType=sk.kRGBA_8888_ColorType))[:, :, :3].copy())


if __name__ == "__main__":
    capa(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 2160).save(sys.argv[2])
