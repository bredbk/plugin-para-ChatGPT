"""Medidas de arte em centímetros no mesmo plano frontal. Y cresce para baixo.

Base de ``geometria_cena.py`` do projeto GatoDramaTV (estudo de escala da porta do Flame).
"""

from dataclasses import dataclass
from math import acos, atan2, cos, degrees, hypot, sin

PX_CM = 2.4  # adulto de 1,74 m = 418 unidades do palco de 720 × 1280


def piso_x(x, y, desloc, *, centro=360, horizonte=950, abertura=0.32, altura=330):
    """Projeta o piso e a base dos objetos da mesma rua com a mesma câmera.

    x é a posição no cenário. y é o ponto de apoio na tela. Aplique o
    deslocamento só aqui, sem compensações independentes no sprite.
    """
    return centro + (x - desloc - centro) * (1 + abertura * (y - horizonte) / altura)


def ease(t):
    """Curva de quinto grau: velocidade e aceleração zeradas nas pontas."""
    t = max(0.0, min(1.0, t))
    return t * t * t * (10 + t * (-15 + 6 * t))


@dataclass(frozen=True)
class Caixa:
    x: float
    y: float
    largura: float
    altura: float

    def contem(self, b, folga=0):
        return (self.x + folga <= b.x and self.y + folga <= b.y
                and b.x + b.largura + folga <= self.x + self.largura
                and b.y + b.altura + folga <= self.y + self.altura)

    def separada(self, b, folga=0):
        return (self.x + self.largura + folga <= b.x or b.x + b.largura + folga <= self.x
                or self.y + self.altura + folga <= b.y or b.y + b.altura + folga <= self.y)


@dataclass(frozen=True)
class Porta:
    """Porta residencial: folha de 90 × 210 cm, maçaneta a 100 cm e fechadura 13 cm abaixo."""

    centro: float
    piso: float = 944
    largura: float = 90
    altura: float = 210
    macaneta: float = 100
    fechadura: float = 87
    recuo: float = 9

    def folha(self):
        w, h = self.largura * PX_CM, self.altura * PX_CM
        return Caixa(self.centro - w / 2, self.piso - h, w, h)

    def ponto(self, recuo, h, abertura=0.0):
        """Ponto da folha (recuo e altura em cm) com a folha girada: 0 fechada, 1 aberta."""
        ang = 1.32 * abertura  # radianos; a dobradiça fica à direita
        f = self.folha()
        longe = (self.largura - recuo) * PX_CM
        escala = 1 + 0.13 * sin(ang) * longe / f.largura
        meio = self.piso - 125 * PX_CM  # altura dos olhos: a base desce e o topo sobe pouco
        return f.x + f.largura - longe * cos(ang), meio + (self.piso - h * PX_CM - meio) * escala

    def conferir(self):
        """Mesmos critérios do estudo: proporção, altura da maçaneta e ferragens separadas."""
        if not 0.36 <= self.largura / self.altura <= 0.51 or not 0.43 <= self.macaneta / self.altura <= 0.53:
            raise ValueError("Proporção fora do perfil da porta residencial")
        disco = lambda h, r: Caixa(self.recuo - r, self.altura - h - r, 2 * r, 2 * r)  # noqa: E731
        m, f = disco(self.macaneta, 4), disco(self.fechadura, 3.5)
        if not all(Caixa(0, 0, self.largura, self.altura).contem(p, 1) for p in (m, f)):
            raise ValueError("Ferragem fora da folha")
        if not m.separada(f, 2) or f.y < m.y:
            raise ValueError("Ferragens sobrepostas, invertidas ou próximas demais")
        return True


def braco(dx, dy, a=44.0, b=44.0):
    """Ângulos (manga, antebraço), da vertical para fora, para a mão chegar em (dx, dy) a partir do ombro.

    O comprimento dos segmentos não muda. Alvo longe demais: o braço aponta para ele.
    """
    d = max(24.0, min(a + b - 1.5, hypot(dx, dy)))
    direcao = degrees(atan2(dx, dy))
    abre = degrees(acos(max(-1, min(1, d / (2 * a))))) if a == b else 0
    return direcao - abre, direcao + abre


def limitar(dx, dy, alcance):
    """Encurta o gesto até o alcance do personagem, na mesma direção."""
    d = hypot(dx, dy)
    k = min(1.0, alcance / d) if d else 1.0
    return dx * k, dy * k
