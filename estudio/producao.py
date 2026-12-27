import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import av

from .episodio import CANAIS
from .efeitos import compor_efeitos
from .licencas import credito_da_voz
from .narracao import conferir_voz, narrador
from .publicacao import metadados, texto_para_colar
from .scarlett import DiretorScarlett
from .video import Diretor
from .voz import gerar_voz
from .voz.audio import FOLGA_PURO, META_LUFS, gravar_wav, medir_loudness


QUATRO_K = 2160, 2  # largura de saída e fator: pinta em 4320 e reduz, sem serrilhado


def controle(video, tl, qc):
    with av.open(str(video)) as arq:
        v, a = arq.streams.video[0], arq.streams.audio[0]
        duracoes = [float(s.duration * s.time_base) for s in (v, a)]
        quadros = v.frames
        fps = float(v.average_rate or 0)
        formato = [v.codec_context.width, v.codec_context.height]
    alvo = META_LUFS if "tratamento" in tl else -14.0
    dados = medir_loudness(str(video))
    lufs, pico = float(dados["input_i"]), float(dados["input_tp"])
    ok = (
        qc["aprovado"]
        and qc["maior_pausa_s"] <= 0.8
        and alvo - (FOLGA_PURO if tl.get("tratamento") == "puro" else 1) <= lufs <= alvo + 1
        and pico <= -1
        and fps == tl["fps"]
        and quadros == tl["quadros"]
        and max(*duracoes, tl["duracao_s"]) - min(*duracoes, tl["duracao_s"]) <= 1 / tl["fps"]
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
        volume=0.65 if ep.visual == "scarlett" else 1.0,  # música mais baixa, pedida pelo dono em 22/12/2026
        pratos=ep.visual != "scarlett",  # decisão do dono: nada que lembre chiado
        calmos=[[c["inicio_s"], c["fim_s"]] for c in tl["cenas"] if c["id"] in calmas],
    )


def _sha_audio(video):
    h = hashlib.sha256()
    with av.open(str(video)) as arq:
        for pacote in arq.demux(audio=0):
            h.update(bytes(pacote))
    return h.hexdigest()


def refazer_em_4k(ep, origem, dest):
    """Redesenha em 4K um vídeo pronto. O áudio é copiado sem recodificar e a origem não muda."""
    import imageio_ffmpeg

    if ep.visual != "scarlett":
        raise ValueError("O 4K só vale para o visual scarlett")
    if dest.exists() and any(dest.iterdir()):
        raise ValueError(f"A pasta {dest} já tem arquivos. Escolha outra com --pasta")
    tl = json.loads((origem / "timeline.json").read_text(encoding="utf8"))
    if [c["id"] for c in tl["cenas"]] != [c.id for c in ep.cenas]:
        raise ValueError("O roteiro não corresponde a esse vídeo: as cenas são diferentes")
    base, final = origem / "final.mp4", dest / "final.mp4"
    antes = _sha_audio(base)
    dest.mkdir(parents=True, exist_ok=True)
    for nome in ("timeline.json", "qc.json", "voz.wav", "legendas.srt", "trilha.json", "publicacao.txt"):
        if (origem / nome).exists():
            shutil.copy2(origem / nome, dest / nome)
    DiretorScarlett(ep, tl, *QUATRO_K).exportar(dest)
    mudo = dest / "silencioso.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-n", "-i", str(mudo), "-i", str(base),
                    "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
    if _sha_audio(final) != antes:
        raise ValueError("O áudio do vídeo em 4K saiu diferente do original")
    ficha = json.loads((origem / "ficha.json").read_text(encoding="utf8"))
    ficha["qc"] = controle(final, tl, json.loads((origem / "qc.json").read_text(encoding="utf8")))
    (dest / "ficha.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2), encoding="utf8")
    mudo.unlink()
    return ficha


def produzir(ep, pasta, modo="teste", largura=1080, cache=None, idiomas=None, fator=1):
    canais = {i: CANAIS[i] for i in idiomas or CANAIS}
    for idioma in canais:  # todos antes de renderizar qualquer um
        conferir_voz(modo, idioma)
    resultados = {}
    for idioma, canal in canais.items():
        dest = pasta / idioma
        dest.mkdir(parents=True, exist_ok=True)
        motor = narrador(modo, idioma)
        tl = gerar_voz(ep.voz(), idioma, motor, dest, cache / idioma if cache else None,
                       fps_video=30 if modo == "teste" else 60)
        del motor
        scarlett = ep.visual == "scarlett"
        diretor = DiretorScarlett(ep, tl, largura, fator) if scarlett else Diretor(ep, tl, largura)
        diretor.exportar(dest)
        (dest / "trilha.json").write_text(json.dumps(trilha(ep, tl)), encoding="utf8")
        mix = Path(__file__).resolve().parents[1] / "producao" / "mix_sync.py"
        video = dest / "final.mp4"
        extras = []
        if scarlett:
            gravar_wav(str(dest / "efeitos.wav"), compor_efeitos(ep, tl), 48000)
            extras = ["--efeitos", str(dest / "efeitos.wav")]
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
                *extras,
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
            publicacao=metadados(ep, idioma, credito_da_voz(tl["motor"])),
            convites=dict(curtir=ep.cena_do_like(), inscrever=ep.convites.inscrever),
            qc=qc,
        )
        (dest / "ficha.json").write_text(
            json.dumps(ficha, ensure_ascii=False, indent=2), encoding="utf8"
        )
        (dest / "publicacao.txt").write_text(texto_para_colar(ficha["publicacao"]), encoding="utf8")
        (dest / "silencioso.mp4").unlink()
        (dest / "efeitos.wav").unlink(missing_ok=True)
        resultados[idioma] = ficha
    return resultados
