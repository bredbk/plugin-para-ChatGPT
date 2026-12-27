"""Regressões de focinho dos gatos no visual Scarlett."""
import unittest

import numpy as np
import skia as sk

from estudio.episodio import Ator, Movimento
from estudio.poses import pose
from estudio.scarlett import Gato, Pincel


def focinho(t, voz, acao="parar", emocao="feliz", olhar=0, pelagem="malhado", topo=266):
    gato = Gato(Ator(tipo="gato", cor="#89796c", pelagem=pelagem))
    m = Movimento(ator="g", de=.5, ate=.5, acao=acao, emocao=emocao)
    q = pose("parar", "feliz", 0, 0, 2)
    sup = sk.Surface(492, 400)
    gato.cabeca(Pincel(sup.getCanvas()), t, m, q, voz, {"olhar": olhar}, t, 2)
    return sup.toarray()[topo:318, 214+olhar:278+olhar, :3].copy()


class Focinho(unittest.TestCase):
    def test_faixa_do_rajado_acompanha_o_nariz(self):
        for emocao in ("triste", "feliz"):
            base = focinho(.3, 0, emocao=emocao, pelagem="rajado", topo=190)
            for olhar in (-13, 0, 13):
                virou = focinho(.55, 1, emocao=emocao, olhar=olhar, pelagem="rajado", topo=190)
                np.testing.assert_array_equal(base, virou)

    def test_sorriso_fechado_sem_oscilacao(self):
        base = focinho(0, 0)
        for t in (.2, .55, .9, 1.6):
            for voz in (0, .5, 1):
                self.assertTrue(np.array_equal(base, focinho(t, voz)))

    def test_miado_independente_da_voz(self):
        def miar(t, voz):
            return focinho(t, voz, "miar", "curioso")
        self.assertTrue(np.array_equal(miar(.55, 0), miar(.55, 1)))
        self.assertFalse(np.array_equal(miar(.55, 0), miar(.1, 1)))
        self.assertTrue(np.array_equal(miar(.1, 0), miar(1, 1)))

    def test_eixo_e_simetria(self):
        base = focinho(.3, 0)
        self.assertTrue(np.array_equal(base, focinho(.3, 0, olhar=13)))
        self.assertLess(np.abs(base.astype(float)-base[:, ::-1]).mean(), 2)


if __name__ == "__main__":
    unittest.main()
