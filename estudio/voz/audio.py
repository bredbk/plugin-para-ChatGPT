"""Tratamento e controle de qualidade de cada fala sintetizada.

Corrige as causas das pequenas falhas do kit original:
- corte seco no fim da fala (clique) → fade de entrada e de saída;
- silêncio sobrando no começo e no fim → recorte por limiar;
- volume diferente entre frases → equalização pelo RMS da parte falada;
- componente DC → remoção da média.
E detecta o que não dá para corrigir (estalos, buracos, fala acelerada demais),
para que a frase seja gerada de novo com outra semente.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import wave
from dataclasses import dataclass, field

import numpy as np

ALVO_RMS_DBFS = -20.0   # volume médio da parte falada de cada frase
PICO_MAX = 0.89         # cerca de −1 dBFS
FADE_ENTRADA_S = 0.005
FADE_SAIDA_S = 0.025
LIMIAR_SILENCIO_DB = -45.0  # relativo ao pico da frase
MARGEM_S = 0.03


def _db(x: float) -> float:
    return 20 * np.log10(max(x, 1e-12))


def _janelas_rms(y: np.ndarray, sr: int, janela_s: float = 0.01) -> np.ndarray:
    n = max(1, int(sr * janela_s))
    m = len(y) // n
    if m == 0:
        return np.array([np.sqrt(np.mean(y ** 2))]) if len(y) else np.zeros(1)
    return np.sqrt(np.mean(y[: m * n].reshape(m, n) ** 2, axis=1))


def tratar_fala(y: np.ndarray, sr: int) -> np.ndarray:
    """Remove DC, recorta silêncios das pontas, aplica fades e iguala o volume."""
    y = np.asarray(y, dtype=np.float64).copy()
    if len(y) == 0:
        return y.astype(np.float32)
    y -= y.mean()
    pico = np.max(np.abs(y))
    if pico <= 0:
        return y.astype(np.float32)
    limiar = pico * 10 ** (LIMIAR_SILENCIO_DB / 20)
    ativos = np.nonzero(np.abs(y) > limiar)[0]
    margem = int(sr * MARGEM_S)
    ini = max(0, ativos[0] - margem)
    fim = min(len(y), ativos[-1] + margem)
    y = y[ini:fim]
    a0, a1 = ativos[0] - ini, ativos[-1] - ini + 1  # trecho com som dentro do recorte
    # volume: RMS só das janelas com fala
    rms = _janelas_rms(y, sr)
    falando = rms[rms > np.max(rms) * 10 ** (-30 / 20)]
    rms_fala = np.sqrt(np.mean(falando ** 2)) if len(falando) else np.sqrt(np.mean(y ** 2))
    ganho = 10 ** (ALVO_RMS_DBFS / 20) / max(rms_fala, 1e-9)
    ganho = min(ganho, PICO_MAX / max(np.max(np.abs(y)), 1e-9))
    y *= ganho
    # fades em cosseno presos ao começo e ao fim do som (não da margem):
    # um TTS que termina com a onda no meio vira um final suave, sem clique
    n_ini = min(int(sr * FADE_ENTRADA_S), (a1 - a0) // 4)
    n_fim = min(int(sr * FADE_SAIDA_S), (a1 - a0) // 4)
    y[:a0] = 0
    y[a1:] = 0
    if n_ini > 1:
        y[a0:a0 + n_ini] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n_ini))
    if n_fim > 1:
        y[a1 - n_fim:a1] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n_fim))
    return y.astype(np.float32)


@dataclass
class Avaliacao:
    problemas: list[str] = field(default_factory=list)
    duracao_s: float = 0.0
    caracteres_por_s: float = 0.0

    @property
    def ok(self) -> bool:
        return not self.problemas


def avaliar_fala(y: np.ndarray, sr: int, texto_falado: str, idioma: str) -> Avaliacao:
    """Procura defeitos audíveis numa fala já tratada."""
    av = Avaliacao(duracao_s=len(y) / sr if sr else 0.0)
    if len(y) == 0:
        av.problemas.append("fala vazia")
        return av
    if not np.isfinite(y).all():
        av.problemas.append("amostras inválidas (NaN ou infinito)")
        return av
    if np.max(np.abs(y)) >= 0.999:
        av.problemas.append("saturação (clipping)")
    # estalos: pico isolado na segunda derivada, muito acima da vizinhança.
    # Comparar com os blocos vizinhos evita confundir estalo com "s" e "x",
    # que também têm derivada alta, mas por vários milissegundos seguidos.
    d2 = np.abs(y[2:] - 2 * y[1:-1] + y[:-2])
    bloco = max(1, int(sr * 0.005))
    nb = len(d2) // bloco
    if nb >= 9:
        picos = d2[: nb * bloco].reshape(nb, bloco).max(axis=1)
        for b in range(nb):
            viz = np.concatenate([picos[max(0, b - 4):b], picos[b + 1:b + 5]])
            if picos[b] > 0.05 and picos[b] > 8 * np.median(viz):
                av.problemas.append(f"possível estalo em {b * bloco / sr:.2f} s")
                break
    # buracos: silêncio longo no meio da fala (palavra engolida, falha do modelo)
    rms = _janelas_rms(y, sr)
    mudo = rms < np.max(rms) * 10 ** (-40 / 20)
    maior, atual = 0, 0
    for m in mudo[5:-5]:
        atual = atual + 1 if m else 0
        maior = max(maior, atual)
    if maior * 0.01 > 0.6:
        av.problemas.append(f"silêncio de {maior * 0.01:.2f} s no meio da fala")
    # ritmo: caracteres por segundo fora da faixa natural
    letras = len(re.sub(r"[^\w]", "", texto_falado))
    av.caracteres_por_s = letras / av.duracao_s if av.duracao_s else 0.0
    faixa = (8.0, 20.0) if idioma == "pt" else (8.0, 19.0)
    if not faixa[0] <= av.caracteres_por_s <= faixa[1]:
        av.problemas.append(
            f"ritmo fora do natural: {av.caracteres_por_s:.1f} letras/s (faixa {faixa[0]:.0f}–{faixa[1]:.0f})"
        )
    return av


def gravar_wav(caminho: str, y: np.ndarray, sr: int) -> None:
    """WAV PCM 16 bits mono."""
    pcm = np.clip(np.asarray(y, dtype=np.float64), -1, 1)
    pcm = (pcm * 32767).astype("<i2")
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def ler_wav(caminho: str) -> tuple[np.ndarray, int]:
    with wave.open(caminho, "rb") as w:
        sr = w.getframerate()
        dados = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    return dados.astype(np.float32) / 32767, sr


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg  # type: ignore
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        exe = shutil.which("ffmpeg")
        if not exe:
            raise RuntimeError("FFmpeg não encontrado: instale imageio-ffmpeg ou ffmpeg.")
        return exe


def medir_loudness(caminho: str, ffmpeg: str | None = None) -> dict:
    """Mede loudness integrado (LUFS), true peak (dBTP) e LRA de um arquivo."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    r = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostats", "-i", caminho, "-af",
         "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    bloco = r.stderr[r.stderr.rindex("{"): r.stderr.rindex("}") + 1]
    return json.loads(bloco)


def normalizar_duas_passagens(entrada: str, saida: str, lufs: float = -14.0, tp: float = -1.5,
                              lra: float = 11.0, sr_saida: int = 48000,
                              argumentos_saida: list[str] | None = None,
                              ffmpeg: str | None = None) -> dict:
    """Normalização linear em duas passagens (sem o 'bombeamento' da passagem única).

    Use no arquivo final, depois de juntar voz e trilha.
    """
    ffmpeg = ffmpeg or ffmpeg_exe()
    m = medir_loudness(entrada, ffmpeg)
    filtro = (
        f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:linear=true:"
        f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
        f"offset={m['target_offset']}"
    )
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", entrada, "-af", filtro, "-ar", str(sr_saida)]
    cmd += argumentos_saida or []
    cmd.append(saida)
    subprocess.run(cmd, check=True)
    return m
