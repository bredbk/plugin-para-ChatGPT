"""Poses em unidades do palco. Os tempos são em segundos, inclusive nas prévias."""

from dataclasses import dataclass
from math import cos, pi, sin


def suave(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pulso(t, centro, raio):
    return suave(1 - abs(t - centro) / raio)


def piscar(t):
    # Fecha rápido e reabre devagar. Uma pequena variação evita o efeito de metrônomo.
    fase = t % 5.6
    centro = 0.64 if fase < 2 else 3.18
    return pulso(fase, centro, 0.075 if fase < centro else 0.12)


@dataclass(frozen=True)
class Pose:
    passo: float
    levantar: float
    altura: float
    compressao: float
    recolher: float
    inclinacao: float
    olhar: float
    orelhas: float
    aceno: float


def pose(acao, emocao, t, local, duracao):
    """t inclui a fase do ator. Ações compartilhadas usam o relógio local da cena."""
    correndo = acao == "correr"
    andando = acao in ("andar", "correr", "abraçar")
    intensidade = suave(local / 0.2) * suave((duracao - local) / 0.25)
    fase = t * (15 if correndo else 9)
    passo = sin(fase) * intensidade if andando else 0
    levantar = cos(fase) * intensidade if andando else 0
    altura = passo**2 * (5 if correndo else 2)
    compressao = recolher = aceno = 0.0
    if acao == "pular":
        # Antecipação e pouso em torno de um único arco balístico.
        # Limitar o voo evita deixar o personagem suspenso em falas longas.
        janela = min(duracao, 1.16)
        p = (local - (duracao - janela) / 2) / janela
        voo = min(1, max(0, (p - 0.2) / 0.56))
        altura = 70 * 4 * voo * (1 - voo)
        recolher = sin(pi * voo)
        compressao = (
            0.10 * pulso(p, 0.13, 0.07)
            - 0.04 * pulso(p, 0.25, 0.09)
            + 0.12 * pulso(p, 0.81, 0.08)
            - 0.025 * pulso(p, 0.92, 0.07)
        )
    elif acao == "acenar":
        aceno = intensidade * (0.8 + 0.2 * sin(10 * t))

    if acao == "dormir":
        return Pose(0, 0, 0, 0, 0, 2, 0, -4, 0)

    reacao = pulso(local, min(0.48, 0.4 * duracao), 0.32)
    inclinacao = 2 * sin(2 * t) + 3 * passo - 5 * recolher
    olhar = 0.7 * sin(2.4 * t) + reacao
    orelhas = 2 * cos(4 * t) - 3 * passo - 5 * recolher
    if emocao == "curioso":
        inclinacao += 9 * reacao + 3 * sin(2 * t)
        orelhas += 5 * reacao
    elif emocao in ("triste", "preocupado"):
        inclinacao -= 6 * reacao
        orelhas -= 5 + 3 * reacao
    elif emocao == "assustado":
        inclinacao -= 7 * reacao
        orelhas += 6 * reacao
        olhar += 0.8
    elif emocao == "feliz":
        inclinacao += 5 * reacao
        orelhas += 3 * reacao
    return Pose(passo, levantar, altura, compressao, recolher, inclinacao, olhar, orelhas, aceno)
