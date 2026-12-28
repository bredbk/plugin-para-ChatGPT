"""Leitura do YouTube com um servidor simulado. Nenhum teste usa a rede."""
import base64
import hashlib
import json
import os
import sys
import threading
import time
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from estudio import youtube
from estudio.episodio import Episodio
from estudio.fila import Fila

LUA = json.loads((Path(__file__).parents[1] / "estudio/exemplos/lua.json").read_text(encoding="utf8"))
CLIENTE = {"installed": {"client_id": "id-de-teste", "client_secret": "segredo-de-teste"}}


class Google:
    """Imita só as respostas que o módulo usa."""

    def __init__(self):
        self.canal, self.revogado, self.pedidos = youtube.IDS["pt"], False, []
        self.escopos = " ".join(youtube.ESCOPOS)

    def __call__(self, r):
        url, q = str(r.url).split("?")[0], dict(r.url.params)
        self.pedidos.append((r.method, url, q))
        if url == youtube.TOKEN:
            self.corpo = {k: v[0] for k, v in parse_qs(r.content.decode()).items()}
            if self.revogado:
                return httpx.Response(400, json={"error": "invalid_grant"})
            return httpx.Response(200, json=dict(access_token="acesso", refresh_token="renova", scope=self.escopos))
        if url == youtube.REVOGAR:
            return httpx.Response(200, json={})
        assert r.method == "GET" and r.headers["authorization"] == "Bearer acesso"
        if url.endswith("/channels"):
            return httpx.Response(200, json={"items": [
                {"id": self.canal, "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}}}]})
        if url.endswith("/playlistItems"):
            pagina = q.get("pageToken")
            ids = ["bbbbbbbbbbb", "ccccccccccc"] if pagina else ["aaaaaaaaaaa"]
            return httpx.Response(200, json={
                "items": [{"contentDetails": {"videoId": i}} for i in ids],
                **({} if pagina else {"nextPageToken": "p2"})})
        if url.endswith("/videos"):
            titulos = {"aaaaaaaaaaa": LUA["titulo"]["pt"].upper(), "bbbbbbbbbbb": "Título | com\nquebra", "ccccccccccc": "Rascunho"}
            return httpx.Response(200, json={"items": [dict(
                id=i, snippet=dict(title=titulos[i], publishedAt="2026-12-10T12:00:00Z"),
                contentDetails=dict(duration="PT20S"),
                status=dict(privacyStatus="private" if i[0] == "c" else "public")) for i in q["id"].split(",")]})
        if url == youtube.ANALISES:
            nomes = [n for n in (q.get("dimensions"), *q["metrics"].split(",")) if n]
            if q.get("dimensions") == "elapsedVideoTimeRatio":
                linhas = [[k / 100, 1 - k / 200, 9 if k == 40 else 1] for k in range(1, 101)]
            elif q.get("dimensions") == "video":
                linhas = [["bbbbbbbbbbb"] + [900] * (len(nomes) - 1), ["aaaaaaaaaaa"] + [1234] * (len(nomes) - 1)]
            elif q.get("dimensions") == "day":
                linhas = [["2026-12-20"] + [5] * (len(nomes) - 1)]
            elif q.get("dimensions"):
                linhas = [["SHORTS", 80, 100]]
            else:
                linhas = [[7] * len(nomes)]
            return httpx.Response(200, json={"columnHeaders": [{"name": n} for n in nomes], "rows": linhas})
        raise AssertionError(url)


@pytest.fixture
def google(tmp_path, monkeypatch):
    monkeypatch.setenv("ESTUDIO_CREDENCIAIS", str(tmp_path / "cred"))
    return Google()


def canal(google, tmp_path, lang="pt", conectado=True):
    c = youtube.Canal(lang, tmp_path / "dados", httpx.Client(transport=httpx.MockTransport(google)))
    if conectado:
        youtube._gravar(c.arq_cliente, CLIENTE)
        youtube._gravar(c.arq_token, {"refresh_token": "renova"})
    return c


def navegador(vistos, estado=None):
    def abrir(url):
        q = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
        vistos.update(q)

        def voltar():
            httpx.get(q["redirect_uri"], params={"code": "invasor", "state": "errado"}, trust_env=False)
            httpx.get(q["redirect_uri"], params={"code": "codigo", "state": estado or q["state"]}, trust_env=False)

        threading.Thread(target=voltar, daemon=True).start()

    return abrir


def test_login_so_leitura_com_pkce(google, tmp_path):
    arq, vistos = tmp_path / "cliente.json", {}
    arq.write_text(json.dumps(CLIENTE))
    c = canal(google, tmp_path, conectado=False)
    c.conectar(arq, navegador(vistos))
    assert all(e.endswith(".readonly") for e in vistos["scope"].split())
    esperado = base64.urlsafe_b64encode(hashlib.sha256(google.corpo["code_verifier"].encode()).digest())
    assert vistos["code_challenge"] == esperado.rstrip(b"=").decode()
    assert google.corpo["code"] == "codigo"  # a volta com estado errado foi ignorada
    assert json.loads(c.arq_token.read_text()) == {"refresh_token": "renova"}
    if os.name == "posix":
        assert c.arq_token.stat().st_mode & 0o77 == 0


def test_login_recusa_canal_trocado_permissao_parcial_e_demora(google, tmp_path):
    arq = tmp_path / "cliente.json"
    arq.write_text(json.dumps(CLIENTE))
    c = canal(google, tmp_path, "en", conectado=False)
    with pytest.raises(ValueError, match="não é do KittyDrama"):
        c.conectar(arq, navegador({}))
    google.escopos = youtube.ESCOPOS[0]
    with pytest.raises(ValueError, match="todas as permissões"):
        c.conectar(arq, navegador({}))
    with pytest.raises(ValueError, match="a tempo"):
        c.conectar(arq, navegador({}, "errado"), limite_s=1)
    arq.write_text(json.dumps({"web": {}}))
    with pytest.raises(ValueError, match="Desktop"):
        c.conectar(arq, navegador({}))
    assert not c.arq_token.exists()


def test_coleta_so_le_o_canal_certo(google, tmp_path):
    c = canal(google, tmp_path)
    r = c.coletar(28, hoje=date(2026, 12, 24))
    assert (r["inicio"], r["fim"]) == ("2026-11-26", "2026-12-23")
    assert set(r["videos"]) == {"aaaaaaaaaaa", "bbbbbbbbbbb", "ccccccccccc"}
    analises = [q for _, u, q in google.pedidos if u == youtube.ANALISES]
    assert {q["ids"] for q in analises} == {f"channel=={youtube.IDS['pt']}"}
    assert ("2026-10-29", "2026-11-25") in {(q["startDate"], q["endDate"]) for q in analises}
    assert {q["filters"] for q in analises if "filters" in q} == {"video==aaaaaaaaaaa", "video==bbbbbbbbbbb"}
    google.canal = youtube.IDS["en"]
    with pytest.raises(ValueError, match="não é do GatoDrama"):
        canal(google, tmp_path).coletar()


def test_coleta_segue_quando_so_o_ponto_de_saida_falha(google, tmp_path, monkeypatch):
    c, original, quebradas = canal(google, tmp_path), youtube.Canal._pedir, ["stoppedWatching"]

    def pedir(self, metodo, url, **k):
        if any(q in k.get("params", {}).get("metrics", "") for q in quebradas):
            raise youtube.ErroYouTube("YouTube respondeu 500: An internal error has occurred.")
        return original(self, metodo, url, **k)

    monkeypatch.setattr(youtube.Canal, "_pedir", pedir)
    curva = c.coletar(28, hoje=date(2026, 12, 24))["videos"]["aaaaaaaaaaa"]["retencao"]
    assert len(curva) == 100 and "stoppedWatching" not in curva[0]
    assert youtube._maior_saida({"retencao": curva, "duracao_s": 20}) == "–"
    quebradas.append("audienceWatchRatio")
    with pytest.raises(ValueError, match="500"):
        c.coletar(28, hoje=date(2026, 12, 24))


def test_relatorio_mostra_retencao_nos_convites(google, tmp_path):
    fila = Fila(tmp_path / "dados")
    ep = Episodio.model_validate(LUA)
    fila.importar(ep)
    pasta = fila.base / "lote1/pt"
    pasta.mkdir(parents=True)
    (pasta / "ficha.json").write_text(json.dumps({"convites": {"curtir": "x", "inscrever": True}}))
    (pasta / "timeline.json").write_text(json.dumps(
        {"fps": 60, "quadro_encerramento": 1080, "cenas": [{"id": "x", "quadro_inicio": 582}]}))
    with fila.db() as db:
        db.execute("UPDATE fila SET lote='lote1' WHERE id=?", (ep.id,))
    c = canal(google, tmp_path)
    c.coletar()
    texto = youtube.relatorio(c, fila)
    linha = next(x for x in texto.splitlines() if x.endswith(f"| {ep.id} |"))
    # 20 s: 3 s = 0,15; like em 10 s = 0,50; convite final em 18 s = 0,90; mais saídas em 0,40
    assert linha.split("|")[2:6] == [" 0,93 ", " 0,75 ", " 0,55 ", " 8,0 s "]
    assert "1.234" in texto and "Título / com quebra" in texto and "Rascunho" not in texto
    assert "KittyDrama" not in texto
    youtube.vincular(fila, "pt", ep.id, "bbbbbbbbbbb")
    assert youtube.relatorio(c, fila).count(f"| {ep.id} |") == 2
    with pytest.raises(ValueError, match="ausente"):
        youtube.vincular(fila, "pt", "nao-existe", "bbbbbbbbbbb")


def test_dados_vencem_e_somem_sem_autorizacao(google, tmp_path):
    c = canal(google, tmp_path)
    velha = c.coletar()
    youtube._gravar(c.arq_coleta, {**velha, "em": time.time() - 31 * 86400})
    youtube.limpar_vencidas(tmp_path / "dados")
    assert not c.arq_coleta.exists()
    c.coletar()
    google.revogado = True
    with pytest.raises(ValueError, match="Conecte de novo"):
        canal(google, tmp_path, conectado=False).coletar()
    assert not c.arq_coleta.exists() and not c.arq_token.exists()


def test_apagar_revoga(google, tmp_path):
    c = canal(google, tmp_path)
    c.coletar()
    assert c.apagar()
    assert ("POST", youtube.REVOGAR) in [p[:2] for p in google.pedidos]
    assert not any(a.exists() for a in (c.arq_coleta, c.arq_token, c.arq_cliente))


def test_erros_sem_credenciais(tmp_path, monkeypatch):
    monkeypatch.setenv("ESTUDIO_CREDENCIAIS", str(tmp_path / "cred"))

    def negar(r):
        if str(r.url) == youtube.TOKEN:
            return httpx.Response(200, json={"access_token": "acesso"})
        return httpx.Response(403, json={"error": {"message": "API desativada no projeto"}})

    with pytest.raises(ValueError, match="403: API desativada"):
        canal(negar, tmp_path).coletar()

    def cair(r):
        raise httpx.ConnectError(f"falhou {r.content}")

    with pytest.raises(ValueError, match="Sem resposta") as e:
        canal(cair, tmp_path).coletar()
    assert "segredo" not in str(e.value) and "renova" not in str(e.value)


def test_duracao():
    assert [youtube.segundos(x) for x in ("PT31S", "PT1M2S", "P1DT1H", "")] == [31, 62, 90000, 0]


def test_comando_sem_conexao(tmp_path, monkeypatch, capsys):
    from estudio.__main__ import main

    monkeypatch.setenv("ESTUDIO_CREDENCIAIS", str(tmp_path / "cred"))
    monkeypatch.setenv("ESTUDIO_DADOS", str(tmp_path / "dados"))
    monkeypatch.setattr(sys, "argv", ["estudio", "youtube", "coletar", "pt"])
    with pytest.raises(SystemExit):
        main()
    assert "youtube conectar pt" in capsys.readouterr().err
