# mix_sync.py: junta o video do gatos_sync.py, a voz do estudio.voz e a trilha do mix.py.
# Mudancas em relacao ao mix.py original:
#  - a duracao vem do timeline.json (antes: 60 s fixos);
#  - os trechos calmos da trilha acompanham as cenas onde a historia pede calma,
#    mesmo que as cenas tenham mudado de tamanho;
#  - normalizacao final em duas passagens (-14 LUFS, -1,5 dBTP), sem "respirar";
#  - confere no fim: duracao do video = duracao do audio, loudness medido.
# Uso: python mix_sync.py 1 Masha-Video.mp4 saida\masha\pt [Masha-GatoDrama-PT.mp4]
#  --trilha ARQ.json  {"semente": int, "humor": "heroico|divertido|emocionante", "calmos": [[ini, fim], ...]}
#     trilha própria do episódio (tom, progressão, andamento e melodia vêm da semente).
#     PT e EN do mesmo episódio usam o mesmo arquivo, logo a mesma música.
import json
import os
import subprocess
import sys
from math import pi

import numpy as np

# O pacote v1 inclui estudio ao lado do script. No repositório fica na raiz.
base = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base if os.path.isdir(os.path.join(base, "estudio")) else os.path.dirname(base))
from estudio.voz.audio import ffmpeg_exe, gravar_wav, ler_wav, medir_loudness, normalizar_duas_passagens

N = int(sys.argv[1])
video = sys.argv[2]
pasta = sys.argv[3]
nome = ['Tara', 'Masha', 'Piran', 'Lilly'][N]
saida = sys.argv[4] if len(sys.argv) > 4 else f"{nome}-GatoDrama-{os.path.basename(os.path.normpath(pasta)).upper()}.mp4"
bird = N % 2
R = 48000
TL = json.load(open(os.path.join(pasta, 'timeline.json'), encoding='utf8'))
# O valor em segundos do JSON foi arredondado para milissegundos.
D = TL['quadros'] / TL['fps'] if 'quadros' in TL and 'fps' in TL else TL['duracao_s']

voz, sr = ler_wav(os.path.join(pasta, 'voz.wav'))
if sr != R:
    voz = np.interp(np.linspace(0, len(voz) - 1, int(len(voz) * R / sr)), np.arange(len(voz)), voz)
n = int(round(D * R))
voice = np.zeros(n)
voice[:min(n, len(voz))] = voz[:n]

# Os trechos calmos do original (19-29 s e 35-40 s) estavam presos as cenas de 3,33 s.
# Convertemos "tempo antigo" -> "cena" -> "tempo novo".
limites_novos = [c['inicio_s'] for c in TL['cenas']] + [D]
def tempo_novo(t_antigo):
    k = min(int(t_antigo / (10 / 3)), len(TL['cenas']) - 1)
    frac = t_antigo / (10 / 3) - k
    return limites_novos[k] + frac * (limites_novos[k + 1] - limites_novos[k])
calmos = [(tempo_novo(19), tempo_novo(29)), (tempo_novo(35), tempo_novo(40))]

# Trilha original do mix.py (gerada com folga e cortada na duracao do episodio)
audio = np.zeros(R * int(max(60, D) + 3))
def note(start, midi, vol, duration):
    s = int(start * R); a = audio[s:s + int(duration * R)]; z = np.arange(len(a)) / R; w = 2 * pi * 440 * 2 ** ((midi - 69) / 12) * z
    a += vol * (np.sin(w) + .25 * np.sin(2.002 * w) + .08 * np.sin(3 * w)) * np.exp(-4 * z / duration) * np.minimum(z * 70, 1)
rng = np.random.default_rng(783 + N)
bars0 = [32, 28, 30, 34][N]
beat = 15 / bars0 * (D / 60)          # mesmo numero de compassos, andamento ajustado a duracao
bars = bars0
if "--livre" in sys.argv:
    bars = max(1, round(D / 2.1))
    beat = D / (4 * bars)
    calmos = [(D * .33, D * .48), (D * .65, D * .74)]
# Trilha por episódio (falha F1): sem --trilha, cada canal tocava sempre a mesma música.
TRILHA = None
if "--trilha" in sys.argv:
    TRILHA = json.load(open(sys.argv[sys.argv.index("--trilha") + 1], encoding="utf8"))
    rng = np.random.default_rng(int(TRILHA["semente"]))
    humor = TRILHA.get("humor", "heroico")
    # graus: I=(0,maior) ii=(2,menor) iii=(4,menor) IV=(5,maior) V=(7,maior) vi=(9,menor)
    I, ii, iii, IV, V, vi = (0, 0), (2, 1), (4, 1), (5, 0), (7, 0), (9, 1)
    progressoes = {
        "heroico": [[I, V, vi, IV], [I, IV, V, I], [vi, IV, I, V], [I, iii, IV, V]],
        "divertido": [[I, vi, ii, V], [I, IV, I, V], [I, ii, V, I], [IV, V, iii, vi]],
        "emocionante": [[vi, IV, I, V], [I, vi, IV, V], [vi, ii, V, I], [IV, I, V, vi]],
    }[humor]
    tom = 48 + int(rng.integers(-3, 5))
    prog = [progressoes[int(k)] for k in rng.choice(len(progressoes), 2, replace=False)]
    prog = prog[0] + prog[1]
    bird = {"heroico": 0, "divertido": 1}.get(humor, int(rng.integers(2)))
    desloc_melodia = int(rng.integers(4))
    bars = max(1, round(D / {"heroico": 2.0, "divertido": 1.7, "emocionante": 2.6}[humor]))
    beat = D / (4 * bars)
    calmos = [tuple(c) for c in TRILHA.get("calmos", [])]
else:
    desloc_melodia = N
for b in range(bars):
    if TRILHA:
        grau, menor = prog[b % len(prog)] if b < bars - 1 else (0, 0)
        root = tom + grau
        third = 3 if menor else 4
    else:
        root = ([48, 53, 48, 55, 57, 53, 55, 48] if not bird else [50, 57, 59, 55, 50, 55, 57, 50])[b % 8]
        if b == bars - 1: root = 50 if bird else 48
        root += [2, -2, 0, 3][N]
        third = 3 if root - [2, -2, 0, 3][N] == (59 if bird else 57) else 4
    chord = [0, third, 7, 12, 12 + third, 19]
    for j in range(8):
        start = (b * 4 + j * .5) * beat + (.038 if j % 2 and not bird else 0)
        if b == bars - 1 and j > 0: continue
        soft = any(a < start < b2 for a, b2 in calmos)
        if j in (0, 4, 7):
            note(start, root - 12 + (7 if j == 4 else 0), .27, .63)
        if j in ([1, 3, 5, 7] if not bird else [0, 3, 6]) or b == bars - 1:
            for h in chord[:3]: note(start, root + h + 12, .056, .38 if b < bars - 1 else 1.8)
        melody = ([[3, 4, 5, -1, 4, 3, 2, -1], [2, -1, 3, 4, 3, -1, 1, 2], [4, 3, -1, 2, 3, 4, 5, -1], [3, -1, 2, -1, 0, -1, -1, -1]] if bird else [[2, -1, 3, 4, -1, 3, 2, 1], [2, -1, 1, 2, 3, -1, -1, 4], [5, -1, 4, 3, 2, 1, 2, -1], [3, -1, -1, 2, 0, -1, -1, -1]])[(b + desloc_melodia) % 4][j]
        if melody >= 0 and (not soft or j % 4 == 0):
            m = root + chord[melody] + 12
            note(start, m, .075, .46 if bird else .72)
            note(start + .1, m + 12, .024, .3)
        s = int(start * R); a = audio[s:s + 7200]; z = np.arange(len(a)) / R
        if j % 4 == 0: a += .23 * np.sin(2 * pi * (51 * z + 1.6 * (1 - np.exp(-48 * z)))) * np.exp(-23 * z)
        if not soft:
            noise = rng.normal(size=len(a)); noise = np.diff(noise, prepend=0)
            a += noise * (.039 if j % 4 == 2 else .013) * np.exp(-z * (33 if j % 4 == 2 else 78))
audio = audio[:n]

# Abaixa a trilha 7 dB enquanto ha fala (mesma regra do mix.py, com o limiar relativo a voz)
bloco = 480
m = n // bloco
env = np.sqrt(np.mean(voice[:m * bloco].reshape(m, bloco) ** 2, axis=1))
limiar = 0.16 * np.percentile(env[env > 0], 90) if np.any(env > 0) else 1
gate = np.convolve((env > limiar).astype(float), np.ones(32), 'same').clip(0, 1)
gate = np.convolve(np.pad(gate, (15, 15), 'edge'), np.hanning(31) / 15, 'valid')
gate = np.concatenate([np.repeat(gate, bloco), np.full(n - m * bloco, gate[-1] if m else 0)])
t = np.arange(n) / R
fala = voice[np.abs(voice) > 0]
ref = np.std(fala) if len(fala) else 0.1
bed = audio / max(np.std(audio), 1e-9) * ref * 10 ** ((-14 - 7 * gate) / 20)
bed *= np.minimum(1, t / .24) * np.minimum(1, (D - t) / 1.65)
mix = bed if "--instrumental" in sys.argv else voice + bed
mix *= min(1, .86 / max(np.max(np.abs(mix)), 1e-9))

ff = ffmpeg_exe()
tmp_wav = saida + '.mix.wav'
tmp_m4a = saida + '.audio.m4a'
gravar_wav(tmp_wav, mix, R)
normalizar_duas_passagens(tmp_wav, tmp_m4a, lufs=-14, tp=-1.5, lra=11, sr_saida=R,
                          argumentos_saida=['-c:a', 'aac', '-b:a', '192k'], ffmpeg=ff)
subprocess.run([ff, '-y', '-loglevel', 'error', '-i', video, '-i', tmp_m4a, '-map', '0:v:0', '-map', '1:a:0',
                '-c', 'copy', '-movflags', '+faststart', saida], check=True)
os.remove(tmp_wav); os.remove(tmp_m4a)

final = medir_loudness(saida, ff)
r = subprocess.run([ff, '-hide_banner', '-i', saida], capture_output=True, text=True)
dur = [l for l in r.stderr.splitlines() if 'Duration' in l]
print(saida)
print('  ', dur[0].strip() if dur else '', '| timeline:', D, 's')
print('   loudness', final['input_i'], 'LUFS | pico', final['input_tp'], 'dBTP')
