"""Reproduz as falhas F1 a F5 do MVP (docs/falhas-graves-mvp.md).

Uso, na raiz do repositório, com o ambiente do MVP ativado:
    python tests/reproduzir_falhas_mvp.py

Leva cerca de 1 minuto: produz dois episódios no modo teste numa pasta temporária.
As falhas F3 a F5 são conferidas sem renderizar vídeo.
Cada falha termina com "FALHA REPRODUZIDA" ou "corrigida" (todas corrigidas
em 2026-12-21; o script fica como teste de regressão).
Não é coletado pelo pytest (o nome não começa com test_).
"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from pydantic import ValidationError

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from estudio.episodio import Episodio  # noqa: E402
from estudio.producao import semente_do_id  # noqa: E402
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

    def produzir(par):
        n, arq = par
        r = subprocess.run([sys.executable, "-m", "estudio", "produzir", str(arq), "--modo", "teste"],
                           cwd=RAIZ, env=dict(env, ESTUDIO_DADOS=str(tmp / f"dados{n}")),
                           capture_output=True, text=True, check=True)
        return Path(r.stdout.strip().splitlines()[-1])

    with ThreadPoolExecutor(2) as ex:
        lotes = list(ex.map(produzir, enumerate((RAIZ / "estudio/exemplos/lua.json", tmp / "lua2.json"))))
    ff = ffmpeg_exe()

    def instrumental(pasta, n, id=None):
        # Com id: mesma linha do tempo, clima e mixagem; só a semente da trilha muda.
        nome, trilha = "instrumental", pasta / "trilha.json"
        if id:
            dados = json.loads(trilha.read_text(encoding="utf8"))
            dados["semente"] = semente_do_id(id)
            nome, trilha = f"instrumental-{id}", pasta / f"trilha-{id}.json"
            trilha.write_text(json.dumps(dados), encoding="utf8")
        subprocess.run([sys.executable, str(RAIZ / "producao/mix_sync.py"), n, str(pasta / "final.mp4"),
                        str(pasta), str(pasta / f"{nome}.mp4"), "--livre", "--instrumental",
                        "--trilha", str(trilha)],
                       cwd=RAIZ, env=env, capture_output=True, check=True)
        raw = subprocess.run([ff, "-loglevel", "error", "-i", str(pasta / f"{nome}.mp4"),
                              "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, "<f4")

    a, b = instrumental(lotes[0] / "pt", "0"), instrumental(lotes[1] / "pt", "0")
    e = instrumental(lotes[0] / "en", "1")
    n = min(len(a), len(b), len(e))
    corr_ab = np.corrcoef(a[:n], b[:n])[0, 1]
    print(f"  duração dos dois episódios PT: {len(a) / 48000:.2f} s e {len(b) / 48000:.2f} s")
    print(f"  lua PT x lua2 PT: correlação {corr_ab:.4f}, diferença máxima {np.max(np.abs(a[:n] - b[:n])):.5f}")
    print(f"  lua PT x lua EN:  correlação {np.corrcoef(a[:n], e[:n])[0, 1]:.4f}")
    pares = [("lua", "lua2"), ("winnie", "floquinho"), ("mia", "sam"), ("lua", "scarlett")]
    ids = sorted({i for p in pares for i in p})
    with ThreadPoolExecutor(2) as ex:
        som = dict(zip(ids, ex.map(lambda i: instrumental(lotes[0] / "pt", "0", i), ids)))
    ruim = corr_ab >= 0.3
    print("  mesma linha do tempo (lua PT), clima heroico, só o ID muda:")
    for x, y in pares:
        c = np.corrcoef(som[x], som[y])[0, 1]
        ruim |= abs(c) >= 0.3
        print(f"    {x} / {y}: {c:.4f}")
    print("  FALHA REPRODUZIDA" if ruim else "  corrigida")
    return ruim


def f3_f4_semente():
    print("\n== F3: semente pela posição da cena / F4: voz sem controle no contrato ==")
    import copy
    from estudio.voz import gerar_voz
    from estudio.voz.motores import SinteticoTTS
    t = Path(tempfile.mkdtemp(prefix="falhas-voz-"))
    m = SinteticoTTS()
    voz = lambda e: Episodio.model_validate(e).voz()
    silencio = lambda *_: None
    gerar_voz(voz(LUA), "pt", m, t / "a", t / "cache", log=silencio)
    n = len(m.chamadas)
    gerar_voz(voz(LUA), "pt", m, t / "b", t / "cache", log=silencio)
    repetir = len(m.chamadas) - n
    e2 = copy.deepcopy(LUA)
    nova = copy.deepcopy(LUA["cenas"][0])
    nova["id"], nova["texto"] = "abertura", {"pt": "Era uma tarde de chuva.", "en": "It was a rainy afternoon."}
    e2["cenas"].insert(0, nova)
    n = len(m.chamadas)
    gerar_voz(voz(e2), "pt", m, t / "c", t / "cache", log=silencio)
    inserir = len(m.chamadas) - n
    e3 = copy.deepcopy(LUA)
    e3["cenas"][1]["tomada"] = {"pt": 1}
    n = len(m.chamadas)
    gerar_voz(voz(e3), "pt", m, t / "d", t / "cache", log=silencio)
    tomada = len(m.chamadas) - n
    e3["narracao"] = {"pt": {"velocidade": 1.05}}
    cfg = voz(e3)["idiomas"]
    print(f"  F3: inserir 1 cena no início gerou {inserir} falas novas de {len(e2['cenas'])} (o certo é 1)")
    print(f"  F4: produzir de novo o mesmo roteiro gerou {repetir} falas novas (cache, o certo é 0)")
    print(f"  F4: 'tomada' de uma cena gerou {tomada} fala nova (o certo é 1)")
    print(f"  F4: configuração de voz entregue com 'narracao': {cfg}")
    f3 = inserir != 1
    f4 = tomada != 1 or cfg["pt"].get("velocidade") != 1.05
    print("  F3", "FALHA REPRODUZIDA" if f3 else "corrigida")
    print("  F4", "FALHA REPRODUZIDA" if f4 else "corrigida")
    return f3 or f4


def f5_fila_parada():
    print("\n== F5: item parado na fila ==")
    from estudio.fila import Fila
    f = Fila(tempfile.mkdtemp(prefix="falhas-fila-"))
    f.importar(Episodio.model_validate(LUA))
    produtor = Fila(f.base)
    original, visto = produtor.proximo, {}

    def proximo():
        r = original()
        if not r and not visto:
            # o produtor acabou de esvaziar a fila e ainda segura a trava:
            # o editor enfileira e a tarefa dele encontra a trava ocupada.
            f.enfileirar("lua", "teste")
            visto["executar"] = f.executar()
        return r

    produtor.proximo = proximo
    produtor.executar()
    estado = f.status("lua")["estado"]
    print(f"  executar() do editor com a trava ocupada devolveu {visto['executar']}; "
          f"depois que o produtor terminou, o estado ficou '{estado}'")
    ruim = estado == "fila"
    print("  FALHA REPRODUZIDA (só sai com Retomar)" if ruim else "  corrigida")
    return ruim


if __name__ == "__main__":
    r = [f2_pronuncia(), f3_f4_semente(), f5_fila_parada(), f1_trilha()]
    sys.exit(1 if any(r) else 0)
