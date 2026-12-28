"""Teste da passagem da porta, com o roteiro da V2 em três velocidades."""
import unittest
from pathlib import Path
import json
from estudio.scarlett import DiretorScarlett, abertura_entrada, tempos_entrada
from estudio.episodio import Episodio
from estudio.geometria import Porta

class Entrada(unittest.TestCase):
    def test_porta_larry(self):
        raiz = Path(__file__).resolve().parents[1]
        ep = Episodio.model_validate_json((raiz/"estudio/exemplos/larry-v2.json").read_text("utf-8-sig"))
        i = next(i for i,c in enumerate(ep.cenas) if c.id=="casa")
        cena = ep.cenas[i]
        m = next(m for m in cena.elenco if m.acao=="entrar")
        tl = {"fps": 60, "idioma": "pt", "quadros": 240, "cenas": [], "boca": [0.0] * 240}
        dr = DiretorScarlett(ep,tl,720)
        p = Porta(cena.posicao*720)
        for dur in (1.5, 2.45, 4.0):
            _, inicio, livre, fim = tempos_entrada(dur)
            for q in range(round(dur*60)):
                t = q/60
                dr.c.clear(0)
                x,y,k,_ = dr.ator(m,i,t,t,dur,0,0)
                if t <= livre:
                    self.assertEqual(y,926)
                    self.assertAlmostEqual(x,(p.folha().x+p.ponto(0,0,1)[0])/2)
                    a = dr.sup.toarray()[:,:,3]
                    limite = int(p.ponto(0,0,abertura_entrada(t,dur))[0])
                    self.assertFalse(a[:,limite:].any())
                    if t <= inicio:
                        self.assertFalse(a.any())
                elif t >= fim:
                    self.assertAlmostEqual(x,m.ate*720)
                    self.assertAlmostEqual(y,dr.chao(m,cena))
                else:
                    self.assertEqual(abertura_entrada(t,dur),1)

if __name__=="__main__":
    unittest.main()
