"""Escolhe as leituras do Zebby. Descarta fala cortada no começo ou no fim, com buraco, ou diferente das outras.

O Pocket TTS às vezes encerra a gravação no meio da última palavra. O controle do motor não vê isso,
porque o tratamento aplica uma saída suave por cima do corte. Aqui a medida é feita no áudio bruto.
Uso na raiz: python episodios/zebby/zebby_escolha.py [--gravar]
"""
import json
import sys
from pathlib import Path

import numpy as np

from estudio.episodio import Episodio
from estudio.narracao import leitura
from estudio.voz.audio import avaliar_fala, fim_do_som, tratar_fala
from estudio.voz.entonacao import direcao, medidas
from estudio.voz.timeline import Cache, Fala, fala_da_cena, semente_da_cena

cache = Cache("saidas/motor/cache/pt")
# Impressão do modelo e do perfil do Rafael usados no Zebby. Entra na chave do cache.
MODELO = "pocket-4.0.1-portuguese_24l-2n-a786e0035e6dd6655259164172e7feeb58a519bf072db83dd034a0d39c85433f"


def nivel(y, sr):
    n = sr // 100
    e = np.sqrt(np.mean(y[:len(y) // n * n].reshape(-1, n) ** 2, axis=1))
    return 20 * np.log10(np.maximum(e, 1e-7) / e.max())


def cortes(y, sr):
    """Som forte já no primeiro instante, ou ainda no último: a palavra foi cortada."""
    db, r = nivel(np.asarray(y, float), sr), []
    if db[:4].max() > -30:
        r.append(f"começo cortado ({db[:4].max():.0f} dB)")
    if db[-8:].max() > -32:
        r.append(f"fim cortado ({db[-8:].max():.0f} dB)")
    voz = np.nonzero(db > -32)[0]
    antes = np.nonzero(db > -48)[0][0]
    if voz[0] - antes > 14:
        r.append(f"começo apagado por {(voz[0] - antes) / 100:.2f} s")
    mudo = maior = 0
    for v in db[voz[0]:voz[-1]]:
        mudo = mudo + 1 if v < -34 else 0
        maior = max(maior, mudo)
    if maior > 42:
        r.append(f"pausa interna de {maior / 100:.2f} s")
    return r


def ultima_vogal(y, sr):
    """Força da voz, de 100 a 1000 Hz, nos últimos 130 ms ouvidos. Muito baixa: a última sílaba saiu só soprada."""
    y = np.asarray(y, float)
    v = np.nonzero(nivel(y, sr) > -34)[0][-1] + 1
    q = np.fft.rfft(y)
    f = np.fft.rfftfreq(len(y), 1 / sr)
    q[(f < 100) | (f > 1000)] = 0
    return float(nivel(np.fft.irfft(q, len(y)), sr)[max(0, v - 13):v].max())


def som(y, sr):
    """Espectro em bandas da fala, 20 ms por passo, sem as pontas mudas."""
    db = nivel(np.asarray(y, float), sr)
    v = np.nonzero(db > -34)[0]
    y = np.asarray(y, float)[v[0] * sr // 100:(v[-1] + 1) * sr // 100]
    n, w = sr // 50, 1024
    q = np.lib.stride_tricks.sliding_window_view(np.pad(y, w // 2), w)[::n] * np.hanning(w)
    p = np.abs(np.fft.rfft(q)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    f = np.fft.rfftfreq(w, 1 / sr)
    c = np.linspace(mel(90), mel(7600), 28)
    b = np.maximum(0, 1 - abs(mel(f)[None] - c[:, None]) / (c[1] - c[0]))
    m = np.log(p @ b.T + 1e-7 * p.sum(1).max())
    k = np.cos(np.pi / 28 * (np.arange(28) + .5)[None] * np.arange(1, 14)[:, None])
    m = m @ k.T
    return (m - m.mean(0)) / (m.std() + 1e-9)


def distancia(a, b):
    d = np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)).tolist()
    ant = [0.0] + [1e9] * len(b)
    for l in d:
        atual = [1e9]
        for j, v in enumerate(l):
            atual.append(min(ant[j] + v * 1.4, ant[j + 1] + v, atual[j] + v))
        ant = atual
    return ant[-1] / (len(a) + len(b))


def main():
    ep = Episodio.model_validate_json(Path("episodios/zebby/zebby-v3.json").read_bytes()).voz()
    escolha = {}
    for c in ep["cenas"]:
        txt = fala_da_cena(c, "pt", None, ep["nomes_foneticos"]["pt"])
        lidas = []
        for t in range(40):
            r = cache.ler(Cache.chave(MODELO, leitura(txt, "pt"), 1.0, semente_da_cena(43, c["id"], t)))
            if r is None:
                continue
            y, sr = r
            limpo = tratar_fala(y, sr)
            av = avaliar_fala(limpo, sr, txt, "pt")
            vogal = ultima_vogal(y, sr)
            f = Fala(limpo, sr, 0, 1, av.problemas, av.caracteres_por_s)
            lidas.append(dict(t=t, f=f, vogal=vogal,
                              ruim=cortes(y, sr) + av.problemas + ([f"última sílaba soprada ({vogal:.0f} dB)"] if vogal < -24 and txt[-2] != "s" else []), som=som(y, sr), hz=medidas(f)))
        n = len(lidas)
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i):
                D[i, j] = D[j, i] = distancia(lidas[i]["som"], lidas[j]["som"])
        for i, l in enumerate(lidas):
            l["dif"] = float(np.median(np.delete(D[i], i)))
        meio = np.median([l["dif"] for l in lidas])
        for l in lidas:
            l["dif"] /= meio
            if l["dif"] > 1.17:
                l["ruim"].append(f"diferente das outras ({l['dif']:.2f})")
            medio, antes, fim = l["hz"]
            r = l["f"].caracteres_por_s
            custo = abs(r - 15.3) * .09 + max(0, r - 16.6) * .2 + max(0, l["dif"] - 1) * 2
            if direcao(c) == "pergunta":
                custo += abs((fim - antes) / max(medio, 1) - .3) * .6
            else:  # afirmação que termina subindo parece interrompida
                custo += max(0, fim - 112) * .006
            l["custo"] = custo
        boas = sorted((l for l in lidas if not l["ruim"]), key=lambda l: l["custo"])
        print(f"\n{c['id']}: {txt}  [{len(boas)} boas de {n}]")
        for l in boas[:3] + [l for l in lidas if l["ruim"]]:
            print(f"  {l['t']:2} {l['f'].caracteres_por_s:4.1f}/s dif {l['dif']:.2f} hz {l['hz']} vogal {l['vogal']:.0f} {'; '.join(l['ruim'])}")
        if boas:
            escolha[c["id"]] = boas[0]["t"]
    print("\n", escolha)
    if "--gravar" in sys.argv:
        Path("episodios/zebby/zebby-tomadas.json").write_text(json.dumps(escolha, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
