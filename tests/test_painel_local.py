"""Valida o índice com metadados em memória, sem renderizar ou copiar vídeo."""
import json

import pytest
from estudio import painel_local as painel
from estudio.geometria import piso_x


def test_cadastro_sem_copias(tmp_path, monkeypatch):
    destino = tmp_path / painel.PASTA
    destino.mkdir()
    registro = destino / painel.INDICE
    registro.write_text('[]', encoding='utf8')
    monkeypatch.setattr(painel, "dados", lambda root, item: item)
    primeiro = tmp_path / "Novo" / "V1" / "pt"
    pagina = painel.atualizar(primeiro, tmp_path)
    painel.atualizar(primeiro, tmp_path)
    painel.atualizar(tmp_path / "Outro" / "V1" / "pt", tmp_path)
    painel.atualizar(tmp_path / "Novo" / "V1.1" / "pt", tmp_path)
    itens = json.loads(painel.ler(registro))
    assert [(i['numero'],i['pasta']) for i in itens] == [(1,'Novo/V1.1/pt'),(2,'Outro/V1/pt')]
    with pytest.raises(ValueError):
        painel.atualizar(primeiro, tmp_path)
    assert set(destino.iterdir()) == {registro,pagina}
    assert "Novo/V1.1/pt" in painel.ler(pagina)


def test_sem_arquivos_nao_altera_o_painel(tmp_path):
    destino = tmp_path / painel.PASTA
    destino.mkdir()
    registro = destino / painel.INDICE
    registro.write_text("[]", encoding="utf8")
    with pytest.raises(ValueError):
        painel.atualizar(tmp_path / "Erro" / "V1" / "pt", tmp_path)
    assert painel.ler(registro) == "[]"
    assert not (destino / "00-Painel.html").exists()


def test_projecao_calcada():
    for y in (950,964,1054,1280):
        for desloc in (0,40,100,215):
            t = (y - 950) / 330
            a = piso_x(343,950,desloc)
            b = piso_x(343,1280,desloc)
            assert piso_x(343,y,desloc) == pytest.approx(a + t*(b-a))
            assert piso_x(343,y,desloc) == pytest.approx(360+(343-desloc-360)*(1+.32*t))


def test_painel_novo_sem_indice(tmp_path):
    pt = tmp_path / "Winnie/V1.1/pt"
    pt.mkdir(parents=True)
    (pt/"final.mp4").write_bytes(b"video")
    (pt/"capa.png").write_bytes(b"capa")
    (pt/"legendas.srt").write_text("Winnie", "utf8")
    dados = dict(publicacao=dict(titulo="A Winnie", descricao="Ano Novo #Gatos"))
    (pt/"ficha.json").write_text(json.dumps(dados), "utf8")
    pagina = painel.atualizar(pt, tmp_path)
    assert "../Winnie/V1.1/pt/final.mp4" in pagina.read_text("utf8")
    assert json.loads((pagina.parent/painel.INDICE).read_text("utf8"))[0]["numero"] == 1
    assert not list(pagina.parent.glob("*.mp4"))
