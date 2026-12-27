# Voz sincronizada com a animação (passo A2)

> Para Scarlett e Rafael 24L, veja a [escolha da leitura](../../docs/producao-scarlett.md#escolha-da-leitura).

> O guia abaixo descreve o kit v1. Para episódios v2, consulte o [controle de ritmo narrativo](../../docs/ritmo-narrativo.md).

> No pacote de produção (`entregas/GatoDrama-Producao-v1.zip`), o exemplo fica em `episodios\masha.json`, e o `produzir.bat` já faz os passos abaixo.

A voz é gerada **primeiro**, e a duração real de cada fala define o tempo de cada cena. O vídeo, a boca, a legenda e a trilha passam a ler o mesmo `timeline.json`, então não podem se desencontrar.

## O que estava causando as falhas (kit GatoDrama-Masha-M1)

| Sintoma no vídeo | Causa no kit | Correção aqui |
|---|---|---|
| A legenda diz uma coisa e a voz outra | O `falas.txt` e o texto do `gatos.py` eram cópias separadas que divergiram. Na cena 1 a voz diz "E quem estava lá?" e a legenda diz "Já tinha alguém lá dentro". Na cena 6 a voz diz "a vez dela de cuidar" e a legenda diz "a vez de Masha cuidar". | Um único `texto` por cena serve de legenda **e** de fala. Se a pronúncia precisar mudar, use `pronuncia`. Ela é conferida e só pode trocar acentos e números por extenso. Para nomes, use `dicionario_pronuncia` (por exemplo, Obninsk → Óbninsk). |
| Palavra engolida ou final de frase cortado | Toda fala era limitada a 3,085 s, tanto no tamanho do latente quanto no corte da onda. | Não há corte. A cena estica até a fala terminar. |
| Estalo no fim de algumas frases | A onda era cortada no meio, sem fade. | Fades em cosseno presos ao começo e ao fim do som. |
| Frases mais altas que outras | Cada frase era normalizada pelo pico ou pelo desvio padrão do trecho inteiro, silêncio incluído. | O volume é igualado pelo RMS só da parte falada (−20 dBFS), com o pico limitado a −1 dBFS. |
| Volume "respirando" | O `loudnorm` rodava em uma passagem, que é dinâmica. | Ganho fixo no arquivo final, com um limitador só nos picos (`normalizar_duas_passagens`). |
| Pausas longas e a cena mudando antes ou depois da fala | Toda frase tinha 3,33 s fixos (cerca de 21 s de silêncio no Short). | Cada cena dura a fala, mais 0,15 s de entrada e uma pausa conforme a pontuação (0,2 a 0,5 s). Tudo é preso a quadros de 30 fps, sem deriva. |
| Uma frase ruim estraga o vídeo | Nenhuma conferência. A semente era global, então mudar uma frase mudava todas as seguintes. | O QC por frase procura estalo, buraco de silêncio, saturação e ritmo fora do natural. Se achar um defeito, gera de novo com outra semente (até 3). A semente é própria de cada frase. |

## Como rodar no seu PC

Na pasta do repositório, com o Python 3.12 do kit e as mesmas bibliotecas (`numpy`, `onnxruntime` e `imageio-ffmpeg`):

```bat
python -m estudio.voz estudio\exemplos\masha.json --idioma pt --validar
python -m estudio.voz estudio\exemplos\masha.json --idioma pt --modelos C:\caminho\do\kit --saida saida\masha\pt
```

`--modelos` é a pasta que contém `s3\onnx\...` e `s3\voice_styles\M1.json`. Para testar o fluxo sem modelos, use `--motor sintetico`.

A saída tem quatro arquivos:
- `voz.wav`: a voz já posicionada, com a duração exata do vídeo.
- `timeline.json`: para cada cena, `quadro_inicio`, `quadro_fim`, o início e o fim da voz, a `legenda` e a `fala`. Inclui também `boca`, a abertura da boca de 0 a 1 em cada quadro.
- `legendas.srt`: gerado do mesmo texto da legenda, para subir no YouTube.
- `qc.json`: duração, velocidade usada, maior pausa, frases com problema e frases regeradas.

O cache (`saida\masha\cache-voz`) guarda cada frase gerada. Se você mudar uma frase, só ela é gerada de novo.

Se o episódio passar de `duracao_max_s`, a velocidade sobe aos poucos até 1,12×. Se ainda não couber, o programa para e lista as falas mais longas para encurtar.

## Ligando no `gatos.py` (até o motor do passo A1 ficar pronto)

Troque o relógio fixo de 100 quadros por cena pela linha do tempo:

```python
import json
from estudio.voz import cena_no_quadro

tl = json.load(open(r"saida\masha\pt\timeline.json", encoding="utf8"))
F = tl["quadros"]                       # no lugar de 1800
legendas = [c["legenda"] for c in tl["cenas"]]   # no lugar do texto fixo no código

for f in range(F):
    t = f / 30
    i, u = cena_no_quadro(tl, f)        # no lugar de i=f//100 e u=f%100/100
    ease = .5 - .5 * cos(pi * u)
    boca = tl["boca"][f]                # 0 = fechada, 1 = aberta: abre a boca do narrador ou do gato
    ...
```

No `mix.py`, use `voz.wav` como entrada e troque o `60` fixo por `tl["duracao_s"]`. No fim, depois de juntar voz e trilha, normalize em duas passagens:

```python
from estudio.voz.audio import normalizar_duas_passagens
normalizar_duas_passagens("mix.wav", "final.m4a", lufs=-14, argumentos_saida=["-c:a", "aac", "-b:a", "192k"])
```

Os valores −14 LUFS e −1,5 dBTP seguem a referência do YouTube. O kit usava −16 LUFS. O valor pode ser ajustado quando você ouvir o resultado.

## Motores

| Motor | Idioma | Configuração no `episodio.json` |
|---|---|---|
| `supertonic` | PT | `pasta`, `voz` (M1…), `velocidade`, `semente`, `passos` (teste 8 e 12), `threads` (4 no i7-3770) |
| `kokoro` | EN | `modelo`, `vozes`, `voz` (nome ou mistura `{"af_heart":0.75,"af_sarah":0.25}`), `lang` |
| `sintetico` | testes | nenhuma |

## Testes

```bash
python -m pytest -q tests
```

Os testes usam o motor sintético. Eles conferem estes pontos:
- os desencontros das cenas 1 e 6 do kit são barrados;
- nenhuma fala é cortada;
- as cenas ficam encostadas, sem buraco;
- nenhuma pausa passa de 0,8 s;
- a frase com estalo é regerada;
- o cache funciona;
- o loudnorm em duas passagens acerta o alvo.
