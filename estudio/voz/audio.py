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
import os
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
ESTALO_ISOLADO = 0.25     # som em volta, em relação ao pico, abaixo do qual é estalo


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
    # estalos: pico isolado na segunda derivada. Consoantes como "t" e "k" também
    # têm derivada alta, mas o som em volta delas acompanha: em 172 falas reais do
    # Kokoro o vizinho mais forte (10 ms) tinha ao menos 30% do pico. Num estalo
    # típico tem cerca de 5%.
    d2 = np.abs(y[2:] - 2 * y[1:-1] + y[:-2])
    bloco = max(1, int(sr * 0.005))
    nb = len(d2) // bloco
    if nb >= 9:
        blocos = d2[: nb * bloco].reshape(nb, bloco)
        picos = blocos.max(axis=1)
        perto, colado = int(sr * 0.01), max(4, int(sr * 0.00017))
        for b in range(nb):
            viz = np.concatenate([picos[max(0, b - 4):b], picos[b + 1:b + 5]])
            if picos[b] > 0.05 and picos[b] > 8 * np.median(viz):
                q = b * bloco + int(np.argmax(blocos[b]))
                volta = np.concatenate([d2[max(0, q - perto):max(0, q - colado)], d2[q + colado + 1:q + perto]])
                if volta.max(initial=0) < ESTALO_ISOLADO * picos[b]:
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


def mudar_ritmo(y: np.ndarray, sr: int, velocidade: float) -> np.ndarray:
    """Acelera ou desacelera a fala sem mudar o tom."""
    y = np.asarray(y, dtype=np.float32)
    if velocidade == 1:
        return y
    r = subprocess.run(
        [ffmpeg_exe(), "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
         "-af", f"atempo={velocidade}", "-f", "f32le", "pipe:1"],
        input=y.tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def limitar(y: np.ndarray, sr: int, teto: float) -> np.ndarray:
    """Limitador com antecipação: abaixa só os picos, sem distorcer nem mudar a duração."""
    bloco = max(1, sr // 1000)
    n = -(-len(y) // bloco)
    picos = np.abs(np.pad(y, (0, n * bloco - len(y)))).reshape(n, bloco).max(axis=1)
    ganho = np.minimum(1, teto / np.maximum(picos, 1e-12))
    if np.all(ganho >= 1):
        return y
    meia = 6  # suaviza ±6 ms; o mínimo cobre ±7 ms, então nenhum pico escapa
    largo = np.pad(ganho, meia + 1, mode="edge")
    minimo = np.lib.stride_tricks.sliding_window_view(largo, 2 * meia + 3).min(axis=1)
    janela = np.hanning(2 * meia + 3)[1:-1]
    suave = np.convolve(np.pad(minimo, meia, mode="edge"), janela / janela.sum(), "valid")
    centros = (np.arange(n) + 0.5) * bloco
    return y * np.interp(np.arange(len(y)), centros, suave)


def normalizar_duas_passagens(entrada: str, saida: str, lufs: float = -14.0, tp: float = -1.5,
                              lra: float = 11.0, sr_saida: int = 48000,
                              argumentos_saida: list[str] | None = None,
                              ffmpeg: str | None = None) -> dict:
    """Leva o arquivo final ao volume alvo com ganho fixo, limitando só os picos.

    O ``loudnorm`` linear vira dinâmico quando o pico não cabe no teto, o que acontece
    com voz de verdade: o volume ficava abaixo da meta e o áudio saía mais longo que o
    vídeo. Aqui a duração não muda, amostra por amostra. ``lra`` fica por compatibilidade.
    """
    ffmpeg = ffmpeg or ffmpeg_exe()
    m = medir_loudness(entrada, ffmpeg)
    y, sr = ler_wav(entrada)
    y = np.asarray(y, np.float64)
    teto = 10 ** ((tp - 0.5) / 20)  # folga para o pico entre amostras e o AAC
    tmp = saida + ".norm.wav"
    try:
        ganho, z = 0.0, y
        medida = float(m["input_i"])
        if np.isfinite(medida):
            rendimento = 1.0  # quanto o volume sobe por dB de ganho; cai quando o limitador atua
            for _ in range(10):
                passo, antes = (lufs - medida) / rendimento, medida
                ganho += passo
                z = limitar(y * 10 ** (ganho / 20), sr, teto)
                gravar_wav(tmp, z, sr)
                nova = medir_loudness(tmp, ffmpeg)
                medida, excesso = float(nova["input_i"]), float(nova["input_tp"]) - tp
                if excesso > 0:
                    teto *= 10 ** (-(excesso + 0.1) / 20)
                if abs(passo) > 0.05:
                    rendimento = min(1.0, max(0.25, (medida - antes) / passo))
                if excesso <= 0 and abs(medida - lufs) < 0.1:
                    break
        else:
            gravar_wav(tmp, z, sr)  # silêncio: nada a normalizar
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", tmp, "-ar", str(sr_saida),
                        *(argumentos_saida or []), saida], check=True)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return m
