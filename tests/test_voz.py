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


def test_reamostrar_nao_cria_agudos():
    """Passar de 24 para 48 kHz não pode somar som acima de 12 kHz: soava como chiado na voz."""
    from estudio.voz.audio import reamostrar

    sr = 24000
    t = np.arange(sr) / sr
    y = 0.4 * np.sin(2 * np.pi * 300 * t) + 0.1 * np.sin(2 * np.pi * 9500 * t) * np.hanning(sr)
    z = reamostrar(y, sr, 48000)
    e = np.abs(np.fft.rfft(z * np.hanning(len(z)))) ** 2
    hz = np.fft.rfftfreq(len(z), 1 / 48000)
    assert len(z) == 2 * len(y) and np.abs(z[::2] - y)[100:-100].max() < 1e-3
    assert e[hz > 12500].sum() < 1e-7 * e.sum()
    assert np.array_equal(reamostrar(y, sr, sr), y.astype(np.float32))


def test_fim_da_fala_nao_e_abaixado():
    """A última sílaba sai com o volume que o narrador deu; só a cauda, já quase muda, se apaga."""
    sr = 24000
    t = np.arange(sr) / sr
    natural = np.exp(-np.maximum(0, t - 0.6) * 14)  # a voz vai sumindo aos poucos
    y = np.concatenate([np.zeros(2400), 0.6 * np.sin(2 * np.pi * 140 * t) * natural, np.zeros(2400)])
    z = tratar_fala(y, sr)
    razao = np.abs(z).max() / np.abs(y - y.mean()).max()
    ini = np.nonzero(z)[0][0]
    fala = z[ini + 480:ini + 480 + int(0.8 * sr)]
    orig = (y - y.mean())[2400 + 480:2400 + 480 + len(fala)] * razao
    atraso = min(range(-40, 41), key=lambda d: np.abs(fala[100:-100] - np.roll(orig, d)[100:-100]).sum())
    assert np.abs(fala[100:-100] - np.roll(orig, atraso)[100:-100]).max() < 0.02


def test_nivelar_levanta_o_fim_sem_tranco():
    from estudio.voz.audio import espalhar_picos, nivelar

    sr = 24000
    t = np.arange(2 * sr) / sr
    y = 0.4 * np.sin(2 * np.pi * 150 * t) * np.where(t < 1.4, 1, 0.3)
    z = nivelar(y, sr)
    rms = lambda s: np.sqrt(np.mean(s ** 2))  # noqa: E731
    antes, agora = (20 * np.log10(rms(s[int(1.7 * sr):]) / rms(s[sr // 2:sr])) for s in (y, z))
    assert 2 < agora - antes < 8
    assert len(z) == len(y) and abs(rms(espalhar_picos(y, sr)) / rms(y) - 1) < 0.01


def test_limitador_nao_segue_a_vibracao_da_voz():
    from estudio.voz.audio import limitar

    sr = 48000
    t = np.arange(sr) / sr
    y = np.sin(2 * np.pi * 100 * t) ** 9 * 1.6  # picos estreitos a cada ciclo, como na voz grave
    z = limitar(y, sr, 0.7)
    ganho = z[np.abs(y) > 1.0] / y[np.abs(y) > 1.0]
    assert np.abs(z).max() <= 0.7 + 1e-6
    assert np.ptp(ganho[len(ganho) // 4:-len(ganho) // 4]) < 0.01


class Variavel(SinteticoTTS):
    """A duração muda com a semente, como no Pocket TTS."""
    varia_ritmo = True

    def __init__(self):
        super().__init__()
        self.variacao, self.ajustes = "", []

    def configurar(self, temperatura=None, passos=None):
        self.ajustes.append((temperatura, passos))
        self.variacao = "" if temperatura is None and passos is None else f"t{temperatura}-p{passos}"

    def sintetizar(self, texto, velocidade, semente):
        self.lps = 13 + semente % 8
        return super().sintetizar(texto, velocidade, semente)


def test_ritmo_escolhe_a_tomada_sem_esticar(ep, tmp_path, monkeypatch):
    ep["visual"] = "scarlett"
    from estudio.voz import timeline

    monkeypatch.setattr(timeline, "mudar_ritmo", lambda *a: pytest.fail("não pode esticar a voz"))
    ep["cenas"] = ep["cenas"][:4]
    medias = {}
    for ritmo in ("lento", "rapido"):
        ep["idiomas"]["pt"].update(ritmo=ritmo, candidatas=12, velocidade=1.0, tratamento="puro")
        t = gerar_voz(ep, "pt", Variavel(), tmp_path / ritmo, log=lambda *_: None)
        medias[ritmo] = np.mean([c["letras_por_s"] for c in t["cenas"]])
        assert t["tratamento"] == "puro"
    assert abs(medias["lento"] / timeline.RITMOS["lento"] - 1) < 0.06
    assert medias["rapido"] > medias["lento"] + 2


def test_ritmo_e_pausa_por_cena(ep, tmp_path):
    ep["visual"] = "scarlett"
    ep["cenas"] = ep["cenas"][:3]
    ep["cenas"][0]["pausa_s"] = 0.7
    ep["cenas"][1]["ritmo"] = 19.0
    ep["idiomas"]["pt"].update(velocidade=1.0, candidatas=12)
    t = gerar_voz(ep, "pt", Variavel(), tmp_path, log=lambda *_: None)
    a, b = t["cenas"][:2]
    assert abs(a["fim_s"] - a["voz_fim_s"] - 0.7) < 0.03
    assert abs(b["letras_por_s"] - 19) < 1.2


def test_controles_do_modelo_entram_no_cache(ep, tmp_path):
    ep["visual"] = "scarlett"
    ep["cenas"] = ep["cenas"][:2]
    ep["idiomas"]["pt"]["velocidade"] = 1.0
    motor = Variavel()
    gerar_voz(ep, "pt", motor, tmp_path / "a", tmp_path / "c", log=lambda *_: None)
    n = len(motor.chamadas)
    gerar_voz(ep, "pt", motor, tmp_path / "b", tmp_path / "c", log=lambda *_: None)
    assert len(motor.chamadas) == n
    ep["idiomas"]["pt"].update(temperatura=0.5, passos=4)
    gerar_voz(ep, "pt", motor, tmp_path / "d", tmp_path / "c", log=lambda *_: None)
    assert len(motor.chamadas) > n and motor.ajustes[-1] == (0.5, 4)


def test_voz_pura_so_recebe_ganho_fixo(ep, tmp_path, monkeypatch):
    ep["visual"] = "scarlett"
    from estudio.voz import timeline
    from estudio.voz.audio import ganho_fixo

    for nome in ("nivelar", "espalhar_picos", "mudar_ritmo"):
        monkeypatch.setattr(timeline, nome, lambda *a, n=nome: pytest.fail(f"{n} não entra na voz pura"))
    ep["cenas"] = ep["cenas"][:1]
    ep["idiomas"]["pt"].update(velocidade=1.0, tratamento="puro")
    gerar_voz(ep, "pt", SinteticoTTS(), tmp_path, log=lambda *_: None)
    voz, _ = ler_wav(str(tmp_path / "voz.wav"))
    ganho_fixo(str(tmp_path / "voz.wav"), str(tmp_path / "s.wav"), -16, -1.5, 24000, ["-c:a", "pcm_s16le"])
    m, (z, _) = medir_loudness(str(tmp_path / "s.wav")), ler_wav(str(tmp_path / "s.wav"))
    g = (z @ voz) / (voz @ voz)
    assert np.abs(z - g * voz).max() < 2e-3  # um ganho só, do começo ao fim
    assert float(m["input_tp"]) <= -1.4 and float(m["input_i"]) <= -15.8


def test_comparar_ritmo(tmp_path):
    from estudio.voz.comparar import comparar

    linhas = []
    r = comparar(Variavel(), "A bola da Bia sumiu na chuva.", "pt", tmp_path, 5, escrever=linhas.append)
    assert [x[0] for x in r] == sorted(x[0] for x in r) and all(x[2].is_file() for x in r)
    assert any("Variação" in s for s in linhas)


def test_ritmo_livre_fica_com_a_primeira_leitura_boa(ep, tmp_path):
    ep["visual"] = "scarlett"
    ep["cenas"] = ep["cenas"][:3]
    ep["idiomas"]["pt"].update(ritmo="natural", velocidade=1.0)
    ep["cenas"][1]["ritmo"] = "livre"
    motor = Variavel()
    t = gerar_voz(ep, "pt", motor, tmp_path, log=lambda *_: None)
    assert t["cenas"][1]["tentativa"] == 1
    assert len(motor.chamadas) > 3  # nas outras, várias leituras


def test_leitura_aprovada_nao_muda_a_legenda(ep, tmp_path):
    ep["visual"] = "scarlett"
    from estudio.narracao import leitura

    assert leitura("Bueiro, bueiros e um bueiro.", "pt") == "Bu-êro, bu-êros e um bu-êro."
    assert leitura(leitura("um bueiro", "pt"), "pt") == "um bu-êro" and leitura("bueiro", "en") == "bueiro"

    class Leitor(SinteticoTTS):
        troca = staticmethod(lambda texto: texto)

        def leitura(self, texto):
            return self.troca(texto)

    ep["cenas"], ep["cenas"][0]["texto"]["pt"] = ep["cenas"][:1], "Ele caiu num bueiro."
    ep["cenas"][0].pop("pronuncia", None)
    motor = Leitor()
    gerar_voz(ep, "pt", motor, tmp_path / "a", tmp_path / "c", log=lambda *_: None)
    motor.troca = lambda texto: leitura(texto, "pt")
    t = gerar_voz(ep, "pt", motor, tmp_path / "b", tmp_path / "c", log=lambda *_: None)
    assert motor.chamadas[-1][0] == "Ele caiu num bu-êro."  # som novo não reaproveita a gravação antiga
    assert t["cenas"][0]["legenda"] == "Ele caiu num bueiro."
    assert "bu-êro" not in (tmp_path / "b" / "legendas.srt").read_text(encoding="utf8")


def test_scarlett_tomada_fixa_independe_da_busca_de_ritmo(ep, tmp_path):
    from estudio.voz.timeline import semente_da_cena

    ep["visual"] = "scarlett"
    ep["cenas"] = ep["cenas"][:2]
    ep["idiomas"]["pt"].update(ritmo="natural", velocidade=1.0, tratamento="puro", semente=43)
    for c, n in zip(ep["cenas"], [3, 1]):
        c["tomada"] = {"pt": n}
    motor = Variavel()
    tl = gerar_voz(ep, "pt", motor, tmp_path)
    assert len(motor.chamadas) == 2
    for c, n in zip(tl["cenas"], [3, 1]):
        assert c["tomada"] == n
        assert c["semente"] == semente_da_cena(43, c["id"], n)
