"""Envio privado com um YouTube simulado que segue o protocolo retomável. Nada usa a rede."""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from estudio import envio, youtube
from estudio.envio import Envios
from estudio.episodio import Episodio
from estudio.fila import Fila, resumo
from estudio.painel import aplicativo

LUA = json.loads((Path(__file__).parents[1] / "estudio/exemplos/lua.json").read_text(encoding="utf8"))
AGORA = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
SESSAO = "https://www.googleapis.com/upload/youtube/v3/videos?upload_id=x1"


class YouTube:
    def __init__(self):
        self.canal, self.videos, self.sessoes, self.falhas = youtube.IDS["pt"], {}, 0, []
        self.recebido, self.recurso, self.total, self.pronto = b"", None, 0, None
        self.vencida = self.esconder = False
        self.mudar = {}

    def __call__(self, r):
        url, q = str(r.url).split("?")[0], dict(r.url.params)
        if url == youtube.TOKEN:
            return httpx.Response(200, json={"access_token": "acesso"})
        assert r.headers["authorization"] == "Bearer acesso"
        if url.endswith("/channels"):
            return httpx.Response(200, json={"items": [
                {"id": self.canal, "contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]})
        if url.endswith("/playlistItems"):
            return httpx.Response(200, json={"items": [{"contentDetails": {"videoId": i}} for i in self.videos]})
        if url == envio.ENVIAR and r.method == "POST":
            self.sessoes += 1
            self.recurso, self.recebido, self.pronto = json.loads(r.content), b"", None
            self.total, self.vencida = int(r.headers["x-upload-content-length"]), False
            assert q == {"uploadType": "resumable", "part": "snippet,status"}
            return httpx.Response(200, headers={"location": SESSAO})
        if r.method == "PUT":
            return self.parte(r)
        assert r.method == "GET" and url.endswith("/videos")
        return httpx.Response(200, json={"items": [] if self.esconder else [
            self.videos[i] for i in q["id"].split(",") if i in self.videos]})

    def parte(self, r):
        falha = self.falhas.pop(0) if self.falhas and r.content else None
        if falha == "antes":
            raise httpx.ConnectError("caiu")
        if isinstance(falha, int):
            return httpx.Response(falha, json={"error": {"message": "recusado"}})
        if self.vencida:
            return httpx.Response(404)
        m = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", r.headers["content-range"])
        if m:
            assert int(m[1]) == len(self.recebido) and int(m[3]) == self.total
            self.recebido += r.content
        if len(self.recebido) == self.total and not self.pronto:
            self.pronto = f"video{len(self.videos):06d}"
            self.videos[self.pronto] = dict(
                id=self.pronto, snippet=dict(self.recurso["snippet"], channelId=self.canal, publishedAt="2026-12-24T12:00:00Z"),
                contentDetails={"duration": "PT20S"},
                status={"uploadStatus": "uploaded", **self.recurso["status"], **self.mudar})
        if falha == "depois":
            raise httpx.ReadTimeout("sem resposta")
        if self.pronto:
            return httpx.Response(201, json={"id": self.pronto})
        cab = {"range": f"bytes=0-{len(self.recebido) - 1}"} if self.recebido else {}
        return httpx.Response(308, headers=cab)


@pytest.fixture
def yt(tmp_path, monkeypatch):
    monkeypatch.setenv("ESTUDIO_CREDENCIAIS", str(tmp_path / "cred"))
    monkeypatch.setattr(envio, "PARTE", 1000)
    for lang in ("pt", "en"):
        youtube._gravar(tmp_path / f"cred/{lang}-cliente.json", {"installed": {"client_id": "x"}})
        youtube._gravar(tmp_path / f"cred/{lang}-envio-token.json", {"refresh_token": "r"})
    return YouTube()


@pytest.fixture
def fila(tmp_path):
    f = Fila(tmp_path / "dados")
    f.importar(Episodio.model_validate(LUA))
    aprov = {}
    for lang in ("pt", "en"):
        p = f.base / "lote1" / lang
        p.mkdir(parents=True)
        (p / "final.mp4").write_bytes(bytes(range(256)) * 10)
        (p / "legendas.srt").write_text("1")
        (p / "qc.json").write_text("{}")
        (p / "ficha.json").write_text(json.dumps(dict(
            titulo=LUA["titulo"][lang], fontes=["https://a.org/x"], motor="pocket-4.0.1-x-2n-" + (envio.ALBA if lang == "en" else "0" * 64))))
        aprov[lang] = dict(hash=resumo(p), em=0)
    with f.db() as db:
        db.execute("UPDATE fila SET lote='lote1',estado='aprovado',aprovacoes=?", (json.dumps(aprov),))
    return f


def envios(fila, yt, agora=AGORA):
    return Envios(fila, httpx.Client(transport=httpx.MockTransport(yt)), lambda: agora, lambda s: None)


ID = LUA["id"]


def test_envia_privado_agendado_e_confere(fila, yt):
    e = envios(fila, yt)
    r = e.preparar(ID, "pt", False, "2026-12-28 18:00")
    assert r["publicar"] == "28/12/2026 18:00 (Bahia)" and yt.sessoes == 0
    r = e.enviar(ID, "pt")
    assert r["estado"] == "enviado" and yt.recebido == (fila.base / "lote1/pt/final.mp4").read_bytes()
    assert yt.recurso["status"] == dict(
        privacyStatus="private", selfDeclaredMadeForKids=False, containsSyntheticMedia=False, publishAt="2026-12-28T21:00:00Z")
    assert yt.recurso["snippet"]["defaultLanguage"] == "pt-BR" and "https://a.org/x" in yt.recurso["snippet"]["description"]
    assert e.enviar(ID, "pt")["video"] == r["video"] and yt.sessoes == 1  # repetir não duplica
    with pytest.raises(ValueError, match="já tem um envio"):
        e.preparar(ID, "pt", False)
    with pytest.raises(ValueError, match="já está no YouTube"):
        e.cancelar(ID, "pt")
    vinculos = json.loads((fila.base / "youtube/vinculos.json").read_text())
    assert vinculos == {"pt": {r["video"]: ID}}


def test_sem_data_fica_so_privado_e_ingles_mostra_nova_york(fila, yt):
    yt.canal = youtube.IDS["en"]
    e = envios(fila, yt)
    assert "20/01/2027 16:00 em Nova York" in e.preparar(ID, "en", True, "2027-01-20 18:00", gravar=False)["publicar"]
    assert e.agenda() == []
    r = e.preparar(ID, "en", True)
    assert "Alba MacKenna" in r["descricao"] and r["publicar"] is None
    e.enviar(ID, "en")
    assert "publishAt" not in yt.recurso["status"] and yt.recurso["status"]["privacyStatus"] == "private"


@pytest.mark.parametrize("falhas", [["antes"], [None, "antes", 503], [None, None, "depois"], [401]])
def test_continua_de_onde_parou_sem_duplicar(fila, yt, falhas):
    yt.falhas = falhas
    e = envios(fila, yt)
    e.preparar(ID, "pt", False)
    e.enviar(ID, "pt")
    assert yt.sessoes == len(yt.videos) == 1
    assert yt.recebido == (fila.base / "lote1/pt/final.mp4").read_bytes()


def test_retoma_em_outro_processo(fila, yt):
    yt.falhas = [None] + ["antes"] * envio.TENTATIVAS
    e = envios(fila, yt)
    e.preparar(ID, "pt", False)
    with pytest.raises(ValueError, match="retomar"):
        e.enviar(ID, "pt")
    assert e.agenda()[0]["estado"] == "erro" and "upload_id" not in str(e.agenda())
    envios(fila, yt).enviar(ID, "pt")
    assert yt.sessoes == len(yt.videos) == 1


def test_resposta_perdida_e_sessao_vencida(fila, yt):
    e = envios(fila, yt)
    e.preparar(ID, "pt", False)
    yt.falhas = [None, None, "depois"]
    original = yt.parte

    def cair_depois(r):
        if yt.pronto:
            raise httpx.ConnectError("caiu")
        return original(r)

    yt.parte = cair_depois
    with pytest.raises(ValueError):
        e.enviar(ID, "pt")
    with pytest.raises(ValueError, match="pode ter chegado"):
        e.cancelar(ID, "pt")
    yt.parte, yt.vencida = original, True
    guardados, yt.videos = yt.videos, {}
    with pytest.raises(ValueError, match="Confira no Studio"):
        e.enviar(ID, "pt")
    yt.videos = guardados
    assert e.enviar(ID, "pt")["estado"] == "enviado" and yt.sessoes == 1


def test_nunca_conclui_com_horario_vencido(fila, yt):
    e = envios(fila, yt)
    for ruim in ("2026-12-24 09:30", "2020-01-01 10:00", "amanhã"):
        with pytest.raises(ValueError):
            e.preparar(ID, "pt", False, ruim)
    e.preparar(ID, "pt", False, "2026-12-24 12:00")
    yt.falhas = [None] + ["antes"] * envio.TENTATIVAS
    with pytest.raises(ValueError):
        e.enviar(ID, "pt")
    tarde = envios(fila, yt, AGORA + timedelta(hours=5))
    with pytest.raises(ValueError, match="agende de novo"):
        tarde.enviar(ID, "pt")
    assert not yt.videos
    tarde.cancelar(ID, "pt")
    assert tarde.agenda() == []


def test_recusa_canal_trocado_arquivo_mudado_e_titulo_repetido(fila, yt):
    e = envios(fila, yt)
    e.preparar(ID, "en", False)
    with pytest.raises(ValueError, match="não é do KittyDrama"):
        e.enviar(ID, "en")
    e.preparar(ID, "pt", False)
    yt.videos["velho000001"] = dict(
        id="velho000001", snippet=dict(title=LUA["titulo"]["pt"].upper(), publishedAt="2026-12-01T00:00:00Z"),
        contentDetails={}, status={"privacyStatus": "public"})
    with pytest.raises(ValueError, match="já tem um vídeo com este título"):
        e.enviar(ID, "pt")
    yt.videos.clear()
    (fila.base / "lote1/pt/final.mp4").write_bytes(b"outro")
    with pytest.raises(ValueError, match="mudou depois da aprovação"):
        e.enviar(ID, "pt")
    e.cancelar(ID, "pt")
    with pytest.raises(ValueError, match="não está aprovada"):
        e.preparar(ID, "pt", False)
    assert yt.sessoes == 0


def test_recusa_definitiva_recomeca_e_alerta_se_nao_for_privado(fila, yt):
    e = envios(fila, yt)
    e.preparar(ID, "pt", False)
    yt.falhas = [400]
    with pytest.raises(ValueError, match="400: recusado"):
        e.enviar(ID, "pt")
    yt.mudar = {"privacyStatus": "public"}
    with pytest.raises(ValueError, match="ATENÇÃO"):
        e.enviar(ID, "pt")
    assert e.agenda()[0]["estado"] == "conferir" and yt.sessoes == 2
    yt.videos[yt.pronto]["status"]["privacyStatus"] = "private"
    assert e.enviar(ID, "pt")["estado"] == "enviado" and yt.sessoes == 2


def test_um_envio_por_vez(fila, yt):
    a, b = envios(fila, yt), envios(fila, yt)
    a.preparar(ID, "pt", False)
    with a._exclusivo(), pytest.raises(ValueError, match="outro envio"):
        b.enviar(ID, "pt")


def test_painel_exige_confirmacao(fila, yt, monkeypatch):
    chamadas = []
    monkeypatch.setattr(Envios, "enviar", lambda self, i, lang: chamadas.append((i, lang)))
    c, cab = TestClient(aplicativo(fila), base_url="http://127.0.0.1"), {"X-Estudio": "local"}
    url, corpo = f"/fila/{ID}/pt/envio", dict(infantil=False, sintetico=False, descricao="x", confirmado=True)
    assert "https://a.org/x" in c.get(f"/fila/{ID}/pt/descricao").json()
    assert c.post(url, json=corpo).status_code == 403
    assert c.post(url, json={**corpo, "confirmado": False}, headers=cab).status_code == 422
    assert c.post(url, json={k: v for k, v in corpo.items() if k != "infantil"}, headers=cab).status_code == 422
    assert not chamadas and c.get("/agenda").json() == []
    assert c.post(url, json=corpo, headers=cab).json()["privacidade"] == "privado"
    assert chamadas == [(ID, "pt")]
    assert c.post(url, json=corpo, headers=cab).status_code == 409
    assert c.post(url + "/cancelar", json={}, headers=cab).json() is True


def test_terminal_so_envia_com_confirmar(fila, yt, monkeypatch, capsys):
    from estudio.__main__ import main

    monkeypatch.setenv("ESTUDIO_DADOS", str(fila.base))
    monkeypatch.setattr(sys, "argv", ["estudio", "youtube", "enviar", "pt", ID, "--infantil", "nao"])
    main()
    saida = capsys.readouterr().out
    assert "Nada foi enviado" in saida and "Privacidade: privado" in saida
    assert Envios(fila).agenda() == []


def test_login_de_envio_e_separado(fila, yt):
    leitura, enviar = youtube.Canal("pt", fila.base), youtube.Canal("pt", fila.base, envio=True)
    assert leitura.arq_token != enviar.arq_token
    assert not any("upload" in x for x in leitura.escopos)
    assert not any(x.endswith(("/youtube", "force-ssl")) for x in enviar.escopos)
