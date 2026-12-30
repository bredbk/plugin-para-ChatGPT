"""Palco em pé, 720 × 1280, para os shorts dos heróis. Usa os desenhos de herois_arte.py com câmera própria:
o cenário continua acima e abaixo do que aparece no vídeo longo, e o enquadramento segue quem importa em cada fala.
Topo, legenda, coração e encerramento são os mesmos dos outros shorts do canal.
"""
import os
from math import sin

import skia as sk

import herois_arte as arte
from estudio.arte import Tela
from estudio.convites import DURACAO_LIKE_S, convite_curtir, patinha
from estudio.geometria import ease
from estudio.poses import pulso
from estudio.scarlett import AZUL, OURO, PAPEL, TINTA, VERMELHO, Pincel, blocos, largura_do_texto
from herois_roteiro import CAPITULOS as ROTEIRO
from longo_base import DiretorLongo

CHAO_TELA, TOPO = 1060, 408
JANELA = [0, 1280, 0]  # parte do palco que a câmera mostra agora: esquerda, direita e alto

# Câmera de cada plano: (fala, atraso, centro x, tamanho, duração do movimento). O tamanho vai de 0,9 a 1,4.
# "plano@n" vale só quando ele é o n-ésimo plano do short, contando de 0.
CAMERA = {
    "h_vulto0": [(0, -9, 420, 1.0), (0, .7, 1040, 1.0)], "h_alerta": [(0, -9, 640, 1.0)], "h_adota": [(0, -9, 470, 1.3)],
    "h_estante": [(0, -9, 420, .95), (0, .9, 890, .95)], "h_dorme": [(0, -9, 590, .9), (1, -.2, 650, .9)], "h_vulto": [(0, -9, 590, .9), (1, -.1, 900, .9)],
    "h_telefone": [(0, -9, 560, .9), (1, -.1, 930, .9)], "h_ouve": [(0, -9, 700, .95)], "h_ataca": [(0, -9, 930, .9)], "h_foge": [(0, -9, 690, .9)],

    "b_porta": [(0, -9, 655, 1.05)], "b_casa": [(0, -9, 590, .95)], "b_jardim": [(0, -9, 380, .9), (1, -.2, 860, .9)], "b_chegam": [(0, -9, 420, .9)],
    "b_empurra": [(0, -9, 460, .9)], "b_carro": [(0, -9, 640, 1.1)], "b_salta": [(0, -9, 800, .9), (1, -.2, 480, .9)], "b_foge": [(0, -9, 480, .9)],
    "b_fim": [(0, -9, 725, .92)],

    "t_guia": [(0, -9, 490, 1.0), (1, -.1, 600, 1.0)], "t_cesto": [(0, -9, 640, 1.0)], "t_bate": [(0, -9, 480, .9)], "t_triste": [(0, -9, 620, .9)],
    "t_chega": [(0, -9, 860, .9)], "t_encontro": [(0, -9, 480, 1.0)], "t_jardim": [(0, -9, 600, .95), (0, 1.0, 660, .95)], "t_dorme": [(0, -9, 640, .95)], "t_fim": [(0, -9, 640, .92)],

    "y_peito": [(0, -9, 580, .9)], "y_sofa": [(0, -9, 560, .95)], "y_passeio": [(0, -9, 580, .9)], "y_mia": [(0, -9, 580, .9)], "y_percebe": [(0, -9, 580, .9)],
    "y_hospital": [(0, -9, 480, .9), (1, -.1, 760, .9)], "y_volta": [(0, -9, 800, .9), (1, -.1, 572, .9)], "y_fim": [(0, -9, 560, .9)],

    "i_medalha": [(0, -9, 640, .95)], "i_porto": [(0, -9, 660, .9), (2, -.1, 660, 1.0)], "i_navio": [(0, -9, 450, .95), (1, .2, 800, .9)],
    "i_ataque": [(0, -9, 640, .9)], "i_ratos": [(0, -9, 640, .9)], "i_cacada": [(0, -9, 400, .9), (0, .5, 860, .9, 2.4), (1, -.1, 640, .95, .3)], "i_fim": [(0, -9, 640, .95)],

    "o_gato": [(0, -9, 770, .95), (1, -.1, 640, 1.0, .4)], "o_central": [(0, -9, 583, 1.1)], "o_predio": [(0, -9, 690, .9)], "o_acha": [(0, -9, 798, .9)],
    "o_quem": [(0, -9, 640, 1.15)], "o_treino": [(0, -9, 650, .9)], "o_policial": [(0, -9, 645, .9)], "o_fim": [(0, -9, 625, .9)],

    "a_pinta": [(0, -9, 580, 1.0)], "a_caixa": [(0, -9, 670, .9)], "a_colo": [(0, -9, 540, 1.0), (1, -.1, 580, .9, .3)], "a_banho": [(0, -9, 460, .9)],
    "a_pula": [(0, -9, 480, .9), (0, .2, 697, .9)], "a_senta": [(0, -9, 640, .95)], "a_fala": [(0, -9, 440, 1.0)], "a_fim": [(0, -9, 630, 1.0)],

    "e_porao@0": [(0, -9, 660, 1.05)], "e_padre": [(0, -9, 590, 1.0)], "e_desce": [(0, -9, 300, .95), (1, .4, 940, .95, 3.6), (2, .4, 300, .95, 3.5), (3, .3, 940, .95, 1.8)],
    "e_porao": [(0, -9, 530, .95)], "e_ceu": [(0, -9, 620, .9)], "e_ruina": [(0, -9, 480, .9), (1, .4, 760, .9, 1.6)], "e_ouve": [(0, -9, 550, .9)],
    "e_acha": [(0, -9, 640, 1.0), (2, 0, 780, .9)], "e_medalha": [(0, -9, 615, .9)],
}
NUNCA = 1e9
# Quando cada momento do plano acontece, na ordem das falas do vídeo longo: (fala do short, atraso). Sem entrada, cada fala leva o seu momento.
MOMENTOS = {
    "h_vulto0": [(0, 0), (0, 1.4)], "h_alerta": [(0, 0), (0, .9)], "h_adota": [(0, -9), (0, -9)], "h_estante": [(0, 0), (0, .1), (0, 2.3)],
    "a_pinta": [(0, 0), (1, 0)], "b_fim": [(0, -9), (0, -9)], "y_passeio": [(0, -9), (0, -9)], "y_fim": [(0, -9), (0, 0)], "i_fim": [(0, -9)] * 3, "o_treino": [(0, 0), (1, 0), (0, NUNCA), (2, 0)],
    "o_fim": [(0, -9), (0, -9)], "a_caixa": [(0, 0), (1, 0)], "e_porao@3": [(0, -9), (0, -.5)], "e_ruina": [(0, -3), (0, 0), (1, 0)],
    "e_acha": [(0, 0), (1, 0), (2, 0), (1, 0)], "e_desce": [(0, 0), (1, 0), (2, 0), (3, -.4), (3, 3.3), (0, NUNCA), (0, NUNCA)],
}
INGLES = os.environ.get("SHORTS_IDIOMA") == "en"
if INGLES:
    from herois_en_arte import escrito
else:
    escrito = str
CREDITO = {"homer": "Time", "smudge": "LoveMeow • E! News", "pwditat": "ITV News", "billy": "Yahoo News", "simon": "PDSA • Purr 'n' Fur",
           "tommy": "NBC News", "thula": "Guideposts", "faith": "Purr 'n' Fur"}


def _texto_na_tela(original):
    def texto(d, x, y, s, n, cor=PAPEL, larg=1100, cont=0, f=1.0, giro=0.0):
        if s.endswith("ª VEZ") or s == "!" and n == 120:  # cairiam em cima da janela da igreja e da patinha do like
            return None
        s = escrito(s)
        a, b, alto = JANELA
        larg = min(larg, b - a - 90)
        meia = min(larg, largura_do_texto(s, n)) / 2 + 45
        return original(d, min(max(x, a + meia), b - meia), max(y, alto + .55 * n + 10), s, n, cor, larg, cont, f, giro)
    return texto


arte.texto = _texto_na_tela(arte.texto)


def i_medalha(q):
    """O gato e a medalha mais perto um do outro, para caberem na tela em pé."""
    d = q.d
    arte.raios(d, 640, 420, "#2f5478", "#38618a", q.t)
    arte.simon(q, 490, arte.PISO + 16, .84, "feliz", olhar=9)
    with arte.plano(d, 860, 350 + 6 * sin(1.6 * q.t), 1.2 * q.f(0, .3) + .01, giro=3 * sin(1.4 * q.t)):
        for n, c in enumerate(("#5f9a58", "#8a5a3a", "#8cc3e0")):
            d.caixa(-54 + 36 * n, -170, 36, 130, c, 0, TINTA, 3)
        d.oval(0, 30, 82, 82, "#c98a4a", TINTA, 6)
        d.oval(0, 30, 64, 64, None, "#8a5a2c", 5)
        d.pata(0, 42, 1.5, "#6f4520")
    arte.texto(d, 640, 60, "O ÚNICO GATO", 72, OURO, 900, 6, q.f(1))


def a_pinta(q):
    """Calada na primeira fala, contente na segunda."""
    d, alegre = q.d, q.f(1)
    arte.quarto_iris(q)
    arte.tapete(d, "#8aa86a")
    arte.tela(d, 740, arte.PISO + 2, 1.1, .3 + .7 * q.u)
    arte.iris_pinta(q, 500, "curioso" if alegre < .5 else "feliz")
    arte.fala_balao(d, 360, 170, "...", q.f(0, .3) * (1 - alegre), 1, 50)
    if alegre > .5:
        arte.coracoes(d, q.t, ((440, 250), (600, 240)))


def a_caixa(q):
    """A mãe um passo mais perto, para caber inteira na tela em pé."""
    d = q.d
    arte.quarto_iris(q)
    arte.tapete(d, "#8aa86a")
    f = q.f(1, .2, .5)
    q.h("iris", 380, arte.PISO + 6, arte.CI, "curioso", olhar=11)
    q.h("mae_i", 930, arte.PISO, 1.12, "feliz", olhar=-11)
    arte.caixinha(d, 655, arte.PISO + 8, 1.05, f)
    q.g("thula", 655, arte.PISO - 4, arte.FIL, "curioso" if f < .5 else "feliz", sombra=False, cauda=0, olhar=-6)
    arte.grade_caixinha(d, 655, arte.PISO + 8, 1.05, f)
    if f > .9:
        arte.coracoes(d, q.t, ((670, 350), (600, 330)))


arte.PLANOS.update(a_caixa=a_caixa, i_medalha=i_medalha, a_pinta=a_pinta)


class DiretorShort(DiretorLongo):
    def __init__(self, tl, nome, chamadas, curtir, largura=1080, pt_de=None):
        self.pt_de = pt_de or {}
        super().__init__(tl, arte.ELENCO, arte.PLANOS, {}, 64, 1, arte.MIADOS)
        self.nome, self.chamadas, self.saida = nome, chamadas, largura
        self.sup = sk.Surface(largura, largura * 16 // 9)
        self.c = self.sup.getCanvas()
        self.c.scale(largura / 720, largura / 720)
        self.cor = arte.ELENCO[nome]["cor"]
        for i, p in enumerate(self.lista):
            p["reais"], p["camera"] = p["falas"], CAMERA.get(f"{p['quadro']}@{i}", CAMERA[p["quadro"]])
            m = MOMENTOS.get(f"{p['quadro']}@{i}", MOMENTOS.get(p["quadro"]))
            if m and max(n for n, _ in m) < len(p["reais"]):
                p["falas"] = [p["reais"][n] + a for n, a in m]
            else:
                p["falas"] = self.momentos(p, tl["cenas"][p["ordem"]:])
        self.voz_fim = tl["cenas"][-1]["voz_fim_s"]
        self.curtir = tl["cenas"][curtir]["voz_inicio_s"]

    def momentos(self, p, cenas):
        """Cada momento do desenho acompanha a mesma fala do vídeo longo. O que ela cortou acontece na fala seguinte."""
        minhas = [self.pt_de.get((c["capitulo"], c["legenda"]), c["legenda"]) for c in cenas[:len(p["reais"])]]
        antes = [x for c in ROTEIRO for k, x in c["falas"] if k == p["quadro"]]
        if not set(minhas) & set(antes):
            return p["reais"]
        r, prox = [], 1e9
        for x in reversed(antes):
            prox = p["reais"][minhas.index(x)] if x in minhas else prox
            r.append(prox)
        return r[::-1]

    def camera(self, p, t):
        x, k = p["camera"][0][2:]
        for n, a, x1, k1, *s in p["camera"][1:]:
            f = ease((t - p["reais"][n] - a) / (s[0] if s else .7)) if n < len(p["reais"]) else 0
            x, k = x + (x1 - x) * f, k + (k1 - k) * f
        return x, k

    def plano_(self, p, q):
        x, k = self.camera(p, (q - p["ini"]) / self.fps)
        self.c.save()
        self.c.clipRect(sk.Rect.MakeLTRB(0, TOPO, 720, 1280))
        sobe = 170 * ease((q / self.fps - self.voz_fim - .45) / .4)  # o painel final não cobre os personagens
        JANELA[:] = [x - 360 / k, x + 360 / k, 606 - (CHAO_TELA - sobe - TOPO) / k]
        self.c.translate(360 - x * k, CHAO_TELA - sobe - 606 * k)
        self.c.scale(k, k)
        super().plano_(p, q)
        self.c.restore()

    def quadro(self, q):
        i = next(n for n, p in enumerate(self.lista) if q < p["fim"])
        p, n, t = self.lista[i], round(.2 * self.fps), q / self.fps
        self.plano_(p, q)
        if i and q - p["ini"] < n:
            self.c.saveLayerAlpha(None, round(255 * (1 - ease((q - p["ini"] + 1) / (n + 1)))))
            self.plano_(self.lista[i - 1], p["ini"] - 1)
            self.c.restore()
        d, k = Pincel(self.c), next(n for n, c in enumerate(self.tl["cenas"]) if q < c["quadro_fim"] or c is self.tl["cenas"][-1])
        self.topo(d, *self.chamadas[k].split("|"))
        self.legendar(d, t)
        if 0 <= t - self.curtir < DURACAO_LIKE_S:
            self.no_app(lambda tela: convite_curtir(tela, t - self.curtir, self.cor))
        if t > self.voz_fim + .45:
            self.encerrar(d, t - self.voz_fim - .45)
        return self.sup.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]

    def topo(self, d, a, b):
        d.caixa(0, 0, 720, TOPO, arte.CORES[self.nome][0])
        d.caixa(57, 101, 225, 51, PAPEL)
        d.texto(169, 126, "@GatoDramaTV", 26, TINTA, 208)
        d.caixa(453, 101, 211, 51, TINTA)
        d.texto(558, 126, "HISTÓRIA REAL", 27, PAPEL, 192)
        d.texto(360, 236, a, 48, PAPEL, 560, 5)
        n = min(60, 60 * 545 / max(1, largura_do_texto(b, 60)))
        w = largura_do_texto(b, n) + 58
        x = 360 - w / 2
        d.pol([(x, 296), (720 - x, 292), (714 - x, 340), (720 - x, 389), (x, 396), (x + 6, 345)], VERMELHO)
        d.texto(360, 342, b, n, PAPEL, w, 1)

    def legendar(self, d, t):
        for c in self.tl["cenas"]:
            if c["voz_inicio_s"] - .05 <= t < c["voz_fim_s"] + .12:
                partes = c["legenda"].split("|")  # a divisão do roteiro vale quando cabe na tela
                if len(c["legenda"]) <= 30 or max(map(len, partes)) > 31:
                    partes = blocos(c["legenda"])
                fala, total, fim = c["voz_fim_s"] - c["voz_inicio_s"], sum(map(len, partes)), c["voz_inicio_s"]
                for n, s in enumerate(partes):
                    fim += fala * len(s) / total
                    if t < fim or n == len(partes) - 1:
                        w = min(500, largura_do_texto(s, 37)) + 44
                        d.caixa(360 - w / 2, 1112, w, 61, "#342831e6", 16)
                        d.texto(360, 1142, s, 37, PAPEL, w - 40)
                        return

    def encerrar(self, d, s):
        e = ease(s / .4)
        y = 1290 - 290 * e
        d.caixa(150, y - 49, 420, 42, TINTA, 9)
        d.texto(360, y - 28, ("Source: " if INGLES else "Fonte: ") + CREDITO[self.nome], 24, PAPEL, 396)
        d.caixa(-10, y, 740, 310, AZUL, 34, TINTA, 5)
        d.texto(360, y + 40, "Inscreva-se no", 36, PAPEL, 560)
        d.texto(360, y + 86, "GatoDramaTV", 52, OURO, 560)
        toque = sum(ease(pulso(s, x, .16)) for x in (.6, 1.0, 1.7, 2.1))
        self.no_app(lambda tela: patinha(tela, 180, (y + 222) / 2 + 6 * toque, 90, e * .95, self.cor))

    def no_app(self, pintar):
        self.c.save()
        self.c.scale(2, 2)
        pintar(Tela(self.c))
        self.c.restore()
