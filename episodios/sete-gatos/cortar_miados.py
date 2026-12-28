"""Baixa os miados do Freesound (CC0) e refaz os cortes usados no vídeo. Uso: python cortar_miados.py [ffmpeg]

As gravações não ficam no repositório. A origem de cada uma está em sons/miados/ORIGEM.md.
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

R, PASTA = 48000, Path(__file__).parent / "sons" / "miados"
ORIGEM = {"A": "110/110011_1537422", "B": "412/412017_3652520", "C": "333/333916_4930786", "D": "362/362652_5966858",
          "E": "714/714179_12865696", "F": "763/763906_13111422", "G": "728/728095_12846320", "H": "511/511448_3728489"}
CORTES = {"G1": ("G", .0, .66), "G2": ("G", 1.74, 2.36), "G3": ("G", 3.44, 4.16), "A": ("A", .13, 1.12), "B": ("B", .27, 1.03),
          "C": ("C", .17, 1.12), "D": ("D", .222, 1.14), "E": ("E", .0, .72), "F": ("F", .86, 1.56), "H1": ("H", 4.23, 5.09),
          "H2": ("H", 4.23, 5.09)}


def cortar(y, nome):
    """Tira graves e agudos fora do miado, suaviza as pontas e iguala o volume do trecho forte."""
    _, a, b = CORTES[nome]
    y = y[int(a * R):int(b * R)].astype(float)
    if nome == "H2":  # segundo miado do Midnight: o mesmo, um pouco mais agudo
        y = np.interp(np.arange(0, len(y) - 1, 1.05), np.arange(len(y)), y)
    y = sosfiltfilt(butter(2, [190, 11000], "band", fs=R, output="sos"), y)
    i, f = int(.012 * R), int(.09 * R)
    y[:i] *= np.linspace(0, 1, i)
    y[-f:] *= np.linspace(1, 0, f) ** 1.5
    e = np.sqrt(np.convolve(y ** 2, np.ones(960) / 960, "same"))
    y *= .12 / np.sqrt(np.mean(y[e > .35 * e.max()] ** 2))
    assert abs(y).max() < 1, nome
    return (y * 32767).astype(np.int16)


def main(ffmpeg="ffmpeg"):
    sons = {}
    for letra, caminho in ORIGEM.items():
        with urllib.request.urlopen(f"https://cdn.freesound.org/previews/{caminho}-hq.mp3") as r:
            mp3 = r.read()
        cru = subprocess.run([ffmpeg, "-v", "error", "-i", "-", "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], input=mp3, capture_output=True, check=True)
        sons[letra] = np.frombuffer(cru.stdout, np.float32)
    PASTA.mkdir(parents=True, exist_ok=True)
    for nome, (letra, *_) in CORTES.items():
        wavfile.write(PASTA / f"{nome}.wav", R, cortar(sons[letra], nome))
        print(nome)


if __name__ == "__main__":
    main(*sys.argv[1:])
