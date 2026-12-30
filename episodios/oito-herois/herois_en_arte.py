"""As mesmas cenas de herois_arte.py, com o que está escrito nelas em inglês."""
import herois_arte as arte
import longo_base as base
from herois_arte import *  # noqa: F401,F403
from herois_arte import MIADOS, RESPIRO  # noqa: F401
from herois_en_roteiro import LETREIROS

_texto, _largura = base.Pincel.texto, arte.largura_do_texto


def escrito(s):
    return LETREIROS.get(s, s)


base.Pincel.texto = lambda self, x, y, s, *a, **k: _texto(self, x, y, escrito(s), *a, **k)
base.largura_do_texto = arte.largura_do_texto = lambda s, *a, **k: _largura(escrito(s), *a, **k)
