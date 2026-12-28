"""Zebby V4: fone no lado certo, voz mais calma e 60 segundos. Uso na raiz, com PYTHONPATH=".;episodios/zebby":
python episodios/zebby/zebby_v4.py roteiro | leituras PARTE PARTES INICIO FIM [ids] | escolha | voz PASTA
    | folha PASTA IMAGEM [ids] | video PASTA
A V3.1 continua em zebby-v3.json e saidas/Zebby/V3.1.
"""
import json
import sys
from pathlib import Path

import zebby_v3 as base

ROTEIRO = base.ROTEIRO = Path("episodios/zebby/zebby-v4.json")
TOMADAS = Path("episodios/zebby/zebby-tomadas-v4.json")
ALVO = 14.0  # letras por segundo. A V3.1 ficou perto de 15,7
DURACAO = 60.0


def m(ator, de, acao="parar", emocao="feliz"):
    return dict(ator=ator, de=de, ate=de, acao=acao, emocao=emocao)


TROCAS = {
    "toque": ("Aí, o Zebby dava|um toquinho no braço dela.", "So Zebby gave her arm|a little tap."),
    "noite": ("De noite, se ouvia um barulho,|ele acordava a dona.", "At night, if he heard a noise,|he woke her up."),
    "patinha": ("Com uma patinha,|bem na cabeça!", "With a paw,|right on the head!"),
    "cartas": ("Quando chegava carta,|ele levava até o quarto.", "When mail came,|he took it to the bedroom."),
    "ninguem": ("E, olha só,|ele nunca foi treinado.", "And get this:|he was never trained."),
}
CASA = dict(cenario="casa", clima="sol", ritmo="livre")
NOVAS = {  # entram depois da cena indicada. Fatos do texto da Cats Protection, de 18/07/2023
    "nome": [
        dict(id="casa", texto=dict(pt="Os dois moram juntos,|na Inglaterra.", en="The two live together|in England."),
             chamada=dict(pt="UMA CASA|NA INGLATERRA", en="A HOUSE|IN ENGLAND"), elenco=[m("h", .6), m("g", .4)], **CASA)],
    "incrivel": [
        dict(id="perto", texto=dict(pt="Onde ela vai,|ele vai atrás.", en="Wherever she goes,|he follows."),
             chamada=dict(pt="SEMPRE|POR PERTO", en="ALWAYS|CLOSE BY"), elenco=[m("h", .66), m("g", .3)], **CASA),
        dict(id="juntos", texto=dict(pt="E ela conta que, com ele,|não se sente sozinha.", en="And she says that with him|she doesn't feel lonely."),
             chamada=dict(pt="COM ELE|NÃO TEM SOLIDÃO", en="NEVER|LONELY"), elenco=[m("h", .6), m("g", .3)], **CASA)],
    "premio": [
        dict(id="milhares", texto=dict(pt="Ele concorreu|com milhares de gatos.", en="He was up against|thousands of cats."),
             chamada=dict(pt="MILHARES|DE GATOS", en="THOUSANDS|OF CATS"), elenco=[m("g", .5, emocao="curioso")], **CASA)],
    "titulo": [
        dict(id="heroi", texto=dict(pt="Pra ela,|o Zebby é um herói.", en="To her,|Zebby is a hero."),
             chamada=dict(pt="O HERÓI|DA GENEVIEVE", en="HER|HERO"), elenco=[m("g", .5)], **CASA)],
}


def roteiro():
    ep = json.loads(Path("episodios/zebby/zebby-v3.json").read_text(encoding="utf8"))
    tomadas = json.loads(TOMADAS.read_text(encoding="utf8")) if TOMADAS.exists() else {}
    cenas = []
    for c in ep["cenas"]:
        if c["id"] in TROCAS:
            pt, en = TROCAS[c["id"]]
            c["texto"] = dict(pt=pt, en=en)
            c["chamada"]["en"] = en
        cenas += [c, *NOVAS.get(c["id"], [])]
    for c in cenas:
        c["tomada"] = {"pt": tomadas.get(c["id"], 0)}
        c["pausa_s"] = .75
    cenas[-1].pop("pausa_s")
    ROTEIRO.write_text(json.dumps(dict(ep, cenas=cenas), ensure_ascii=False, indent=2), encoding="utf8")


def leituras(parte, partes, ini, fim, *ids):
    from estudio.narracao import narrador
    from estudio.voz.timeline import Cache, fala_da_cena, semente_da_cena
    ep = base.ler().voz()
    motor = narrador("local", "pt")
    motor.configurar(None, None)
    cache = Cache("saidas/motor/cache/pt")
    cenas = [c for c in ep["cenas"] if not ids or c["id"] in ids]
    for k, (c, t) in enumerate((c, t) for t in range(int(ini), int(fim)) for c in cenas):
        if k % int(partes) == int(parte):
            dito = motor.leitura(fala_da_cena(c, "pt", None, ep["nomes_foneticos"]["pt"]))
            s = semente_da_cena(43, c["id"], t)
            chave = Cache.chave(motor.id_modelo, dito, 1.0, s)
            if cache.ler(chave) is None:
                cache.gravar(chave, *motor.sintetizar(dito, 1.0, s))


def escolha():
    """Os mesmos filtros de zebby_escolha, preferindo a leitura mais calma entre as boas."""
    import numpy as np
    import zebby_escolha as z
    ep, r = base.ler().voz(), {}
    for c in ep["cenas"]:
        txt, lidas = z.fala_da_cena(c, "pt", None, ep["nomes_foneticos"]["pt"]), []
        for t in range(100):
            v = z.cache.ler(z.Cache.chave(z.MODELO, z.leitura(txt, "pt"), 1.0, z.semente_da_cena(43, c["id"], t)))
            if v is None:
                continue
            y, sr = v
            limpo = z.tratar_fala(y, sr)
            av, vogal = z.avaliar_fala(limpo, sr, txt, "pt"), z.ultima_vogal(y, sr)
            f = z.Fala(limpo, sr, 0, 1, av.problemas, av.caracteres_por_s)
            ruim = z.cortes(y, sr) + av.problemas + (["sílaba final soprada"] if vogal < -24 and txt[-2] != "s" else [])
            lidas.append(dict(t=t, v=av.caracteres_por_s, ruim=ruim, som=z.som(y, sr), hz=z.medidas(f), seg=z.fim_do_som(limpo, sr)))
        n = len(lidas)
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i):
                D[i, j] = D[j, i] = z.distancia(lidas[i]["som"], lidas[j]["som"])
        for i, l in enumerate(lidas):
            l["dif"] = float(np.median(np.delete(D[i], i)))
        meio = np.median([l["dif"] for l in lidas])
        for l in lidas:
            l["dif"] /= meio
            if l["dif"] > 1.17:
                l["ruim"].append("diferente das outras")
            medio, antes, fim = l["hz"]
            l["custo"] = max(0, l["v"] - ALVO) * .3 + max(0, ALVO - 1.5 - l["v"]) * .3 + max(0, l["dif"] - 1) * 2
            l["custo"] += abs((fim - antes) / max(medio, 1) - .3) * .6 if z.direcao(c) == "pergunta" else max(0, fim - 112) * .006
        boas = sorted((l for l in lidas if not l["ruim"]), key=lambda l: l["custo"])
        print(f"{c['id']:9} {len(boas):2} boas de {n}:", " | ".join(f"{l['t']} {l['v']:.1f}/s {l['seg']:.2f}s dif {l['dif']:.2f} hz {l['hz']}" for l in boas[:3]))
        if boas:
            r[c["id"]] = boas[0]["t"]
    TOMADAS.write_text(json.dumps(r, indent=1), encoding="utf8")
    roteiro()


def voz(pasta):
    """Reparte o silêncio para o vídeo fechar em 60 s. A fala não é esticada."""
    import tempfile
    from estudio.narracao import narrador
    from estudio.voz import gerar_voz
    if (pasta / "voz.wav").exists():
        raise SystemExit(f"{pasta} já tem uma narração")
    motor, ep = narrador("local", "pt"), base.ler().voz()
    pesos = dict(porque=1.02, visita=1.02, juntos=1.02, titulo=1.02)
    for c in ep["cenas"]:
        c["pausa_s"] = .1
    with tempfile.TemporaryDirectory() as t:
        falta = DURACAO - gerar_voz(ep, "pt", motor, t, "saidas/motor/cache/pt")["duracao_s"]
    soma = sum(pesos.get(c["id"], 1) for c in ep["cenas"])
    for c in ep["cenas"]:
        c["pausa_s"] = .1 + (falta - .17) * pesos.get(c["id"], 1) / soma
    ep["encerramento_s"] = 0
    tl = None
    for ajuste in range(12):  # cada cena arredonda para um quadro inteiro: acerta o que sobra na última
        ep["encerramento_s"] = base.ler().voz()["encerramento_s"]
        with tempfile.TemporaryDirectory() as t:
            tl = gerar_voz(ep, "pt", motor, t, "saidas/motor/cache/pt", log=lambda *_: None)
        if tl["quadros"] == round(DURACAO * tl["fps"]):
            break
        ep["cenas"][-1]["pausa_s"] += DURACAO - tl["duracao_s"]
    print("pausa comum", round(ep["cenas"][0]["pausa_s"], 2))
    gerar_voz(ep, "pt", motor, pasta, "saidas/motor/cache/pt")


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
    else:
        base.main()
