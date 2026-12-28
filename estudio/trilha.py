"""Trilha original por episódio (F1). A partitura vem da semente e do humor.

``partitura`` não conhece a duração: PT e EN do mesmo episódio têm o mesmo tom,
andamento, acordes, ritmo e melodia. ``compor`` só decide quantos compassos cabem.
"""

import numpy as np

# Graus: (semitons acima do tom, acorde menor?)
_GRAUS = {
    "I": (0, 0), "ii": (2, 1), "iii": (4, 1), "IV": (5, 0), "V": (7, 0), "vi": (9, 1),
}
_PROGRESSOES = {
    "heroico": ["I V vi IV", "I IV V I", "vi IV I V", "I iii IV V", "IV I V vi",
                "I IV vi V", "I V IV V", "vi V IV V"],
    "divertido": ["I vi ii V", "I IV I V", "I ii V I", "IV V iii vi", "I V ii V",
                  "I IV ii V", "ii V I vi", "I iii ii V"],
    "emocionante": ["vi IV I V", "I vi IV V", "vi ii V I", "IV I V vi", "I iii vi IV",
                    "vi iii IV I", "IV V vi I", "ii vi IV V"],
}
_SEGUNDOS_POR_COMPASSO = {"heroico": 2.0, "divertido": 1.7, "emocionante": 2.6}
# Colcheias (0 a 7) em que cada parte toca.
_BAIXO = [(0, 4, 7), (0, 3, 6), (0, 4), (0, 2, 4, 6), (0, 3, 4, 7), (0, 5, 6)]
_ACORDES = [(1, 3, 5, 7), (0, 3, 6), (2, 6), (0, 2, 5), (1, 4, 6), (0, 4)]
_BUMBO = [(0, 4), (0, 3, 6), (0, 5), (0, 2, 4, 6), (0, 3, 4), (0,)]
_CAIXA = [(2, 6), (4,), (2, 5), (6,), (3, 7)]
_ESCALA = (0, 2, 4, 5, 7, 9, 11)
# Peso de cada harmônico: flauta, caixinha de música, cordas, órgão.
_TIMBRES = [(1, .1, .05), (1, .05, .3, .2), (1, .45, .25, .12), (1, .3, 0, .25)]


def partitura(semente: int, humor: str) -> dict:
    """Escolhas musicais do episódio, iguais em qualquer duração ou idioma."""
    rng = np.random.default_rng(int(semente))

    def um(opcoes):
        return opcoes[int(rng.integers(len(opcoes)))]

    a, b = rng.choice(len(_PROGRESSOES[humor]), 2, replace=False)
    prog = " ".join(_PROGRESSOES[humor][int(k)] for k in (a, b)).split()
    # Quatro compassos de melodia: passos curtos na escala, com pausas.
    densidade = rng.uniform(.45, .8)
    passo, melodia = int(rng.integers(0, 5)), []
    for _ in range(4):
        compasso = []
        for _ in range(8):
            passo = int(np.clip(passo + um((-2, -1, -1, 0, 1, 1, 2, 3)), -2, 8))
            compasso.append(passo if rng.random() < densidade else None)
        melodia.append(compasso)
    return dict(
        tom=int(rng.integers(43, 55)),
        compasso_s=round(_SEGUNDOS_POR_COMPASSO[humor] * float(rng.uniform(.8, 1.25)), 4),
        progressao=prog,
        baixo=um(_BAIXO), acordes=um(_ACORDES), bumbo=um(_BUMBO), caixa=um(_CAIXA),
        melodia=melodia,
        oitava_melodia=um((12, 12, 24)),
        suingue=um((0.0, 0.0, .12, .2)),
        timbre_acordes=um(_TIMBRES), timbre_melodia=um(_TIMBRES),
        tom_bumbo=float(rng.uniform(44, 62)),
        volume_baixo=float(rng.uniform(.18, .27)),
        volume_bumbo=float(rng.uniform(.1, .2)),
        volume_melodia=float(rng.uniform(.08, .13)),
    )


def compor(semente: int, humor: str, duracao: float, calmos=(), sr: int = 48000,
           pratos: bool = True) -> np.ndarray:
    """Áudio mono da trilha. A mesma entrada gera sempre as mesmas amostras.

    ``pratos``: percussão aguda feita de ruído. No celular ela pode soar como chiado.
    """
    p = partitura(semente, humor)
    ruido = np.random.default_rng([int(semente), 1])
    audio = np.zeros(int(sr * (duracao + 3)))
    n = max(1, round(duracao / p["compasso_s"]))
    colcheia = duracao / (8 * n)

    def nota(inicio, midi, vol, dur, timbre):
        s = int(inicio * sr)
        a = audio[s:s + int(dur * sr)]
        z = np.arange(len(a)) / sr
        w = 2 * np.pi * 440 * 2 ** ((midi - 69) / 12) * z
        onda = sum(peso * np.sin((k + 1) * w) for k, peso in enumerate(timbre) if peso)
        a += vol * onda * np.exp(-4 * z / dur) * np.minimum(z * 70, 1)

    for b in range(n):
        ultimo = b == n - 1  # termina no repouso
        grau, menor = _GRAUS["I" if ultimo else p["progressao"][b % len(p["progressao"])]]
        raiz = p["tom"] + grau
        triade = (0, 3 if menor else 4, 7)
        for j in range(1 if ultimo else 8):
            inicio = (b * 8 + j + (p["suingue"] if j % 2 else 0)) * colcheia
            calmo = any(x < inicio < y for x, y in calmos)
            if j in p["baixo"]:
                nota(inicio, raiz - 12 + (7 if j >= 4 else 0), p["volume_baixo"], .63, (1, .25, .08))
            if ultimo or j in p["acordes"]:
                for h in triade:
                    nota(inicio, raiz + h + 12, .056, 1.8 if ultimo else .42, p["timbre_acordes"])
            m = p["melodia"][b % 4][j]
            if m is not None and not ultimo and (not calmo or j % 4 == 0):
                oitava, k = divmod(m, 7)
                midi = p["tom"] + _ESCALA[k] + 12 * oitava
                if j % 4 == 0:  # tempo forte: nota do acorde mais próxima
                    midi = min((raiz + h + 12 * o for h in triade for o in (-1, 0, 1)),
                               key=lambda x: (abs(x - midi), x))
                nota(inicio, midi + p["oitava_melodia"], p["volume_melodia"], .6, p["timbre_melodia"])
            s = int(inicio * sr)
            a = audio[s:s + int(.15 * sr)]
            z = np.arange(len(a)) / sr
            if j in p["bumbo"]:
                fase = p["tom_bumbo"] * z + 1.6 * (1 - np.exp(-48 * z))
                a += p["volume_bumbo"] * np.sin(2 * np.pi * fase) * np.exp(-23 * z)
            if pratos and not calmo:
                chiado = np.diff(ruido.normal(size=len(a)), prepend=0)
                forte = j in p["caixa"]
                a += chiado * (.039 if forte else .013) * np.exp(-z * (33 if forte else 78))
    return audio[:int(round(duracao * sr))]
