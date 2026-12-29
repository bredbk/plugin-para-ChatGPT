"""As mesmas cenas de bebes_arte.py, com o que está escrito nelas em inglês."""
import longo_base as base
from bebes_arte import *  # noqa: F401,F403
from bebes_arte import RESPIRO  # noqa: F401
from bebes_en_roteiro import LETREIROS

_texto, _largura = base.Pincel.texto, base.largura_do_texto


MENOR = {"INSCRITO": .76, "MIAU!": .86}  # palavras que ficam mais largas em inglês e encostariam no desenho


def _escreve(self, x, y, s, tamanho, *a, **k):
    return _texto(self, x, y, LETREIROS.get(s, s), tamanho * MENOR.get(s, 1), *a, **k)


base.Pincel.texto = _escreve
base.largura_do_texto = lambda s, *a, **k: _largura(LETREIROS.get(s, s), *a, **k)
