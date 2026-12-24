"""Patinha de like e convite de inscrição."""
import json
from pathlib import Path

import numpy as np
import pytest
import skia as sk
from pydantic import ValidationError

from estudio.convites import cor_da_pata
from estudio.episodio import ENCERRAMENTO_S, Episodio
from estudio.video import Diretor, arrumar_legenda
from estudio.voz import gerar_voz
from estudio.voz.motores import SinteticoTTS

LUA = json.loads((Path(__file__).parents[1] / "estudio/exemplos/lua.json").read_text(encoding="utf8"))


def episodio(**convites):
    return Episodio.model_validate({**LUA, "convites": convites})


def linha_do_tempo(ep, pasta, idioma="pt"):
    return gerar_voz(ep.voz(), idioma, SinteticoTTS(), pasta, log=lambda *_: None)


def pixels(diretor, q):
    return diretor.quadro(q).toarray(colorType=sk.kRGBA_8888_ColorType).astype(int)


def test_cena_do_like():
    ep = Episodio.model_validate(LUA)
    ids = [c.id for c in ep.cenas]
    assert ep.cena_do_like() in ids[1:-1]
    assert episodio(cena=ids[1]).cena_do_like() == ids[1]
    assert episodio(curtir=False).cena_do_like() is None
    curto = json.loads(json.dumps(LUA))
    curto["cenas"] = curto["cenas"][:2]
    assert Episodio.model_validate(curto).cena_do_like() is None
    with pytest.raises(ValidationError, match="não existe"):
        episodio(cena="fantasma")


def test_like_evita_cena_triste():
    dados = json.loads(json.dumps(LUA))
    for c in dados["cenas"]:
        c["musica"] = "normal"
        for m in c["elenco"]:
            m["emocao"] = "feliz"
    antes = Episodio.model_validate(dados).cena_do_like()
    next(c for c in dados["cenas"] if c["id"] == antes)["elenco"][0]["emocao"] = "triste"
    assert Episodio.model_validate(dados).cena_do_like() != antes


def test_encerramento_conta_no_tempo(tmp_path):
    com = linha_do_tempo(episodio(), tmp_path / "a")
    sem = linha_do_tempo(episodio(inscrever=False), tmp_path / "b")
    assert com["quadros"] - sem["quadros"] == round(ENCERRAMENTO_S * com["fps"])
    assert com["quadro_encerramento"] == sem["quadros"] == com["cenas"][-1]["quadro_fim"]
    assert len(com["boca"]) == com["quadros"]
    assert (tmp_path / "a/legendas.srt").read_bytes() == (tmp_path / "b/legendas.srt").read_bytes()


def test_limite_inclui_o_convite(tmp_path):
    ep = episodio()
    voz = ep.voz()
    voz["duracao_max_s"] = linha_do_tempo(episodio(inscrever=False), tmp_path / "a")["duracao_s"] + 2.2
    t = gerar_voz(voz, "pt", SinteticoTTS(), tmp_path / "b", log=lambda *_: None)
    assert t["velocidade"] > 1 and t["duracao_s"] <= voz["duracao_max_s"]


@pytest.mark.parametrize("idioma", ["pt", "en"])
def test_patinha_so_aparece_na_hora_e_fora_dos_personagens(tmp_path, idioma):
    ep, sem = episodio(), episodio(curtir=False)
    tl = linha_do_tempo(ep, tmp_path, idioma)
    a, b = Diretor(ep, tl, 360), Diretor(sem, tl, 360)
    muda = {}
    for q in range(tl["quadros"]):
        ativo = a.no_like(q) is not None
        if ativo or q % 15 == 0:
            dif = np.abs(pixels(a, q) - pixels(b, q)).sum(2) > 30
            assert ativo or not dif.any()
            if ativo:
                muda[q] = np.argwhere(dif)
    yx = np.concatenate([v for v in muda.values() if len(v)])
    assert yx[:, 0].max() < 428 and yx[:, 1].max() < 341  # fora da legenda e do corte lateral do app
    patas = yx[yx[:, 1] < 290]
    assert patas[:, 0].min() > 365  # a pata não sobe para corpo e rosto
    ultimo = pixels(a, tl["quadros"] - 1)
    assert np.abs(ultimo - pixels(b, tl["quadros"] - 1)).max() == 0


def test_convite_acompanha_60_fps_e_nao_muda_o_ritmo(tmp_path):
    """Com ajuste de ritmo, inclusive quando a segunda síntese é descartada."""
    for limite in (60, None):
        t = {}
        for nome, inscrever in (("com", True), ("sem", False)):
            ep = Episodio.model_validate(
                {**LUA, "convites": {"inscrever": inscrever}, "narracao": {"pt": {"ajustar_ppm": True}}}
            )
            voz = ep.voz()
            if limite is None:
                voz["duracao_max_s"] = t0 + voz.get("encerramento_s", 0)
            t[nome] = gerar_voz(voz, "pt", SinteticoTTS(), tmp_path / f"{nome}{limite}", log=lambda *_: None, fps_video=60)
        com, sem = t["com"], t["sem"]
        assert com["ritmo"] == sem["ritmo"] and com["velocidade"] == sem["velocidade"]
        assert com["quadro_encerramento"] == com["cenas"][-1]["quadro_fim"] == sem["quadros"]
        assert com["quadros"] - sem["quadros"] == round(ENCERRAMENTO_S * 60)
        base = Episodio.model_validate({**LUA, "convites": {"inscrever": False}})
        t0 = gerar_voz(base.voz(), "pt", SinteticoTTS(), tmp_path / "base", log=lambda *_: None)["duracao_s"]


def test_like_dura_o_mesmo_a_60_fps(tmp_path):
    ep, tempos = episodio(), []
    for fps in (30, 60):
        tl = gerar_voz(ep.voz(), "pt", SinteticoTTS(), tmp_path / str(fps), log=lambda *_: None, fps_video=fps)
        d = Diretor(ep, tl, 180)
        ativos = [q for q in range(tl["quadros"]) if d.no_like(q) is not None]
        tempos.append((ativos[0] / fps, len(ativos) / fps))
    assert tempos[0] == pytest.approx(tempos[1], abs=1 / 30)


def test_cor_da_pata():
    ep = Episodio.model_validate(LUA)
    assert cor_da_pata(ep) == ep.personagens["lua"].cor


def test_legenda_grande_e_sem_barra_de_progresso(tmp_path):
    ep = episodio(curtir=False)
    d = Diretor(ep, linha_do_tempo(ep, tmp_path), 360)
    for texto in (["Lá dentro, um cachorrinho", "tremia de frio."], ["Ninguém entendeu nada!"]):
        linhas, corpo = arrumar_legenda(d.d, texto)
        assert " ".join(linhas) == " ".join(texto)
        assert len(linhas) <= 3 and corpo >= 21
    assert len(arrumar_legenda(d.d, ["Ninguém entendeu nada!"])[0]) == 2
    c = d.tl["cenas"][-1]  # mesma legenda no começo e no fim da cena
    a, b = pixels(d, c["quadro_inicio"]), pixels(d, c["quadro_fim"] - 1)
    assert np.array_equal(a[440:], b[440:])
    assert np.ptp(a[440:545, 70:290].sum(2)) > 300
