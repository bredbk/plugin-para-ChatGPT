"""Agenda os oito shorts dos heróis no Kitty Drama TV, com as travas de estudio/envio.py: privado, com data e conferido depois.
Uso na raiz, com PYTHONPATH=motor: tts/Scripts/python.exe motor/herois_shorts_en_envio.py conferir | conectar | enviar [NOME ...]
A autora aprovou os vídeos, as capas e a agenda em 30/12/2026 (o Homer passou para 03/01). Os horários são de Brasília.
"""
import hashlib
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

from estudio.envio import ALBA, Envios, mostrar
from estudio.episodio import CANAIS
from estudio.fila import Fila
from estudio.youtube import Canal, ErroYouTube, _corpo

BASE = Path("saidas/Shorts-Herois").resolve()
AGENDA = {
    "1-Homer": "2027-01-03 13:30", "2-Smudge": "2026-12-30 18:00", "3-Pwditat": "2026-12-31 13:30", "4-Billy": "2026-12-31 18:00",
    "5-Simon": "2027-01-01 13:30", "6-Tommy": "2027-01-01 18:00", "7-Thula": "2027-01-02 13:30", "8-Faith": "2027-01-02 18:00"}
CAPA = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"


class Pasta:
    """O mínimo da fila do painel que o envio usa. Estes vídeos foram aprovados na conversa, fora do painel."""
    base = BASE
    db = contextmanager(Fila.db.__wrapped__)

    def item(self, episodio):
        if episodio not in AGENDA:
            raise ErroYouTube("Short fora da agenda aprovada")


class EnviosHerois(Envios):
    def _aprovado(self, episodio, lang):
        self.fila.item(episodio)
        lote = f"{episodio}/EN-V1"
        pasta = BASE / lote / lang
        if lang != "en" or not json.loads((pasta / "controle.json").read_text(encoding="utf8"))["aprovado"]:
            raise ErroYouTube("Versão sem controle aprovado")
        if not (pasta / "final.mp4").exists():
            os.link(pasta / "video.mp4", pasta / "final.mp4")  # o mesmo arquivo com outro nome, sem ocupar espaço
        if not os.path.samefile(pasta / "video.mp4", pasta / "final.mp4"):
            raise ErroYouTube("final.mp4 não é o vídeo aprovado")
        return lote, pasta

    @staticmethod
    def _licenciada(ficha, lang):
        """Só a Alba: CC BY 4.0 conferida em huggingface.co/kyutai/tts-voices em 30/12/2026."""
        if not ficha.get("motor", "").endswith(ALBA) or "CC BY 4.0" not in ficha["publicacao"]["descricao"]:
            raise ErroYouTube("A voz não é a Alba licenciada, ou falta o crédito na descrição")


def capa(episodio, video):
    c = Canal("en", BASE, envio=True)
    c.conferir()
    imagem = next((BASE / episodio / "EN-V1/en").glob("*-Scarlett.png"))
    _corpo(c.http.post(CAPA, params=dict(videoId=video), content=imagem.read_bytes(),
                       headers={"Authorization": f"Bearer {c.acesso}", "Content-Type": "image/png"}))


def main(acao, *nomes):
    if acao == "conectar":
        Canal("en", BASE, envio=True).conectar(limite_s=3000)
        return print("Autorizado para envio:", CANAIS["en"])
    if hashlib.sha256(Path("motor/modelos/en.safetensors").read_bytes()).hexdigest() != ALBA:
        raise SystemExit("O perfil de voz em inglês não é o da Alba")
    e = EnviosHerois(Pasta())
    for n in nomes or AGENDA:
        if acao == "conferir":
            r = e.preparar(n, "en", False, AGENDA[n], gravar=False)
            print(n, "\n" + mostrar(r) if n == "1-Homer" else f"{r['publicar']} | {r['titulo']}", flush=True)
        elif acao == "enviar":
            if not e.item(n, "en"):
                e.preparar(n, "en", False, AGENDA[n])
            r = e.enviar(n, "en")
            print(n, r["estado"], r["publicar"], r["video"], "legenda:", r["legenda"], r["erro"] or "", flush=True)
            try:
                capa(n, r["video"])
                print("  capa enviada", flush=True)
            except ErroYouTube as x:
                print("  capa não aceita:", x, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
