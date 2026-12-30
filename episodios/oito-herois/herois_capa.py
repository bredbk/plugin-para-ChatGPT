"""Capa dos 8 gatos heróis: quatro fotos em recortes assimétricos e os gatos desenhados na frente.
Uso na raiz, com o PYTHONPATH do LEIAME e LONGO=herois: python episodios/oito-herois/herois_capa.py IMAGEM [largura] [pasta das fotos]
As fotos são de uso livre e mostram gatos parecidos, não os das histórias: saidas/Oito-Herois/Fotos-livres/fontes.md.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import bebes as b
import bebes_capas
from herois_arte import *  # noqa: F403
from longo_base import Quadro

FOTOS = Path("saidas/Oito-Herois/Fotos-livres/originais")
# arquivo, cantos do recorte, rosto na foto (fração), centro do rosto na capa, largura da foto
RECORTES = (
    ("1-Simon.jpg", ((20, 212), (300, 184), (350, 700), (20, 684)), (.51, .455), (162, 409), 480),
    ("2-Tommy.jpg", ((330, 182), (640, 206), (606, 686), (378, 702)), (.48, .38), (476, 381), 362),
    ("3-Thula.jpg", ((670, 204), (968, 180), (934, 702), (634, 688)), (.45, .315), (806, 361), 400),
    ("4-Faith.jpg", ((998, 180), (1260, 210), (1260, 688), (962, 704)), (.50, .37), (1116, 374), 362),
)
GATOS = (("simon", 172, 8), ("tommy", 486, 8), ("thula", 806, -8), ("faith", 1112, -8))


def medalha(d, x, y, k):
    """Medalha de herói, com fita e estrela."""
    with plano(d, x, y, k):
        for l in (-1, 1):
            d.pol([(l * 4, -96), (l * 40, -96), (l * 22, -20), (l * -10, -20)], VERMELHO if l < 0 else "#33517f", TINTA, 5)
        d.oval(0, 14, 50, 50, OURO, TINTA, 6)
        d.oval(0, 14, 37, 37, "#ffe08a", "#c9922e", 4)
        d.pol([((26 if n % 2 == 0 else 11) * sin(n * pi / 5), 14 - (26 if n % 2 == 0 else 11) * cos(n * pi / 5)) for n in range(10)], VERMELHO, TINTA, 3)


def capa(q):
    d = q.d
    d.caixa(-10, -10, 1300, 740, "#27395f")
    for f in RECORTES:
        bebes_capas.foto(d, *f)
    for a, x, l in GATOS:
        q.g(a, x, 708, .47, "feliz", olhar=l, frente=1 if x < 640 else -1, sombra=False)
    adesivo(d.c, lambda c: medalha(c, 646, 634, .92), 7)
    d.texto(270, 88, "8 GATOS", 122, PAPEL, 440, 8)
    bebes_capas.fita(d, 880, 88, "FORAM HERÓIS", 100, 720)


if __name__ == "__main__":
    bebes_capas.FOTOS = Path(sys.argv[3]) if len(sys.argv) > 3 else FOTOS
    dr = b.diretor(b.linha_do_tempo("saidas/Oito-Herois/V2/pt"), int(sys.argv[2]) if len(sys.argv) > 2 else 3840)
    dr.miados = ()
    capa(Quadro(dr, Pincel(dr.c), 1.1, 4, [0], {}, 0))
    Image.fromarray(np.asarray(dr.sup.toarray(colorType=sk.kRGBA_8888_ColorType))[:, :, :3].copy()).save(sys.argv[1])
