"""Envio de um vídeo aprovado ao YouTube: sempre privado, com agendamento opcional.

Garantias:
- só o arquivo aprovado no painel (mesmo hash), no canal do idioma, com confirmação do dono;
- `privacyStatus` sempre declarado como private: o padrão da API é público;
- voz sem licença registrada não sobe;
- um vídeo por episódio e canal. Um envio interrompido continua de onde parou;
- nunca conclui perto do horário marcado: agendar no passado publica na hora.
"""

import json
import re
import time
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import httpx
from filelock import FileLock, Timeout

from .episodio import CANAIS
from .fila import resumo
from .licencas import RAFAEL, licenca_da_voz
from .publicacao import LIMITE_TAGS, tamanho_das_tags
from .youtube import DADOS, Canal, ErroYouTube, _corpo, _ler, _normal, vincular

ENVIAR = "https://www.googleapis.com/upload/youtube/v3/videos"
LEGENDAS = "https://www.googleapis.com/upload/youtube/v3/captions"
FUSO = ZoneInfo("America/Sao_Paulo")  # o dono digita sempre no horário de Brasília
FUSO_PUBLICO = {"pt": ZoneInfo("America/Sao_Paulo"), "en": ZoneInfo("America/New_York")}
LINGUA = {"pt": "pt-BR", "en": "en-US"}
ANIMAIS = "15"  # categoria Pets & Animals
# Impressão digital do perfil baixado por baixar-vozes. A licença (CC BY 4.0) pede o crédito.
ALBA = "23305fad273b37be7ff3b17770b80ce2e0e0aa5edf153ecfd6cf5217de6dd489"
ANTECEDENCIA = timedelta(minutes=30)
FOLGA = timedelta(minutes=15)
PARTE = 8 * 1024 * 1024  # múltiplo de 256 KiB
TENTATIVAS = 6


class SessaoVencida(ErroYouTube):
    pass


class Envios:
    def __init__(self, fila, http=None, agora=lambda: datetime.now(timezone.utc), dormir=time.sleep):
        self.fila, self.http, self.agora, self.dormir = fila, http, agora, dormir
        self.trava = FileLock(str(fila.base / "envio.lock"), timeout=0)
        with fila.db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS envios(
             episodio TEXT, lang TEXT, lote TEXT, hash TEXT, recurso TEXT, publicar TEXT,
             estado TEXT, sessao TEXT, completo INTEGER DEFAULT 0, video TEXT, erro TEXT, em REAL,
             legenda INTEGER DEFAULT 0,
             PRIMARY KEY(episodio, lang))""")
        with fila.db() as db:
            if not self._tem_legenda(db):  # banco criado antes do envio de legendas
                db.execute("BEGIN IMMEDIATE")  # painel e rotina podem abrir juntos
                if not self._tem_legenda(db):
                    db.execute("ALTER TABLE envios ADD COLUMN legenda INTEGER DEFAULT 0")

    @staticmethod
    def _tem_legenda(db):
        return any(c["name"] == "legenda" for c in db.execute("PRAGMA table_info(envios)"))

    # Registro local

    def item(self, episodio, lang):
        with self.fila.db() as db:
            r = db.execute("SELECT * FROM envios WHERE episodio=? AND lang=?", (episodio, lang)).fetchone()
        return dict(r) if r else None

    def _mudar(self, e, **campos):
        e.update(campos)
        with self.fila.db() as db:
            db.execute(f"UPDATE envios SET {','.join(c + '=?' for c in campos)} WHERE episodio=? AND lang=?",
                       (*campos.values(), e["episodio"], e["lang"]))

    def itens(self):
        with self.fila.db() as db:
            return [dict(r) for r in db.execute("SELECT * FROM envios ORDER BY publicar IS NULL, publicar")]

    def agenda(self):
        return [self.resumo(e) for e in self.itens()]

    @staticmethod
    def resumo(e):
        """O que o dono precisa conferir. Não inclui o endereço da sessão de envio."""
        r = json.loads(e["recurso"])
        return dict(
            episodio=e["episodio"], lang=e["lang"], canal=CANAIS[e["lang"]], estado=e["estado"],
            erro=e["erro"], video=e["video"], titulo=r["snippet"]["title"],
            descricao=r["snippet"]["description"], privacidade="privado", publicar=quando(e["publicar"], e["lang"]),
            infantil=r["status"]["selfDeclaredMadeForKids"], sintetico=r["status"]["containsSyntheticMedia"],
            tags=r["snippet"].get("tags", []), legenda=bool(e["legenda"]),
        )

    # Preparação

    def _aprovado(self, episodio, lang):
        if lang not in CANAIS:
            raise ErroYouTube("Canal: use pt ou en")
        s = self.fila.status(episodio)  # confere o hash dos arquivos
        if lang not in s["aprovados"]:
            raise ErroYouTube(f"A versão {lang.upper()} de {episodio} não está aprovada no painel")
        return s["lote"], self.fila.base / s["lote"] / lang

    def descricao(self, episodio, lang):
        """Texto inicial da descrição, para o dono revisar."""
        _, pasta = self._aprovado(episodio, lang)
        ficha = _ler(pasta / "ficha.json")
        if (ficha.get("publicacao") or {}).get("descricao"):
            return ficha["publicacao"]["descricao"]
        pt = lang == "pt"
        linhas = ["História real contada em animação." if pt else "A true story told in animation."]
        if ficha["fontes"]:
            linhas += ["", "Fontes:" if pt else "Sources:", *ficha["fontes"]]
        linhas += ["", "Narração com voz gerada por IA." if pt else "Narrated by an AI-generated voice."]
        if ALBA in ficha["motor"]:
            linhas.append("Voice: Alba MacKenna / Kyutai (Pocket TTS), CC BY 4.0.")
        return "\n".join(linhas)

    def preparar(self, episodio, lang, infantil, publicar=None, descricao=None, sintetico=False, gravar=True):
        """Monta o envio. Só `gravar` registra; nada é enviado aqui."""
        lote, pasta = self._aprovado(episodio, lang)
        if type(infantil) is not bool or type(sintetico) is not bool:
            raise ErroYouTube("Decida se o vídeo é feito para crianças")
        if self.item(episodio, lang):
            raise ErroYouTube("Este episódio já tem um envio neste canal. Veja a agenda.")
        ficha = _ler(pasta / "ficha.json")
        self._licenciada(ficha, lang)
        if publicar:
            try:
                publicar = datetime.fromisoformat(publicar)
            except ValueError:
                raise ErroYouTube("Data: use 2026-12-28 18:00, no horário de Brasília") from None
            publicar = (publicar if publicar.tzinfo else publicar.replace(tzinfo=FUSO)).astimezone(timezone.utc)
            if publicar - self.agora() <= ANTECEDENCIA:
                raise ErroYouTube("Agende com mais de 30 minutos de antecedência")
            publicar = publicar.strftime("%Y-%m-%dT%H:%M:%SZ")
        dados = ficha.get("publicacao") or {}
        titulo = (dados.get("titulo") or ficha["titulo"]).replace("|", " ").strip()
        tags = dados.get("tags") or []
        titulo = " ".join(titulo.split())
        descricao = (self.descricao(episodio, lang) if descricao is None else descricao).strip()
        if not titulo or len(titulo) > 100 or len(descricao.encode()) > 5000 or re.search("[<>]", titulo + descricao):
            raise ErroYouTube("Título até 100 e descrição até 5.000 caracteres, sem os sinais < e >")
        if tamanho_das_tags(tags) > LIMITE_TAGS:
            raise ErroYouTube(f"As tags passam de {LIMITE_TAGS} caracteres")
        status = dict(privacyStatus="private", selfDeclaredMadeForKids=infantil, containsSyntheticMedia=sintetico)
        if publicar:
            status["publishAt"] = publicar
        recurso = dict(
            snippet=dict(title=titulo, description=descricao, categoryId=ANIMAIS, tags=tags,
                         defaultLanguage=LINGUA[lang], defaultAudioLanguage=LINGUA[lang]),
            status=status,
        )
        e = dict(episodio=episodio, lang=lang, lote=lote, hash=resumo(pasta), recurso=json.dumps(recurso, ensure_ascii=False),
                 publicar=publicar, estado="preparado", sessao=None, completo=0, video=None, erro=None, em=time.time(), legenda=0)
        if gravar:
            with self.fila.db() as db:
                n = db.execute(f"INSERT OR IGNORE INTO envios({','.join(e)}) VALUES ({','.join('?' * len(e))})",
                               tuple(e.values()))
                if not n.rowcount:
                    raise ErroYouTube("Este episódio já tem um envio neste canal. Veja a agenda.")
        return self.resumo(e)

    def cancelar(self, episodio, lang, conferi=False):
        """Esquece um envio que não chegou a criar vídeo."""
        with self._exclusivo():
            e = self.item(episodio, lang)
            if not e:
                raise ErroYouTube("Envio ausente")
            if e["video"]:
                raise ErroYouTube("O vídeo já está no YouTube. Mude ou apague no Studio.")
            if e["completo"] and not conferi:
                raise ErroYouTube("O vídeo pode ter chegado ao YouTube. Use retomar, ou confira no Studio antes de cancelar.")
            with self.fila.db() as db:
                db.execute("DELETE FROM envios WHERE episodio=? AND lang=?", (episodio, lang))

    # Envio

    @staticmethod
    def _licenciada(ficha, lang):
        if not licenca_da_voz(ficha["motor"]):
            raise ErroYouTube("Voz sem licença confirmada. " + (RAFAEL if lang == "pt" else "")
                              + " Troque a voz ou registre a licença com: python -m estudio licenca")

    def _exclusivo(self):
        try:
            return self.trava.acquire()
        except Timeout:
            raise ErroYouTube("Há outro envio em andamento. Espere terminar.") from None

    def enviar(self, episodio, lang, legenda=True):
        """Envia ou continua um envio preparado, confere o resultado no canal e manda a legenda."""
        with self._exclusivo():
            e = self.item(episodio, lang)
            if not e:
                raise ErroYouTube("Envio ausente")
            if e["estado"] == "enviado" and (e["legenda"] or not legenda):
                return self.resumo(e)
            pronto = e["estado"] == "enviado"  # só falta a legenda
            try:
                canal = Canal(lang, self.fila.base, self.http, envio=True)
                envios = canal.conferir()
                if not e["video"]:
                    self._licenciada(_ler(self.fila.base / e["lote"] / lang / "ficha.json"), lang)
                    self._mudar(e, estado="enviando", erro=None)
                    self._mudar(e, video=self._transferir(canal, envios, e), sessao=None)
                if not pronto:  # depois da data marcada ele já pode estar público
                    self._conferir(canal, e)
            except Exception as x:
                if pronto:
                    raise
                self._mudar(e, estado="conferir" if e["video"] else "erro",
                            erro=str(x) if isinstance(x, ValueError) else f"{type(x).__name__}")
                raise
            vincular(self.fila, lang, episodio, e["video"])
            self._mudar(e, estado="enviado", erro=None if e["legenda"] else "Falta enviar a legenda. Use retomar.")
            if legenda and not e["legenda"]:
                try:
                    self._legendar(canal, e)
                    self._mudar(e, legenda=1, erro=None)
                except (ErroYouTube, OSError) as x:  # o vídeo já está certo: só a legenda fica pendente
                    self._mudar(e, erro=f"O vídeo subiu, mas a legenda não: {x} Use retomar.")
            return self.resumo(e)

    def _legendar(self, canal, e):
        """Manda o SRT aprovado. Se ele já estiver no vídeo, o YouTube responde 409."""
        pasta = self.fila.base / e["lote"] / e["lang"]
        if resumo(pasta) != e["hash"]:
            raise ErroYouTube("O arquivo mudou depois da aprovação.")
        marca = uuid.uuid4().hex
        dados = json.dumps(dict(snippet=dict(videoId=e["video"], language=LINGUA[e["lang"]], name="", isDraft=False)))
        corpo = (f"--{marca}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{dados}\r\n"
                 f"--{marca}\r\nContent-Type: application/octet-stream\r\n\r\n").encode()
        corpo += (pasta / "legendas.srt").read_bytes() + f"\r\n--{marca}--\r\n".encode()
        try:
            r = canal.http.post(LEGENDAS, params=dict(uploadType="multipart", part="snippet"), content=corpo, headers={
                "Authorization": f"Bearer {canal.acesso}", "Content-Type": f"multipart/related; boundary={marca}"})
        except httpx.HTTPError as x:
            raise ErroYouTube(f"sem resposta ({type(x).__name__}).") from None
        if r.status_code != 409:
            _corpo(r)

    def _no_prazo(self, e):
        if e["publicar"] and datetime.fromisoformat(e["publicar"]) - self.agora() < FOLGA:
            raise ErroYouTube("O horário marcado está perto demais ou já passou. Cancele este envio e agende de novo.")

    def _igual_no_canal(self, canal, envios, e):
        titulo = _normal(json.loads(e["recurso"])["snippet"]["title"])
        return [i for i, v in canal._videos(envios).items() if _normal(v["titulo"]) == titulo]

    def _transferir(self, canal, envios, e):
        pasta = self.fila.base / e["lote"] / e["lang"]
        if resumo(pasta) != e["hash"]:
            raise ErroYouTube("O arquivo mudou depois da aprovação")
        arquivo = pasta / "final.mp4"
        if e["sessao"]:
            try:
                return self._partes(canal, e, arquivo, None)
            except SessaoVencida:
                if e["completo"]:
                    # A última parte saiu, mas a resposta se perdeu: o vídeo pode existir.
                    iguais = self._igual_no_canal(canal, envios, e)
                    if len(iguais) == 1:
                        return iguais[0]
                    raise ErroYouTube(
                        "Não deu para saber se o vídeo chegou. Confira no Studio. "
                        "Se ele não estiver lá, cancele este envio e prepare outro."
                    ) from None
                self._mudar(e, sessao=None)
        self._no_prazo(e)
        if self._igual_no_canal(canal, envios, e):
            raise ErroYouTube(f"O {canal.nome} já tem um vídeo com este título")
        try:
            r = canal.http.post(
                ENVIAR, params=dict(uploadType="resumable", part="snippet,status"), content=e["recurso"].encode(),
                headers={"Authorization": f"Bearer {canal.acesso}", "Content-Type": "application/json; charset=UTF-8",
                         "X-Upload-Content-Length": str(arquivo.stat().st_size), "X-Upload-Content-Type": "video/mp4"},
            )
        except httpx.HTTPError as x:
            raise ErroYouTube(f"Sem resposta do YouTube ({type(x).__name__}). Use retomar.") from None
        _corpo(r)
        sessao = r.headers.get("location", "")
        destino = urlsplit(sessao)
        if destino.scheme != "https" or not (destino.hostname or "").endswith(".googleapis.com"):
            raise ErroYouTube("O YouTube não abriu a sessão de envio")
        self._mudar(e, sessao=sessao, completo=0)
        return self._partes(canal, e, arquivo, 0)

    def _partes(self, canal, e, arquivo, posicao):
        """Protocolo retomável do Google. `posicao` None pergunta onde o envio parou."""
        total, falhas = arquivo.stat().st_size, 0
        with arquivo.open("rb") as f:
            while True:
                cab, dados = {"Content-Range": f"bytes */{total}"}, b""
                if posicao is not None:
                    self._no_prazo(e)
                    f.seek(posicao)
                    dados = f.read(PARTE)
                    fim = posicao + len(dados)
                    cab = {"Content-Range": f"bytes {posicao}-{fim - 1}/{total}", "Content-Type": "video/mp4"}
                    if fim == total:
                        self._mudar(e, completo=1)
                try:
                    r = canal.http.put(e["sessao"], content=dados,
                                       headers={"Authorization": f"Bearer {canal.acesso}", **cab})
                except httpx.HTTPError:
                    r = None
                if r is not None:
                    if r.status_code in (200, 201):
                        return r.json()["id"]
                    if r.status_code == 308:
                        chegou = re.fullmatch(r"bytes=0-(\d+)", r.headers.get("range", ""))
                        nova = int(chegou[1]) + 1 if chegou else 0
                        if nova < total:
                            if posicao is None or nova > posicao:
                                if posicao is not None:
                                    falhas = 0
                                posicao = nova
                                continue
                    elif r.status_code in (404, 410):
                        raise SessaoVencida("A sessão de envio venceu")
                    elif r.status_code == 401:
                        canal._acessar()
                    elif r.status_code != 429 and r.status_code < 500:
                        self._mudar(e, sessao=None, completo=0)  # recusa definitiva: não há vídeo
                        _corpo(r)
                falhas += 1
                if falhas >= TENTATIVAS:
                    raise ErroYouTube("A conexão caiu durante o envio. Use retomar para continuar de onde parou.")
                self.dormir(min(2 ** falhas, 30))
                posicao = None

    def _conferir(self, canal, e):
        """Lê o vídeo de volta: canal certo, privado e com o horário pedido."""
        itens = canal._get(DADOS + "videos", part="snippet,status", id=e["video"]).get("items", [])
        if not itens:
            raise ErroYouTube(f"Vídeo {e['video']} enviado, mas ainda não aparece no canal. Use retomar em alguns minutos.")
        v, s = itens[0], itens[0]["status"]
        marcado = datetime.fromisoformat(s["publishAt"]) if s.get("publishAt") else None
        pedido = datetime.fromisoformat(e["publicar"]) if e["publicar"] else None
        if v["snippet"]["channelId"] != canal.id or s["privacyStatus"] != "private" or marcado != pedido:
            raise ErroYouTube(f"ATENÇÃO: abra o vídeo {e['video']} no Studio agora. Canal, privacidade ou horário não são os pedidos.")
        if s.get("uploadStatus") in ("failed", "rejected", "deleted"):
            raise ErroYouTube(f"O YouTube recusou o vídeo {e['video']}: {s.get('failureReason') or s.get('rejectionReason')}")


def quando(publicar, lang):
    """Horário do dono e, se for outro, o do público do canal."""
    if not publicar:
        return None
    t = datetime.fromisoformat(publicar)
    dono, publico = t.astimezone(FUSO), t.astimezone(FUSO_PUBLICO[lang])
    texto = f"{dono:%d/%m/%Y %H:%M} (Brasília)"
    if publico.utcoffset() != dono.utcoffset():
        texto += f", {publico:%d/%m/%Y %H:%M} em Nova York"
    return texto


def mostrar(r):
    """Resumo em texto para o terminal."""
    sim = {True: "sim", False: "não"}
    return "\n".join([
        f"Canal: {r['canal']}", f"Título: {r['titulo']}", "Privacidade: privado",
        f"Publicação: {r['publicar'] or 'sem agendamento, fica privado'}",
        f"Feito para crianças: {sim[r['infantil']]}", f"Conteúdo realista alterado ou sintético: {sim[r['sintetico']]}",
        f"Tags: {', '.join(r['tags'])}", "Descrição:", r["descricao"],
    ])
