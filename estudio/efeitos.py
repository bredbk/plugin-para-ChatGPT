"""Sons curtos que acompanham a ação do visual scarlett. Tudo sintetizado, sem arquivos de terceiros.

Só tons com altura definida. Ruído de sopro soa como chiado no celular e não entra aqui, nem na troca
de cena (decisão do dono em 22/12/2026).
"""

from math import pi

import numpy as np

from .scarlett import contato, entrada_pela_porta, tempos_entrada

SR = 48000


def compor_efeitos(ep, tl):
    n = round(tl["quadros"] / tl["fps"] * SR)
    y = np.zeros(n)

    def tom(ini, hz, dur, amp, queda=8.0, desliza=0.0):
        i = int(ini * SR)
        t = np.arange(max(0, min(int(dur * SR), n - i))) / SR
        if len(t):
            y[i:i + len(t)] += (amp * np.sin(2 * pi * (hz * t + desliza * t * t / 2)) * np.minimum(1, t * 90)
                                * np.exp(-queda * t) * np.minimum(1, (dur - t) * 40))

    for cena, c in zip(ep.cenas, tl["cenas"]):
        ini, dur = c["inicio_s"], c["fim_s"] - c["inicio_s"]
        toque = ini + contato(cena, dur)
        acoes = {m.acao for m in cena.elenco}
        if ep.id == "winnie":
            if cena.id=="lares":
                for j in range(5):
                    tom(ini+dur*(.13+.155*j),605+j*97,.19,.057,13)
            if cena.id=="saude":
                for dt in (.49,.56,.75,.82):
                    tom(ini+dt*dur,118,.115,.069,24,-203)
            if cena.id=="dias":
                for dt in (.15,.32,.49,.66,.83):
                    tom(ini+dt*dur,697,.043,.04,38,-3200)
            if cena.id in ("virada","ultima"):
                tom(ini+.27,740,.88,.045,4)
                tom(ini+.28,1482,.58,.021,6)
            if cena.id=="bola":
                for dt in (.35,.64,.82):
                    tom(ini+dt*dur,460,.095,.080,24,-1460)
            if cena.id=="colo":
                i=int((ini+.48)*SR)
                v=np.arange(min(int(dur*SR),n-i))/SR
                onda=2*pi*(25*v+.2*np.sin(5*v))
                y[i:i+len(v)]+=np.sin(pi*v/dur)**2*(.5+.5*np.cos(onda))**3*(.095*np.sin(4*onda)+.05*np.sin(7*onda))
        if ep.id == "chamine":
            if cena.id in ("som","quem"):
                from .chamine import miado
                m = miado(SR, .49 if cena.id=="som" else .38, 1 if cena.id=="som" else .93)
                k = int((ini+dur-.045)*SR)-len(m)
                y[k:k+len(m)] += m
            if cena.id in ("mia","noite"):
                for j in range(3):
                    tom(ini+.18+.15*j, (1568,1976,2349)[j],.47,.048,6)
            if cena.id == "abrir":
                for f in (.24,.80):
                    tom(ini+dur*f,288,.1,.107,23,-188)
                    tom(ini+dur*f+.038,765,.14,.045,19)
            if cena.id == "outro":
                tom(ini+dur*.55,932,.47,.07,7)
                tom(ini+dur*.62,1175,.45,.055,7)
            if cena.id == "marcas":
                for j in range(5):
                    tom(ini+dur*(.19+.133*j),350+j*45,.096,.068,25,321)
        if ep.id == "victor":
            if cena.id == "duas":
                for h,fr in ((.18,984),(.52,662)):
                    tom(ini+dur*h,fr,.32,.067,9)
            if cena.id == "toque":
                tom(ini+dur*.36,1280,.31,.12,10)
                for k,h in enumerate((.57,.73,.84)):
                    tom(ini+dur*h,325+k*88,.115,.11/(1+k),18,-660)
            if cena.id in ("ideia","lembranca"):
                tom(ini+dur*.57,1174,.5,.078,7)
                tom(ini+dur*.64,1568,.51,.046,6)
            if cena.id == "roda":
                for j in range(6):
                    tom(ini+dur*(.18+.105*j),399+j*61,.13,.049,15,170)
            if cena.id == "baixo":
                tom(ini+dur*.61,445,.21,.077,12,-890)
        if ep.id == "presepio":
            if cena.id in ("bigodes","gato","cama"):
                for j,hz in enumerate((784,988,1175)):
                    tom(ini+.22+.18*j,hz,.65,.064,6)
            if cena.id == "risada":
                tom(ini+dur*.69,423,.065,.19,34,-1700)
                tom(ini+dur*.72,689,.085,.13,28,-950)
            if cena.id == "foto":
                for j in range(3):tom(ini+dur*(.25+j*.17),522+131*j,.20,.072,11)
        if ep.id == "strawberry":
            if cena.id in ("morango","reencontro"):
                for j, hz in enumerate((784, 988, 1175, 1568)):
                    tom(ini+.1+.15*j,hz,.86,.066,5.3)
            if cena.id == "dezembro":
                tom(ini+1.5,895,.19,.08,14)
            if cena.id in ("pista","resposta"):
                tom(ini+.29,740,.34,.09,8)
                tom(ini+.42,988,.42,.08,7)
            if cena.id == "colo":
                # Ronrom discreto e pulsado no intervalo antes do convite.
                i=int((ini+dur*.59)*SR)
                u=np.arange(min(int(1.6*SR),n-i))/SR
                fase=2*pi*(25*u+.17*np.sin(5*u))
                env=np.sin(pi*u/1.6)**2 * (.5+.5*np.cos(fase))**3
                y[i:i+len(u)]+=env*(.12*np.sin(4*fase)+.06*np.sin(7*fase))
        if "pular" in acoes:
            tom(toque - 0.30, 300, 0.24, 0.10, 6, 900)
            tom(toque + 0.33, 120, 0.12, 0.32, 24, -300)
        if "preso" in acoes:
            for k in range(2):
                tom(ini + 0.5 + 0.34 * k, 196 - 22 * k, 0.4, 0.10, 6)
        if acoes & {"andar", "correr", "entrar", "deitar"}:
            passo = 0.21 if "correr" in acoes else 0.35
            inicio, janela = 0.15, 0.7 * dur
            if entrada_pela_porta(cena):
                _, _, livre, fim = tempos_entrada(dur)
                inicio, janela = livre + 0.15, fim - livre
            for k in range(int(janela / passo)):
                tom(ini + inicio + k * passo, 190 + 45 * (k % 2), 0.07, 0.10, 38)
        if cena.objeto == "portao_abrindo":
            tom(ini + 0.12, 130, 1.1, 0.10, 1.2, 60)
        if "alcançar" in acoes:
            tom(toque, 620, 0.10, 0.14, 26)
        if acoes & {"abraçar", "segurar"}:
            for k, hz in enumerate((523, 659, 784)):
                tom(ini + 0.3 + 0.13 * k, hz, 0.7, 0.13, 5)
        if cena.objeto == "porta_abrindo":
            tom(toque + 0.03, 540, 0.10, 0.22, 24)
            abrir = ini + tempos_entrada(dur)[1] if entrada_pela_porta(cena) else toque + 0.14
            tom(abrir, 210, 0.5, 0.10, 5, 160)
        if "resgatar" in acoes:
            for k, hz in enumerate((523, 659, 784)):
                tom(toque + 0.62 + 0.13 * k, hz, 0.7, 0.13, 5)
        if cena.objeto in ("ambulancia", "caminhao", "caminhao_bueiro"):
            for k in range(3):
                tom(ini + 0.1 + 0.3 * k, 640 if k % 2 else 520, 0.28, 0.07, 2)
        if cena.objeto == "trem":
            for hz in (311, 392):
                tom(ini + 0.2, hz, 0.8, 0.09, 2)
    like = ep.cena_do_like()
    for c in tl["cenas"]:
        if c["id"] == like:
            for k, dt in enumerate((0.7, 1.2)):
                tom(c["inicio_s"] + 0.3 + dt, 880 + 220 * k, 0.16, 0.10, 14)
    fim = tl.get("quadro_encerramento", tl["quadros"]) / tl["fps"]
    if ep.convites.inscrever:
        for k, hz in enumerate((659, 988)):
            tom(fim + 0.12 + 0.12 * k, hz, 0.7, 0.13, 5)
    return y.astype(np.float32)
