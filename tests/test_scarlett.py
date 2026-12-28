"""Visual scarlett, metadados, licença da voz e envio agendado."""
import copy
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from estudio import licencas, producao
from estudio.efeitos import compor_efeitos
from estudio.episodio import Episodio
from estudio.fila import Fila
from estudio.publicacao import metadados, tamanho_das_tags, texto_para_colar
from estudio.scarlett import DiretorScarlett, blocos, chamada, soltura
from estudio.voz import gerar_voz
from estudio.voz.motores import SinteticoTTS

EXEMPLOS = Path(__file__).parents[1] / "estudio/exemplos"
QUILTY = json.loads((EXEMPLOS / "quilty.json").read_text(encoding="utf8"))
FLAME = json.loads((EXEMPLOS / "flame.json").read_text(encoding="utf8"))
AGORA = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)


def episodio(**campos):
    return Episodio.model_validate({**copy.deepcopy(QUILTY), **campos})


@pytest.fixture(autouse=True)
def modelos(tmp_path, monkeypatch):
    monkeypatch.setenv("ESTUDIO_MODELOS", str(tmp_path / "modelos"))


def linha(ep, pasta, idioma="pt"):
    return gerar_voz(ep.voz(), idioma, SinteticoTTS(), pasta, log=lambda *_: None)


# Contrato e desenho
def test_recursos_novos_exigem_o_visual():
    with pytest.raises(ValidationError, match="scarlett"):
        episodio(visual="simples")
    lua = Episodio.model_validate_json((EXEMPLOS / "lua.json").read_bytes())
    assert (lua.visual, lua.voz()["fps"], episodio().voz()["fps"]) == ("simples", 30, 60)


def test_duracao_do_convite_final(tmp_path):
    ep = episodio()
    tl = linha(ep, tmp_path)
    assert tl["quadros"] - tl["quadro_encerramento"] == round(ep.convites.duracao_s * 60)


def test_todas_as_combinacoes_desenham(tmp_path):
    from estudio.episodio import Cena, Movimento

    def opcoes(modelo, campo):
        return modelo.model_fields[campo].annotation.__args__

    dupla = {"preso", "resgatar", "segurar", "iluminar", "deitar"}  # pedem elenco próprio: têm testes separados
    acoes, emocoes = [a for a in opcoes(Movimento, "acao") if a not in dupla], opcoes(Movimento, "emocao")
    cenarios, objetos, climas = (opcoes(Cena, c) for c in ("cenario", "objeto", "clima"))
    pessoas = {"g": dict(tipo="gato", cor="#282939", pelagem="bicolor"),
               "m": dict(tipo="gato", cor="#e87c35", pelagem="malhado", coleira="#36ad96"),
               "l": dict(tipo="gato", cor="#888888"), "c": dict(tipo="cao", cor="#c9a27a"),
               "a": dict(tipo="adulto", cor="#a86f4c", acessorio="jaleco"),
               "k": dict(tipo="crianca", cor="#f0b98d", acessorio="oculos"), "b": dict(tipo="bebe", cor="#ffdaa9")}
    ids, cenas = list(pessoas), []
    for i in range(max(map(len, (acoes, emocoes, cenarios, objetos))) + 1):
        elenco = [dict(ator=ids[(i + j) % 7], de=0.25 + 0.5 * j, ate=0.25 + 0.5 * j, acao=acoes[(i + 4 * j) % len(acoes)],
                       emocao=emocoes[(i + j) % len(emocoes)]) for j in (0, 1)]
        objeto = objetos[i % len(objetos)]
        cenario = "rua" if "bueiro" in objeto else "quartel" if objeto == "portao_abrindo" else cenarios[i % len(cenarios)]
        cenas.append(dict(id=f"c{i}", texto=dict(pt="Uma cena de teste.", en="One test scene."), elenco=elenco,
                          cenario=cenario, objeto=objeto, clima=climas[i % 4]))
    ep = episodio(personagens=pessoas, cenas=cenas, convites={}, nomes_foneticos={})
    d = DiretorScarlett(ep, linha(ep, tmp_path), 90)
    quadros = [d.quadro((c["quadro_inicio"] + c["quadro_fim"]) // 2) for c in d.tl["cenas"]]
    assert all(q.shape == (160, 90, 3) and q.std() > 20 for q in quadros)
    assert len({q.tobytes() for q in quadros}) == len(quadros)


def test_emocao_muda_o_rosto(tmp_path):
    faces = []
    for emocao in ("feliz", "triste", "bravo"):
        dados = copy.deepcopy(QUILTY)
        dados["cenas"][3]["elenco"][0].update(emocao=emocao, acao="parar")
        ep = Episodio.model_validate(dados)
        tl = linha(ep, tmp_path / emocao)
        faces.append(DiretorScarlett(ep, tl, 180).quadro(tl["cenas"][3]["quadro_inicio"] + 60).astype(int))
    assert all(np.abs(faces[a] - faces[b]).max() > 60 for a, b in ((0, 1), (1, 2), (0, 2)))


def test_legenda_na_tela_tem_a_fala_inteira(tmp_path):
    ep = episodio()
    d = DiretorScarlett(ep, linha(ep, tmp_path), 90)
    for cena, faixa, trechos in zip(ep.cenas, d.tl["cenas"], d.trechos):
        assert " ".join(t[2] for t in trechos) == cena.texto.pt.replace("|", " ")
        assert trechos[0][0] == faixa["voz_inicio_s"] and trechos[-1][1] >= faixa["voz_fim_s"]
        assert all(a[1] == pytest.approx(b[0]) for a, b in zip(trechos, trechos[1:]))
    assert blocos("Sabe pra quê? Pra deixar o cachorro entrar!") == ["Sabe pra quê?", "Pra deixar o cachorro entrar!"]
    assert max(map(len, blocos("Num abrigo do Texas, os funcionários encontravam a porta aberta."))) <= 30


def test_chamada_usa_o_texto_quando_vazia():
    ep = episodio()
    ep.cenas[0].chamada = None
    assert chamada(ep.cenas[0], "pt") == ("QUEM SOLTAVA OS GATOS", "DO ABRIGO TANTAS VEZES?")


def test_bracos_em_repouso_ficam_na_vertical():
    from estudio.episodio import Ator, Movimento
    from estudio.poses import pose
    from estudio.scarlett import Humano

    h = Humano(Ator(tipo="adulto", cor="#ffdcab"))
    m = Movimento(ator="a", de=0.5, ate=0.5, emocao="feliz")
    q = pose("parar", "feliz", 1, 1, 3)
    assert h.gesto(1, m, 1, dict(alcance=0, abraco=0, atraso=0, olhar=0, alvo=(0, 0)), q) == ((0, 0), (0, 0))


# Movimento e proporção
def observar(cena, pasta, monkeypatch, **mudancas):
    """Posições e gestos do primeiro ator em todos os quadros da cena."""
    dados = copy.deepcopy(QUILTY)
    dados["cenas"][cena].update(mudancas)
    ep = Episodio.model_validate(dados)
    d = DiretorScarlett(ep, linha(ep, pasta), 90)
    faixa, visto = d.tl["cenas"][cena], []
    obj = d.atores[ep.cenas[cena].elenco[0].ator]
    original = type(obj).desenhar

    def espiar(self, c, s, m, q, boca, extra, local, dur):
        if self is obj:
            mt = c.getTotalMatrix()
            px, py = self.OMBRO[0] + extra["alvo"][0] * extra["alcance"], self.OMBRO[1] + extra["alvo"][1] * extra["alcance"]
            ponto = mt.mapXY(px, py)
            pes = mt.mapXY(*self.pes)
            visto.append(dict(t=local, passo=q.passo, mao=(ponto.x() * 8, ponto.y() * 8), pes=(pes.x() * 8, pes.y() * 8),
                              alcance=extra["alcance"], alvo=extra["alvo"]))
        return original(self, c, s, m, q, boca, extra, local, dur)

    monkeypatch.setattr(type(obj), "desenhar", espiar)
    for q in range(faixa["quadro_inicio"] + 12, faixa["quadro_fim"]):
        d.quadro(q)
    monkeypatch.undo()
    return d, ep.cenas[cena], faixa, visto


@pytest.mark.parametrize("cena", [4, 7])  # pulo na maçaneta e toque sobre o móvel
def test_pata_encosta_na_macaneta_antes_de_abrir(cena, tmp_path, monkeypatch):
    from estudio.geometria import Porta
    from estudio.scarlett import contato

    d, c, faixa, visto = observar(cena, tmp_path, monkeypatch, camera="fixa")
    porta = Porta(720 * c.posicao)
    alvo = porta.ponto(porta.recuo, porta.macaneta)
    toque = contato(c, faixa["fim_s"] - faixa["inicio_s"])
    v = min(visto, key=lambda v: abs(v["t"] - toque))
    assert v["alcance"] > 0.95
    assert np.hypot(v["mao"][0] - alvo[0], v["mao"][1] - alvo[1]) < 32


def test_pata_solta_tem_alcance_curto(tmp_path, monkeypatch):
    from estudio.scarlett import Gato

    _, _, _, visto = observar(7, tmp_path, monkeypatch)
    assert max(np.hypot(*v["alvo"]) for v in visto) <= Gato.ALCANCE + 1e-6


def test_movimento_e_continuo(tmp_path, monkeypatch):
    """A velocidade muda aos poucos. No pulo, o impulso e o pouso são secos só na vertical."""
    for cena in (1, 2, 4):
        _, _, _, visto = observar(cena, tmp_path / str(cena), monkeypatch, camera="fixa")
        pes = np.array([v["pes"] for v in visto])
        vel = np.diff(pes, axis=0)
        muda = np.abs(np.diff(vel, axis=0))
        if cena == 4:  # tira só o impulso da saída do chão; no alto e no pouso não há tranco lateral
            muda = np.sort(muda[:, 0])[:-2]
        assert muda.max() < 6, cena


def test_parado_nao_da_passos(tmp_path, monkeypatch):
    _, _, _, visto = observar(1, tmp_path, monkeypatch)
    assert max(abs(v["passo"]) for v in visto) > 0.8
    assert abs(visto[-1]["passo"]) < 0.02


def test_proporcao_da_porta_e_do_elenco(tmp_path):
    from dataclasses import replace

    from estudio.geometria import PX_CM, Porta, braco

    p = Porta(500)
    assert p.conferir()
    for errado in (dict(macaneta=30), dict(fechadura=99), dict(recuo=1), dict(largura=143)):
        with pytest.raises(ValueError):
            replace(p, **errado).conferir()
    ep = episodio()
    d = DiretorScarlett(ep, linha(ep, tmp_path), 90)
    cena = ep.cenas[6]  # adulto e gato juntos
    adulto, gato = (d.escala(m, cena) * d.atores[m.ator].altura for m in cena.elenco)
    assert 160 < adulto / PX_CM < 190 and 0.55 < gato / adulto < 0.75
    a, b = braco(60, 30)
    ang = np.radians([a, b])
    assert (44 * np.sin(ang).sum(), 44 * np.cos(ang).sum()) == pytest.approx((60, 30), abs=0.5)


def test_efeitos_cobrem_o_video(tmp_path):
    ep = episodio()
    tl = linha(ep, tmp_path)
    y = compor_efeitos(ep, tl)
    assert len(y) == round(tl["quadros"] / 60 * 48000) and np.isfinite(y).all() and np.abs(y).max() > 0.05


def test_efeitos_sem_chiado(tmp_path):
    """Nada de ruído: a energia fica nos tons graves e médios, e a troca de cena não tem som próprio."""
    for dados in (QUILTY, FLAME):
        ep = Episodio.model_validate(dados)
        y = compor_efeitos(ep, linha(ep, tmp_path / ep.id))
        espectro = np.abs(np.fft.rfft(y)) ** 2
        hz = np.fft.rfftfreq(len(y), 1 / 48000)
        assert espectro[hz > 3000].sum() < 1e-3 * espectro.sum()
    parado = episodio()
    parado.convites.curtir = parado.convites.inscrever = False
    for c in parado.cenas:
        c.objeto = "nenhum"
        for m in c.elenco:
            m.acao = "parar"
    assert not compor_efeitos(parado, linha(parado, tmp_path / "parado")).any()


def test_trilha_sem_pratos():
    from estudio.producao import trilha
    from estudio.trilha import compor

    def agudo(y):
        e = np.abs(np.fft.rfft(y)) ** 2
        return e[np.fft.rfftfreq(len(y), 1 / 48000) > 6000].sum() / e.sum()

    com, sem = (compor(7, "divertido", 8, pratos=p) for p in (True, False))
    assert agudo(sem) < 0.1 * agudo(com)
    tl = dict(cenas=[])
    lua = Episodio.model_validate_json((EXEMPLOS / "lua.json").read_bytes())
    assert (trilha(episodio(), tl)["pratos"], trilha(lua, tl)["pratos"]) == (False, True)


# Resgate e colo
def flame(cena, **mudancas):
    dados = copy.deepcopy(FLAME)
    dados["cenas"][cena].update(mudancas)
    return Episodio.model_validate(dados)


@pytest.mark.parametrize("mudancas, erro", [
    (dict(objeto="nenhum"), "bueiro"),
    (dict(cenario="casa"), "rua"),
    (dict(elenco=[dict(ator="davi", de=0.5, ate=0.5, acao="resgatar")]), "único animal"),
    (dict(elenco=[dict(ator="flame", de=0.5, ate=0.5, acao="resgatar")]), "adulto ou criança"),
    (dict(elenco=[dict(ator="davi", de=0.5, ate=0.5, acao="preso")]), "gato ou cão"),
    (dict(elenco=[dict(ator="davi", de=0.5, ate=0.5, acao="deitar")]), "gato ou cão"),
])
def test_resgate_recusa_elenco_errado(mudancas, erro):
    with pytest.raises(ValidationError, match=erro):
        flame(7, **mudancas)


@pytest.mark.parametrize("bicho", ["gato", "cao"])
def test_resgate_e_continuo_e_termina_no_chao(bicho, tmp_path, monkeypatch):
    from estudio.scarlett import BUEIRO_B, BUEIRO_Y, VOO_S

    dados = copy.deepcopy(FLAME)
    dados["personagens"]["flame"]["tipo"] = bicho
    ep = Episodio.model_validate(dados)
    d = DiretorScarlett(ep, linha(ep, tmp_path), 90)
    faixa, obj, visto = d.tl["cenas"][7], d.atores["flame"], []
    original = type(obj).desenhar

    def espiar(self, c, s, m, q, boca, extra, local, dur):
        pes = c.getTotalMatrix().mapXY(*self.pes)
        visto.append((local, pes.x() * 8, pes.y() * 8, c.getTotalMatrix().getScaleX() * 8))
        return original(self, c, s, m, q, boca, extra, local, dur)

    monkeypatch.setattr(type(obj), "desenhar", espiar)
    for q in range(faixa["quadro_inicio"] + 12, faixa["quadro_fim"]):
        d.quadro(q)
    v = np.array(visto)
    solta = soltura(faixa["fim_s"] - faixa["inicio_s"])
    passo = np.hypot(*np.diff(v[:, 1:3], axis=0).T)
    assert passo.max() < 22  # sem salto de posição entre quadros, inclusive na soltura
    assert np.abs(np.diff(v[:, 3])).max() < 0.03  # o tamanho não muda de repente
    fim = v[v[:, 0] > solta + VOO_S + 0.3]
    assert np.ptp(fim[:, 1:3], axis=0).max() < 0.5  # pousou e ficou
    assert fim[0, 2] > BUEIRO_Y + BUEIRO_B and fim[0, 1] > 540  # no piso, ao lado do vão
    nas_maos = v[abs(v[:, 0] - solta + 0.2) < 0.05]
    assert nas_maos[0, 2] <= BUEIRO_Y + BUEIRO_B + 8  # solta quando já está na altura da borda


def test_deitar_chega_andando_e_se_acomoda(tmp_path, monkeypatch):
    ep = flame(5, objeto="nenhum", elenco=[dict(ator="flame", de=0.25, ate=0.55, acao="deitar", emocao="feliz")])
    d = DiretorScarlett(ep, linha(ep, tmp_path), 90)
    faixa, obj, visto = d.tl["cenas"][5], d.atores["flame"], []

    def espiar(self, c, s, m, q, boca, extra, local, dur):
        visto.append((local / dur, c.getTotalMatrix().mapXY(*self.pes).x() * 8, q.compressao))

    monkeypatch.setattr(type(obj), "desenhar", espiar)
    for q in range(faixa["quadro_inicio"] + 12, faixa["quadro_fim"]):
        d.quadro(q)
    p, x, baixa = np.array(visto).T
    parado = p > 0.56
    assert x[-1] - x[0] > 60 and np.ptp(x[parado]) < 1  # chega andando e não desliza deitado
    assert baixa[-1] > baixa[~parado][-1] + 0.25 and np.abs(np.diff(baixa)).max() < 0.04  # desce sem tranco


def test_previa_de_um_idioma_nao_passa_pela_fila(tmp_path, monkeypatch, capsys):
    from estudio import __main__ as cli

    real = producao.produzir
    monkeypatch.setenv("ESTUDIO_DADOS", str(tmp_path / "dados"))
    monkeypatch.setattr(producao, "produzir", lambda *a, **k: real(*a, largura=90, **k))
    dados = copy.deepcopy(QUILTY)
    dados["cenas"], dados["convites"], dados["nomes_foneticos"] = dados["cenas"][:2], {}, {}
    arq = tmp_path / "quilty.json"
    arq.write_text(json.dumps(dados), encoding="utf8")
    monkeypatch.setattr("sys.argv", ["estudio", "previa", str(arq), "--modo", "teste"])
    cli.main()
    pasta = tmp_path / "dados" / "previas" / "quilty"
    assert (pasta / "pt" / "final.mp4").is_file() and not (pasta / "en").exists()
    assert str(pasta / "pt" / "final.mp4") in capsys.readouterr().out
    assert Fila(tmp_path / "dados").listar() == []
    with pytest.raises(SystemExit, match="Já existe"):  # nunca por cima de um vídeo pronto
        cli.main()


def test_jaleco_e_branco_com_cruz_e_sem_corte(tmp_path):
    dados = copy.deepcopy(FLAME)
    dados["personagens"]["lia"].update(acessorio="jaleco", cor2="#4b8078")
    dados["cenas"][5].update(cenario="hospital", objeto="nenhum", elenco=[
        dict(ator="lia", de=0.5, ate=0.5, acao="parar", emocao="feliz")])
    ep = Episodio.model_validate(dados)
    d = DiretorScarlett(ep, linha(ep, tmp_path), 720)
    c = d.tl["cenas"][5]
    im = d.quadro((c["quadro_inicio"] + c["quadro_fim"]) // 2).astype(int)
    peito = im[850:930, 345:430]
    assert peito.min() > 240  # frente lisa e branca, sem a cor de cor2 e sem linha no meio
    lado = im[850:910, 285:345].reshape(-1, 3)
    assert ((lado[:, 0] > 190) & (lado[:, 1] < 80)).sum() > 500  # a cruz


def test_cena_vazia_so_com_objeto():
    assert not flame(0).cenas[0].elenco
    with pytest.raises(ValidationError, match="personagem"):
        flame(0, objeto="nenhum")
    with pytest.raises(ValidationError, match="quartel"):
        flame(4, cenario="rua")


def test_entrar_cresce_ate_a_frente(tmp_path, monkeypatch):
    ep = flame(4)
    d = DiretorScarlett(ep, linha(ep, tmp_path), 90)
    faixa, obj, visto = d.tl["cenas"][4], d.atores["flame"], []
    original = type(obj).desenhar

    def espiar(self, c, *a):
        mt = c.getTotalMatrix()
        visto.append((mt.mapXY(*self.pes).y() * 8, mt.getScaleY() * 8))
        return original(self, c, *a)

    monkeypatch.setattr(type(obj), "desenhar", espiar)
    for q in range(faixa["quadro_inicio"] + 12, faixa["quadro_fim"]):
        d.quadro(q)
    v = np.array(visto)
    assert v[-1, 0] - v[0, 0] > 90 and v[-1, 1] / v[0, 1] > 1.5
    assert np.abs(np.diff(v[:, 0])).max() < 6  # anda, não salta


def test_exemplo_flame_desenha_nos_dois_idiomas(tmp_path):
    ep = flame(0)
    assert not ep.avisos()[1:]  # só o lembrete de ouvir o nome
    for idioma in ("pt", "en"):
        d = DiretorScarlett(ep, linha(ep, tmp_path / idioma, idioma), 90)
        assert all(d.quadro((c["quadro_inicio"] + c["quadro_fim"]) // 2).std() > 20 for c in d.tl["cenas"])


def test_fala_corrida_e_desacelerada():
    from estudio.voz.audio import avaliar_fala, tratar_fala
    from estudio.voz.timeline import desacelerar

    texto = "Pra deixar o cachorro entrar!"
    y, sr = SinteticoTTS(letras_por_s=14).sintetizar(texto, 1.0, 1)
    y = tratar_fala(y, sr)
    letras = 24
    for ritmo, corrige in ((20.8, False), (22.8, True), (29, False)):
        curta = tratar_fala(y[: int(sr * letras / ritmo)], sr)
        av = avaliar_fala(curta, sr, texto, "pt")
        r = desacelerar(curta, sr, texto, "pt", av)
        assert (r is not None) is corrige, av
        if corrige:
            assert not av.ok and r[1].ok and len(r[0]) > len(curta)


def test_quadro_nao_depende_da_ordem(tmp_path):
    ep = episodio()
    tl = linha(ep, tmp_path)
    corte = tl["cenas"][2]["quadro_inicio"]
    a, b = DiretorScarlett(ep, tl, 90), DiretorScarlett(ep, tl, 90)
    for q in range(corte - 3, corte + 3):
        a.quadro(q)
    assert np.array_equal(a.quadro(corte + 3), b.quadro(corte + 3))


# Metadados
def test_metadados_por_canal():
    ep = episodio()
    pt, en = metadados(ep, "pt"), metadados(ep, "en", "Alba MacKenna / Kyutai, CC BY 4.0")
    assert pt["titulo"] == ep.titulo.pt and en["titulo"] == ep.titulo.en
    assert "dramatizações" in pt["descricao"] and all(str(f) in pt["descricao"] for f in ep.fontes)
    assert "Alba MacKenna" in en["descricao"] and "Voz:" not in pt["descricao"]
    assert "#GatoDrama" in pt["descricao"] and "#KittyDrama" in en["descricao"]
    assert (pt["idioma"], en["idioma"], pt["infantil"]) == ("pt-BR", "en-US", None)
    assert pt["tags"][0] == "Quilty" and len({t.lower() for t in pt["tags"]}) == len(pt["tags"])
    assert "DESCRIÇÃO" in texto_para_colar(pt)


def test_metadados_sem_texto_proprio_nao_contam_o_final():
    ep = episodio(publicacao={})
    d = metadados(ep, "pt")["descricao"]
    assert d.startswith("Quem soltava os gatos do abrigo") and "cachorro" not in d


def test_tags_no_limite_do_youtube():
    muitas = [f"etiqueta bem comprida numero {i}" for i in range(20)]
    ep = episodio(publicacao=dict(pt=dict(tags=muitas)))
    assert tamanho_das_tags(metadados(ep, "pt")["tags"]) <= 500
    with pytest.raises(ValidationError):
        episodio(publicacao=dict(pt=dict(titulo="<b>oi</b> gato")))


def test_avisa_historia_ja_publicada():
    dados = copy.deepcopy(QUILTY)
    dados["cenas"][3]["texto"]["pt"] = "O responsável era|a Masha!"
    assert any("Masha" in a and "7m" not in a for a in Episodio.model_validate(dados).avisos())
    assert not any("já existe" in a for a in episodio().avisos())


# Aprovação e envio
def test_licenca_por_perfil(tmp_path):
    a, b = "pocket-4.0.1-portuguese_24l-2n-aaa", "pocket-4.0.1-portuguese_24l-2n-bbb"
    assert licencas.licenca_da_voz(a) is None
    assert licencas.licenca_da_voz("kokoro:pm_alex:pt-br:1")[0] == "Apache 2.0"
    licencas.registrar(a, "CC BY 4.0, https://exemplo.org", "Fulana")
    assert licencas.credito_da_voz(a) == "Fulana" and licencas.licenca_da_voz(b) is None
    with pytest.raises(ValueError):
        licencas.registrar(b, "ok")


def test_mcp_nao_envia():
    from estudio import ponte

    fonte = Path(ponte.__file__).read_text(encoding="utf8")
    assert "youtube" not in fonte and "agendar" not in fonte


def test_gato_preto_tem_olhos_visiveis():
    from estudio.episodio import Ator
    from estudio.scarlett import Gato

    assert Gato(Ator(tipo="gato", cor="#272535")).preto_solido
    assert not Gato(Ator(tipo="gato", cor="#282939", pelagem="bicolor")).preto_solido
    assert not Gato(Ator(tipo="gato", cor="#888888")).preto_solido


def test_fator_so_muda_a_suavidade(tmp_path):
    """O 4K pinta no dobro e reduz: mesmo tamanho de saída, mesmo desenho, bordas mais limpas."""
    ep = episodio()
    tl = linha(ep, tmp_path)
    q = tl["cenas"][0]["quadro_inicio"] + 30
    simples, dobro = DiretorScarlett(ep, tl, 360).quadro(q), DiretorScarlett(ep, tl, 360, 2).quadro(q)
    assert simples.shape == dobro.shape == (640, 360, 3)
    assert 0 < abs(simples.astype(int) - dobro).mean() < 4


@pytest.mark.parametrize("nome", [
    "chamine-v1", "dewey-v2", "flame", "larry-v2", "presepio-v1", "quilty",
    "rademenes-v2", "strawberry-v1", "stubbs-v2", "truffles-v2",
    "victor-v1", "willow-v2", "winnie-v1.1",
])
def test_roteiro_scarlett_desenha_cada_cena(nome, tmp_path):
    ep = Episodio.model_validate_json((EXEMPLOS / (nome + ".json")).read_bytes())
    assert ep.visual == "scarlett"
    tl = gerar_voz(ep.voz(), "pt", SinteticoTTS(), tmp_path)
    dr = DiretorScarlett(ep, tl, 180)
    for cena in tl["cenas"]:
        imagem = dr.quadro((cena["quadro_inicio"] + cena["quadro_fim"]) // 2)
        assert imagem.shape == (320, 180, 3)
        assert imagem.std() > 10
