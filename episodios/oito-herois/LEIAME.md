# Oito gatos que foram heróis

Compilado horizontal em português, com oito histórias reais. Usa o mesmo programa do episódio `sete-gatos`; aqui ficam só o roteiro, as cenas e as leituras escolhidas.

Na raiz do projeto:

```powershell
$env:PYTHONPATH = ".;episodios/oito-herois;episodios/sete-gatos;episodios/zebby"
$env:LONGO = "herois"
python episodios/sete-gatos/bebes.py conferir
python episodios/sete-gatos/bebes.py folha - cenas.png homer
```

Os outros passos (`completar`, `escolha`, `voz`, `som`, `video`, `confere`, `ficha`) estão em [sete-gatos](../sete-gatos/LEIAME.md). Sem `LONGO`, o programa faz o episódio dos bebês, igual a antes.

- `herois_roteiro.py`: falas, pronúncia dos nomes e links das reportagens.
- `herois_arte.py`: elenco e cenas. O cachorro, o gato sem os olhos e os uniformes usam marcas do elenco, tratadas em `longo_base.py`.
- `herois_capa.py`: capa com quatro fotos de uso livre e os gatos desenhados. As fotos não ficam no repositório; os autores estão na nota do roteiro.

## Shorts, um por gato

- `herois_shorts.py`: falas, voz, som, vídeo e conferência dos oito shorts em pé.
- `herois_shorts_tela.py`: enquadramento de cada cena, faixa do alto, legendas, patinha do like e encerramento.
- `herois_shorts_capa.py`: capas em pé.
- `herois_shorts_textos.py`: título, descrição, hashtags e índice do painel.
- `herois_shorts-tomadas.json`: leitura escolhida de cada fala. As vozes não ficam no repositório.

### Em inglês

Com `SHORTS_IDIOMA=en`, `herois_shorts.py` faz os mesmos shorts em inglês, com a voz Alba.

- `herois_en_roteiro.py` e `herois_en_arte.py`: falas, pronúncia dos nomes e textos desenhados nas cenas.
- `herois_shorts_en_textos.py`: capas, título, descrição e tags.
- `herois_shorts_en_envio.py`: `conferir` mostra sem enviar, `conectar` faz o login de envio e `enviar` agenda como privado, com legenda e capa. Só envie com a aprovação do dono.
- `herois_shorts_en_confere.py`: lê de volta no canal data, privacidade, público e legenda.
