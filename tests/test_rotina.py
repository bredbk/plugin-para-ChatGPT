"""Rotina diária, pendências e resultados no painel, com o YouTube simulado."""
import json
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from test_envio import ID, LUA, YouTube, envios, fila, yt  # noqa: F401
from test_youtube import Google, canal, google  # noqa: F401

from estudio import rotina, youtube
from estudio.episodio import Episodio
from estudio.fila import Fila
from estudio.painel import aplicativo

AGORA = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)


def textos(f, tipo=None, agora=AGORA):
    return [t["texto"] for t in rotina.tarefas(f, agora) if tipo in (None, t["tipo"])]


def cliente(g):
    return httpx.Client(transport=httpx.MockTransport(g))


def test_rotina_coleta_so_os_conectados_e_nao_repete(google, tmp_path):  # noqa: F811
    c = canal(google, tmp_path)
    f = Fila(tmp_path / "dados")
    assert rotina.executar(f, cliente(google)) == ["GatoDrama: métricas atualizadas", "KittyDrama: não conectado"]
    assert all(m == "GET" or u == youtube.TOKEN for m, u, _ in google.pedidos)
    n = len(google.pedidos)
    assert "já atualizadas" in rotina.executar(f, cliente(google), so_velhas=True)[0] and len(google.pedidos) == n
    velha = c.coleta()
    youtube._gravar(c.arq_coleta, {**velha, "em": time.time() - 86400})
    assert "métricas atualizadas" in rotina.executar(f, cliente(google), so_velhas=True)[0]


def test_falha_de_um_canal_vira_pendencia_e_nao_trava_o_outro(google, tmp_path):  # noqa: F811
    for lang in ("pt", "en"):
        canal(google, tmp_path, lang)
    google.canal = youtube.IDS["en"]
    f = Fila(tmp_path / "dados")
    feito = rotina.executar(f, cliente(google))
    assert "não é do GatoDrama" in feito[0] and feito[1] == "KittyDrama: métricas atualizadas"
    assert any("GatoDrama: a última coleta falhou" in t for t in textos(f, "urgente"))
    assert not any("KittyDrama" in t for t in textos(f, "urgente"))


def test_rotina_nunca_envia_e_confere_o_que_ficou_pendente(fila, yt):  # noqa: F811
    e = envios(fila, yt)
    e.preparar(ID, "pt", False)
    rotina.executar(fila, cliente(yt))
    assert yt.sessoes == 0 and e.agenda()[0]["estado"] == "preparado"
    yt.esconder = True
    with pytest.raises(ValueError):
        e.enviar(ID, "pt")
    assert any("o envio de lua parou" in t for t in textos(fila, "urgente"))
    yt.esconder = False
    assert f"GatoDrama: {ID} conferido" in rotina.executar(fila, cliente(yt))
    assert yt.sessoes == 1 and e.agenda()[0]["estado"] == "enviado"


def test_pendencias_da_semana(fila, yt):  # noqa: F811
    assert "GatoDrama: aprovado e ainda não enviado: lua." in textos(fila, "fazer")
    roteiro = {**LUA, "genero": "real"}
    with fila.db() as db:
        db.execute("UPDATE fila SET roteiro=?", (json.dumps(roteiro),))
    semana = next(t for t in textos(fila, "planejar") if "GatoDrama: 7 dos" in t)
    assert "25/12" in semana and "31/12" in semana and "preparo: 1" in semana and "faltam 6 roteiro" in semana
    e = envios(fila, yt)
    e.preparar(ID, "pt", False, "2026-12-28 23:30")  # 29/12 em UTC, 28/12 na Bahia
    e.enviar(ID, "pt")
    semana = next(t for t in textos(fila, "planejar") if "GatoDrama: 6 dos" in t)
    assert "28/12" not in semana and "29/12" in semana
    assert not any(t.startswith("GatoDrama: aprovado") for t in textos(fila))


def test_avisa_agendado_que_nao_publicou_e_le_agenda_do_studio(fila, yt):  # noqa: F811
    e = envios(fila, yt)
    e.preparar(ID, "pt", False, "2026-12-26 18:00")
    v = e.enviar(ID, "pt")["video"]
    depois = datetime(2026, 12, 27, 12, tzinfo=timezone.utc)
    video = dict(titulo="x", publicado="2026-12-24T12:00:00Z", duracao_s=20, privacidade="private", agendado=None)
    outro = dict(video, titulo="y", agendado="2026-12-29T21:00:00Z")
    arq = fila.base / "youtube/pt.json"
    youtube._gravar(arq, dict(em=depois.timestamp(), videos={v: video, "studio00001": outro}))
    assert any("devia estar público" in t for t in textos(fila, "urgente", depois))
    assert "29/12" not in next(t for t in textos(fila, agora=depois) if "GatoDrama: 6 dos" in t)
    youtube._gravar(arq, dict(em=depois.timestamp(), videos={v: dict(video, privacidade="public")}))
    assert not textos(fila, "urgente", depois)


def test_painel_mostra_um_canal_por_vez(google, tmp_path):  # noqa: F811
    f = Fila(tmp_path / "dados")
    f.importar(Episodio.model_validate(LUA))
    canal(google, tmp_path).coletar()
    c = TestClient(aplicativo(f), base_url="http://127.0.0.1")
    r = c.get("/canais/pt").json()
    assert r["coleta"]["dias"][0]["day"] == "2026-12-20" and len(r["coleta"]["totais"]) == 8
    aaa = next(v for v in r["coleta"]["videos"] if v["id"][0] == "a")
    assert aaa["episodio"] == ID and len(aaa["retencao"]) == 100 and aaa["aos_3s"] == "0,93"
    assert "KittyDrama" not in json.dumps(r, ensure_ascii=False)
    assert c.get("/canais/en").json() == dict(canal="KittyDrama", conectado=False, coleta=None)
    assert "Pedido para a IA" in c.get("/canais/pt/relatorio").json()
    assert c.post("/canais/en/coletar", json={}).status_code == 403
    r = c.post("/canais/en/coletar", json={}, headers={"X-Estudio": "local"})
    assert r.status_code == 409 and "não conectado" in r.json()["detail"]
    assert "Atualizar métricas" in c.get("/resultados.js").text and c.get("/hoje").status_code == 200


def test_tarefa_do_windows(tmp_path, monkeypatch):
    monkeypatch.setenv("ESTUDIO_CREDENCIAIS", str(tmp_path / "cred & cia"))
    f, chamadas = Fila(tmp_path / "meus dados"), []

    def rodar(cmd, **k):
        if "/XML" in cmd:
            raiz = ET.fromstring(open(cmd[cmd.index("/XML") + 1], "rb").read())
            chamadas.append({e.tag.split("}")[1]: e.text for e in raiz.iter()})
        else:
            chamadas.append(cmd)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    rotina.automatizar(f, "08:15", rodar=rodar, windows=True)
    x = chamadas[0]
    assert x["StartBoundary"].endswith("T08:15:00") and x["StartWhenAvailable"] == "true"
    assert x["Command"] and "youtube rotina" in x["Arguments"]
    assert f'"{f.base}"' in x["Arguments"] and "cred & cia" in x["Arguments"]
    rotina.automatizar(f, desligar=True, rodar=rodar, windows=True)
    assert "/Delete" in chamadas[1]
    with pytest.raises(ValueError, match="Agendador"):
        rotina.automatizar(f, rodar=lambda *a, **k: SimpleNamespace(returncode=1, stdout="", stderr="x"), windows=True)
    with pytest.raises(ValueError, match="09:10"):
        rotina.automatizar(f, "25:00", windows=True)
    with pytest.raises(ValueError, match="Só no Windows"):
        rotina.automatizar(f, windows=False)


def test_terminal_rotina_e_hoje(tmp_path, monkeypatch, capsys):
    from estudio.__main__ import main

    dados = tmp_path / "outra"
    monkeypatch.setenv("ESTUDIO_CREDENCIAIS", "x")
    monkeypatch.setattr(sys, "argv", ["estudio", "youtube", "rotina", "--dados", str(dados), "--credenciais", str(tmp_path / "c")])
    main()
    assert "GatoDrama: não conectado" in capsys.readouterr().out and (dados / "fila.sqlite").exists()
    monkeypatch.setenv("ESTUDIO_DADOS", str(dados))
    monkeypatch.setattr(sys, "argv", ["estudio", "youtube", "hoje"])
    main()
    assert "[planejar] GatoDrama: conecte" in capsys.readouterr().out
