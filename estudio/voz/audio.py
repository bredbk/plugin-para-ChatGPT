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
CAUDA_S = 0.16  # o que resta da última sílaba depois do limiar, com saída suave
FOLGA_PURO = 7.5  # a voz pura não passa pelo limitador e fica mais baixa que a meta
META_LUFS = -16.0  # volume do vídeo pronto. Em -14 a voz precisa de muita limitação e distorce
NIVEL_DB = (-4.0, 7.0)  # quanto o nivelamento pode descer ou subir um trecho
ESTALO_ISOLADO = 0.25     # som em volta, em relação ao pico, abaixo do qual é estalo


RITMO_NATURAL = {"pt": (8.0, 22.0), "en": (8.0, 19.0)}  # letras por segundo


def _db(x: float) -> float:
    return 20 * np.log10(max(x, 1e-12))


def _janelas_rms(y: np.ndarray, sr: int, janela_s: float = 0.01) -> np.ndarray:
    n = max(1, int(sr * janela_s))
    m = len(y) // n
    if m == 0:
        return np.array([np.sqrt(np.mean(y ** 2))]) if len(y) else np.zeros(1)
    return np.sqrt(np.mean(y[: m * n].reshape(m, n) ** 2, axis=1))


def fim_do_som(y: np.ndarray, sr: int) -> float:
    """Segundos até o fim audível da fala, sem contar a cauda que se apaga."""
    y = np.abs(np.asarray(y))
    if not len(y) or y.max() <= 0:
        return 0.0
    som = np.nonzero(y > y.max() * 10 ** (LIMIAR_SILENCIO_DB / 20))[0]
    return min(len(y) / sr, (som[-1] + 1) / sr + MARGEM_S)


def tratar_fala(y: np.ndarray, sr: int, *, preservar_final: bool = True) -> np.ndarray:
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
    cauda = 1 + max(margem, int(sr * CAUDA_S)) if preservar_final else margem
    fim = min(len(y), ativos[-1] + cauda)
    y = y[ini:fim]
    a0, a1 = ativos[0] - ini, ativos[-1] - ini + 1  # trecho com som dentro do recorte
    # volume: RMS só das janelas com fala
    rms = _janelas_rms(y, sr)
    falando = rms[rms > np.max(rms) * 10 ** (-30 / 20)]
    rms_fala = np.sqrt(np.mean(falando ** 2)) if len(falando) else np.sqrt(np.mean(y ** 2))
    ganho = 10 ** (ALVO_RMS_DBFS / 20) / max(rms_fala, 1e-9)
    ganho = min(ganho, PICO_MAX / max(np.max(np.abs(y)), 1e-9))
    y *= ganho
    n_ini = min(int(sr * FADE_ENTRADA_S), (a1 - a0) // 4)
    n_fim = min(int(sr * FADE_SAIDA_S), (a1 - a0) // 4)
    y[:a0] = 0
    if n_ini > 1:
        y[a0:a0 + n_ini] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n_ini))
    if not preservar_final:
        # O planejador de pausas do visual simples contabiliza a margem inteira.
        y[a1:] = 0
        if n_fim > 1:
            y[a1 - n_fim:a1] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n_fim))
        return y.astype(np.float32)
    # A saída suave cai depois do som, na cauda natural, para não abaixar a última sílaba.
    # Só entra no som quando a voz acaba de repente, com a onda no meio, para não dar clique.
    ultimo = np.sqrt(np.mean(y[max(a0, a1 - sr // 100):a1] ** 2))
    if ultimo > np.max(np.abs(y)) * 10 ** (-28 / 20):
        a1 -= n_fim
        y[a1:a1 + n_fim] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n_fim))
        y[a1 + n_fim:] = 0
    elif (n := len(y) - a1) > 1:
        y[a1:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n))
    return y.astype(np.float32)


def espalhar_picos(y: np.ndarray, sr: int, hz: float = 300.0, ordem: int = 4) -> np.ndarray:
    """Passa-tudo: não muda o volume de nenhuma frequência, só desencontra os picos da voz grave.

    A onda da voz masculina é bem mais alta de um lado. Com os picos espalhados, a voz chega ao
    volume do vídeo com menos limitação.
    """
    y = np.asarray(y, dtype=np.float64)
    if len(y) == 0:
        return y.astype(np.float32)
    borda = sr // 20
    x = np.pad(y, borda)
    f = 1j * np.fft.rfftfreq(len(x), 1 / sr) / hz
    z = np.fft.irfft(np.fft.rfft(x) * ((f - 1) / (f + 1)) ** ordem, len(x))
    return z[borda:borda + len(y)].astype(np.float32)


def nivelar(y: np.ndarray, sr: int) -> np.ndarray:
    """Aproxima trechos fracos e fortes da fala com um ganho lento, como quem mexe no botão de volume.

    Levanta o fim das frases, que o narrador fala mais baixo, e deixa menos trabalho para o limitador.
    O ganho muda em centenas de milissegundos, então não altera o timbre.
    """
    y = np.asarray(y, dtype=np.float64)
    passo = max(1, int(sr * 0.01))
    n = len(y) // passo
    if n < 20 or not np.any(y):
        return y.astype(np.float32)
    rms = np.sqrt(np.mean(y[: n * passo].reshape(n, passo) ** 2, axis=1))
    jan = np.hanning(27)[1:-1]
    media = np.sqrt(np.convolve(np.pad(rms ** 2, 12, mode="edge"), jan / jan.sum(), "valid"))
    db = 20 * np.log10(np.maximum(media, 1e-9))
    ref = np.percentile(db, 80)
    ganho = np.clip((ref - db) * 0.5, *NIVEL_DB)
    voz = np.nonzero(db > ref - 26)[0]  # na pausa e na cauda, o ganho só acompanha o da fala vizinha
    ganho = np.interp(np.arange(n), voz, ganho[voz])
    suave = np.convolve(np.pad(ganho, 12, mode="edge"), jan / jan.sum(), "valid")
    centros = (np.arange(n) + 0.5) * passo
    y = y * 10 ** (np.interp(np.arange(len(y)), centros, suave) / 20)
    return (y * min(1.0, PICO_MAX / np.max(np.abs(y)))).astype(np.float32)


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
    falada = fim_do_som(y, sr)
    av.caracteres_por_s = float(letras / falada) if falada else 0.0
    faixa = RITMO_NATURAL.get(idioma, RITMO_NATURAL["en"])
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


def reamostrar(y: np.ndarray, de: int, para: int) -> np.ndarray:
    """Muda a taxa sem criar agudos que a voz não tem.

    A interpolação linear espelhava os sons de "s" acima de 12 kHz, e isso soava como chiado.
    Aqui o espectro é copiado e o resto fica em zero.
    """
    y = np.asarray(y, dtype=np.float64)
    if de == para or len(y) == 0:
        return y.astype(np.float32)
    borda = de // 20  # silêncio nas pontas: o fim da fala não vaza para o começo
    x = np.pad(y, borda)
    n = round(len(x) * para / de)
    origem = np.fft.rfft(x)
    destino = np.zeros(n // 2 + 1, complex)
    k = min(len(origem), len(destino))
    destino[:k] = origem[:k]
    z = np.fft.irfft(destino, n) * n / len(x)
    ini, m = round(borda * para / de), round(len(y) * para / de)
    return z[ini:ini + m].astype(np.float32)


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
    """Limitador com antecipação e volta lenta, sem mudar a duração.

    O ganho é o mais baixo dos 24 ms de cada lado, suavizado. Uma janela menor que a vibração da voz
    grave (perto de 10 ms) mexe no ganho a cada ciclo, e isso soa como distorção.
    """
    bloco = max(1, sr // 1000)
    n = -(-len(y) // bloco)
    picos = np.abs(np.pad(y, (0, n * bloco - len(y)))).reshape(n, bloco).max(axis=1)
    ganho = np.minimum(1, teto / np.maximum(picos, 1e-12))
    if np.all(ganho >= 1):
        return y
    meia = 24  # suaviza ±24 ms; o mínimo cobre ±25 ms, então nenhum pico escapa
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


def ganho_fixo(entrada: str, saida: str, lufs: float, tp: float, sr_saida: int = 48000,
               argumentos_saida: list[str] | None = None, ffmpeg: str | None = None) -> None:
    """Volume final com um único ganho para o vídeo inteiro, até a meta ou até o pico permitido. Sem limitador."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    m = medir_loudness(entrada, ffmpeg)
    y, sr = ler_wav(entrada)
    if np.isfinite(float(m["input_i"])):
        y = y * 10 ** (min(lufs - float(m["input_i"]), tp - 0.2 - float(m["input_tp"])) / 20)
    tmp = saida + ".ganho.wav"
    try:
        gravar_wav(tmp, y, sr)
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", tmp, "-ar", str(sr_saida),
                        *(argumentos_saida or []), saida], check=True)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def corrigir_volume(entrada: str, saida: str) -> tuple[float, float]:
    """Copia o vídeo sem recodificar a imagem, com o áudio em -14 LUFS. Devolve (antes, depois)."""
    ff = ffmpeg_exe()
    wav, m4a = saida + ".tmp.wav", saida + ".tmp.m4a"
    try:
        antes = float(medir_loudness(entrada, ff)["input_i"])
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", entrada, "-vn", "-ac", "1", "-ar", "48000", wav], check=True)
        normalizar_duas_passagens(wav, m4a, argumentos_saida=["-c:a", "aac", "-b:a", "192k"], ffmpeg=ff)
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", entrada, "-i", m4a, "-map", "0:v:0", "-map", "1:a:0",
                        "-c", "copy", "-movflags", "+faststart", saida], check=True)
        return antes, float(medir_loudness(saida, ff)["input_i"])
    finally:
        for x in (wav, m4a):
            if os.path.exists(x):
                os.remove(x)
