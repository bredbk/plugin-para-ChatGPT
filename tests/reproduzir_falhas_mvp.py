"""Reproduz as falhas graves F1 e F2 do MVP (docs/falhas-graves-mvp.md).

Uso, na raiz do repositório, com o ambiente do MVP ativado:
    python tests/reproduzir_falhas_mvp.py

Leva cerca de 1 minuto: produz dois episódios no modo teste numa pasta temporária.
Enquanto as falhas existirem, o script termina com "FALHA REPRODUZIDA".
Depois de corrigidas, deve terminar com "corrigida".
Não é coletado pelo pytest (o nome não começa com test_).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from pydantic import ValidationError

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from estudio.episodio import Episodio  # noqa: E402
from estudio.voz.audio import ffmpeg_exe  # noqa: E402
from estudio.voz.timeline import fala_da_cena  # noqa: E402

LUA = json.loads((RAIZ / "estudio/exemplos/lua.json").read_text(encoding="utf8"))


def f2_pronuncia():
    print("\n== F2: pronúncia fora do contrato v2 ==")
    falhas = 0
    for nome, mudar in [
        ("pronuncia na cena", lambda e: e["cenas"][0].__setitem__("pronuncia", {"pt": "A bola da Bia sumiu na chuva."})),
        ("dicionario_pronuncia no episódio", lambda e: e.__setitem__("dicionario_pronuncia", {"pt": {"Obninsk": "Óbninsk"}})),
    ]:
        e = json.loads(json.dumps(LUA))
        mudar(e)
        try:
            Episodio.model_validate(e)
            print(f"  {nome}: aceito")
        except ValidationError as x:
            falhas += 1
            print(f"  {nome}: RECUSADO ({x.errors()[0]['type']})")
    e = json.loads(json.dumps(LUA))
    e["cenas"][0]["texto"]["pt"] = "Masha vivia em Obninsk."
    v = Episodio.model_validate(e).voz()
    print("  fala gerada para 'Masha vivia em Obninsk.':",
          fala_da_cena(v["cenas"][0], "pt", (v.get("dicionario_pronuncia") or {}).get("pt")))
    print("  FALHA REPRODUZIDA" if falhas else "  corrigida")
    return bool(falhas)


def f1_trilha():
    print("\n== F1: mesma trilha para episódios diferentes ==")
    tmp = Path(tempfile.mkdtemp(prefix="falhas-mvp-"))
    ep2 = json.loads(json.dumps(LUA).replace("Bia", "Ana").replace("Bea", "Ann"))
    ep2["id"], ep2["titulo"] = "lua2", {"pt": "Ana e a bola vermelha", "en": "Ann and the red ball"}
    (tmp / "lua2.json").write_text(json.dumps(ep2, ensure_ascii=False), encoding="utf8")
    env = dict(os.environ, ESTUDIO_DADOS=str(tmp / "dados"))
    lotes = []
    for arq in (RAIZ / "estudio/exemplos/lua.json", tmp / "lua2.json"):
        r = subprocess.run([sys.executable, "-m", "estudio", "produzir", str(arq), "--modo", "teste"],
                           cwd=RAIZ, env=env, capture_output=True, text=True, check=True)
        lotes.append(Path(r.stdout.strip().splitlines()[-1]))
    ff = ffmpeg_exe()

    def instrumental(pasta, n):
        subprocess.run([sys.executable, str(RAIZ / "producao/mix_sync.py"), n, str(pasta / "final.mp4"),
                        str(pasta), str(pasta / "instrumental.mp4"), "--livre", "--instrumental"],
                       cwd=RAIZ, env=env, capture_output=True, check=True)
        raw = subprocess.run([ff, "-loglevel", "error", "-i", str(pasta / "instrumental.mp4"),
                              "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, "<f4")

    a, b = instrumental(lotes[0] / "pt", "0"), instrumental(lotes[1] / "pt", "0")
    e = instrumental(lotes[0] / "en", "1")
    n = min(len(a), len(b), len(e))
    corr_ab = np.corrcoef(a[:n], b[:n])[0, 1]
    print(f"  duração dos dois episódios PT: {len(a) / 48000:.2f} s e {len(b) / 48000:.2f} s")
    print(f"  lua PT x lua2 PT: correlação {corr_ab:.4f}, diferença máxima {np.max(np.abs(a[:n] - b[:n])):.5f}")
    print(f"  lua PT x lua EN:  correlação {np.corrcoef(a[:n], e[:n])[0, 1]:.4f}")
    ruim = corr_ab > 0.99
    print("  FALHA REPRODUZIDA" if ruim else "  corrigida")
    return ruim


if __name__ == "__main__":
    r = [f2_pronuncia(), f1_trilha()]
    sys.exit(1 if any(r) else 0)
