"""Episódios longos na horizontal. LONGO=bebes (padrão), bebes_en ou herois escolhe o episódio. Uso na raiz, com PYTHONPATH=motor e tts/Scripts/python.exe:
motor/bebes.py conferir | leituras PARTE PARTES INICIO FIM [ids] | escolha | voz PASTA |
folha PASTA IMAGEM [capítulos ou planos] | som PASTA | video PASTA | confere PASTA | ficha PASTA. PASTA "-" usa tempos estimados.
"""
import json
import os
import sys
from importlib import import_module
from pathlib import Path

if Path("motor/modelos").is_dir():
    os.environ.setdefault("ESTUDIO_MODELOS", str(Path("motor/modelos").resolve()))
os.environ["ESTUDIO_MOTOR_PT"] = os.environ["ESTUDIO_MOTOR_EN"] = "pocket"
LONGO = os.environ.get("LONGO", "bebes")
rot = import_module(f"{LONGO}_roteiro")
IDIOMA = getattr(rot, "IDIOMA", "pt")
TOMADAS = Path(rot.__file__).with_name(f"{LONGO}-tomadas.json")  # ao lado do roteiro
CACHE = f"saidas/motor/cache/{IDIOMA}"
_MODELO = {}
TOM = getattr(rot, "TOM", 143)  # Hz, mediana das leituras do Rafael neste episódio
ALVO = getattr(rot, "ALVO", 14.4)  # letras por segundo, o ritmo calmo aprovado no Zebby V4.1


def episodio():
    from estudio import narracao
    narracao.LEITURAS.setdefault(IDIOMA, {}).update(rot.LEITURAS)
    tomadas = json.loads(TOMADAS.read_text(encoding="utf8")) if TOMADAS.exists() else {}
    cenas = [dict(c, tomada={IDIOMA: tomadas.get(c["id"], 0)}, ritmo="livre", tom_pt="auto") for c in rot.cenas()]
    return dict(id=rot.ID, cenas=cenas, fps=60, duracao_max_s=rot.DURACAO_MAX, encerramento_s=0,
                nomes_foneticos={IDIOMA: rot.NOMES}, dicionario_pronuncia={},
                idiomas={IDIOMA: dict(semente=43, tratamento="puro", ritmo="livre", velocidade=1.0, candidatas=1)})


def conferir():
    from estudio.voz.timeline import validar_episodio
    ep = episodio()
    letras = sum(len(c["texto"][IDIOMA].replace("|", " ")) for c in ep["cenas"])
    print(len(ep["cenas"]), "falas,", letras, "letras, cerca de", round(letras / 14.6), "s de fala")
    print("\n".join(validar_episodio(ep, IDIOMA)) or "roteiro válido")


def leituras(parte, partes, ini, fim, *ids):
    from estudio.narracao import narrador
    from estudio.voz.timeline import Cache, fala_da_cena, semente_da_cena
    ep, motor, cache = episodio(), narrador("local", IDIOMA), Cache(CACHE)
    motor.configurar(None, None)
    cenas = [c for c in ep["cenas"] if not ids or c["id"] in ids or c["capitulo"] in ids]
    for k, (c, t) in enumerate((c, t) for t in range(int(ini), int(fim)) for c in cenas):
        if k % int(partes) == int(parte):
            dito = motor.leitura(fala_da_cena(c, IDIOMA, None, rot.NOMES))
            s = semente_da_cena(43, c["id"], t)
            chave = Cache.chave(motor.id_modelo, dito, 1.0, s)
            if cache.ler(chave) is None:
                cache.gravar(chave, *motor.sintetizar(dito, 1.0, s))
            print(t, c["id"], flush=True)


def provisoria():
    """Linha do tempo estimada, para olhar o desenho antes da voz."""
    q, cenas = 0, []
    for c in rot.cenas():
        n = len(c["texto"][IDIOMA]) / 14
        fim = q + round((n + .85) * 60)
        cenas.append(dict(id=c["id"], capitulo=c["capitulo"], quadro=c["quadro"], legenda=c["texto"][IDIOMA], quadro_inicio=q, quadro_fim=fim,
                          inicio_s=q / 60, fim_s=fim / 60, voz_inicio_s=q / 60 + .15, voz_fim_s=q / 60 + .15 + n))
        q = fim
    return dict(fps=60, quadros=q, cenas=cenas)


def linha_do_tempo(pasta):
    return json.loads((Path(pasta) / "timeline.json").read_text(encoding="utf8")) if pasta != "-" else provisoria()


def diretor(tl, largura=1920, fator=1):
    arte = import_module(f"{LONGO}_arte")
    from longo_base import DiretorLongo
    return DiretorLongo(tl, arte.ELENCO, arte.PLANOS, arte.capitulos(rot.CAPITULOS), largura, fator, arte.MIADOS)


def folha(pasta, imagem, *partes):
    """Quadros de cada plano: um no meio de cada fala. ``partes`` são capítulos ou nomes de planos."""
    import numpy as np
    import skia as sk
    tl = linha_do_tempo(pasta)
    dr, quadros = diretor(tl, 640), []
    for c in tl["cenas"]:
        if not partes or c["capitulo"] in partes or c["quadro"] in partes:
            quadros.append(dr.quadro(round((c["quadro_inicio"] * .28 + c["quadro_fim"] * .72))).copy())
    while len(quadros) % 4:
        quadros.append(np.zeros_like(quadros[0]))
    g = np.vstack([np.hstack(quadros[i:i + 4]) for i in range(0, len(quadros), 4)])
    sk.Image.fromarray(np.ascontiguousarray(np.dstack([g, np.full(g.shape[:2], 255, np.uint8)])), colorType=sk.kRGBA_8888_ColorType).save(imagem)


def modelo():
    """Identificação da voz nas leituras guardadas, igual à do motor, sem precisar carregar o modelo."""
    import hashlib
    from estudio.narracao import VARIANTE_POCKET, pasta_modelos
    return _MODELO.setdefault(IDIOMA, f"pocket-4.0.1-{VARIANTE_POCKET[IDIOMA]}-2n-" + hashlib.sha256((pasta_modelos() / f"{IDIOMA}.safetensors").read_bytes()).hexdigest())


def sujeira(z, y, sr, txt):
    """Resto de som antes da primeira palavra. As leituras limpas começam em silêncio ou já na voz."""
    y, db = z.np.asarray(y, float), z.nivel(y, sr)
    i, antes = int(z.np.nonzero(db > -34)[0][0]), None
    for k in range(i, min(len(db) - 4, i + 120), 2):  # primeira vogal: som forte e periódico
        w = y[k * sr // 100:(k + 4) * sr // 100]
        w = w - w.mean()
        r = z.np.correlate(w, w, "full")[len(w) - 1:]
        if db[k] > -24 and r[sr // 320:sr // 70].max() > .45 * r[0]:
            antes = (k - i) * 10
            break
    surda = txt[:1].lower() in "csfpqtvjx" or txt[:3] in ("His", "Ach")  # estas começam mesmo com sopro ou estalo
    return ([f"entra no meio do som ({db[:4].max():.0f} dB)"] if db[:4].max() > -21 else []) + \
        ([f"resto de som por {antes} ms"] if antes is None or antes > (260 if surda else 130) else [])


def medir(z, c, t, txt):
    """Uma leitura do cache com as medidas e os motivos para descartar. Nada se ela ainda não existe."""
    v = z.Cache(CACHE).ler(z.Cache.chave(modelo(), z.leitura(txt, IDIOMA), 1.0, z.semente_da_cena(43, c["id"], t)))
    if v is None:
        return None
    y, sr = v
    limpo = z.tratar_fala(y, sr)
    av, vogal, hz = z.avaliar_fala(limpo, sr, txt, IDIOMA), z.ultima_vogal(y, sr), None
    hz = z.medidas(z.Fala(limpo, sr, 0, 1, av.problemas, av.caracteres_por_s))
    if t in getattr(rot, "RECUSADAS", {}).get(c["id"], ()):
        return dict(t=t, v=0, hz=(TOM, TOM, TOM), ruim=["recusada pela autora"], y=y, sr=sr, sobe=0, custo=9)
    # Ataque: até -15 dB ainda é uma consoante inteira; acima disso a palavra começou no meio.
    ini = float(z.nivel(z.np.asarray(y, float), sr)[:4].max())
    frases = len([p for p in c["texto"][IDIOMA].replace(":", ".").replace("!", ".").split(".") if p.strip()])
    ruim = [r for r in z.cortes(y, sr) if not r.startswith("começo cortado") or ini > -15] + av.problemas
    if frases > 1:  # entre duas frases a respiração é natural até 0,75 s
        ruim = [r for r in ruim if not ("pausa interna" in r and float(r.split()[-2]) <= .75) and not ("silêncio de" in r and float(r.split()[2]) <= .72)]
    # Em "gigante" e "noite" o i final já sai soprado na fala brasileira.
    if vogal < (-36 if IDIOMA == "en" or txt.rstrip(".!?").endswith("te") else -26) and txt[-2] != "s":
        ruim.append("sílaba final soprada")
    if txt.startswith("..."):  # o silêncio pedido na frente é aparado depois
        ruim = [r for r in ruim if not r.startswith("começo apagado")]
    ruim += sujeira(z, y, sr, txt)
    l, seg, calma = dict(t=t, v=av.caracteres_por_s, hz=hz, ruim=ruim, y=y, sr=sr), z.fim_do_som(limpo, sr), c["texto"][IDIOMA].count(".") + c["texto"][IDIOMA].count("|")
    if abs(hz[0] / TOM - 1) > .16:
        ruim.append(f"tom {hz[0]:.0f} Hz")
    if l["v"] > 17.4 or l["v"] < (8.5 if calma > 2 else 10.5) and seg > 1.2:
        ruim.append(f"ritmo {l['v']:.1f}")
    medio, antes, fim = hz
    pergunta, l["sobe"] = "?" in c["texto"][IDIOMA], (fim - antes) / max(medio, 1)
    l["custo"] = max(0, l["v"] - ALVO - .6) * .3 + max(0, ALVO - 1.4 - l["v"]) * .3 + max(0, abs(medio / TOM - 1) - .05) * 5 + max(0, ini + 26) * .02
    l["custo"] += max(0, .2 - l["sobe"]) * 2.2 + max(0, l["sobe"] - .5) if pergunta else max(0, fim - TOM * 112 / 143) * .006
    return l


def completar(parte, partes, maximo=30, boas=2, *ids):
    """Grava só para quem precisa: segue até ter ``boas`` leituras sem defeito e calmas em cada fala."""
    import zebby_escolha as z
    from estudio.narracao import narrador
    motor, cs = narrador("local", IDIOMA), [c for c in episodio()["cenas"] if not ids or c["id"] in ids][int(parte)::int(partes)]
    motor.configurar(None, None)
    estado = [[c, z.fala_da_cena(c, IDIOMA, None, rot.NOMES), 0, 0] for c in cs]
    while any(e[2] < int(maximo) and e[3] < int(boas) for e in estado):
        for e in estado:
            c, txt, t, n = e
            if t >= int(maximo) or n >= int(boas):
                continue
            l = medir(z, c, t, txt)
            if l is None:
                dito, s = z.leitura(txt, IDIOMA), z.semente_da_cena(43, c["id"], t)
                z.Cache(CACHE).gravar(z.Cache.chave(motor.id_modelo, dito, 1.0, s), *motor.sintetizar(dito, 1.0, s))
                l = medir(z, c, t, txt)
            e[2] += 1
            e[3] += not l["ruim"] and l["custo"] < .75 and (l["sobe"] > .04 or "?" not in c["texto"][IDIOMA])
        print(sum(e[3] >= int(boas) for e in estado), "de", len(estado), "prontas, volta", max(e[2] for e in estado), flush=True)


def _melhor(c):
    """A leitura escolhida de uma fala, já comparada com as vizinhas."""
    import numpy as np
    import zebby_escolha as z
    from estudio import narracao
    narracao.LEITURAS.setdefault(IDIOMA, {}).update(rot.LEITURAS)  # cada processo precisa das regras de leitura do episódio
    txt = z.fala_da_cena(c, IDIOMA, None, rot.NOMES)
    lidas = [l for l in (medir(z, c, t, txt) for t in range(60)) if l]
    # A comparação de timbre é cara: usa só as oito melhores.
    lidas = sorted(lidas, key=lambda l: (len(l["ruim"]), l["custo"]))[:8]
    sons = [z.som(l["y"], l["sr"]) for l in lidas]
    D = np.zeros((len(sons), len(sons)))
    for i in range(len(sons)):
        for j in range(i):
            D[i, j] = D[j, i] = z.distancia(sons[i], sons[j])
    difs = [float(np.median(np.delete(D[i], i))) for i in range(len(lidas))]
    for l, d in zip(lidas, difs):
        l["dif"] = d / np.median(difs)
        l["custo"] += max(0, l["dif"] - 1) * 2
        if l["dif"] > 1.2:
            l["ruim"].append("diferente das outras")
    m = min(lidas, key=lambda l: (len(l["ruim"]), l["custo"]))
    return {k: v for k, v in m.items() if k not in ("y", "sr")}


def escolha(processos=6, *ids):
    """Grava a melhor leitura de cada fala e lista as que ainda pedem atenção. Com ``ids``, as outras falas ficam como estão."""
    from multiprocessing import Pool
    import numpy as np
    cs = [c for c in episodio()["cenas"] if not ids or c["id"] in ids]
    guardadas = json.loads(TOMADAS.read_text(encoding="utf8")) if ids else {}
    with Pool(int(processos)) as p:
        melhores = p.map(_melhor, cs, 4)
    faltam = []
    for c, m in zip(cs, melhores):
        if m["ruim"] or m["custo"] > 1.1:
            faltam.append(c["id"])
            print("rever", c["id"], c["texto"][IDIOMA], m["ruim"], f"{m['custo']:.2f} {m['v']:.1f}/s {m['hz']}")
        if "?" in c["texto"][IDIOMA]:
            print("pergunta", c["texto"][IDIOMA], f"sobe {m['sobe']:.2f}, {m['v']:.1f}/s")
    a = np.array([(m["hz"][0], m["v"]) for m in melhores])
    print(f"tom {np.median(a[:, 0]):.0f} Hz (de {a[:, 0].min():.0f} a {a[:, 0].max():.0f}); ritmo {np.median(a[:, 1]):.1f} (de {a[:, 1].min():.1f} a {a[:, 1].max():.1f}); rever {len(faltam)}")
    TOMADAS.with_name(f"{LONGO}-faltam.txt").write_text(" ".join(faltam), encoding="utf8")
    TOMADAS.write_text(json.dumps(guardadas | {c["id"]: m["t"] for c, m in zip(cs, melhores)} | getattr(rot, "FIXAS", {}), indent=1), encoding="utf8")


def pausa(cenas, i):
    """Peso do silêncio depois da fala: curto dentro do plano, maior na troca, bem maior entre histórias."""
    c, prox = cenas[i], cenas[i + 1] if i + 1 < len(cenas) else None
    if prox is None:
        return 3.2
    if prox["quadro"] == "cartao" or prox["capitulo"] == "fecha" != c["capitulo"]:
        return 1.9
    if c["quadro"] == "cartao":
        return 1.35
    if c["texto"][IDIOMA].endswith("?"):
        return 1.12
    return .92 if prox["quadro"] != c["quadro"] else .76


def voz(pasta, total=600):
    """O silêncio fecha a duração. A fala nunca é esticada."""
    import tempfile
    from estudio.narracao import narrador
    from estudio.voz import gerar_voz
    from estudio.voz.timeline import semente_da_cena
    pasta = Path(pasta)
    if (pasta / "voz.wav").exists():
        raise SystemExit(f"{pasta} já tem uma narração")
    motor, ep = narrador("local", IDIOMA), episodio()
    cs = ep["cenas"]
    assert all(c["tomada"][IDIOMA] is not None for c in cs)
    for c in cs:
        c["pausa_s"] = .3
    mudo = lambda *_: None
    with tempfile.TemporaryDirectory() as tmp:
        seco = gerar_voz(ep, IDIOMA, motor, tmp, CACHE, 1, mudo)
        seco = json.loads((Path(tmp) / "timeline.json").read_text(encoding="utf8"))
    fala = sum(c["voz_fim_s"] - c["inicio_s"] for c in seco["cenas"])
    pesos = [pausa(cs, i) for i in range(len(cs))]
    escala = min(1.12, max(.7, (float(total) - fala) / sum(pesos)))
    RESPIRO = import_module(f"{LONGO}_arte").RESPIRO
    ordem = {}
    for i, (c, p) in enumerate(zip(cs, pesos)):
        ordem[c["quadro"]] = n = ordem.get(c["quadro"], -1) + 1
        c["pausa_s"] = round(p * escala + RESPIRO.get((c["quadro"], n), 0), 3)  # tempo para os miados
    gerar_voz(ep, IDIOMA, motor, pasta, CACHE, 1)  # uma tentativa: vale a leitura escolhida, sem troca automática
    arq = pasta / "timeline.json"
    tl = json.loads(arq.read_text(encoding="utf8"))
    for c, o in zip(tl["cenas"], cs):
        assert c["id"] == o["id"] and c["tomada"] == o["tomada"][IDIOMA], (c["id"], c["tomada"], o["tomada"])
        assert c["semente"] == semente_da_cena(43, c["id"], c["tomada"]), c["id"]
        c.update(quadro=o["quadro"], capitulo=o["capitulo"])
    arq.write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"fala {fala:.0f} s, escala das pausas {escala:.2f}, total {tl['quadros'] / 60:.1f} s")


def trechos(tl):
    """Início e fim de cada capítulo, em segundos."""
    r = {}
    for c in tl["cenas"]:
        a = r.setdefault(c["capitulo"], [c["inicio_s"], 0])
        a[1] = c["fim_s"]
    r[tl["cenas"][-1]["capitulo"]][1] = tl["quadros"] / tl["fps"]
    return r


def miados(tl):
    """Início em segundos de cada miado da tabela, no lugar em que a fala realmente termina."""
    MIADOS = import_module(f"{LONGO}_arte").MIADOS
    falas = {}
    for c in tl["cenas"]:
        falas.setdefault(c["quadro"], []).append(c)
    r = []
    for m in MIADOS:
        c = falas[m["quadro"]][m["fala"]]
        r.append(dict(m, ini=c["voz_fim_s"] + m["dt"]))
        assert r[-1]["ini"] + m["dur"] < c["fim_s"] + .35, m
    return r


def som(pasta):
    """Voz sem retoque e uma música por história, com passagem de 1,2 s entre elas. Nada de ruído."""
    import numpy as np
    from estudio.trilha import compor
    from estudio.voz.audio import META_LUFS, ganho_fixo, gravar_wav, ler_wav, reamostrar
    pasta, R = Path(pasta), 48000
    tl = linha_do_tempo(pasta)
    n = round(tl["quadros"] / tl["fps"] * R)
    fala, sr = ler_wav(str(pasta / "voz.wav"))
    fala = reamostrar(fala, sr, R) if sr != R else fala
    v = np.zeros(n)
    v[:min(n, len(fala))] = fala[:n]
    humor, musica = {c["id"]: c["humor"] for c in rot.CAPITULOS}, np.zeros(n)
    for k, (cap, (a, b)) in enumerate(trechos(tl).items()):
        i, f = max(0, round((a - .6) * R)), min(n, round((b + .6) * R))
        y = compor(7300 + 61 * k, humor[cap], (f - i) / R, (), R, False)[:f - i]
        y = y / np.std(y)
        rampa, m = np.sin(np.linspace(0, np.pi / 2, round(1.2 * R))) ** 2, round(1.2 * R)
        if i:
            y[:m] *= rampa
        if f < n:
            y[-m:] *= rampa[::-1]
        musica[i:i + len(y)] += y
    from miados import toca
    ref = np.std(v[np.abs(v) > 0])
    gatos = np.zeros(n)
    tabela = miados(tl)
    for m in tabela:
        y = toca(m["som"], m["modo"])
        i = round(m["ini"] * R)
        gatos[i:i + len(y)] += y * ref * .85 * m["vol"]
    bloco = 480
    ativa = np.zeros(n // bloco + 1)
    for c in tl["cenas"]:
        ativa[int(c["voz_inicio_s"] * 100):int(c["voz_fim_s"] * 100) + 1] = 1
    for m in tabela:
        ativa[int(m["ini"] * 100):int((m["ini"] + m["dur"]) * 100) + 1] = 1
    h = np.hanning(33)[1:-1]
    porta = np.convolve(np.pad(np.convolve(ativa, np.ones(33), "same").clip(0, 1), 15, "edge"), h / h.sum(), "valid")
    porta = np.interp(np.arange(n) / bloco, np.arange(len(porta)), porta)
    t = np.arange(n) / R
    cama = musica * ref * .65 * 10 ** ((-14 - 7 * porta) / 20) * np.minimum(1, t / .24) * np.minimum(1, (n / R - t) / 2.5)
    mix = v + cama + gatos
    mix *= min(1, .86 / np.abs(mix).max())
    gravar_wav(str(pasta / "mix.wav"), mix, R)
    ganho_fixo(str(pasta / "mix.wav"), str(pasta / "audio.m4a"), META_LUFS, -1.5, R, ["-c:a", "aac", "-b:a", "192k"])
    print("som pronto", round(n / R, 2), "s")


def _pedaco(a):
    import subprocess
    import skia  # noqa: F401
    from estudio.voz.audio import ffmpeg_exe
    pasta, n, ini, fim, largura = a
    alvo = Path(pasta) / "partes" / f"{n:03}.mp4"
    if alvo.exists():
        return n
    dr = diretor(linha_do_tempo(pasta), largura)
    tmp = alvo.with_suffix(".tmp.mp4")
    p = subprocess.Popen([ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{largura}x{largura * 9 // 16}", "-r", "60", "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-g", "120", str(tmp)], stdin=subprocess.PIPE)
    for q in range(ini, fim):
        p.stdin.write(dr.quadro(q).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"pedaço {n} falhou")
    tmp.replace(alvo)
    return n


def _pedaco_firme(a):
    """Repete uma parte que falhou por falta de memória, depois de uma espera."""
    import time
    for vez in range(4):
        try:
            return _pedaco(a)
        except (OSError, RuntimeError, MemoryError) as e:
            if vez == 3:
                raise
            print(f"parte {a[1]} falhou ({e}); nova tentativa em 30 s", flush=True)
            time.sleep(30)


def video(pasta, processos=6, tamanho=900, largura=1920):
    import subprocess
    from multiprocessing import Pool
    from estudio.voz.audio import ffmpeg_exe
    pasta = Path(pasta)
    saida = pasta / "video.mp4"
    if saida.exists():
        raise SystemExit(f"{saida} já existe")
    total = linha_do_tempo(pasta)["quadros"]
    (pasta / "partes").mkdir(exist_ok=True)
    lista = [(str(pasta), n, i, min(total, i + int(tamanho)), int(largura)) for n, i in enumerate(range(0, total, int(tamanho)))]
    with Pool(int(processos)) as p:
        for k, n in enumerate(p.imap_unordered(_pedaco_firme, lista)):
            print(f"{k + 1}/{len(lista)} (parte {n})", flush=True)
    rol = pasta / "partes" / "lista.txt"
    rol.write_text("".join(f"file '{n:03}.mp4'\n" for n in range(len(lista))), encoding="utf8")
    subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-i", str(rol), "-i", str(pasta / "audio.m4a"), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-movflags", "+faststart", str(saida)], check=True)
    print("vídeo pronto", saida)


def quatro_k(aprovada, pasta, processos=6):
    """Versão final em 3840 x 2160, com o mesmo áudio e os mesmos tempos da versão aprovada."""
    import shutil
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    for nome in ("timeline.json", "audio.m4a", "voz.wav", "legendas.srt", "publicacao.txt"):
        if not (pasta / nome).exists():
            shutil.copy2(Path(aprovada) / nome, pasta / nome)
    video(pasta, processos, 300, 3840)
    confere(pasta, 3840)


def confere(pasta, largura=1920):
    """Controle próprio do formato longo; o do motor só aceita até 60 s."""
    import av
    import numpy as np
    from estudio.voz.audio import ler_wav, medir_loudness
    pasta = Path(pasta)
    tl, dados = linha_do_tempo(pasta), medir_loudness(str(pasta / "video.mp4"))
    with av.open(str(pasta / "video.mp4")) as arq:
        v, a = arq.streams.video[0], arq.streams.audio[0]
        dur = [float(s.duration * s.time_base) for s in (v, a)]
        forma, quadros, fps = (v.codec_context.width, v.codec_context.height), v.frames, float(v.average_rate)
        som_ = np.concatenate([f.to_ndarray().mean(0) for f in arq.decode(a)])
        sr = a.rate
    voz_, svr = ler_wav(str(pasta / "voz.wav"))
    env = lambda y, r: np.sqrt(np.mean(np.asarray(y[:len(y) // (r // 100) * (r // 100)], float).reshape(-1, r // 100) ** 2, 1))
    x, y = env(voz_, svr), env(som_, sr)
    m = min(len(x), len(y)) - 60
    fora = {}
    for nome, i in (("começo", 0), ("meio", m // 2), ("fim", m - 6000)):
        p = x[i + 30:i + 6000] - x[i + 30:i + 6000].mean()
        fora[nome] = 10 * max(range(-25, 26), key=lambda d: float(np.dot(p, y[i + 30 + d:i + 6000 + d][:len(p)])))
    cs = tl["cenas"]
    pausas = [round(b["voz_inicio_s"] - a_["voz_fim_s"], 2) for a_, b in zip(cs, cs[1:])]
    r = dict(formato=forma, fps=fps, quadros=quadros, esperado=tl["quadros"], duracao_video=dur[0], duracao_audio=dur[1], lufs=float(dados["input_i"]), pico=float(dados["input_tp"]),
             atraso_do_som_ms=fora, maior_pausa_na_historia_s=max(p for p, b in zip(pausas, cs[1:]) if b["quadro"] != "cartao" and b["capitulo"] != "fecha"), maior_pausa_s=max(pausas),
             problemas_de_voz=[c["id"] for c in cs for p in c["problemas"] if not ("silêncio de" in p and float(p.split()[2]) <= .72 and sum(c["legenda"].count(x) for x in ".:?!") > 1)])
    r["aprovado"] = forma == (int(largura), int(largura) * 9 // 16) and fps == 60 and quadros == tl["quadros"] and abs(dur[0] - dur[1]) < .05 and r["pico"] <= -1 and -24 <= r["lufs"] <= -15 and all(abs(f) <= 30 for f in fora.values()) and not r["problemas_de_voz"]
    (pasta / "controle.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(r, ensure_ascii=False, indent=1))


def ficha(pasta):
    """Título, descrição com capítulos do YouTube e links das histórias reais."""
    tl, tempos = linha_do_tempo(pasta), []
    F = getattr(rot, "FICHA", dict(abre="Abertura", fecha="O que eles têm em comum", referencias="Referências", marcas="#gatos #historiasreais #gatodramatv"))
    for c in rot.CAPITULOS:
        s = int(trechos(tl)[c["id"]][0])
        nome = (F[c["id"]] if c["id"] in ("abre", "fecha") else "") or f"{c['nome']} ({c['lugar'].replace(' · ', ', ')})"
        tempos.append(f"{s // 60}:{s % 60:02} {nome}")
    links = [f"{c['nome']}: " + " | ".join(rot.FONTES[c["id"]]) for c in rot.CAPITULOS if c["id"] in rot.FONTES]
    (Path(pasta) / "publicacao.txt").write_text(f"{rot.TITULO}\n\n{rot.RESUMO}\n\n" + "\n".join(tempos) + f"\n\n{F['referencias']}\n" + "\n".join(links)
                                                + f"\n\n{rot.NOTA}\n\n{F['marcas']}\n", encoding="utf8")
    print((Path(pasta) / "publicacao.txt").read_text(encoding="utf8"))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
