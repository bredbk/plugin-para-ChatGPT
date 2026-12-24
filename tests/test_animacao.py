import json
from pathlib import Path

import numpy as np
import pytest

from estudio.episodio import Episodio
from estudio.poses import piscar, pose
from estudio.producao import controle, produzir
from estudio.video import Diretor
from estudio.voz import gerar_voz
from estudio.voz.motores import SinteticoTTS
from estudio.voz.timeline import envelope_boca


@pytest.fixture
def lua():
    arquivo = Path(__file__).parents[1] / "estudio/exemplos/lua.json"
    return Episodio.model_validate_json(arquivo.read_text(encoding="utf8"))


def test_tempo_e_poses_da_previa(lua, tmp_path):
    def linha(fps):
        return gerar_voz(lua.voz(), "pt", SinteticoTTS(), tmp_path / str(fps), fps_video=fps)

    a, b = linha(30), linha(60)
    assert b["quadros"] == 2 * a["quadros"] == len(b["boca"])
    assert b["duracao_s"] == a["duracao_s"]
    for arquivo in ("voz.wav", "legendas.srt"):
        assert (tmp_path / "30" / arquivo).read_bytes() == (tmp_path / "60" / arquivo).read_bytes()
    for x, y in zip(a["cenas"], b["cenas"], strict=True):
        for campo in ("quadro_inicio", "quadro_fim"):
            assert y[campo] == 2 * x[campo]
    # Recorte do palco durante a corrida, sem a barra de progresso.
    previa, final = Diretor(lua, a, 360), Diretor(lua, b, 360)
    q = a["cenas"][1]["quadro_inicio"] + 21
    palco = previa.quadro(q).toarray()[230:417]
    assert np.array_equal(palco, final.quadro(2 * q).toarray()[230:417])
    assert not np.array_equal(palco, final.quadro(2 * q + 1).toarray()[230:417])


def test_envelope_mantem_tempo_de_soltura():
    sinal = np.repeat([1.0, 0.0, 0.0], 800)
    a = envelope_boca(sinal, 24000, 30, 3)
    b = envelope_boca(sinal, 24000, 60, 6)
    assert a == b[1::2]


def test_salto_tem_preparo_voo_e_pouso():
    def salto(p):
        return pose("pular", "feliz", p, p, 1.0)

    assert salto(0).altura == salto(1).altura == 0
    assert salto(0.13).compressao > 0
    assert salto(0.48).altura == pytest.approx(70)
    assert salto(0.48).recolher == pytest.approx(1)
    assert salto(0.81).compressao > 0
    assert salto(1).compressao == 0
    assert pose("pular", "feliz", 1, 1, 8).altura == 0


def test_expressao_e_descanso():
    assert piscar(0.5) == 0 and piscar(0.64) == 1 and piscar(0.8) == 0
    assert piscar(0.59) < piscar(0.69)
    triste, atento = [pose("parar", e, 1, 0.48, 2) for e in ("triste", "curioso")]
    assert triste.orelhas < atento.orelhas
    assert triste.inclinacao < atento.inclinacao
    assert pose("dormir", "curioso", 1, 0.48, 2).olhar == 0


@pytest.mark.parametrize("modo,fps", [("teste", 30), ("local", 60), ("pocket", 60)])
def test_exportacao_e_controle_por_canal(lua, tmp_path, monkeypatch, modo, fps):
    monkeypatch.setattr("estudio.producao.narrador", lambda *_: SinteticoTTS())
    monkeypatch.setattr("estudio.producao.conferir_voz", lambda *_: None)
    lua.cenas = lua.cenas[:1]
    fichas = produzir(lua, tmp_path, modo, largura=180)
    for idioma in ("pt", "en"):
        pasta = tmp_path / idioma
        tl = json.loads((pasta / "timeline.json").read_text(encoding="utf8"))
        qc = fichas[idioma]["qc"]
        assert qc["fps"] == tl["fps"] == fps
        assert qc["aprovado"], qc
        tl["fps"] = 60 if fps == 30 else 30
        assert not controle(pasta / "final.mp4", tl, qc["voz"])["aprovado"]
