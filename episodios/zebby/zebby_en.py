"""Zebby em inglês (Kitty Drama), com a história da V4. Voz Alba 24L. Uso na raiz, com PYTHONPATH=".;episodios/zebby":
python episodios/zebby/zebby_en.py roteiro | leituras PARTE PARTES INICIO FIM [ids] | escolha | voz PASTA
    | folha PASTA IMAGEM [ids] | video PASTA
"""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["ESTUDIO_MOTOR_EN"] = "pocket"
import zebby_v3 as base

ROTEIRO = base.ROTEIRO = Path("episodios/zebby/zebby-en-v2.json")
TOMADAS = Path("episodios/zebby/zebby-tomadas-en-v2.json")
CACHE = "saidas/motor/cache/en"
DURACAO = 60.0
# fala, título na tela
TEXTOS = {
    "telefone": ("The phone was ringing,|and the cat kept tapping his owner.", "THE PHONE RANG|HE TAPPED HER"),
    "porque": ("But why was he doing that?", "WHY WAS HE|TAPPING HER?"),
    "nome": ("Zebby lives with Genevieve,|who is deaf.", "ZEBBY|AND GENEVIEVE"),
    "aparelho": ("Without her hearing aid,|she couldn't hear the phone.", "NO HEARING AID|NO SOUND"),
    "toque": ("So Zebby gave her|a little tap on the arm.", "A LITTLE|PAW TAP"),
    "atende": ("She put in her hearing aid|and answered the call.", "HEARING AID IN|HELLO?"),
    "visita": ("And when someone was at the door?", "SOMEONE|AT THE DOOR?"),
    "andava": ("He paced in front of her|until she noticed.", "BACK|AND FORTH"),
    "noite": ("At night, if he heard a noise,|he woke her up.", "A NOISE|IN THE DARK?"),
    "patinha": ("With a paw,|right on the head!", "A PAW|ON THE HEAD"),
    "cartas": ("When the mail came,|he carried it to her bedroom.", "SPECIAL|DELIVERY"),
    "chinelos": ("He even brought|her slippers!", "EVEN HER|SLIPPERS"),
    "incrivel": ("What an amazing cat!", "WHAT A|CAT!"),
    "perto": ("Wherever she goes,|he follows close behind.", "ALWAYS|CLOSE BY"),
    "juntos": ("And she says that with him around,|she doesn't feel lonely.", "NEVER|LONELY"),
    "ninguem": ("And get this,|he was never trained.", "NOBODY|TAUGHT HIM"),
    "premio": ("In 2023, he won a big award.", "2023|THE BIG AWARD"),
    "titulo": ("Zebby was named|Cat of the Year in the United Kingdom!", "CAT OF THE YEAR|IN THE UK"),
    "heroi": ("And to her,|Zebby is a hero.", "GENEVIEVE'S|HERO"),
}


def roteiro():
    ep = json.loads(Path("episodios/zebby/zebby-v4.json").read_text(encoding="utf8"))
    tomadas = json.loads(TOMADAS.read_text(encoding="utf8")) if TOMADAS.exists() else {}
    ep["cenas"] = [c for c in ep["cenas"] if c["id"] in TEXTOS]  # duas a menos que em português, para sobrar pausa
    for c in ep["cenas"]:
        c["texto"]["en"], c["chamada"]["en"] = TEXTOS[c["id"]]
        c["tomada"] = {"en": tomadas.get(c["id"], 0)}
        c.pop("ritmo", None)
    premio = next(c for c in ep["cenas"] if c["id"] == "premio")
    premio["pronuncia"]["en"] = "In twenty twenty-three, he won a big award."
    ep["narracao"]["en"] = dict(ritmo="livre", semente=43, velocidade=1, tratamento="puro")
    ROTEIRO.write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf8")


def falas(ids=()):
    from estudio.voz.timeline import fala_da_cena
    ep = base.ler().voz()
    nomes = (ep.get("nomes_foneticos") or {}).get("en")
    return [(c, fala_da_cena(c, "en", None, nomes)) for c in ep["cenas"] if not ids or c["id"] in ids]


def leituras(parte, partes, ini, fim, *ids):
    from estudio.narracao import narrador
    from estudio.voz.timeline import Cache, semente_da_cena
    motor, cache, todas = narrador("local", "en"), Cache(CACHE), falas(ids)
    motor.configurar(None, None)
    Path("saidas/episodios/zebby/zebby-en-modelo.txt").write_text(motor.id_modelo, encoding="utf8")
    for k, (t, (c, txt)) in enumerate((t, x) for t in range(int(ini), int(fim)) for x in todas):
        if k % int(partes) == int(parte):
            dito, s = motor.leitura(txt) if hasattr(motor, "leitura") else txt, semente_da_cena(43, c["id"], t)
            chave = Cache.chave(motor.id_modelo, dito, 1.0, s)
            if cache.ler(chave) is None:
                cache.gravar(chave, *motor.sintetizar(dito, 1.0, s))


def medir(y, sr):
    """Tom mediano, por autocorrelação, só nos trechos com voz."""
    import numpy as np
    y, n, h, f0 = np.asarray(y, float), int(.04 * sr), int(.01 * sr), []
    e = [np.sqrt(np.mean(y[i:i + n] ** 2)) for i in range(0, len(y) - n, h)]
    for k, i in enumerate(range(0, len(y) - n, h)):
        if e[k] > max(e) * .12:
            q = y[i:i + n] - y[i:i + n].mean()
            a = np.correlate(q, q, "full")[n - 1:]
            a /= a[0]
            p = int(sr / 400) + a[int(sr / 400):int(sr / 90)].argmax()
            if a[p] > .55:
                f0.append(sr / p)
    return float(np.median(f0)) if f0 else 0.0


def escolha():
    """Leituras inteiras, de tom e ritmo parecidos entre si."""
    import numpy as np
    from estudio.narracao import leitura
    from estudio.voz.audio import avaliar_fala, fim_do_som, tratar_fala
    from estudio.voz.timeline import Cache, semente_da_cena
    from zebby_escolha import cortes
    modelo, cache, r = Path("saidas/episodios/zebby/zebby-en-modelo.txt").read_text(encoding="utf8"), Cache(CACHE), {}
    boas, total = {}, {}
    for c, txt in falas():
        boas[c["id"]], total[c["id"]] = [], 0
        for t in range(100):
            v = cache.ler(Cache.chave(modelo, leitura(txt, "en"), 1.0, semente_da_cena(43, c["id"], t)))
            if v is None:
                continue
            total[c["id"]] += 1
            y, sr = v
            limpo = tratar_fala(y, sr)
            av = avaliar_fala(limpo, sr, txt, "en")
            if not cortes(y, sr) and not av.problemas:
                boas[c["id"]].append((t, av.caracteres_por_s, medir(limpo, sr), fim_do_som(limpo, sr)))
    tudo = [x for v in boas.values() for x in v]
    tom, ritmo = np.median([x[2] for x in tudo]), np.percentile([x[1] for x in tudo], 30)
    print(f"tom mediano {tom:.0f} Hz, ritmo calmo {ritmo:.1f} letras/s")
    for id, v in boas.items():
        v.sort(key=lambda x: abs(x[2] / tom - 1) * 4 + abs(x[1] / ritmo - 1) * 2)
        print(f"{id:9} {len(v):2} boas de {total[id]}:", " | ".join(f"{t} {c:.1f}/s {h:.0f} Hz {s:.2f}s" for t, c, h, s in v[:3]))
        if v:
            r[id] = v[0][0]
    print("fala total", round(sum(v[0][3] for v in boas.values() if v), 1))
    TOMADAS.write_text(json.dumps(r, indent=1), encoding="utf8")
    roteiro()


def voz(pasta):
    """Reparte o silêncio para fechar em 60 s, sem passar de 0,8 s entre as falas."""
    from estudio.narracao import narrador
    from estudio.voz import gerar_voz
    if (pasta / "voz.wav").exists():
        raise SystemExit(f"{pasta} já tem uma narração")
    motor, ep = narrador("local", "en"), base.ler().voz()

    def montar(destino, **k):
        return gerar_voz(ep, "en", motor, destino, CACHE, **k)
    pausa = .1
    for _ in range(4):
        for c in ep["cenas"]:
            c["pausa_s"] = pausa
        with tempfile.TemporaryDirectory() as t:
            falta = DURACAO - montar(t, log=lambda *_: None)["duracao_s"]
        if abs(falta) < .2:
            break
        pausa = min(.63, pausa + (falta - .1) / len(ep["cenas"]))
    if 0 < falta <= .6:
        ep["encerramento_s"] += falta
    print("pausa", round(pausa, 2), "faltou", round(falta, 3))
    montar(pasta)


def preparar():
    """Letreiros em inglês dentro das cenas, também nos processos auxiliares."""
    import render_kitty as rk
    from estudio.scarlett import Pincel
    Pincel.texto = rk.rotulo
    return rk


def iniciar(tl):
    preparar()
    base.iniciar_original(tl)


base.iniciar_original = base.iniciar
base.iniciar = iniciar

if __name__ == "__main__":
    acao = sys.argv[1]
    if acao == "roteiro":
        roteiro()
    elif acao == "leituras":
        leituras(*sys.argv[2:])
    elif acao == "escolha":
        escolha()
    elif acao == "voz":
        voz(Path(sys.argv[2]))
    elif acao == "video":
        import estudio.producao as pr
        rk, pasta, ep = preparar(), Path(sys.argv[2]), base.ler()
        rk.configurar(pr)
        if (pasta / "final.mp4").exists():
            raise SystemExit("já existe")
        tl = json.loads((pasta / "timeline.json").read_text(encoding="utf8"))
        assert [c.texto.en for c in ep.cenas] == [c["legenda"] for c in tl["cenas"]]
        pr.narrador = lambda *a, **k: None
        pr.gerar_voz = lambda *a, **k: tl
        print(json.dumps(pr.produzir(ep, pasta.parent, modo="local", idiomas=["en"])["en"]["qc"], ensure_ascii=False))
    else:
        base.main()
