"""Renderização por cena, sem tabela de episódios."""

from itertools import combinations
from pathlib import Path

import av
import skia as sk

from .arte import CREME, TINTA, Animal, Cenario, Pessoa, Tela
from .convites import DURACAO_LIKE_S, convite_curtir, convite_inscrever, cor_da_pata
from .episodio import CANAIS
from .voz import cena_no_quadro


LEGENDA = 252  # largura máxima: os botões do Shorts começam em x = 310 (print do app, 12/2026)
CORPO = 24  # tamanho da legenda
DISSOLVENCIA_S = 0.2


def arrumar_legenda(d, linhas):
    """Linhas e tamanho da letra. Só redivide as linhas do roteiro que não cabem em CORPO."""
    melhor, corpo = linhas, d.tamanho(linhas, CORPO, LEGENDA)
    palavras = " ".join(linhas).split()
    for n in (2, 3):  # o menor número de linhas que couber
        if corpo == CORPO:
            break
        opcoes = [
            [" ".join(palavras[a:b]) for a, b in zip((0, *cortes), (*cortes, None))]
            for cortes in combinations(range(1, len(palavras)), n - 1)
        ]
        if opcoes:
            # Compara sem teto, para preferir a divisão mais equilibrada.
            nova = max(opcoes, key=lambda o: d.tamanho(o, 999, LEGENDA))
            if d.tamanho(nova, CORPO, LEGENDA) > corpo:
                melhor, corpo = nova, d.tamanho(nova, CORPO, LEGENDA)
    return melhor, corpo


class Diretor:
    def __init__(self, ep, tl, largura=1080):
        self.ep, self.tl = ep, tl
        self.palco = sk.Surface(largura, largura * 16 // 9)
        self.d = Tela(self.palco.getCanvas())
        self.d.c.scale(largura / 360, largura / 360)
        self.atores = {
            k: (Animal if v.tipo in ("gato", "cao") else Pessoa)(v)
            for k, v in ep.personagens.items()
        }
        self.fundo = Cenario()
        self.pata = cor_da_pata(ep)
        self.fim = tl.get("quadro_encerramento", tl["quadros"])
        like = ep.cena_do_like()
        self.like = next((c["quadro_inicio"] + round(0.3 * tl["fps"]) for c in tl["cenas"] if c["id"] == like), None)

    def no_like(self, q):
        """Segundos desde o começo do convite para curtir, ou None fora dele."""
        s = None if self.like is None else (q - self.like) / self.tl["fps"]
        return s if s is not None and 0 <= s < DURACAO_LIKE_S and q < self.fim else None

    def quadro(self, q):
        i, p = cena_no_quadro(self.tl, q)
        cena = self.ep.cenas[i]
        faixa = self.tl["cenas"][i]
        fps = self.tl["fps"]
        t = q / fps
        local = (q - faixa["quadro_inicio"]) / fps
        duracao = (faixa["quadro_fim"] - faixa["quadro_inicio"]) / fps
        u = p * p * (3 - 2 * p)
        d = self.d
        c = d.c
        c.save()
        zoom = {
            "aproximar": 1 + 0.13 * u,
            "afastar": 1.13 - 0.13 * u,
            "seguir": 1.12,
            "fixa": 1,
        }[cena.camera]
        m = cena.elenco[0]
        pan = 32 * (0.5 - m.de - (m.ate - m.de) * u) if cena.camera == "seguir" else 0
        c.translate(180 + pan, 300)
        c.scale(zoom, zoom)
        c.translate(-180, -300)
        self.fundo.fundo(d, cena, t)
        if cena.objeto not in ("caixa", "bola"):
            self.fundo.objeto(d, cena, t)
        for j, m in enumerate(sorted(cena.elenco, key=lambda m: m.plano == "frente")):
            self.atores[m.ator].animar(
                d, m, u, t + j * 0.32, self.tl["boca"][q], local, duracao
            )
        if cena.objeto in ("caixa", "bola"):
            self.fundo.objeto(d, cena, t)
        self.fundo.clima(d, cena, t)
        c.restore()
        # Dissolve apenas o palco. A legenda muda no quadro exato da fala.
        if q == faixa["quadro_inicio"] and i:
            self.anterior = getattr(self, "ultimo", None)
        if i and local < DISSOLVENCIA_S and getattr(self, "anterior", None):
            c.save()
            c.clipRect(sk.Rect.MakeWH(360, 428))
            c.resetMatrix()
            c.drawImage(
                self.anterior,
                0,
                0,
                sk.SamplingOptions(),
                sk.Paint(Alphaf=(1 - local / DISSOLVENCIA_S) * (6 / 7)),
            )
            c.restore()
        if q == faixa["quadro_fim"] - 1:
            self.ultimo = self.palco.makeImageSnapshot()
        lang = self.tl["idioma"]
        d.caixa(19, 44, 134, 28, 14, TINTA)
        c.save()
        c.translate(-94, 0)
        d.texto(CANAIS[lang], 62, 13, CREME, 115)
        c.restore()
        if self.no_like(q) is not None:
            convite_curtir(d, self.no_like(q), self.pata)
        d.caixa(-8, 428, 376, 230, 28, TINTA)
        if q >= self.fim:
            convite_inscrever(d, (q - self.fim) / self.tl["fps"], lang, self.pata)
            return self.palco.makeImageSnapshot()
        linhas = [s.strip() for s in faixa["legenda"].split("|")]
        linhas, corpo = arrumar_legenda(d, linhas)
        for j, s in enumerate(linhas):
            d.texto(s, 499 + 31 * (j - (len(linhas) - 1) / 2), corpo, CREME, LEGENDA + 1)
        if self.ep.genero == "ficcao":
            d.texto("FICÇÃO" if lang == "pt" else "FICTION", 557, 10, "#EEB78A")
        return self.palco.makeImageSnapshot()

    def exportar(self, pasta: Path):
        with av.open(str(pasta / "silencioso.mp4"), "w") as out:
            st = out.add_stream("libx264", rate=self.tl["fps"])
            ctx = st.codec_context
            ctx.width, ctx.height = self.palco.width(), self.palco.height()
            ctx.pix_fmt = "yuv420p"
            ctx.options = {"preset": "veryfast", "crf": "18", "threads": "4"}
            capa = self.tl["quadros"] // 2
            if self.no_like(capa) is not None:
                capa = max(0, self.like - 1)
            for q in range(self.tl["quadros"]):
                img = self.quadro(q)
                if q == capa:
                    img.save(str(pasta / "capa.png"))
                frame = av.VideoFrame.from_ndarray(
                    img.toarray(colorType=sk.kRGBA_8888_ColorType), format="rgba"
                )
                frame.pts = q
                for packet in st.encode(frame):
                    out.mux(packet)
            for packet in st.encode():
                out.mux(packet)
