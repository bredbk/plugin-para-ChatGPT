"""Confere a narração montada: silêncio antes e depois de cada fala, sem sobreposição."""
import json
import sys
import wave
from pathlib import Path

import numpy as np

pasta = Path(sys.argv[1])
tl = json.loads((pasta / "timeline.json").read_text(encoding="utf8"))
with wave.open(str(pasta / "voz.wav")) as w:
    sr, y = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())[:, 0] / 32768
n = sr // 100
e = np.sqrt(np.mean(y[:len(y) // n * n].reshape(-1, n) ** 2, axis=1))
db = 20 * np.log10(np.maximum(e, 1e-7) / e.max())
fim = 0
for c in tl["cenas"]:
    a, b = int(c["inicio_s"] * 100), int(c["fim_s"] * 100)
    v = a + np.nonzero(db[a:b] > -36)[0]
    print(f"{c['id']:9} começa {v[0] / 100:5.2f} acaba {(v[-1] + 1) / 100:5.2f} silêncio antes {v[0] / 100 - fim:.2f} s | "
          f"troca de cena {b / 100:.2f}, nível nela {db[b - 2:b + 2].max():.0f} dB")
    fim = (v[-1] + 1) / 100
print("total", tl["quadros"] / tl["fps"], "pico", abs(y).max(), sr)
