"""Miados por síntese: harmônicos moldados por ressonâncias que abrem e fecham como a boca do gato. Sem ruído.

Cada gato muda de altura, duração, contorno e tamanho da boca. ``abafado`` imita o alto-falante da babá eletrônica
ou uma parede no caminho.
"""
import numpy as np

T = [0, .1, .25, .45, .65, .85, 1]
CONTORNOS = {  # altura ao longo do miado, em relação ao tom do gato
    "miau": [.8, .95, 1.12, 1.15, 1.02, .82, .68],
    "pedido": [.78, .9, 1.0, 1.06, 1.12, 1.18, 1.08],
    "longo": [.76, .96, 1.14, 1.16, 1.12, .98, .74],
    "curto": [.9, 1.08, 1.2, 1.14, .98, .84, .74],
    "choroso": [.95, 1.14, 1.06, .97, 1.02, .88, .72],
}


def abertura(x, contorno="miau"):
    """Quanto a boca abre em cada instante, de 0 a 1. O desenho usa a mesma curva."""
    v = [0, .3, .85, 1, .8, .38, 0] if contorno != "longo" else [0, .35, .9, 1, 1, .6, 0]
    return np.interp(x, T, v)


def miado(sr, dur, hz, contorno="miau", boca=1.0, semente=0):
    rng, n = np.random.default_rng(semente), int(dur * sr)
    t = np.arange(n) / sr
    x = t / dur
    liso = lambda v: np.convolve(np.pad(np.interp(x, T, v), sr // 40, "edge"), np.hanning(sr // 20 + 1) / np.hanning(sr // 20 + 1).sum(), "same")[sr // 40:sr // 40 + n]
    f0 = hz * liso(CONTORNOS[contorno])
    for f, a in ((5.1, .009), (8.3, .005), (13.7, .003)):  # tremor pequeno, para não soar como apito
        f0 *= 1 + a * np.sin(2 * np.pi * (f * rng.uniform(.9, 1.1) * t + rng.random()))
    fase = 2 * np.pi * np.cumsum(f0) / sr
    ab = abertura(x, contorno)
    # "mi" fechado e agudo, "a" aberto, "u" fechado e grave.
    formantes = ((520 + 880 * ab, 190), (liso([2900, 3000, 2600, 2150, 1800, 1350, 1200]), 300), (liso([4300, 4300, 4100, 3900, 3700, 3400, 3300]), 480), (np.full(n, 6100.), 800))
    y = np.zeros(n)
    for h in range(1, int(11000 / f0.min()) + 1):
        f = f0 * h
        g = 1 / h ** .4
        for c, larg in formantes:
            c = c / boca
            g = g * c * c / np.sqrt((c * c - f * f) ** 2 + (larg * f) ** 2)
        y += g * np.clip((11000 - f) / 1500, 0, 1) * np.sin(h * fase + .4 * h * h % 6.28)
    vol = liso([0, .3, .85, 1, .86, .45, 0]) * (1 + .07 * np.sin(fase / 2)) * np.minimum(1, t / .03) * np.minimum(1, (dur - t) / .06)
    y *= vol
    return y / np.sqrt(np.mean(y[ab > .3] ** 2))


def _faixa(y, sr, a, b, ordem=2):
    """Filtro de fase zero pela transformada: corta graves e agudos com curva suave."""
    n = len(y) + sr // 4
    f = np.fft.rfftfreq(n, 1 / sr) + 1e-6
    g = 1 / np.sqrt((1 + (a / f) ** (2 * ordem)) * (1 + (f / b) ** (2 * ordem)))
    return np.fft.irfft(np.fft.rfft(y, n) * g, n)[:len(y)]


def ambiente(y, sr, modo=""):
    """Sala pequena. "baba" passa pelo alto-falante; "parede" vem de fora do quarto."""
    y = np.concatenate([y, np.zeros(int(.22 * sr))])
    if modo == "baba":
        y = 1.5 * _faixa(np.tanh(.9 * _faixa(y, sr, 520, 1900, 3)), sr, 480, 2100, 3)
    elif modo == "parede":
        y = _faixa(y, sr, 150, 900, 2)
    seco = y.copy()
    for atraso, g in ((.013, .16), (.029, .12), (.047, .08), (.083, .05)):
        k = int(atraso * sr)
        y[k:] += g * _faixa(seco, sr, 200, 3200, 1)[:-k]
    y[-int(.05 * sr):] *= np.linspace(1, 0, int(.05 * sr))
    return y
