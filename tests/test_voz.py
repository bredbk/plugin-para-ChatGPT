"""Testes do módulo de voz com o motor sintético (não precisa de modelos)."""
import copy
import json
from pathlib import Path

import numpy as np
import pytest

from estudio.voz.audio import avaliar_fala, ffmpeg_exe, ler_wav, medir_loudness, normalizar_duas_passagens, gravar_wav, tratar_fala
from estudio.voz.motores import SinteticoTTS
from estudio.voz.texto import validar_cena
from estudio.voz.timeline import ErroEpisodio, cena_no_quadro, fala_da_cena, gerar_voz, validar_episodio

_RAIZ = Path(__file__).resolve().parents[1]
MASHA = next(p for p in (_RAIZ / "estudio" / "exemplos" / "masha.json", _RAIZ / "episodios" / "masha.json") if p.exists())


def _ffmpeg():
    try:
        return ffmpeg_exe()
    except RuntimeError:
        return None


@pytest.fixture
def ep():
    e = json.loads(MASHA.read_text(encoding="utf-8"))
    e["idiomas"]["pt"]["motor"] = "sintetico"
    return e


def test_masha_valido(ep):
    assert validar_episodio(ep, "pt") == []


def test_detecta_fala_diferente_da_legenda():
    # Os dois desencontros do kit original (falas.txt x legenda do gatos.py)
    erros = validar_cena("c01", "Masha entrou numa caixa.|Já tinha alguém lá dentro.",
                         "Masha entrou numa caixa. E quem estava lá?", "pt")
    assert erros and "não diz o mesmo" in erros[0]
    erros = validar_cena("c06", "Em 10 de janeiro, foi a vez|de Masha cuidar de alguém.",
                         "Em dez de janeiro, foi a vez dela de cuidar de alguém.", "pt")
    assert erros
    # número por extenso e acento são permitidos
    assert validar_cena("c06", "Em 10 de janeiro, foi a vez|de Masha cuidar de alguém.",
                        "Em dez de janeiro, foi a vez de Masha cuidar de alguém.", "pt") == []


def test_fala_usa_dicionario_e_numeros(ep):
    dic = ep["dicionario_pronuncia"]["pt"]
    assert "Óbninsk" in fala_da_cena(ep["cenas"][3], "pt", dic)
    assert fala_da_cena(ep["cenas"][5], "pt", dic).startswith("Em dez de janeiro")
    assert "|" not in fala_da_cena(ep["cenas"][0], "pt", dic)


def test_legenda_longa_bloqueia(ep):
    ep["cenas"][0]["texto"]["pt"] = "Uma frase bem comprida que não cabe numa linha só de legenda"
    with pytest.raises(ErroEpisodio):
        gerar_voz(ep, "pt", SinteticoTTS(), "/nao/usado", log=lambda *_: None)


def test_timeline_presa_a_quadros(ep, tmp_path):
    t = gerar_voz(ep, "pt", SinteticoTTS(), tmp_path, log=lambda *_: None)
    fps, sr = t["fps"], t["taxa_amostragem"]
    assert t["duracao_s"] <= 60
    assert len(t["boca"]) == t["quadros"]
    voz, _ = ler_wav(str(tmp_path / "voz.wav"))
    assert len(voz) == t["quadros"] * sr // fps
    anterior = 0
    for c in t["cenas"]:
        assert c["quadro_inicio"] == anterior            # cenas encostadas, sem buraco
        assert c["voz_fim_s"] <= c["fim_s"]              # a fala nunca invade a cena seguinte
        assert c["voz_inicio_s"] >= c["inicio_s"]
        anterior = c["quadro_fim"]
    pausas = [b["voz_inicio_s"] - a["voz_fim_s"] for a, b in zip(t["cenas"], t["cenas"][1:])]
    assert max(pausas) < 0.8                              # nada dos 3,3 s fixos do kit antigo
    assert cena_no_quadro(t, 0) == (0, 0.0)
    assert cena_no_quadro(t, t["cenas"][2]["quadro_inicio"])[0] == 2
    srt = (tmp_path / "legendas.srt").read_text(encoding="utf-8")
    assert "Masha entrou numa caixa.\nJá tinha alguém lá dentro." in srt
    assert json.loads((tmp_path / "qc.json").read_text(encoding="utf-8"))["aprovado"]


def test_fala_longa_nao_e_cortada(ep, tmp_path):
    ep["cenas"] = ep["cenas"][:2]
    ep["cenas"][0]["texto"]["pt"] = "Masha entrou numa caixa de papelão|e encontrou alguém bem pequeno."
    motor = SinteticoTTS()
    t = gerar_voz(ep, "pt", motor, tmp_path, log=lambda *_: None)
    c = t["cenas"][0]
    assert c["voz_fim_s"] - c["voz_inicio_s"] > 3.085      # o kit antigo cortava aqui


def test_acelera_para_caber_e_avisa_quando_nao_da(ep, tmp_path):
    ep["duracao_max_s"] = 52
    t = gerar_voz(ep, "pt", SinteticoTTS(), tmp_path / "a", log=lambda *_: None)
    assert t["duracao_s"] <= 52 and t["velocidade"] > 1.04
    ep["duracao_max_s"] = 30
    with pytest.raises(ErroEpisodio, match="Encurte"):
        gerar_voz(ep, "pt", SinteticoTTS(), tmp_path / "b", log=lambda *_: None)


def test_regera_frase_com_estalo(ep, tmp_path):
    alvo = fala_da_cena(ep["cenas"][2], "pt", None)
    motor = SinteticoTTS(defeitos={"estalo": [alvo]})   # estalo só na 1ª síntese desse texto
    t = gerar_voz(ep, "pt", motor, tmp_path, log=lambda *_: None)
    c = t["cenas"][2]
    assert c["problemas"] == [] and c["tentativa"] == 2


def test_inserir_cena_nao_muda_as_outras(ep, tmp_path):
    """F3: a semente vem do id da cena, não da posição."""
    motor = SinteticoTTS()
    a = gerar_voz(ep, "pt", motor, tmp_path / "a", tmp_path / "cache", log=lambda *_: None)
    n = len(motor.chamadas)
    ep2 = copy.deepcopy(ep)
    ep2["cenas"].insert(0, {"id": "c00", "texto": {"pt": "Era inverno na Rússia."}})
    b = gerar_voz(ep2, "pt", motor, tmp_path / "b", tmp_path / "cache", log=lambda *_: None)
    assert len(motor.chamadas) == n + 1
    assert [c["semente"] for c in a["cenas"]] == [c["semente"] for c in b["cenas"][1:]]


def test_tomada_regrava_so_uma_fala(ep, tmp_path):
    """F4: mudar a tomada de uma cena gera só aquela fala de novo."""
    motor = SinteticoTTS()
    a = gerar_voz(ep, "pt", motor, tmp_path / "a", tmp_path / "cache", log=lambda *_: None)
    n = len(motor.chamadas)
    ep2 = copy.deepcopy(ep)
    ep2["cenas"][4]["tomada"] = {"pt": 1}
    b = gerar_voz(ep2, "pt", motor, tmp_path / "b", tmp_path / "cache", log=lambda *_: None)
    assert len(motor.chamadas) == n + 1
    assert b["cenas"][4]["semente"] != a["cenas"][4]["semente"] and b["cenas"][4]["tomada"] == 1


def test_qc_aponta_buraco_e_ritmo():
    m = SinteticoTTS(defeitos={"buraco": ["a b"], "acelerado": ["Uma frase normal de teste."]})
    texto = "Uma frase com um buraco no meio dela toda."
    m.defeitos["buraco"] = [texto]
    y, sr = m.sintetizar(texto, 1.0, 1)
    assert any("silêncio" in p for p in avaliar_fala(tratar_fala(y, sr), sr, texto, "pt").problemas)
    t2 = "Uma frase normal de teste."
    y, sr = m.sintetizar(t2, 1.0, 1)
    assert any("ritmo" in p for p in avaliar_fala(tratar_fala(y, sr), sr, t2, "pt").problemas)


def test_tratar_fala_sem_clique_nas_pontas():
    sr = 24000
    t = np.arange(sr) / sr
    y = np.concatenate([np.zeros(2400), 0.5 * np.sin(2 * np.pi * 220 * t), np.zeros(2400)])
    z = tratar_fala(y, sr)
    assert abs(z[0]) < 1e-6 and abs(z[-1]) < 1e-6
    assert np.max(np.abs(z)) <= 0.9
    assert avaliar_fala(z, sr, "a" * 12, "pt").problemas == []


def test_cache_evita_regerar(ep, tmp_path):
    motor = SinteticoTTS()
    gerar_voz(ep, "pt", motor, tmp_path / "1", tmp_path / "cache", log=lambda *_: None)
    n = len(motor.chamadas)
    ep2 = copy.deepcopy(ep)
    ep2["cenas"][4]["texto"]["pt"] = "Os moradores davam comida|e carinho à gata."
    gerar_voz(ep2, "pt", motor, tmp_path / "2", tmp_path / "cache", log=lambda *_: None)
    assert len(motor.chamadas) == n + 1                   # só a frase alterada foi gerada de novo


@pytest.mark.skipif(_ffmpeg() is None, reason="ffmpeg não instalado")
def test_loudnorm_duas_passagens(tmp_path):
    sr = 48000
    t = np.arange(sr * 8) / sr
    y = 0.05 * np.sin(2 * np.pi * 330 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t))
    gravar_wav(str(tmp_path / "in.wav"), y, sr)
    normalizar_duas_passagens(str(tmp_path / "in.wav"), str(tmp_path / "out.wav"), lufs=-14, ffmpeg=_ffmpeg())
    m = medir_loudness(str(tmp_path / "out.wav"), _ffmpeg())
    assert abs(float(m["input_i"]) + 14) < 1.0
    assert float(m["input_tp"]) <= -1.0
