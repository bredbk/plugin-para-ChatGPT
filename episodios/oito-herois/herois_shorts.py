"""Oito shorts em pé, um por herói do vídeo longo. Roteiro e contas de tempo.
As falas iguais às do vídeo longo mantêm o mesmo id, então usam a leitura que a autora já aprovou.
Uso na raiz, com PYTHONPATH=motor: tts/Scripts/python.exe motor/herois_shorts.py roteiros [ARQUIVO.md] | folha NOME PASTA IMAGEM
| gravar NOME [PARTE PARTES] | escolher NOME | voz NOME PASTA [SEGUNDOS] | som NOME PASTA | video NOME PASTA | confere NOME PASTA
Com SHORTS_IDIOMA=en, tudo sai em inglês, com os textos de herois_en_roteiro.py.
"""
import json
import os
import sys
from pathlib import Path

import herois_roteiro as longo

SHORTS = {
    "homer": ("O ladrão entrou na casa errada", [
        ("h_vulto0", "Um ladrão entrou|na casa errada."),
        ("h_alerta", "Quem estava lá|era um gato cego."),
        ("h_adota", "O nome dele é Homer."),
        ("h_estante", "Em casa, o Homer aprendeu tudo|pelo som e pelo cheiro."),
        ("h_dorme", "Numa madrugada, a dona dele|acordou com um barulho."),
        ("h_dorme", "Era o Homer,|e ele estava rosnando."),
        ("h_dorme", "Só que o Homer|nunca rosnava."),
        ("h_vulto", "Ela acendeu a luz."),
        ("h_vulto", "E tinha um homem parado|no pé da cama."),
        ("h_telefone", "Ela pegou o telefone."),
        ("h_telefone", "E o homem falou:|não faz isso."),
        ("h_telefone", "Foi o erro dele."),
        ("h_ouve", "Porque o Homer não enxergava,|mas ouvia muito bem."),
        ("h_ataca", "Pela voz, ele soube|onde o ladrão estava."),
        ("h_ataca", "E pulou em cima dele!"),
        ("h_foge", "O homem saiu correndo.|E o gato foi atrás."),
        ("h_foge", "E agora, quem tem medo|de gato cego?")]),
    "smudge": ("O gato que virou segurança", [
        ("b_porta", "Esse gato virou segurança|de criança."),
        ("b_casa", "O Smudge era um gato|muito tranquilo."),
        ("b_casa", "Ele morava com o Ethan,|de cinco anos."),
        ("b_jardim", "Um dia, o Ethan jogava bola|na frente de casa."),
        ("b_jardim", "E o Smudge descansava|debaixo do carro."),
        ("b_chegam", "Aí, apareceram|uns meninos maiores."),
        ("b_empurra", "E um deles empurrou|o Ethan no chão."),
        ("b_carro", "Sabe quem viu tudo?"),
        ("b_carro", "Ele mesmo, o Smudge."),
        ("b_salta", "Ele saiu de baixo do carro|feito um foguete."),
        ("b_salta", "E pulou bem no peito|do valentão."),
        ("b_foge", "O menino levou um susto enorme|e saiu chorando."),
        ("b_foge", "Os outros foram atrás."),
        ("b_porta", "Desde esse dia, o Smudge dorme|na porta do quarto do Ethan."),
        ("b_porta", "Ninguém passa sem ele ver."),
        ("b_fim", "Com um irmão desses,|quem precisa de guarda-costas?")]),
    "pwditat": ("A gata que virou guia de um cachorro cego", [
        ("t_guia", "Um cachorro cego|ganhou uma gata-guia."),
        ("t_cesto", "O Terfel tinha oito anos|e perdeu a visão."),
        ("t_bate", "Se tentava andar pela casa,|ele batia em tudo."),
        ("t_triste", "Então o Terfel desistiu."),
        ("t_triste", "Passava o dia inteiro no cesto,|sem vontade de sair."),
        ("t_chega", "Até que uma gata de rua|apareceu na porta."),
        ("t_encontro", "Será que ia dar certo?"),
        ("t_encontro", "A gata foi direto até o cesto."),
        ("t_encontro", "Ela parecia saber:|ele não enxergava nada."),
        ("t_guia", "Com as patinhas,|ela tirou o Terfel do cesto."),
        ("t_guia", "E foi levando ele,|passo a passo, até o jardim."),
        ("t_jardim", "O nome dela é Pwditat."),
        ("t_jardim", "Daí em diante,|ela virou os olhos dele."),
        ("t_dorme", "Os dois não se largavam mais.|Dormiam até juntinhos."),
        ("t_fim", "Nem todo herói enfrenta ladrão."),
        ("t_fim", "Tem herói que mostra o caminho.")]),
    "billy": ("O gato que não deixou a dona dormir", [
        ("y_peito", "Esse gato não deixou|a dona voltar a dormir."),
        ("y_sofa", "O Billy tinha sete anos|e era bem independente."),
        ("y_sofa", "Colo? Nem pensar."),
        ("y_passeio", "Uma noite, a Sam, dona dele,|foi dormir se sentindo bem."),
        ("y_peito", "De madrugada, ela acordou|com um peso no peito."),
        ("y_peito", "Era o Billy."),
        ("y_mia", "Ele miava alto,|bem no ouvido dela."),
        ("y_percebe", "A Sam estava suando muito|e mal conseguia se mexer."),
        ("y_percebe", "O que estava acontecendo?"),
        ("y_hospital", "Era um ataque do coração."),
        ("y_hospital", "Segundo os médicos,|ela chegou a tempo."),
        ("y_volta", "Três dias depois,|a Sam voltou para casa."),
        ("y_volta", "E o Billy?|Ficou horas sem chegar perto."),
        ("y_fim", "Só quer saber de uma coisa:|a hora do jantar.")]),
    "simon": ("O gato de rua que ganhou uma medalha", [
        ("i_medalha", "Esse gato de rua ganhou|uma medalha de herói."),
        ("i_porto", "Em 1948, ele era um gato magrinho|no porto de Hong Kong."),
        ("i_porto", "Um marinheiro, de 17 anos,|ficou com pena."),
        ("i_porto", "E escondeu o gato|debaixo do uniforme."),
        ("i_navio", "Assim, o Simon foi morar|num navio da marinha."),
        ("i_navio", "E logo ganhou um emprego:|caçador de ratos."),
        ("i_ataque", "Mas, em abril de 1949,|o navio foi atacado."),
        ("i_ataque", "O Simon ficou muito ferido."),
        ("i_ratos", "Só que o navio ficou preso no rio.|E a comida era pouca."),
        ("i_ratos", "Pior: os ratos|estavam comendo tudo."),
        ("i_cacada", "Mesmo machucado,|o Simon caçava todo dia."),
        ("i_cacada", "E salvou a comida|da tripulação."),
        ("i_medalha", "Até hoje, é o único gato|que recebeu essa honra."),
        ("i_fim", "Um gatinho de rua,|com honras de marinheiro.")]),
    "tommy": ("Será que esse gato chamou a polícia?", [
        ("o_central", "Numa noite de dezembro,|o telefone da polícia tocou."),
        ("o_central", "Mas, do outro lado, silêncio."),
        ("o_predio", "Por isso, os policiais foram|até o apartamento."),
        ("o_acha", "Lá, encontraram o Gary|caído no chão do quarto."),
        ("o_acha", "Ele usava cadeira de rodas|e não conseguia levantar."),
        ("o_quem", "Quem ligou, então?"),
        ("o_gato", "Do lado do telefone,|só havia um gato."),
        ("o_gato", "Era o Tommy,|com a maior cara de inocente."),
        ("o_treino", "Aí o Gary contou um segredo."),
        ("o_treino", "Uns anos antes, ele tentou|ensinar o gato a pedir ajuda."),
        ("o_treino", "Mas ele nunca soube|se o Tommy tinha aprendido."),
        ("o_policial", "O policial admitiu:|parecia estranho."),
        ("o_policial", "Só que, para ele,|não tinha outra explicação."),
        ("o_fim", "E o seu gato?|Ele saberia pedir ajuda?")]),
    "thula": ("A gata que ajudou uma menina a falar", [
        ("a_pinta", "Quando era pequena,|ela quase não falava."),
        ("a_pinta", "A Iris é uma menina autista|que ama pintar."),
        ("a_caixa", "Até que, um dia,|chegou uma caixinha."),
        ("a_caixa", "Era a Thula,|uma gatinha bem peluda."),
        ("a_colo", "A gatinha saiu e foi direto|para o colo da Iris."),
        ("a_colo", "E as duas dormiram juntas|desde a primeira noite."),
        ("a_banho", "Mas tinha um problema,|a hora do banho."),
        ("a_banho", "A Iris não gostava,|de jeito nenhum."),
        ("a_pula", "A Thula pulou na água!"),
        ("a_pula", "Aos poucos,|a Iris perdeu o medo."),
        ("a_senta", "Um dia, no sofá,|a menina olhou para a gata."),
        ("a_senta", "E falou: senta, gata."),
        ("a_senta", "A Thula sentou."),
        ("a_fala", "Depois dessas palavras,|vieram muitas outras."),
        ("a_fim", "Ela não enfrentou nenhum perigo.|Mas mudou a vida da Iris.")]),
    "faith": ("A gata que não saiu de perto", [
        ("e_porao", "Essa gata sentiu|que tinha algo errado."),
        ("e_padre", "Ela se chama Faith|e morava numa igreja."),
        ("e_desce", "Mas, em setembro de 1940,|a Faith ficou inquieta."),
        ("e_desce", "Ela pegou o filhote pela nuca|e levou para o porão."),
        ("e_desce", "O padre trouxe ele de volta."),
        ("e_desce", "Mas a gata não desistiu."),
        ("e_porao", "No fim, o padre levou|o cestinho para baixo."),
        ("e_ceu", "Dias depois,|as bombas caíram na cidade."),
        ("e_ceu", "E a igreja pegou fogo."),
        ("e_ruina", "Um bombeiro avisou:|ninguém tinha sobrevivido."),
        ("e_ruina", "Mas o padre entrou|para procurar a gata."),
        ("e_ouve", "E ouviu um miado,|bem fraquinho."),
        ("e_acha", "No cantinho do porão,|estava a Faith."),
        ("e_acha", "Ela protegeu o filhote|a noite inteira."),
        ("e_acha", "Os dois sem nenhum arranhão."),
        ("e_medalha", "Anos depois, a Faith ganhou|uma medalha de prata."),
        ("e_medalha", "Pela coragem de não sair|de perto.")]),
}
CHAMADAS = {
    "homer": ["A CASA|ERRADA", "UM GATO|CEGO", "ESSE É|O HOMER", "TUDO PELO|SOM E CHEIRO", "UM|BARULHO", "ELE ESTAVA|ROSNANDO", "ALGO ESTAVA|ERRADO",
              "ELA ACENDEU|A LUZ", "UM ESTRANHO|NO QUARTO!", "HORA DE|PEDIR AJUDA", "NÃO FAZ|ISSO!", "O ERRO|DO LADRÃO", "OUVIDO|DE HERÓI",
              "SÓ|PELA VOZ", "O PULO|DO HOMER!", "CORRE,|LADRÃO!", "QUEM TEM|MEDO AGORA?"],
    "smudge": ["O GATO|SEGURANÇA", "ESSE É|O SMUDGE", "E O|ETHAN", "BOLA NA|FRENTE DE CASA", "UM GATO|DESCANSANDO", "CHEGARAM|OS MAIORES", "UM|EMPURRÃO",
               "QUEM VIU|TUDO?", "OLHA ELE|AÍ!", "FEITO UM|FOGUETE!", "O PULO|DO SMUDGE!", "QUE|SUSTO!", "TODO MUNDO|CORREU", "DE GUARDA|NA PORTA",
               "NINGUÉM|PASSA", "MEU IRMÃO,|MEU HERÓI"],
    "pwditat": ["UMA|GATA-GUIA!", "ESSE É|O TERFEL", "ELE BATIA|EM TUDO", "ELE|DESISTIU", "O DIA TODO|NO CESTO", "UMA VISITA|NA PORTA", "VAI DAR|CERTO?",
                "DIRETO|ATÉ O CESTO", "ELA|SABIA?", "VEM|COMIGO!", "PASSO|A PASSO", "ESSA É|A PWDITAT", "OS OLHOS|DELE", "SEMPRE|JUNTINHOS",
                "UM OUTRO TIPO|DE HERÓI", "ELA MOSTRA|O CAMINHO"],
    "billy": ["NADA DE|DORMIR!", "ESSE É|O BILLY", "COLO?|NEM PENSAR", "UMA NOITE|COMUM", "UM PESO|NO PEITO", "ERA|O BILLY!",
              "ACORDA,|SAM!", "ALGO ESTAVA|ERRADO", "O QUE|ERA?", "ERA O|CORAÇÃO", "CHEGOU|A TEMPO", "DE VOLTA|PARA CASA", "E O|BILLY?", "HORA DO|JANTAR!"],
    "simon": ["MEDALHA|DE HERÓI", "HONG KONG,|1948", "UM NOVO|AMIGO", "GATO|ESCONDIDO", "SIMON,|O MARINHEIRO", "CAÇADOR|DE RATOS", "O NAVIO|FOI ATACADO",
              "SIMON|FICOU FERIDO", "PRESOS|NO RIO", "OS RATOS|COMIAM TUDO", "DE VOLTA|AO TRABALHO", "COMIDA|SALVA!", "O ÚNICO|GATO", "HONRAS DE|MARINHEIRO"],
    "tommy": ["O GATO CHAMOU|A POLÍCIA?", "SÓ|SILÊNCIO", "A POLÍCIA|CHEGOU", "O GARY|CAIU", "ELE PRECISAVA|DE AJUDA", "QUEM|LIGOU?",
              "SÓ TINHA|UM GATO", "ESSE É|O TOMMY", "UM|SEGREDO", "AULA DE|TELEFONE", "SERÁ QUE|APRENDEU?", "QUE|ESTRANHO", "SÓ PODE|SER ELE", "E O SEU|GATO?"],
    "thula": ["ELA QUASE|NÃO FALAVA", "ESSA É|A IRIS", "UMA|SURPRESA", "ESSA É|A THULA", "DIRETO|PARA O COLO", "AMIGAS DESDE|O 1º DIA", "A HORA|DO BANHO",
              "BANHO?|NÃO!", "TCHI-|BUM!", "SEM|MEDO", "UM DIA,|NO SOFÁ", "SENTA,|GATA!", "ELA|SENTOU!", "MAIS E MAIS|PALAVRAS", "UMA AMIZADE|QUE MUDA TUDO"],
    "faith": ["ALGO ESTAVA|ERRADO", "FAITH, A GATA|DA IGREJA", "LONDRES,|1940", "PARA O|PORÃO", "DE VOLTA|PARA CIMA", "ELA NÃO|DESISTIU", "O CESTINHO|DESCEU",
              "CAÍRAM|AS BOMBAS", "A IGREJA|PEGOU FOGO", "NINGUÉM|SOBREVIVEU?", "ELE FOI|PROCURAR", "UM MIADO|FRAQUINHO", "ACHOU|A FAITH!",
              "A NOITE|INTEIRA", "NENHUM|ARRANHÃO!", "MEDALHA|DE PRATA", "CORAGEM|DE MÃE"],
}
ROTEIRO = longo.CAPITULOS
APROVADAS = {t for c in ROTEIRO for _, t in c["falas"]}
IDIOMA, PT_DE = os.environ.get("SHORTS_IDIOMA", "pt"), {}  # fala em inglês -> a mesma em português, que comanda desenho e miados
if IDIOMA == "en":
    import herois_en_roteiro as ingles
    for _k, (_titulo, _novas) in ingles.FALAS.items():
        _antes = SHORTS[_k][1]
        assert len(_novas) == len(_antes) == len(set(_novas)), (_k, len(_novas), len(_antes))
        PT_DE.update({(_k, n): p for n, (_, p) in zip(_novas, _antes)})
        SHORTS[_k] = _titulo, [(q, n) for (q, _), n in zip(_antes, _novas)]
    CHAMADAS, APROVADAS = ingles.CHAMADAS, set()


def capitulo(nome):
    """No formato do vídeo longo: um capítulo só, com o mesmo id do gato."""
    return dict(next(c for c in ROTEIRO if c["id"] == nome), falas=SHORTS[nome][1])


def segundos(nome):
    """Estimativa: 14,5 letras por segundo e meio segundo de respiro por fala."""
    f = SHORTS[nome][1]
    return sum(len(t) for _, t in f) / 14.5 + .5 * len(f)


# Fala em que a patinha do like entra, contando de 0: um momento bom da história, nunca de dor ou perigo.
CURTIR = {"homer": 12, "smudge": 8, "pwditat": 12, "billy": 6, "simon": 11, "tommy": 7, "thula": 12, "faith": 13}
assert all(len(CHAMADAS[k]) == len(v[1]) for k, v in SHORTS.items())


def tempos(nome, pasta="-"):
    """Linha do tempo gravada, ou uma estimada para olhar o desenho antes da voz."""
    if pasta != "-":
        return json.loads((Path(pasta) / "timeline.json").read_text(encoding="utf8"))
    q, cs = 0, []
    for quadro, t in SHORTS[nome][1]:
        n = len(t) / 14.5
        fim = q + round((n + .55) * 60)
        cs.append(dict(capitulo=nome, quadro=quadro, legenda=t, quadro_inicio=q, quadro_fim=fim, inicio_s=q / 60, fim_s=fim / 60,
                       voz_inicio_s=q / 60 + .1, voz_fim_s=q / 60 + .1 + n))
        q = fim
    cs[-1].update(quadro_fim=q + 150, fim_s=(q + 150) / 60)
    return dict(fps=60, quadros=q + 150, cenas=cs)


def folha(nome, pasta, imagem, largura=300):
    """Um quadro perto do fim de cada fala, mais o encerramento."""
    import numpy as np
    from PIL import Image
    from herois_shorts_tela import DiretorShort
    tl = tempos(nome, pasta)
    dr = DiretorShort(tl, nome, CHAMADAS[nome], CURTIR[nome], int(largura), PT_DE)
    qs = [round(c["quadro_inicio"] * .2 + round(c["voz_fim_s"] * 60) * .8) for c in tl["cenas"]] + [tl["quadros"] - 20]
    fs = [dr.quadro(q).copy() for q in qs]
    while len(fs) % 6:
        fs.append(np.zeros_like(fs[0]))
    Image.fromarray(np.vstack([np.hstack(fs[i:i + 6]) for i in range(0, len(fs), 6)])).save(imagem)


def roteiros(arquivo=None):
    md = ["# 8 shorts dos gatos heróis: roteiros", "", "Falas marcadas com **novo** precisam ser gravadas. As outras já foram aprovadas no vídeo longo.",
          "A 🐾 marca a fala em que a patinha toca o coração do like. No fim de todos, a patinha aparece de novo com \"Inscreva-se no GatoDramaTV\".", ""]
    for n, (k, (titulo, falas)) in enumerate(SHORTS.items(), 1):
        for q, t in falas:
            assert q in {x for c in ROTEIRO for x, _ in c["falas"]}, q
            assert len(t) <= 62, t
        novas = sum(t not in APROVADAS for _, t in falas)
        print(f"{n} {k}: {len(falas)} falas, {novas} novas, cerca de {segundos(k):.0f} s")
        md += [f"## {n}. {longo_nome}" if (longo_nome := capitulo(k)["nome"]) else "", "", f"Título: {titulo}. Cerca de {segundos(k):.0f} segundos.", ""]
        md += [f"{i}. {t.replace('|', ' ')}" + ("" if t in APROVADAS else " **novo**") + (" 🐾 **patinha do like**" if i == CURTIR[k] + 1 else "") for i, (_, t) in enumerate(falas, 1)] + [""]
    if arquivo:
        open(arquivo, "w", encoding="utf8").write("\n".join(md))


TOMADAS = Path("motor/herois_shorts-tomadas.json" if IDIOMA == "pt" else "motor/herois_shorts_en-tomadas.json")


def preparar(nome):
    """Os passos de voz e som do vídeo longo, só com as falas deste short. As leituras aprovadas continuam fixas."""
    os.environ["LONGO"] = "herois" if IDIOMA == "pt" else "herois_en"
    import bebes
    cap = capitulo(nome)
    if not TOMADAS.exists():
        TOMADAS.write_text(bebes.TOMADAS.read_text(encoding="utf8") if IDIOMA == "pt" else "{}", encoding="utf8")
    bebes.TOMADAS, bebes.rot.CAPITULOS, bebes.rot.ID, bebes.rot.FIXAS = TOMADAS, [cap], f"heroi-{nome}", {}
    bebes.rot.cenas = lambda: longo.montar([cap], bebes.rot.DITAS, IDIOMA)
    arte = bebes.import_module("herois_arte")
    cs, ordem, onde = bebes.rot.cenas(), {}, {}
    for i, c in enumerate(cs):  # os miados e a pausa deles acompanham a fala, em qualquer posição do short
        ordem[c["quadro"]] = n = ordem.get(c["quadro"], -1) + 1
        antes = [t for k, t in next(x for x in ROTEIRO if x["id"] == nome)["falas"] if k == c["quadro"]]
        fala = PT_DE.get((nome, c["texto"][IDIOMA]), c["texto"][IDIOMA])
        if fala in antes:
            onde[c["quadro"], antes.index(fala)] = n
    arte.MIADOS[:] = [dict(m, fala=onde[m["quadro"], m["fala"]]) for m in arte.MIADOS if (m["quadro"], m["fala"]) in onde]
    respiro = {(q, onde[q, n]): v for (q, n), v in arte.RESPIRO.items() if (q, n) in onde}
    if nome == "faith":
        respiro["e_desce", 3] = 1.3  # tempo para a segunda descida
    arte.RESPIRO.clear()
    arte.RESPIRO.update(respiro)
    return bebes


def novas(nome):
    return [c["id"] for c in preparar(nome).rot.cenas() if c["texto"][IDIOMA] not in APROVADAS]


def gravar(nome, parte=0, partes=1):
    preparar(nome).completar(parte, partes, 30, 3, *novas(nome))


def escolher(nome):
    preparar(nome).escolha(3, *novas(nome))


def voz(nome, pasta, total=30):
    """Pausas curtas, no ritmo dos outros shorts, e tempo no fim para o convite com a patinha."""
    b = preparar(nome)
    longa = b.pausa
    b.pausa = lambda cs, i: 4.3 if i == len(cs) - 1 else .88 * longa(cs, i)
    b.voz(pasta, total)


def som(nome, pasta):
    preparar(nome).som(pasta)


def _parte(a):
    import subprocess
    from estudio.voz.audio import ffmpeg_exe
    from herois_shorts_tela import DiretorShort
    nome, pasta, n, ini, fim, largura = a
    alvo = Path(pasta) / "partes" / f"{n:03}.mp4"
    if alvo.exists():
        return n
    dr, tmp = DiretorShort(tempos(nome, pasta), nome, CHAMADAS[nome], CURTIR[nome], largura, PT_DE), alvo.with_suffix(".tmp.mp4")
    p = subprocess.Popen([ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{largura}x{largura * 16 // 9}", "-r", "60", "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-g", "120", str(tmp)], stdin=subprocess.PIPE)
    for q in range(ini, fim):
        p.stdin.write(dr.quadro(q).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"parte {n} falhou")
    tmp.replace(alvo)
    return n


def video(nome, pasta, processos=4, largura=1080):
    import subprocess
    from multiprocessing import Pool
    from estudio.voz.audio import ffmpeg_exe
    pasta = Path(pasta)
    if (pasta / "video.mp4").exists():
        raise SystemExit(f"{pasta} já tem vídeo")
    motores = [Path(__file__), Path(__file__).with_name("herois_shorts_tela.py")]
    for x in (pasta / "partes").glob("*.mp4"):  # pedaço feito antes da última mudança no desenho não serve mais
        if x.stat().st_mtime < max(m.stat().st_mtime for m in motores):
            x.unlink()
    (pasta / "partes").mkdir(exist_ok=True)
    total = tempos(nome, pasta)["quadros"]
    lista = [(nome, str(pasta), n, i, min(total, i + 300), int(largura)) for n, i in enumerate(range(0, total, 300))]
    with Pool(int(processos)) as p:
        for n in p.imap_unordered(_parte, lista):
            print("parte", n, "de", len(lista), flush=True)
    rol = pasta / "partes" / "lista.txt"
    rol.write_text("".join(f"file '{n:03}.mp4'\n" for n in range(len(lista))), encoding="utf8")
    subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-i", str(rol), "-i", str(pasta / "audio.m4a"), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-movflags", "+faststart", str(pasta / "video.mp4")], check=True)


def confere(nome, pasta, largura=1080):
    """Formato, duração, volume e atraso entre a voz isolada e o som do vídeo."""
    import av
    import numpy as np
    from estudio.voz.audio import ler_wav, medir_loudness
    pasta, tl = Path(pasta), tempos(nome, pasta)
    m = medir_loudness(str(pasta / "video.mp4"))
    with av.open(str(pasta / "video.mp4")) as arq:
        v, a = arq.streams.video[0], arq.streams.audio[0]
        dur = [float(s.duration * s.time_base) for s in (v, a)]
        forma, fps, sr = [v.codec_context.width, v.codec_context.height], float(v.average_rate), a.rate
        audio = np.concatenate([f.to_ndarray().mean(0) for f in arq.decode(a)])
    with av.open(str(pasta / "video.mp4")) as arq:
        quadros = sum(1 for _ in arq.decode(video=0))
    env = lambda y, r: np.sqrt(np.mean(np.asarray(y[:len(y) // (r // 100) * (r // 100)], float).reshape(-1, r // 100) ** 2, 1))
    fala, svr = ler_wav(str(pasta / "voz.wav"))
    x, y = env(fala, svr), env(audio, sr)
    n = min(len(x), len(y)) - 60
    p = x[30:n] - x[30:n].mean()
    atraso = 10 * max(range(-25, 26), key=lambda d: float(np.dot(p, y[30 + d:n + d])))
    cs = tl["cenas"]
    r = dict(formato=forma, fps=fps, quadros=quadros, esperado=tl["quadros"], duracao_video=dur[0], duracao_audio=dur[1], lufs=float(m["input_i"]), pico=float(m["input_tp"]), atraso_do_som_ms=atraso,
             maior_pausa_s=max(round(b["voz_inicio_s"] - a["voz_fim_s"], 2) for a, b in zip(cs, cs[1:])), problemas_de_voz=[c["id"] for c in cs for x in c["problemas"] if not ("silêncio de" in x and float(x.split()[2]) <= .72 and sum(c["legenda"].count(s) for s in ".:?!") > 1)])
    r["aprovado"] = forma == [int(largura), int(largura) * 16 // 9] and fps == 60 and quadros == tl["quadros"] and abs(dur[0] - dur[1]) < .05 and dur[0] <= 60 and r["pico"] <= -1 and -24 <= r["lufs"] <= -15 and abs(atraso) <= 30 and not r["problemas_de_voz"]
    (pasta / "controle.json").write_text(json.dumps(r, indent=1), encoding="utf8")
    print(json.dumps(r))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
