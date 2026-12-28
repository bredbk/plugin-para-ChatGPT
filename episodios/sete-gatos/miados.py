"""Miados de gatos de verdade, aprovados pela autora em 28/12/2026. Gravações CC0 do Freesound, em motor/sons/miados.

G1 é o miado padrão. A boca do desenho segue o volume da própria gravação. Origem de cada som em sons/miados/ORIGEM.md.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np

PASTA, SR = Path(__file__).parent / "sons" / "miados", 48000
PADRAO = "G1"


@lru_cache(None)
def som(nome=PADRAO):
    """O miado com volume médio 1 no trecho forte e a curva de abertura da boca, a cada 10 ms."""
    from scipy.io import wavfile
    if not (PASTA / f"{nome}.wav").exists():
        raise FileNotFoundError(f"Falta o miado {nome}. Rode cortar_miados.py, que baixa as gravações e refaz os cortes.")
    sr, y = wavfile.read(PASTA / f"{nome}.wav")
    assert sr == SR, nome
    y = y / 32767 / .12
    e = np.sqrt(np.convolve(y ** 2, np.hanning(2880) / np.hanning(2880).sum(), "same"))[::480]
    return y, np.clip(e / e.max() * 1.25 - .08, 0, 1)


def duracao(nome=PADRAO):
    return len(som(nome)[0]) / SR


def abertura(x, nome=PADRAO):
    """Quanto a boca abre em cada instante do miado, de 0 a 1."""
    e = som(nome)[1]
    return np.interp(x, np.linspace(0, 1, len(e)), e)


def _faixa(y, a, b, ordem=2):
    """Filtro de fase zero pela transformada: corta graves e agudos com curva suave."""
    n = len(y) + SR // 4
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-6
    g = 1 / np.sqrt((1 + (a / f) ** (2 * ordem)) * (1 + (f / b) ** (2 * ordem)))
    return np.fft.irfft(np.fft.rfft(y, n) * g, n)[:len(y)]


def toca(nome=PADRAO, modo=""):
    """O miado pronto para a mixagem. "baba" passa pelo alto-falante da babá eletrônica; "parede" vem de outro cômodo."""
    y = np.concatenate([som(nome)[0], np.zeros(int(.1 * SR))])
    if modo == "baba":
        y = _faixa(np.tanh(.6 * _faixa(y, 380, 2000, 2)), 340, 2200, 2) * 1.5
    elif modo == "parede":
        y = _faixa(y, 150, 800, 2)
    return y
