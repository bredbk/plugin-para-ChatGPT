import pytest
import skia as sk
from estudio import capas


@pytest.mark.parametrize("nome", capas.NOMES + list(capas.ESPECIAIS))
def test_capa_exemplo(nome):
    superficie = sk.Surface(216, 384)
    canvas = superficie.getCanvas()
    canvas.scale(.3, .3)
    capas.desenhar(canvas, nome)
    assert superficie.toarray()[:, :, 3].mean() > 240
