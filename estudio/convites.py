"""Patinha que mostra onde curtir e se inscrever no Shorts.

Posições em unidades de palco (360 × 640), medidas num print do app para iPhone em
12/2026. O app amplia o vídeo e corta uns 19 de cada lado. Nele, o coração fica em
(318, 389) e o nome do canal em y = 598, com o botão de inscrição à direita do nome.
Isso muda com o aparelho: por isso o coração é maior que o do app e continua
visível se o botão estiver um pouco deslocado.
"""

from math import cos, exp, sin

import skia as sk

from .arte import CREME, ROSA, tinta
from .episodio import CANAIS

DURACAO_LIKE_S = 2.2
FRASES = {"pt": "Inscreva-se|no {}", "en": "Subscribe to|{}"}


def cor_da_pata(ep):
    """A cor do primeiro animal que aparece na história."""
    for cena in ep.cenas:
        for m in cena.elenco:
            if ep.personagens[m.ator].tipo in ("gato", "cao"):
                return ep.personagens[m.ator].cor
    return "#EE8449"


def _suave(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def _entrada(s, fim):
    """Cresce com um pequeno quique e some suavemente até ``fim``."""
    return max(0, 1 - exp(-7 * s) * cos(11 * s)) * (1 - _suave((s - fim + 0.25) / 0.25))


def _toques(s, *instantes):
    return sum(exp(-(((s - t) / 0.09) ** 2)) for t in instantes)


def _coracao(d, x, y, r, k):
    p = sk.Path().moveTo(x, y + r)
    p.cubicTo(x - 1.9 * r, y - 0.25 * r, x - 0.95 * r, y - 1.45 * r, x, y - 0.45 * r)
    p.cubicTo(x + 0.95 * r, y - 1.45 * r, x + 1.9 * r, y - 0.25 * r, x, y + r)
    d.c.drawPath(p.close(), tinta(k))


def patinha(d, x, y, angulo, escala, cor):
    """Pata curta, com contorno de adesivo. A ponta fica em (x, y); ângulo 0 aponta à direita."""
    if escala <= 0.02:
        return
    c = d.c
    c.save()
    c.translate(x, y)
    c.rotate(angulo)
    c.scale(escala, escala)
    c.translate(-14, 0)
    for folga, braco, palma in ((3.5, CREME, CREME), (0, cor, "#FFF9EC")):
        d.linha(-24, 0, 0, 0, braco, 25 + 2 * folga)
        d.oval(0, 0, 17 + folga, 16 + folga, palma)
    d.oval(-4, 0, 5, 6.3, "#F49986")
    for j in (-8, 0, 8):
        d.oval(8 - abs(j) * 0.35, j, 2.8, 3.2, "#F49986")
    c.restore()


def convite_curtir(d, s, cor):
    """Na lateral: o coração acende atrás do botão do app e a patinha toca nele."""
    e, toque = _entrada(s, DURACAO_LIKE_S - 0.1), _toques(s, 0.7, 1.2)
    r = 15 * e * (1 + 0.2 * toque)
    if r > 0.3:
        _coracao(d, 318, 389, r + 2.5, CREME)
        _coracao(d, 318, 389, r, ROSA if s >= 0.7 else "#CDBEB8")
    for i in range(4):
        q = s - 0.7 - i * 0.14
        if 0 < q < 0.9:
            _coracao(d, 309 + i * 6 + 3 * sin(6 * q + i), 366 - 42 * q, 4.5 * (1 - q), ROSA)
    patinha(d, 293 + 7 * toque - 26 * (1 - min(e, 1)), 392, -4, e, cor)


def convite_inscrever(d, s, lang, cor):
    """No painel vazio, logo acima do nome do canal no app."""
    e = _suave(s / 0.3)
    d.c.save()
    d.c.translate(0, 8 * (1 - e))
    for j, linha in enumerate(FRASES[lang].format(CANAIS[lang]).split("|")):
        d.texto(linha, 467 + j * 30, 23, CREME, 252)
    d.c.restore()
    ritmo = _toques(s, 0.7, 1.1, 1.7, 2.1)
    patinha(d, 165, 566 + 9 * ritmo, 90, max(0, 1 - exp(-7 * s) * cos(11 * s)), cor)
