"""Painel restrito ao computador do editor."""

import json
from pathlib import Path
from typing import Literal

from fastapi import BackgroundTasks, FastAPI, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, StrictBool

from .envio import Envios
from .episodio import Episodio
from .fila import Fila
from .narracao import aviso_tomada
from .pedido import pedido_completo
from .rotina import atualizar, tarefas
from .youtube import Canal, limpar_vencidas, relatorio, resultados


class Envio(BaseModel):
    infantil: StrictBool
    sintetico: StrictBool
    publicar: str | None = None
    descricao: str
    confirmado: Literal[True]


class Revisao(BaseModel):
    lote: str
    confirmado: StrictBool


def aplicativo(fila=None):
    app = FastAPI(title="Estúdio")
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    fila = fila or Fila()
    limpar_vencidas(fila.base)
    envios = Envios(fila)

    def transferir(id, lang):
        try:
            envios.enviar(id, lang)
        except Exception:  # noqa: S110
            pass  # o motivo fica na agenda

    @app.middleware("http")
    async def local(request: Request, call_next):
        if request.method == "POST" and request.headers.get("x-estudio") != "local":
            return JSONResponse({"detail": "Use o painel local"}, 403)
        r = await call_next(request)
        r.headers["X-Frame-Options"] = "DENY"
        r.headers["Cache-Control"] = "no-store"
        return r

    @app.exception_handler(ValueError)
    async def invalido(request, exc):
        return JSONResponse({"detail": str(exc)}, 409)

    @app.get("/")
    def inicio():
        return FileResponse(Path(__file__).with_name("painel.html"))

    @app.get("/resultados.js")
    def script():
        return FileResponse(Path(__file__).with_name("resultados.js"), media_type="text/javascript")

    @app.get("/hoje")
    def hoje():
        return tarefas(fila)

    @app.get("/canais/{lang}")
    def canal(lang: Literal["pt", "en"]):
        return resultados(Canal(lang, fila.base), fila)

    @app.post("/canais/{lang}/coletar")
    def coletar(lang: Literal["pt", "en"]):
        atualizar(fila, lang)
        return resultados(Canal(lang, fila.base), fila)

    @app.get("/canais/{lang}/relatorio")
    def planejar(lang: Literal["pt", "en"]):
        return relatorio(Canal(lang, fila.base), fila)

    @app.get("/exemplo")
    def exemplo():
        return FileResponse(Path(__file__).parent / "exemplos" / "lua.json")

    @app.get("/pedido")
    def pedido():
        return pedido_completo([(r["id"], r["titulo"]) for r in fila.listar()])

    @app.get("/fila")
    def lista():
        return fila.listar()

    @app.post("/fila")
    def novo(ep: Episodio):
        return fila.importar(ep)

    @app.post("/fila/{id}/produzir")
    def produzir(
        id: str, modo: Literal["teste", "local", "pocket"], tarefas: BackgroundTasks
    ):
        fila.enfileirar(id, modo)
        tarefas.add_task(fila.executar)
        return {"id": id}

    @app.post("/fila/{id}/regravar")
    def regravar(id: str, cena: str, lang: Literal["pt", "en"]):
        aviso = aviso_tomada(lang)
        return {"tomada": fila.regravar(id, cena, lang), "aviso": aviso}

    @app.get("/fila/{id}/roteiro")
    def roteiro(id: str):
        return json.loads(fila.item(id)["roteiro"])

    @app.post("/fila/{id}/revisar")
    def revisar(id: str, ep: Episodio):
        if ep.id != id:
            raise ValueError("A revisão precisa manter o mesmo ID")
        return {"mudou": fila.revisar(ep)}

    @app.get("/fila/{id}/historico")
    def historico(id: str):
        return fila.historico(id)

    @app.post("/retomar")
    def retomar(tarefas: BackgroundTasks):
        tarefas.add_task(fila.executar)
        return True

    @app.get("/fila/{id}/{lote}/{lang}/{nome}")
    def arquivo(
        id: str,
        lote: str,
        lang: Literal["pt", "en"],
        nome: Literal["final.mp4", "legendas.srt", "ficha.json", "capa.png"],
    ):
        r = fila.item(id)
        if lote != r["lote"] or r["estado"] not in ("aprovado", "revisao", "reprovado"):
            raise ValueError("Versão indisponível")
        path = fila.base / lote / lang / nome
        if not path.is_file():
            raise ValueError("Arquivo ausente")
        return FileResponse(path)

    @app.post("/fila/{id}/{lang}/aprovar")
    def aprovar(id: str, lang: Literal["pt", "en"], revisao: Revisao):
        fila.aprovar(id, lang, revisao.lote, revisao.confirmado)
        return fila.status(id)

    @app.get("/agenda")
    def agenda():
        return envios.agenda()

    @app.get("/fila/{id}/{lang}/descricao")
    def descricao(id: str, lang: Literal["pt", "en"]):
        return envios.descricao(id, lang)

    @app.post("/fila/{id}/{lang}/envio")
    def enviar(id: str, lang: Literal["pt", "en"], envio: Envio, tarefas: BackgroundTasks):
        r = envios.preparar(id, lang, envio.infantil, envio.publicar, envio.descricao, envio.sintetico)
        tarefas.add_task(transferir, id, lang)
        return r

    @app.post("/fila/{id}/{lang}/envio/retomar")
    def retomar_envio(id: str, lang: Literal["pt", "en"], tarefas: BackgroundTasks):
        tarefas.add_task(transferir, id, lang)
        return True

    @app.post("/fila/{id}/{lang}/envio/cancelar")
    def cancelar_envio(id: str, lang: Literal["pt", "en"]):
        envios.cancelar(id, lang)
        return True

    return app
