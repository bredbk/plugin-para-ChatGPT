"""Regressões pedidas na revisão do PR 1: regravar, revisar, trilha, pronúncia e cruzamentos."""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from estudio.episodio import Episodio
from estudio.fila import Fila
from estudio.painel import aplicativo
from estudio.producao import semente_do_id
from estudio.trilha import compor, partitura
from estudio.voz import gerar_voz
from estudio.voz.audio import ffmpeg_exe, gravar_wav
from estudio.voz.motores import SinteticoTTS

RAIZ = Path(__file__).parents[1]
LUA = RAIZ / "estudio/exemplos/lua.json"
REAIS = ["https://example.org/a", "https://example.com/b"]


@pytest.fixture
def dados():
    return json.loads(LUA.read_text(encoding="utf8"))


@pytest.fixture
def motor(monkeypatch):
    """Produção com a voz de verdade do módulo (sintética e com cache), sem renderizar vídeo."""
    m = SinteticoTTS()

    def produzir(ep, pasta, modo, cache=None):
        rel = {}
        for i in ("pt", "en"):
            gerar_voz(ep.voz(), i, m, pasta / i, cache / i, log=lambda *_: None)
            for nome in ("final.mp4", "legendas.srt", "ficha.json", "qc.json"):
                (pasta / i / nome).write_bytes(b"x")
            rel[i] = {"qc": {"aprovado": True}}
        return rel

    monkeypatch.setattr("estudio.fila.produzir", produzir)
    return m


def test_regravar_ate_nova_previa(tmp_path, dados, motor):
    """F4: só a fala escolhida é sintetizada; a prévia antiga sai de cena e vai para o histórico."""
    f = Fila(tmp_path)
    f.importar(Episodio.model_validate(dados))
    with TestClient(aplicativo(f), base_url="http://localhost") as c:
        c.headers["X-Estudio"] = "local"
        c.post("/fila/lua/produzir?modo=teste")
        velho = c.get("/fila").json()[0]
        n = len(motor.chamadas)
        with f.db() as db:
            db.execute("""UPDATE fila SET aprovacoes='{"en": {"hash": "x"}}'""")
        r = c.post("/fila/lua/regravar?cena=fuga&lang=pt").json()
        assert r["tomada"] == 1
        item = c.get("/fila").json()[0]
        assert (item["estado"], item["fichas"], item["lote"], item["aprovados"]) == ("rascunho", {}, None, [])
        h = c.get("/fila/lua/historico").json()
        assert h[0]["lote"] == velho["lote"] and h[0]["motivo"] == "regravar fuga/pt"
        assert "en" in h[0]["aprovacoes"]
        c.post("/fila/lua/produzir?modo=teste")
        novo = c.get("/fila").json()[0]
        assert novo["estado"] == "revisao" and novo["lote"] != velho["lote"]
        assert [t for t, _ in motor.chamadas[n:]] == [dados["cenas"][0]["texto"]["pt"]]
        assert c.get(f"/fila/lua/{novo['lote']}/pt/final.mp4").status_code == 200



def test_regravar_pelo_terminal(tmp_path, dados, motor, monkeypatch, capsys):
    """F4: a sequência da revisão termina, pelo arquivo original e pelo ID."""
    from estudio.__main__ import main

    monkeypatch.setenv("ESTUDIO_DADOS", str(tmp_path / "dados"))
    monkeypatch.chdir(tmp_path)

    def cli(*args):
        monkeypatch.setattr(sys, "argv", ["estudio", *args])
        main()

    cli("importar", str(LUA))
    cli("regravar", "lua", "fuga", "pt")
    cli("produzir", str(LUA), "--modo", "teste")
    f = Fila()
    assert f.status("lua")["estado"] == "revisao"
    monkeypatch.setenv("ESTUDIO_MOTOR_EN", "kokoro")
    cli("regravar", "lua", "fuga", "en")
    assert "Kokoro" in capsys.readouterr().err
    n = len(motor.chamadas)
    cli("produzir", "lua", "--modo", "teste")
    assert len(motor.chamadas) == n + 1
    assert Episodio.model_validate_json(f.item("lua")["roteiro"]).cenas[0].tomada == {"pt": 1, "en": 1}
    # Conteúdo diferente continua protegido: só entra com o comando explícito.
    dados["titulo"]["pt"] = "Outro título"
    novo = tmp_path / "novo.json"
    novo.write_text(json.dumps(dados), encoding="utf8")
    with pytest.raises(SystemExit):
        cli("produzir", str(novo), "--modo", "teste")
    assert f.status("lua")["titulo"] != "Outro título"
    cli("revisar", str(novo))
    assert f.status("lua")["titulo"] == "Outro título"
    with pytest.raises(SystemExit):
        cli("produzir", "nao-existe")


def test_aviso_kokoro(monkeypatch):
    from estudio.narracao import aviso_tomada

    monkeypatch.setenv("ESTUDIO_MOTOR_EN", "kokoro")
    assert "ignora a semente" in aviso_tomada("en")
    monkeypatch.delenv("ESTUDIO_MOTOR_EN")  # o padrão, Pocket, respeita a semente
    assert aviso_tomada("en") is None


def test_revisar_fontes(tmp_path, dados, motor):
    """F6: cadastro sem fontes → duas fontes → fila em modo local, com histórico."""
    dados["genero"] = "real"
    f = Fila(tmp_path)
    f.importar(Episodio.model_validate(dados))
    f.regravar("lua", "fuga", "pt")
    with pytest.raises(ValueError, match="fontes"):
        f.enfileirar("lua", "local")
    dados["fontes"] = REAIS
    with TestClient(aplicativo(f), base_url="http://localhost") as c:
        c.headers["X-Estudio"] = "local"
        assert c.post("/fila/outro/revisar", json=dados).status_code == 409
        assert c.post("/fila/lua/revisar", json=dados).json() == {"mudou": True}
        assert c.post("/fila/lua/revisar", json=dados).json() == {"mudou": False}
        assert c.get("/fila/lua/roteiro").json()["fontes"] == REAIS
    ep = Episodio.model_validate_json(f.item("lua")["roteiro"])
    assert ep.cenas[0].tomada == {"pt": 1}  # a tomada pedida não se perde
    assert [h["motivo"] for h in f.historico("lua")] == ["revisar roteiro", "regravar fuga/pt"]
    assert f.historico("lua")[0]["roteiro"]["fontes"] == []
    f.enfileirar("lua", "local")
    with pytest.raises(ValueError, match="processamento"):
        f.revisar(Episodio.model_validate(dados))
    f.executar()
    lote = f.status("lua")["lote"]
    dados["titulo"]["pt"] = "Título novo"
    for lang in ("pt", "en"):
        f.aprovar("lua", lang, lote, True)
        with pytest.raises(ValueError, match="aprovado"):  # parcial e total
            f.revisar(Episodio.model_validate(dados))


def test_revisar_mantem_duplicatas(tmp_path, dados):
    f = Fila(tmp_path)
    f.importar(Episodio.model_validate(dados))
    outro = json.loads(json.dumps(dados))
    outro["id"] = "outro"
    outro["cenas"][0]["texto"]["pt"] = "Bia perdeu a bola na chuva."
    f.importar(Episodio.model_validate(outro))
    outro["cenas"][0]["texto"] = dados["cenas"][0]["texto"]
    with pytest.raises(ValueError, match="já tem este roteiro"):
        f.revisar(Episodio.model_validate(outro))
    assert f.historico("outro") == []  # nada fica pela metade
    with pytest.raises(ValueError, match="ausente"):
        f.revisar(Episodio.model_validate(dict(outro, id="nenhum")))


PARES = [("lua", "lua2"), ("winnie", "floquinho"), ("mia", "sam"), ("lua", "scarlett")]


def test_trilhas_diferentes_no_audio_mixado(tmp_path):
    """F1: mede o áudio que sai do mix_sync, com a mesma linha do tempo e só o ID mudando."""
    ff, D = ffmpeg_exe(), 12.6
    t = np.arange(int(D * 48000)) / 48000
    gravar_wav(str(tmp_path / "voz.wav"), .2 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * .4 * t) > 0), 48000)
    (tmp_path / "timeline.json").write_text(json.dumps(
        {"duracao_s": D, "cenas": [{"id": "a", "inicio_s": 0, "fim_s": D}]}))
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=s=64x64:r=30:d={D}",
                    str(tmp_path / "v.mp4")], check=True)

    def som(id, nome=None):
        saida = tmp_path / f"{nome or id}.mp4"
        trilha = tmp_path / f"{id}.json"
        trilha.write_text(json.dumps({"semente": semente_do_id(id), "humor": "heroico", "calmos": []}))
        subprocess.run([sys.executable, str(RAIZ / "producao/mix_sync.py"), "0", str(tmp_path / "v.mp4"),
                        str(tmp_path), str(saida), "--livre", "--instrumental", "--trilha", str(trilha)],
                       check=True, capture_output=True)
        return np.frombuffer(subprocess.run([ff, "-loglevel", "error", "-i", str(saida), "-ac", "1", "-f", "f32le",
                                             "-"], check=True, capture_output=True).stdout, "<f4")

    sons = {i: som(i) for i in sorted({i for p in PARES for i in p})}
    for a, b in PARES:
        assert abs(np.corrcoef(sons[a], sons[b])[0, 1]) < .3, (a, b)
    assert np.array_equal(sons["lua"], som("lua", "lua-de-novo"))


@pytest.mark.parametrize("humor", ["heroico", "divertido", "emocionante"])
def test_trilha_variada_e_estavel(humor):
    s = semente_do_id("lua")
    assert np.array_equal(compor(s, humor, 5), compor(s, humor, 5))
    # PT e EN: a partitura não depende da duração, e o andamento quase não muda.
    p = partitura(s, humor)
    for d in (11.9, 12.6, 58):
        assert abs(d / max(1, round(d / p["compasso_s"])) / p["compasso_s"] - 1) < .15
    x = np.array([compor(semente_do_id(f"gato{i}"), humor, 12.6, sr=8000) for i in range(30)])
    c = np.abs(np.corrcoef(x)[np.triu_indices(30, 1)])
    assert np.mean(c < .3) > .98


@pytest.mark.parametrize("lang,campo,a,b,ok", [
    ("pt", "dicionario_pronuncia", "bola", "bicicleta", False),
    ("pt", "dicionario_pronuncia", "Obninsk", "Óbninsk", True),
    ("en", "dicionario_pronuncia", "Obninsk", "Óbninsk", True),
    ("pt", "dicionario_pronuncia", "1957", "mil novecentos e cinquenta e sete", True),
    ("en", "dicionario_pronuncia", "1957", "nineteen fifty-seven", True),
    ("pt", "dicionario_pronuncia", "2", "duas", True),
    ("pt", "dicionario_pronuncia", "2", "três", False),
    ("en", "dicionario_pronuncia", "12", "twenty", False),
    ("pt", "dicionario_pronuncia", "Talkeetna", "Talquítna", False),
    ("pt", "nomes_foneticos", "Talkeetna", "Talquítna", True),
    ("pt", "nomes_foneticos", "bola", "bicicleta", False),
    ("pt", "nomes_foneticos", "Bola", "Bicicleta", False),
    ("pt", "nomes_foneticos", "Bia", "Bento", False),
])
def test_pronuncia_nao_muda_historia(dados, lang, campo, a, b, ok):
    """F2: só acento e número por extenso; som de nome próprio tem campo e aviso próprios."""
    dados[campo] = {lang: {a: b}}
    if not ok:
        with pytest.raises(ValidationError, match=campo):
            Episodio.model_validate(dados)
        return
    ep = Episodio.model_validate(dados)
    assert any(a in x for x in ep.avisos()) == (campo == "nomes_foneticos")


def test_numero_e_nome_chegam_na_fala(dados, tmp_path):
    dados["cenas"][0]["texto"] = {"pt": "Em 1957, Bia foi a Talkeetna.", "en": "In 1957, Bea flew to Talkeetna."}
    dados["dicionario_pronuncia"] = {"pt": {"1957": "mil novecentos e cinquenta e sete"},
                                     "en": {"1957": "nineteen fifty-seven"}}
    dados["nomes_foneticos"] = {"pt": {"Talkeetna": "Talquítna"}}
    v = Episodio.model_validate(dados).voz()
    falas = [gerar_voz(v, i, SinteticoTTS(), tmp_path / i, log=lambda *_: None)["cenas"][0] for i in ("pt", "en")]
    assert falas[0]["fala"] == "Em mil novecentos e cinquenta e sete, Bia foi a Talquítna."
    assert falas[1]["fala"] == "In nineteen fifty-seven, Bea flew to Talkeetna."
    assert falas[0]["legenda"] == "Em 1957, Bia foi a Talkeetna."


@pytest.mark.parametrize("mudar,avisa", [
    ({}, True),
    ({"acao": "abraçar"}, False),
    ({"plano": "fundo"}, False),
])
def test_cruzamento_no_meio(dados, mudar, avisa):
    a, b = dados["cenas"][0]["elenco"]
    a.update(de=.2, ate=.8)
    b.update(de=.8, ate=.2, **mudar)
    avisos = Episodio.model_validate(dados).avisos()
    assert [("cruzam" in x) for x in avisos] == ([True] if avisa else [])


@pytest.mark.parametrize("lang,a,b,ok", [
    ("pt", "Bia", "Bia não", False),
    ("en", "Bea", "Bea not", False),
    ("pt", "Bia", "Bia-não", False),
    ("pt", "Bia", "Bianão", False),
    ("pt", "Bia", "Bia'não", False),
    ("pt", "Bia", "Bia, não", False),
    ("pt", "Noa", "Não", False),
    ("en", "Nat", "Not", False),
    ("pt", "Downing Street", "Dáunin Strít", True),
    ("pt", "Downing Street", "Dáunin não Strít", False),
    ("pt", "Downing Street", "Dáunin Não", False),
    ("pt", "Downing Street", "Dáunin", False),
    ("pt", "Maria da Silva", "María da Sílva", True),
    ("pt", "Winnie da Silva", "Uíni da Silva", True),
    ("pt", "Winnie da Silva", "Uíni não Silva", False),
    ("en", "Jean-Luc", "Jan-Luk", True),
    ("pt", "O'Brien", "O'Bráien", True),
    ("pt", "Talkeetna", "Talquítna", True),
    ("pt", "Scarlett", "Escárlet", True),
])
def test_nome_fonetico_por_partes(dados, lang, a, b, ok):
    """F7: a pronúncia de um nome não inclui nem troca palavras."""
    dados["nomes_foneticos"] = {lang: {a: b}}
    if ok:
        Episodio.model_validate(dados)
    else:
        with pytest.raises(ValidationError, match=f"nomes_foneticos/{lang}: .*{a}"):
            Episodio.model_validate(dados)


@pytest.fixture
def base_antiga(tmp_path, dados):
    """F8: um registro que só a versão anterior aceitava, com tomada pedida, e um válido."""
    f = Fila(tmp_path)
    dados["cenas"][0]["texto"]["pt"] = "Bia chegou a Talkeetna."
    f.importar(Episodio.model_validate(dados))
    f.regravar("lua", "fuga", "pt")
    outro = json.loads(LUA.read_text(encoding="utf8"))
    outro["id"] = "outro"
    f.importar(Episodio.model_validate(outro))
    antigo = json.loads(f.item("lua")["roteiro"])
    antigo["dicionario_pronuncia"] = {"pt": {"Talkeetna": "Talquítna"}}
    with f.db() as db:
        db.execute("DELETE FROM historico")
        db.execute("UPDATE fila SET roteiro=? WHERE id='lua'", (json.dumps(antigo),))
    dados["nomes_foneticos"] = {"pt": {"Talkeetna": "Talquítna"}}
    return f


def test_roteiro_antigo_nao_trava_a_fila(base_antiga, dados, motor):
    f = base_antiga
    with TestClient(aplicativo(f), base_url="http://localhost") as c:
        c.headers["X-Estudio"] = "local"
        itens = {r["id"]: r for r in c.get("/fila").json()}
        assert "dicionario_pronuncia/pt" in itens["lua"]["incompativel"]
        assert itens["outro"]["incompativel"] is None
        for modo in ("teste", "local"):
            r = c.post(f"/fila/lua/produzir?modo={modo}")
            assert r.status_code == 409 and "revisão" in r.json()["detail"]
        assert c.post("/fila/outro/produzir?modo=teste").status_code == 200
        assert f.status("outro")["estado"] == "revisao"
        # Correção inválida ou duplicada não mexe em nada.
        salvo = f.item("lua")
        ruim = c.get("/fila/lua/roteiro").json()
        assert c.post("/fila/lua/revisar", json=ruim).status_code == 422
        repetido = json.loads(LUA.read_text(encoding="utf8"))
        assert c.post("/fila/lua/revisar", json=repetido).status_code == 409
        assert f.item("lua") == salvo and f.historico("lua") == []
        assert c.post("/fila/lua/revisar", json=dados).json() == {"mudou": True}
        assert c.post("/fila/lua/revisar", json=dados).json() == {"mudou": False}
        f = Fila(f.base)  # reinício
        assert f.status("lua")["incompativel"] is None
        assert f.roteiro("lua").cenas[0].tomada == {"pt": 1}
        h = f.historico("lua")
        assert len(h) == 1 and "dicionario_pronuncia" in h[0]["roteiro"]
        assert c.post("/fila/lua/produzir?modo=teste").status_code == 200
        assert f.status("lua")["estado"] == "revisao"


def test_roteiro_antigo_pelo_terminal(base_antiga, dados, tmp_path, monkeypatch, capsys):
    from estudio.__main__ import main

    monkeypatch.setenv("ESTUDIO_DADOS", str(base_antiga.base))

    def cli(*args):
        monkeypatch.setattr(sys, "argv", ["estudio", *args])
        main()
        return capsys.readouterr().out

    assert {r["id"] for r in json.loads(cli("status"))} == {"lua", "outro"}
    with pytest.raises(SystemExit):
        cli("produzir", "lua")
    salvo = json.loads(cli("roteiro", "lua"))
    salvo["nomes_foneticos"] = salvo.pop("dicionario_pronuncia")
    arq = tmp_path / "corrigido.json"
    arq.write_text(json.dumps(salvo), encoding="utf8")
    assert "Revisado" in cli("revisar", str(arq))
    assert "Sem mudanças" in cli("revisar", str(arq))


@pytest.mark.parametrize("estado", ["aprovado", "produzindo", "fila"])
def test_roteiro_antigo_continua_protegido(base_antiga, dados, estado):
    f = base_antiga
    with f.db() as db:
        db.execute("UPDATE fila SET estado=? WHERE id='lua'", (estado,))
    with pytest.raises(ValueError, match="aprovado ou em processamento"):
        f.revisar(Episodio.model_validate(dados))
    assert f.historico("lua") == [] and len(f.listar()) == 2


def test_roteiro_antigo_ja_na_fila_vira_erro(base_antiga):
    f = base_antiga
    with f.db() as db:
        db.execute("UPDATE fila SET estado='fila',modo='teste' WHERE id='lua'")
    f.executar()
    assert f.status("lua")["estado"] == "erro"  # e volta a ser editável
