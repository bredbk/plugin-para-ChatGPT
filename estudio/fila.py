"""Fila local. Um único produtor por diretório, inclusive após reinício."""

import hashlib
import json
import os
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path
from uuid import uuid4

from filelock import FileLock, Timeout
from pydantic import ValidationError

from .episodio import CANAIS, Episodio
from .producao import produzir

RAIZ = Path(__file__).resolve().parents[1]
EDITAVEL = ("rascunho", "erro", "revisao", "reprovado")


def resumo(pasta):
    h = hashlib.sha256()
    for nome in ("final.mp4", "legendas.srt", "ficha.json", "qc.json"):
        with (pasta / nome).open("rb") as arq:
            h.update(hashlib.file_digest(arq, "sha256").digest())
    return h.hexdigest()


def chave_pt(ep):
    """Texto PT normalizado, usado para achar roteiros repetidos."""
    return " ".join(" ".join(c.texto.pt.replace("|", " ") for c in ep.cenas).casefold().split())


def ler_roteiro(texto):
    """Lê um roteiro salvo. Um contrato mais novo pode recusar o que o antigo aceitava (F8)."""
    try:
        return Episodio.model_validate_json(texto)
    except ValidationError as e:
        motivos = "; ".join(x["msg"].removeprefix("Value error, ") for x in e.errors()[:3])
        raise ValueError(
            f"Roteiro salvo por uma versão anterior precisa de revisão (mesmo ID): {motivos}"
        ) from e


def tomadas_salvas(texto):
    """Tomadas por cena, lidas mesmo de um roteiro que o contrato atual recusa."""
    try:
        cenas = json.loads(texto)["cenas"]
        return {
            c["id"]: {i: n for i, n in (c.get("tomada") or {}).items()
                      if i in CANAIS and type(n) is int and 0 <= n <= 99}
            for c in cenas
        }
    except (ValueError, KeyError, TypeError, AttributeError):
        return {}


class Fila:
    def __init__(self, base=None):
        self.base = Path(base or os.getenv("ESTUDIO_DADOS") or RAIZ / "saida/estudio").resolve()
        self.base.mkdir(parents=True, exist_ok=True)
        self.lock = FileLock(str(self.base / "producao.lock"), timeout=0)
        with self.db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS fila(
             id TEXT PRIMARY KEY, roteiro TEXT NOT NULL, chave TEXT UNIQUE,
             estado TEXT, atualizado REAL, lote TEXT, modo TEXT, erro TEXT,
             relatorio TEXT, aprovacoes TEXT DEFAULT '{}')""")
            db.execute("""CREATE TABLE IF NOT EXISTS historico(
             revisao INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT NOT NULL, em REAL, motivo TEXT,
             roteiro TEXT NOT NULL, modo TEXT, lote TEXT, relatorio TEXT, aprovacoes TEXT)""")

    @contextmanager
    def db(self):
        with closing(sqlite3.connect(self.base / "fila.sqlite", timeout=10)) as db:
            db.row_factory = sqlite3.Row
            with db:
                yield db

    def importar(self, ep: Episodio):
        try:
            with self.db() as db:
                db.execute(
                    "INSERT INTO fila(id,roteiro,chave,estado,atualizado) VALUES (?,?,?,'rascunho',?)",
                    (ep.id, ep.model_dump_json(), chave_pt(ep), time.time()),
                )
        except sqlite3.IntegrityError as e:
            raise ValueError(
                "ID ou roteiro PT já cadastrado. Para corrigir um rascunho, use Revisar com o mesmo ID."
            ) from e
        return ep.id

    def item(self, id):
        with self.db() as db:
            r = db.execute("SELECT * FROM fila WHERE id=?", (id,)).fetchone()
        if not r:
            raise ValueError("Episódio ausente")
        return dict(r)

    def roteiro(self, id):
        return ler_roteiro(self.item(id)["roteiro"])

    def listar(self):
        with self.db() as db:
            ids = [
                r[0] for r in db.execute("SELECT id FROM fila ORDER BY atualizado DESC")
            ]
        return [self.status(i) for i in ids]

    def status(self, id):
        r = self.item(id)
        # Um roteiro incompatível não pode esconder o resto da fila.
        try:
            ep, incompativel = ler_roteiro(r["roteiro"]), None
            titulo, genero, avisos = ep.titulo.pt, ep.genero, ep.avisos()
        except ValueError as e:
            incompativel, titulo, genero, avisos = str(e), id, None, []
        rel = json.loads(r["relatorio"] or "{}")
        aprov = json.loads(r["aprovacoes"])
        for lang in list(aprov):
            try:
                if resumo(self.base / r["lote"] / lang) == aprov[lang]["hash"]:
                    continue
            except OSError:
                pass
            del aprov[lang]
            with self.db() as db:
                db.execute(
                    "UPDATE fila SET aprovacoes=?,estado='revisao' WHERE id=? AND lote=? AND aprovacoes=?",
                    (json.dumps(aprov), id, r["lote"], r["aprovacoes"]),
                )
            r = self.item(id)
        return dict(
            id=id,
            titulo=titulo,
            estado=r["estado"],
            segundos=int(time.time() - r["atualizado"]),
            erro=r["erro"],
            modo=r["modo"],
            lote=r["lote"],
            fichas=rel,
            aprovados=list(aprov),
            genero=genero,
            avisos=avisos,
            incompativel=incompativel,
        )

    def enfileirar(self, id, modo):
        if modo not in ("teste", "local", "pocket"):
            raise ValueError("Modo inválido")
        ep = self.roteiro(id)
        if modo != "teste" and ep.genero == "real" and len(ep.dominios()) < 2:
            # F6: antes gastava a produção inteira e só era barrado na aprovação.
            raise ValueError(
                "História real sem fontes de dois domínios: só a prévia em modo teste"
            )
        with self.db() as db:
            n = db.execute(
                """UPDATE fila SET estado='fila',modo=?,atualizado=?,erro=NULL,
              lote=NULL,relatorio=NULL,aprovacoes='{}' WHERE id=? AND estado IN ('rascunho','erro','revisao','reprovado')""",
                (modo, time.time(), id),
            )
            if not n.rowcount:
                raise ValueError("Episódio ausente, aprovado ou em processamento")

    def executar(self):
        """Produz tudo o que estiver na fila. Devolve False só se outro produtor já estava ativo.

        Depois de soltar a trava, confere de novo: um item enfileirado enquanto o
        produtor terminava (e cuja tarefa achou a trava ocupada) não fica parado (falha F5).
        """
        primeira = True
        while True:
            try:
                with self.lock:
                    # A trava entre processos garante que uma execução antiga foi interrompida.
                    with self.db() as db:
                        db.execute(
                            "UPDATE fila SET estado='fila' WHERE estado='produzindo'"
                        )
                    while self.proximo():
                        pass
            except Timeout:
                return not primeira
            primeira = False
            if not self.pendentes():
                return True

    def pendentes(self):
        with self.db() as db:
            return db.execute("SELECT COUNT(*) FROM fila WHERE estado='fila'").fetchone()[0]

    def _editavel(self, db, id):
        r = db.execute("SELECT * FROM fila WHERE id=?", (id,)).fetchone()
        if not r or r["estado"] not in EDITAVEL:
            raise ValueError("Episódio ausente, aprovado ou em processamento")
        return r

    def _nova_revisao(self, db, r, ep, motivo):
        """Guarda a versão atual no histórico e volta a rascunho, sem lote nem aprovação."""
        db.execute(
            """INSERT INTO historico(id,em,motivo,roteiro,modo,lote,relatorio,aprovacoes)
            VALUES (?,?,?,?,?,?,?,?)""",
            (r["id"], time.time(), motivo, r["roteiro"], r["modo"], r["lote"],
             r["relatorio"], r["aprovacoes"]),
        )
        try:
            db.execute(
                """UPDATE fila SET roteiro=?,chave=?,estado='rascunho',atualizado=?,modo=NULL,
                erro=NULL,lote=NULL,relatorio=NULL,aprovacoes='{}' WHERE id=?""",
                (ep.model_dump_json(), chave_pt(ep), time.time(), r["id"]),
            )
        except sqlite3.IntegrityError as e:
            raise ValueError("Outro episódio já tem este roteiro PT") from e

    def regravar(self, id, cena, lang):
        """Pede outra tomada da fala de uma cena; o item volta a rascunho para produzir de novo."""
        if lang not in CANAIS:
            raise ValueError("Idioma inválido")
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            r = self._editavel(db, id)
            ep = ler_roteiro(r["roteiro"])
            alvo = next((c for c in ep.cenas if c.id == cena), None)
            if alvo is None:
                raise ValueError("Cena ausente")
            alvo.tomada[lang] = (alvo.tomada.get(lang, 0) + 1) % 100
            self._nova_revisao(db, r, ep, f"regravar {cena}/{lang}")
        return alvo.tomada[lang]

    def revisar(self, ep: Episodio):
        """Troca o roteiro de um episódio não aprovado, pelo mesmo ID. Devolve False se nada mudou.

        As tomadas já pedidas são mantidas quando o roteiro novo não as informa.
        """
        ep = ep.model_copy(deep=True)
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            r = self._editavel(db, ep.id)
            if json.loads(r["aprovacoes"]):
                raise ValueError(
                    "Um dos idiomas já foi aprovado. Use um novo ID ou produza outro lote antes de revisar."
                )
            tomadas = tomadas_salvas(r["roteiro"])
            for c in ep.cenas:
                c.tomada = {**tomadas.get(c.id, {}), **c.tomada}
            try:
                if ep == ler_roteiro(r["roteiro"]):
                    return False
            except ValueError:
                pass  # a versão salva é incompatível: esta revisão é a correção
            self._nova_revisao(db, r, ep, "revisar roteiro")
        return True

    def historico(self, id):
        """Versões substituídas, da mais nova para a mais antiga. Os arquivos dos lotes ficam no disco."""
        self.item(id)
        with self.db() as db:
            linhas = db.execute(
                "SELECT * FROM historico WHERE id=? ORDER BY revisao DESC", (id,)
            ).fetchall()
        return [
            dict(r, roteiro=json.loads(r["roteiro"]), relatorio=json.loads(r["relatorio"] or "{}"),
                 aprovacoes=json.loads(r["aprovacoes"] or "{}"))
            for r in linhas
        ]

    def proximo(self):
        lote = uuid4().hex
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            r = db.execute(
                "SELECT * FROM fila WHERE estado='fila' ORDER BY atualizado LIMIT 1"
            ).fetchone()
            if not r:
                return False
            db.execute(
                "UPDATE fila SET estado='produzindo',lote=?,atualizado=? WHERE id=?",
                (lote, time.time(), r["id"]),
            )
        try:
            ep = ler_roteiro(r["roteiro"])
            rel = produzir(ep, self.base / lote, r["modo"], cache=self.base / "cache")
            for lang in CANAIS:
                rel[lang]["hash"] = resumo(self.base / lote / lang)
            estado = (
                "revisao"
                if all(rel[i]["qc"]["aprovado"] for i in CANAIS)
                else "reprovado"
            )
            erro = None
        except Exception as e:
            rel, estado, erro = {}, "erro", f"{type(e).__name__}: {e}"[:900]
        with self.db() as db:
            db.execute(
                "UPDATE fila SET estado=?,relatorio=?,erro=?,atualizado=? WHERE lote=?",
                (estado, json.dumps(rel), erro, time.time(), lote),
            )
        return True

    def aprovar(self, id, lang, lote, confirmado):
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            r = db.execute("SELECT * FROM fila WHERE id=?", (id,)).fetchone()
            if (
                not r
                or r["estado"] != "revisao"
                or r["lote"] != lote
                or lang not in CANAIS
                or not confirmado
            ):
                raise ValueError("Confira a versão e a revisão editorial")
            ep = ler_roteiro(r["roteiro"])
            if (
                r["modo"] == "teste"
                or ep.genero != "real"
                or len(ep.dominios()) < 2
            ):
                raise ValueError(
                    "Exige voz real, história real e fontes de dois domínios"
                )
            assinatura = resumo(self.base / lote / lang)
            rel = json.loads(r["relatorio"])[lang]
            if assinatura != rel["hash"] or not rel["qc"]["aprovado"]:
                raise ValueError("Material alterado ou reprovado")
            aprov = json.loads(r["aprovacoes"])
            aprov[lang] = dict(hash=assinatura, em=time.time())
            estado = "aprovado" if set(aprov) == set(CANAIS) else "revisao"
            db.execute(
                "UPDATE fila SET estado=?,aprovacoes=?,atualizado=? WHERE id=?",
                (estado, json.dumps(aprov), time.time(), id),
            )
