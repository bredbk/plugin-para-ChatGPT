import hashlib
import json
import subprocess
import sys
from pathlib import Path

import av

from .episodio import CANAIS
from .narracao import conferir_voz, narrador
from .video import Diretor
from .voz import gerar_voz
from .voz.audio import medir_loudness


def controle(video, tl, qc):
    with av.open(str(video)) as arq:
        v, a = arq.streams.video[0], arq.streams.audio[0]
        duracoes = [float(s.duration * s.time_base) for s in (v, a)]
        quadros = v.frames
        fps = float(v.average_rate or 0)
        formato = [v.codec_context.width, v.codec_context.height]
    duracoes_qc = [*duracoes, tl["quadros"] / tl["fps"]]
    dados = medir_loudness(str(video))
    lufs, pico = float(dados["input_i"]), float(dados["input_tp"])
    ok = (
        qc["aprovado"]
        and qc["maior_pausa_s"] <= 0.8
        and abs(lufs + 14) <= 1
        and pico <= -1
        and quadros == tl["quadros"]
        and fps == tl["fps"]
        and max(duracoes_qc) - min(duracoes_qc) <= 1 / tl["fps"]
        and max(duracoes) <= 60.001
    )
    return dict(
        aprovado=ok,
        lufs=lufs,
        pico=pico,
        quadros=quadros,
        fps=fps,
        formato=formato,
        duracoes=duracoes,
        voz=qc,
    )


def semente_do_id(id):
    return int(hashlib.sha256(id.encode()).hexdigest()[:8], 16)


def trilha(ep, tl):
    """Música própria do episódio (falha F1): semente do id, humor do roteiro e
    trechos calmos nas cenas marcadas ``musica: calma`` (com as durações deste idioma)."""
    calmas = {c.id for c in ep.cenas if c.musica == "calma"}
    return dict(
        semente=semente_do_id(ep.id),
        humor=ep.trilha,
        calmos=[[c["inicio_s"], c["fim_s"]] for c in tl["cenas"] if c["id"] in calmas],
    )


def produzir(ep, pasta, modo="teste", largura=1080, cache=None):
    for idioma in CANAIS:  # os dois antes de renderizar qualquer um
        conferir_voz(modo, idioma)
    resultados = {}
    for idioma, canal in CANAIS.items():
        dest = pasta / idioma
        dest.mkdir(parents=True, exist_ok=True)
        motor = narrador(modo, idioma)
        tl = gerar_voz(
            ep.voz(), idioma, motor, dest, cache / idioma if cache else None,
            fps_video=30 if modo == "teste" else 60,
        )
        del motor
        Diretor(ep, tl, largura).exportar(dest)
        (dest / "trilha.json").write_text(json.dumps(trilha(ep, tl)), encoding="utf8")
        mix = Path(__file__).resolve().parents[1] / "producao" / "mix_sync.py"
        video = dest / "final.mp4"
        subprocess.run(
            [
                sys.executable,
                str(mix),
                "0" if idioma == "pt" else "1",
                str(dest / "silencioso.mp4"),
                str(dest),
                str(video),
                "--livre",
                "--trilha",
                str(dest / "trilha.json"),
            ],
            check=True,
        )
        qc = controle(
            video, tl, json.loads((dest / "qc.json").read_text(encoding="utf8"))
        )
        ficha = dict(
            canal=canal,
            titulo=getattr(ep.titulo, idioma),
            fontes=list(map(str, ep.fontes)),
            motor=tl["motor"],
            convites=dict(curtir=ep.cena_do_like(), inscrever=ep.convites.inscrever),
            qc=qc,
        )
        (dest / "ficha.json").write_text(
            json.dumps(ficha, ensure_ascii=False, indent=2), encoding="utf8"
        )
        (dest / "silencioso.mp4").unlink()
        resultados[idioma] = ficha
    return resultados
