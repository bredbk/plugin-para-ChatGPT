import asyncio
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from estudio.episodio import Episodio
from estudio.fila import Fila
from estudio.narracao import narrador
from estudio.painel import aplicativo


@pytest.fixture
def dados():
    return json.loads(
        (Path(__file__).parents[1] / "estudio/exemplos/lua.json").read_text(
            encoding="utf8"
        )
    )


@pytest.mark.parametrize(
    "problema",
    ["id", "ingles", "ator", "acao", "repetida", "executavel", "vazio", "tempo"],
)
def test_recusa(dados, problema):
    c = dados["cenas"][0]
    if problema == "id":
        dados["id"] = "../fora"
    if problema == "ingles":
        del c["texto"]["en"]
    if problema == "ator":
        c["elenco"][0]["ator"] = "fantasma"
    if problema == "acao":
        c["elenco"][0]["acao"] = "voar"
    if problema == "repetida":
        dados["cenas"].append(c)
    if problema == "executavel":
        dados["cmd"] = "externo"
    if problema == "vazio":
        dados["cenas"] = []
    if problema == "tempo":
        c["elenco"][0]["ate"] = 2
    with pytest.raises(ValidationError):
        Episodio.model_validate(dados)


def test_fila(tmp_path, dados, monkeypatch):
    f = Fila(tmp_path)
    ep = Episodio.model_validate(dados)
    f.importar(ep)
    with pytest.raises(ValueError):
        f.importar(ep.model_copy(update={"id": "novo"}))
    f.enfileirar("lua", "teste")
    with f.db() as db:
        db.execute("UPDATE fila SET estado='produzindo'")
    monkeypatch.setattr("estudio.fila.produzir", lambda *a, **kwargs: 1 / 0)
    Fila(tmp_path).executar()
    assert f.status("lua")["estado"] == "erro"
    f.enfileirar("lua", "local")
    assert f.status("lua")["estado"] == "fila"


def falso(ep, pasta, modo, cache):
    for i in ("pt", "en"):
        dest = pasta / i
        dest.mkdir(parents=True)
        for nome in ("final.mp4", "legendas.srt", "ficha.json", "qc.json"):
            (dest / nome).write_bytes(b"teste")
    return {i: {"qc": {"aprovado": True}} for i in ("pt", "en")}


@pytest.mark.parametrize(
    "modo,genero,fontes,ok",
    [
        ("teste", "real", 2, False),
        ("local", "ficcao", 2, False),
        ("local", "real", 1, False),
        ("local", "real", 2, True),
    ],
)
def test_aprovacao(tmp_path, dados, monkeypatch, modo, genero, fontes, ok):
    dados.update(
        genero=genero,
        fontes=["https://example.org/a", "https://example.com/b"][:fontes],
    )
    f = Fila(tmp_path)
    f.importar(Episodio.model_validate(dados))
    if modo != "teste" and genero == "real" and fontes < 2:
        with pytest.raises(ValueError):
            f.enfileirar("lua", modo)
        # Item enfileirado por versão anterior: a aprovação continua barrando.
        with f.db() as db:
            db.execute("UPDATE fila SET estado='fila',modo=? WHERE id='lua'", (modo,))
    else:
        f.enfileirar("lua", modo)
    monkeypatch.setattr("estudio.fila.produzir", falso)
    f.executar()
    lote = f.status("lua")["lote"]
    with pytest.raises(ValueError):
        f.aprovar("lua", "pt", "antigo", True)
    if not ok:
        with pytest.raises(ValueError):
            f.aprovar("lua", "pt", lote, True)
        return
    for i in ("pt", "en"):
        f.aprovar("lua", i, lote, True)
    assert f.status("lua")["estado"] == "aprovado"
    (tmp_path / lote / "pt/final.mp4").write_bytes(b"novo")
    r = f.status("lua")
    assert r["aprovados"] == ["en"] and r["estado"] == "revisao"
    with pytest.raises(ValueError):
        f.aprovar("lua", "pt", lote, True)


def test_painel(tmp_path, dados, monkeypatch):
    monkeypatch.setattr("estudio.fila.produzir", falso)
    with TestClient(aplicativo(Fila(tmp_path)), base_url="http://localhost") as client:
        assert client.get("/").status_code == 200
        assert client.post("/fila", json=dados).status_code == 403
        client.headers["X-Estudio"] = "local"
        assert client.post("/fila", json=dados).status_code == 200
        assert client.post("/fila", json=dados).status_code == 409
        assert client.post("/fila/lua/produzir?modo=teste").status_code == 200
        lote = client.get("/fila").json()[0]["lote"]
        assert client.get(f"/fila/lua/{lote}/pt/final.mp4").content == b"teste"


def test_perfil_ausente(tmp_path, monkeypatch):
    monkeypatch.setenv("ESTUDIO_MODELOS", str(tmp_path))
    with pytest.raises(ValueError, match="Perfil"):
        narrador("pocket", "pt")


def test_mcp_stdio(tmp_path, dados):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def check():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "estudio", "mcp"],
            env={
                "ESTUDIO_DADOS": str(tmp_path),
                "PYTHONPATH": os.environ.get("PYTHONPATH", ""),
            },
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as cli,
        ):
            await cli.initialize()
            assert {t.name for t in (await cli.list_tools()).tools} == {
                "validar",
                "catalogo",
                "pauta",
                "rascunho",
            }
            for nome in ("catalogo", "validar", "rascunho", "pauta"):
                res = await cli.call_tool(
                    nome, {"roteiro": dados} if nome in ("validar", "rascunho") else {}
                )
                assert not res.isError
            assert Fila(tmp_path).status("lua")["estado"] == "rascunho"

    asyncio.run(asyncio.wait_for(check(), timeout=35))


@pytest.mark.parametrize("n", [1, 3])
def test_render(tmp_path, dados, n):
    from estudio.producao import produzir

    dados["cenas"] = dados["cenas"][:n]
    rel = produzir(Episodio.model_validate(dados), tmp_path, largura=360)
    for i in ("pt", "en"):
        assert rel[i]["qc"]["aprovado"], rel[i]
        assert rel[i]["qc"]["formato"] == [360, 640]
        assert (tmp_path / i / "final.mp4").stat().st_size > 1000


def test_sem_tons_na_producao(monkeypatch):
    monkeypatch.setenv("ESTUDIO_MOTOR_PT", "teste")
    with pytest.raises(ValueError):
        narrador("local", "pt")


def test_perfis_separados(monkeypatch):
    monkeypatch.setenv("ESTUDIO_MOTOR_EN", "kokoro")
    monkeypatch.setenv("ESTUDIO_VOZ_EN", "af_sarah")
    monkeypatch.setattr("estudio.narracao.criar_motor", lambda cfg, lang, base: cfg)
    monkeypatch.setattr("estudio.narracao.conferir_voz", lambda modo, lang: None)
    assert narrador("local", "en") == {
        "motor": "kokoro",
        "voz": "af_sarah",
        "lang": "en-us",
    }


def test_pronuncia_no_contrato(dados):
    """F2: pronúncia por cena e dicionário entram no contrato e chegam à voz."""
    from estudio.voz.timeline import fala_da_cena

    dados["cenas"][0]["texto"]["pt"] = "Masha vivia em Obninsk."
    dados["dicionario_pronuncia"] = {"pt": {"Obninsk": "Óbninsk"}}
    dados["cenas"][1]["pronuncia"] = {"en": "Lúna heard a bark across the street."}
    v = Episodio.model_validate(dados).voz()
    assert fala_da_cena(v["cenas"][0], "pt", v["dicionario_pronuncia"]["pt"]) == "Masha vivia em Óbninsk."
    assert fala_da_cena(v["cenas"][1], "en", None) == "Lúna heard a bark across the street."
    dados["cenas"][1]["pronuncia"] = {"en": "Bea looked everywhere."}
    with pytest.raises(ValidationError):  # pronúncia não pode trocar o que a legenda diz
        Episodio.model_validate(dados)
    del dados["cenas"][1]["pronuncia"]
    dados["dicionario_pronuncia"] = {"es": {"a": "b"}}
    with pytest.raises(ValidationError):
        Episodio.model_validate(dados)


def test_narracao_e_trilha(dados):
    """F4 e F1: ajuste de voz por canal e trilha própria do episódio."""
    from estudio.producao import trilha

    dados["narracao"] = {"en": {"velocidade": 1.1, "semente": 9}}
    dados["cenas"][2]["musica"] = "calma"
    ep = Episodio.model_validate(dados)
    assert ep.voz()["idiomas"] == {"pt": {}, "en": {"velocidade": 1.1, "semente": 9}}
    tl = {"cenas": [{"id": c.id, "inicio_s": i * 2.0, "fim_s": i * 2.0 + 2} for i, c in enumerate(ep.cenas)]}
    t = trilha(ep, tl)
    assert t["calmos"] == [[4.0, 6.0]] and t["humor"] == "heroico"
    dados["id"] = "outro"
    assert trilha(Episodio.model_validate(dados), tl)["semente"] != t["semente"]
    dados["narracao"] = {"pt": {"velocidade": 2}}
    with pytest.raises(ValidationError):
        Episodio.model_validate(dados)


def test_regravar(tmp_path, dados):
    """F4: outra tomada de uma cena, só fora de produção/aprovação."""
    fila = Fila(tmp_path)
    fila.importar(Episodio.model_validate(dados))
    cena = dados["cenas"][1]["id"]
    assert fila.regravar("lua", cena, "pt") == 1
    assert fila.regravar("lua", cena, "pt") == 2
    ep = Episodio.model_validate_json(fila.item("lua")["roteiro"])
    assert ep.cenas[1].tomada == {"pt": 2}
    with pytest.raises(ValueError):
        fila.regravar("lua", "nao_existe", "pt")
    fila.enfileirar("lua", "teste")
    with pytest.raises(ValueError):
        fila.regravar("lua", cena, "pt")


def test_fila_nao_para_com_trava_ocupada(tmp_path, dados, monkeypatch):
    """F5: item enfileirado enquanto o produtor termina é produzido pelo mesmo produtor."""
    import estudio.fila as modulo

    feitos = []

    def falso(ep, pasta, modo, cache=None):
        feitos.append(ep.id)
        raise RuntimeError("sem render no teste")

    monkeypatch.setattr(modulo, "produzir", falso)
    editor = Fila(tmp_path)
    editor.importar(Episodio.model_validate(dados))
    produtor = Fila(tmp_path)
    original, resposta = produtor.proximo, []

    def proximo():
        r = original()
        if not r and not resposta:
            editor.enfileirar("lua", "teste")
            resposta.append(editor.executar())
        return r

    produtor.proximo = proximo
    assert produtor.executar() is True
    assert resposta == [False] and feitos == ["lua"]
    assert editor.status("lua")["estado"] == "erro"


def test_avisos_cedo(tmp_path, dados):
    """F6: fontes e sobreposição aparecem no cadastro; voz real exige fontes."""
    assert Episodio.model_validate(dados).avisos() == []
    dados["genero"] = "real"
    dados["fontes"] = ["https://www.a.com/1", "https://a.com/2"]
    a, b = dados["cenas"][0]["elenco"][:2]
    b["de"], b["ate"] = a["de"], a["ate"]
    ep = Episodio.model_validate(dados)
    assert len(ep.avisos()) == 2
    fila = Fila(tmp_path)
    fila.importar(ep)
    assert len(fila.status("lua")["avisos"]) == 2
    for modo in ("local", "pocket"):
        with pytest.raises(ValueError, match="fontes"):
            fila.enfileirar("lua", modo)
    fila.enfileirar("lua", "teste")
    a["acao"] = "abraçar"
    dados["fontes"][1] = "https://b.com/2"
    assert Episodio.model_validate(dados).avisos() == []
