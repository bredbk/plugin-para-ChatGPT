"""Capa com quatro fotos em recortes assimétricos e os quatro gatos desenhados na frente.
Uso na raiz, com PYTHONPATH=".;episodios/sete-gatos;episodios/zebby": python episodios/sete-gatos/bebes_capa_fotos.py IMAGEM [largura] [pt|en]
As fotos são de uso livre e mostram gatos parecidos, não os das histórias: saidas/Sete-Gatos/Fotos-livres/fontes.md.
"""
import sys

import numpy as np
from PIL import Image

import bebes as b
from bebes_arte import *  # noqa: F403
from bebes_capas import fita, foto
from longo_base import Quadro

# arquivo, cantos do recorte, rosto na foto (fração), centro do rosto na capa, largura da foto
FOTOS = (
    ("1-Masha.jpg", ((20, 212), (300, 184), (350, 700), (20, 684)), (.505, .291), (172, 338), 570),
    ("4-Gatubela.jpg", ((330, 182), (640, 206), (606, 686), (378, 702)), (.410, .343), (488, 342), 930),
    ("5-Spuds.jpg", ((670, 204), (968, 180), (934, 702), (634, 688)), (.402, .362), (808, 338), 1330),
    ("6-Pixie.jpg", ((998, 180), (1260, 210), (1260, 688), (962, 704)), (.515, .395), (1122, 342), 610),
)
TEXTOS = {"pt": ("7 GATOS", "SALVARAM BEBÊS"), "en": ("7 CATS", "SAVED BABIES")}
GATOS = (("masha", 172, 8), ("gatubela", 474, 8), ("spuds", 818, -8), ("pixie", 1112, -8))


def capa(q, idioma="pt"):
    d = q.d
    d.caixa(-10, -10, 1300, 740, "#27395f")
    for f in FOTOS:
        foto(d, *f)
    for a, x, l in GATOS:
        q.g(a, x, 708, .47, "feliz", olhar=l, frente=1 if x < 640 else -1, sombra=False)
    bebe(d, 640, 708, .82, "enrolado", ROUPA["samuel"], "dorme", 0, sombra=False)
    titulo, faixa = TEXTOS[idioma]
    d.texto(270, 88, titulo, 122, PAPEL, 440, 8)
    fita(d, 880, 88, faixa, 100, 720)


if __name__ == "__main__":
    dr = b.diretor(b.linha_do_tempo("saidas/Sete-Gatos/V7/pt"), int(sys.argv[2]) if len(sys.argv) > 2 else 3840)
    dr.miados = ()
    capa(Quadro(dr, Pincel(dr.c), 1.1, 4, [0], {}, 0), sys.argv[3] if len(sys.argv) > 3 else "pt")
    Image.fromarray(np.asarray(dr.sup.toarray(colorType=sk.kRGBA_8888_ColorType))[:, :, :3].copy()).save(sys.argv[1])
