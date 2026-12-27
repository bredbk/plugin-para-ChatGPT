from types import SimpleNamespace
import numpy as np
from estudio.voz import entonacao as e

def test_intencoes():
    assert e.direcao({'texto':{'pt':'“Você perdeu uma gata?”'}})=='pergunta'
    assert e.direcao({'texto':{'pt':'Em inglês, quer dizer morango!'}})=='explicacao'
    assert e.direcao({'texto':{'pt':'A foto chegou.'}})=='natural'
    assert e.direcao({'texto':{'pt':'Já voltou?'},'tom_pt':'natural'})=='natural'

def test_fixacao_de_tomada():
    chamadas=[]
    def gerar(i):
        chamadas.append(i)
        return SimpleNamespace(y=np.ones(50))
    f=e.selecionar({'tom_pt':'explicacao','tomada':{'pt':3}},gerar,8)
    assert chamadas==[3]
    assert np.allclose(f.y,10**(-1.4/20))

def test_pergunta(monkeypatch):
    monkeypatch.setattr(e,'medidas',lambda f:[135,130,[95,176,238,175][f.i]])
    def gerar(i):
        return SimpleNamespace(i=i,caracteres_por_s=16,problemas=['ruido'] if i==3 else [])
    f=e.selecionar({'tom_pt':'pergunta'},gerar,4)
    assert f.i==1

def test_trecho_curto():
    assert len(e.curva(np.zeros(80),24000))==0



def test_fim_grave_nao_vira_subida():
    """Harmônico forte no fim da fala: 107 Hz não pode ser lido como 214."""
    from types import SimpleNamespace

    import numpy as np

    from estudio.voz.entonacao import aviso_pergunta, medidas

    sr = 24000
    hz = np.concatenate([np.full(sr, 157.0), np.linspace(157, 107, sr // 3), np.full(sr // 5, 107.0)])
    fase = 2 * np.pi * np.cumsum(hz) / sr
    forte = np.linspace(0.5, 3, len(hz))
    fala = SimpleNamespace(y=0.1 * (np.sin(fase) + forte * np.sin(2 * fase)), sr=sr)
    medio, anterior, final = medidas(fala)
    assert 145 < medio < 170 and final < 120 and final < anterior
    assert "descendo" in aviso_pergunta({"texto": {"pt": "Só mais cinco?"}}, fala)
    assert aviso_pergunta({"texto": {"pt": "Só mais cinco."}}, fala) is None
