"""Compara a velocidade de várias tomadas da mesma frase. Os WAV saem como o modelo gerou, sem tratamento."""

import re
from pathlib import Path

import numpy as np

from .audio import avaliar_fala, gravar_wav, tratar_fala
from .timeline import RITMOS


def comparar(motor, frase, idioma, pasta, candidatas=8, semente=43, temperatura=None, passos=None, escrever=print):
    """Devolve [(letras por segundo, semente, arquivo, problemas)], da mais lenta para a mais rápida."""
    if not 1 <= candidatas <= 30:
        raise ValueError("Use de 1 a 30 candidatas")
    if not getattr(motor, "varia_ritmo", True):
        raise ValueError("Este motor não varia a fala com a semente. O teste de ritmo é para o Pocket TTS")
    if hasattr(motor, "configurar"):
        motor.configurar(temperatura, passos)
    nome = re.sub(r"[^a-z0-9]+", "-", frase.lower())[:24].strip("-") or "frase"
    marca = getattr(motor, "variacao", "")
    pasta = Path(pasta) / (nome + (f"_{marca}" if marca else ""))
    pasta.mkdir(parents=True, exist_ok=True)
    saida = []
    for k in range(candidatas):
        y, sr = motor.sintetizar(frase, 1.0, semente + k)
        av = avaliar_fala(tratar_fala(y, sr), sr, frase, idioma)
        arq = pasta / f"{av.caracteres_por_s:04.1f}-semente-{semente + k}.wav"
        gravar_wav(str(arq), np.asarray(y) * min(1.0, 0.89 / max(1e-9, float(np.max(np.abs(y))))), sr)
        saida.append((av.caracteres_por_s, semente + k, arq, av.problemas))
        escrever(f"{k + 1}/{candidatas} pronta")
    saida.sort(key=lambda r: r[0])
    for v, s, _, problemas in saida:
        perto = min(RITMOS, key=lambda r: abs(RITMOS[r] - v))
        escrever(f"{v:5.1f} letras/s  semente {s}  perto de {perto}" + (f"  ({'; '.join(problemas)})" if problemas else ""))
    escrever(f"Variação entre a mais lenta e a mais rápida: {100 * (saida[-1][0] / saida[0][0] - 1):.0f}%")
    escrever(f"Áudios em {pasta}")
    return saida
