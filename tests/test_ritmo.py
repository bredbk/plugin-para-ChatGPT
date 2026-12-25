"""Testes do contrato, do áudio final e da sincronia de cenas v2."""

import json
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from estudio.episodio import Episodio
from estudio.voz import gerar_voz
from estudio.voz.audio import ler_wav
from estudio.voz.motores import SinteticoTTS
from estudio.voz.ritmo import RitmoNarrativo

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture
def lua():
    dados = json.loads((RAIZ / "estudio/exemplos/lua.json").read_text(encoding="utf8"))
    # Só o ritmo da fala. O convite final é conferido em test_convites.py.
    return {**dados, "convites": {"inscrever": False}}


def gerar(lua, pasta, idioma="pt", motor=None, cache=None):
    return gerar_voz(
        Episodio.model_validate(lua).voz(),
        idioma,
        motor or SinteticoTTS(),
        pasta,
        cache,
    )


@pytest.mark.parametrize(
    "texto, tipo, segundos",
    [
        ("Foi quando", "continuacao", 0.10),
        ("Na rua,", "virgula", 0.15),
        ("Era um gato.", "ponto", 0.25),
        ("Uma bola!", "exclamacao", 0.30),
        ("“De quem?”", "interrogacao", 0.35),
        ("Até que...", "suspense", 0.50),
        ("Até que…", "suspense", 0.50),
    ],
)
def test_pontuacao(texto, tipo, segundos):
    assert RitmoNarrativo("pt", {}).pausa({"texto": {"pt": texto}}, False) == (
        tipo,
        segundos,
    )


def test_contexto_e_excecoes(lua, tmp_path):
    lua["narracao"] = {
        "pt": {"pausas": {"emocao": 0.54, "interrogacao": 0.41, "encerramento": 1.05}}
    }
    lua["cenas"][2]["pausa_apos"] = {"pt": 0.23, "en": "suspense"}
    pt = gerar(lua, tmp_path / "pt")
    en = gerar(lua, tmp_path / "en", "en")
    assert [c["tipo_pausa"] for c in pt["cenas"]] == [
        "emocao",
        "acao",
        "manual",
        "interrogacao",
        "encerramento",
    ]
    assert [c["pausa_alvo_s"] for c in pt["cenas"]] == [0.54, 0.18, 0.23, 0.41, 1.05]
    assert [c["pausa_alvo_s"] for c in en["cenas"]] == [0.65, 0.18, 0.50, 0.35, 0.8]
    assert pt["velocidade"] == 1.06
    assert (
        json.loads((tmp_path / "pt/qc.json").read_text(encoding="utf8"))[
            "maior_pausa_s"
        ]
        == 0.54
    )


@pytest.mark.parametrize("sr", [24000, 22050, 44117])
def test_mede_silencio_no_wav_sem_deriva(lua, tmp_path, sr):
    lua["cenas"][0]["pausa_apos"] = {"pt": 0.10}
    lua["cenas"][1]["pausa_apos"] = {"pt": 0.80}
    tl = gerar(lua, tmp_path, motor=SinteticoTTS(sr=sr))
    y, taxa = ler_wav(str(tmp_path / "voz.wav"))
    assert taxa == sr
    assert len(y) == tl["quadros"] * sr // 30
    assert len(tl["boca"]) == tl["quadros"]
    anterior = 0
    srt = (tmp_path / "legendas.srt").read_text(encoding="utf8")
    for i, c in enumerate(tl["cenas"]):
        inicio = c["quadro_inicio"] * sr // 30
        fim = c["quadro_fim"] * sr // 30
        trecho = np.abs(y[inicio:fim])
        audivel = np.flatnonzero(trecho > trecho.max() * 10 ** (-45 / 20)) + inicio
        esperado = tl["cenas"][i - 1]["pausa_alvo_s"] if i else 0.05
        assert (audivel[0] - anterior) / sr == pytest.approx(esperado, abs=0.002)
        assert c["voz_inicio_s"] == pytest.approx(audivel[0] / sr, abs=0.002)
        assert c["voz_fim_s"] == pytest.approx((audivel[-1] + 1) / sr, abs=0.002)
        assert c["inicio_s"] <= c["voz_inicio_s"] < c["voz_fim_s"] <= c["fim_s"]
        assert c["legenda"].replace("|", "\n") in srt
        anterior = audivel[-1] + 1
    assert (len(y) - anterior) / sr == pytest.approx(0.80, abs=1 / 30)


def test_pausas_nao_invalidam_cache(lua, tmp_path):
    m = SinteticoTTS()
    cache = tmp_path / "cache"
    gerar(lua, tmp_path / "a", motor=m, cache=cache)
    lua["cenas"][1]["pausa_apos"] = {"pt": "suspense"}
    tl = gerar(lua, tmp_path / "b", motor=m, cache=cache)
    assert len(m.chamadas) == len(lua["cenas"])
    assert tl["cenas"][1]["pausa_medida_s"] == 0.50


@pytest.mark.parametrize("idioma", ["pt", "en"])
def test_meta_inclui_pausas(lua, tmp_path, idioma):
    antes = gerar(lua, tmp_path / "base", idioma)
    lua["narracao"] = {idioma: {"ajustar_ppm": True}}
    m = SinteticoTTS()
    depois = gerar(lua, tmp_path / "novo", idioma, m)
    r = depois["ritmo"]
    assert abs(r["ppm_medido"] - 175) < abs(antes["ritmo"]["ppm_medido"] - 175)
    assert r["ppm_medido"] == round(r["palavras"] * 60 * 30 / depois["quadros"], 1)
    assert 0.9 <= depois["velocidade"] <= 1.12
    assert len(m.chamadas) == 2 * len(lua["cenas"])


def test_restaura_primeira_versao_quando_nao_cabe(lua, tmp_path):
    lua["narracao"] = {"pt": {"ajustar_ppm": True}}
    ep = Episodio.model_validate(lua).voz()
    ep["duracao_max_s"] = 11
    tl = gerar_voz(ep, "pt", SinteticoTTS(), tmp_path / "curta")
    original = gerar({**lua, "narracao": {}}, tmp_path / "base")
    assert tl["quadros"] == original["quadros"]
    assert (tmp_path / "curta/voz.wav").read_bytes() == (
        tmp_path / "base/voz.wav"
    ).read_bytes()


@pytest.mark.parametrize(
    "invalido",
    [
        {"palavras_por_minuto": 300},
        {"pausas": {"emocao": 0.9}},
        {"atraso_inicial": -1},
        {"pausas": {"ponto": float("nan")}},
        {"pausas": {"poto": 0.2}},
        {"ajustar_ppm": "sim"},
    ],
)
def test_limites(lua, invalido):
    lua["narracao"] = {"pt": invalido}
    with pytest.raises(ValidationError):
        Episodio.model_validate(lua)


def test_pausa_na_ultima_cena_e_idioma_invalido(lua):
    lua["cenas"][-1]["pausa_apos"] = {"pt": "acao"}
    with pytest.raises(ValidationError, match="encerramento"):
        Episodio.model_validate(lua)
    lua["cenas"][-1]["pausa_apos"] = {"es": 0.2}
    with pytest.raises(ValidationError):
        Episodio.model_validate(lua)


def test_esquema_publicado():
    assert Episodio.model_json_schema() == json.loads(
        (RAIZ / "estudio/episodio.schema.json").read_text(encoding="utf8")
    )
