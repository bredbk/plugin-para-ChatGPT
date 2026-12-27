# GatoDrama: pacote de produção v1 (voz sincronizada)

Este pacote substitui o fluxo `voz.py` → `mix.py` do kit **GatoDrama-Masha-M1**. A voz é gerada primeiro, e cada cena dura o que a fala dura. O vídeo, as legendas e a trilha seguem esse tempo.

Problemas do kit antigo que ele corrige:
- legenda diferente da fala (cenas 1 e 6 da Masha);
- palavras cortadas em 3,085 s;
- estalos no fim das frases;
- volume desigual entre as frases;
- pausas de 3,33 s fixas.

## O que vem no pacote

| Arquivo | Para que serve |
|---|---|
| `instalar.bat` | Cria o `.venv`, instala as bibliotecas, confere os pesos e roda os testes. |
| `produzir.bat` | Faz o episódio inteiro: voz → vídeo → mixagem final. |
| `produzir.py` | O mesmo que o `.bat`, em Python, se você preferir rodar direto. |
| `estudio\voz\` | O módulo novo de voz: texto, motores, tratamento, QC e linha do tempo. |
| `gatos_sync.py` | O `gatos.py` do kit com o tempo vindo da voz. Os desenhos e as cenas são os mesmos. |
| `mix_sync.py` | O `mix.py` do kit com a duração variável e a normalização em duas passagens. |
| `episodios\masha.json` | O episódio Masha no formato novo, com o texto único por cena. |
| `verificar.py`, `pesos.sha256` | Conferem os pesos do Supertonic (os mesmos do kit). |
| `tests\` | Testes automáticos. Usam uma voz sintética e não precisam dos pesos. |

## Instalação (Windows 10 x64, Python 3.12)

1. Extraia o ZIP numa pasta nova, por exemplo `C:\workspace\GatoDrama-Producao`.
2. Copie a pasta `s3` do PC de origem (`C:\workspace\Vozes-RX580\s3`) para dentro dela. Basta `s3\onnx\` inteira e `s3\voice_styles\M1.json`, cerca de 398 MB. O resultado é:
   ```
   GatoDrama-Producao\
     s3\onnx\...            (os pesos)
     s3\voice_styles\M1.json
     estudio\  episodios\  produzir.bat  ...
   ```
3. Dê dois cliques em `instalar.bat`, ou rode no PowerShell, dentro da pasta:
   ```
   .\instalar.bat
   ```
   No fim deve aparecer `OK` para os 7 pesos, `12 passed` nos testes e `Instalacao OK`.

Depois da instalação, o pacote funciona sem internet.

## Produzir um episódio

No PowerShell, dentro da pasta:

```
.\produzir.bat episodios\masha.json pt --amostra
```

O `--amostra` gera a voz e só a folha com 18 quadros (`Masha-Quadros.jpg`), em poucos segundos. Serve para conferir as legendas antes do render completo.

```
.\produzir.bat episodios\masha.json pt
```

Esse comando gera o vídeo completo. Tudo sai em `saida\masha\pt\`:

| Arquivo | O que é |
|---|---|
| `Masha-GatoDrama-PT.mp4` | **O vídeo final**: imagem, voz e trilha, normalizado a −14 LUFS. |
| `legendas.srt` | Legendas para subir no YouTube Studio. O texto é o mesmo da fala. |
| `qc.json` | Relatório: duração, velocidade usada, maior pausa e frases com problema. |
| `voz.wav`, `timeline.json` | A voz sozinha e o tempo de cada cena. |
| `Masha-Video.mp4`, `Masha-Quadros.jpg` | Arquivos intermediários. |

Se o QC encontrar uma frase com problema, o programa para e diz qual é. Ouça a frase no `voz.wav`:
- se estiver boa, rode de novo com `--forcar`;
- se estiver ruim, reescreva a frase em `episodios\masha.json`.

Só as frases alteradas são geradas de novo, porque as outras ficam guardadas em `saida\masha\cache-voz`.

## Escrever ou ajustar um episódio

Cada cena tem **um texto só**, que é a legenda e também a fala:

```json
{"id": "c06", "texto": {"pt": "Em 10 de janeiro, foi a vez|de Masha cuidar de alguém."}}
```

- `|` quebra a legenda em duas linhas. Use no máximo 2 linhas de 42 caracteres.
- Números de 0 a 99 são falados por extenso automaticamente ("10" → "dez").
- Para nomes difíceis, use o dicionário do episódio: `"dicionario_pronuncia": {"pt": {"Obninsk": "Óbninsk"}}`. A legenda continua "Obninsk" e a voz diz "Óbninsk".
- Se uma fala precisar soar diferente, use `"pronuncia": {"pt": "..."}`. O programa confere se ela diz as mesmas palavras da legenda e recusa se não disser.
- Para segurar uma cena por mais tempo depois da fala, use `"pausa_s": 0.8`.
- Para testar o texto sem gerar nada, rode: `.\.venv\Scripts\python.exe -m estudio.voz episodios\masha.json --idioma pt --validar`

Configuração da voz, em `"idiomas" → "pt"`:
- `velocidade`: 1.04 no kit;
- `semente`: 75;
- `passos`: 8. Vale testar 12, que é mais lento e pode soar mais limpo;
- `threads`: 4 no i7-3770.

Se o episódio passar de 60 s, a velocidade sobe sozinha até 1,12×. Se ainda não couber, o programa lista as falas que precisam ser encurtadas.

**Limite atual:** o `gatos_sync.py` mantém o roteiro visual do kit, com 18 cenas e os 4 episódios Tara, Masha, Piran e Lilly (o índice fica em `"kit_visual"`). Histórias novas e o inglês com Kokoro dependem do motor do passo A1, que é o próximo passo do plano.

## Fonte das legendas

O padrão continua `C:\Windows\Fonts\seguibl.ttf`. Para usar uma fonte de licença livre (pendência P37), defina a variável antes de produzir:

```
$env:GATOS_FONTE = "C:\caminho\da\fonte.ttf"
```

## O que conferir no primeiro teste

1. O `qc.json` está com `"aprovado": true`? Se reprovou alguma frase que soa bem, anote qual é e qual foi o problema apontado. Isso ajusta o QC para o Supertonic.
2. Ouça o começo e o fim das frases: não pode haver corte nem estalo.
3. Veja o vídeo: a legenda muda junto com a fala e o volume é o mesmo do começo ao fim.
4. Anote o tempo de cada passo, que aparece na tela.
