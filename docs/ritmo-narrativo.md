# Ritmo da narração nos Shorts

O Estúdio mede a pausa do último som de uma fala até o primeiro som da próxima. No roteiro v2, cada cena é uma unidade de narração. Para controlar uma pausa no meio de um parágrafo, divida o texto em duas cenas, mantendo a composição visual se necessário. A pontuação dentro da cena continua a cargo do sintetizador. O caractere `|` apenas quebra a linha da legenda.

## Primeiro teste

Use o [exemplo bilíngue da Lua](../estudio/exemplos/lua-ritmo.json). Ele contém o mesmo texto do exemplo básico. Os comandos abaixo usam uma pasta de teste separada para evitar a detecção de roteiro duplicado. No PowerShell, a partir da raiz, com as dependências instaladas, execute em uma nova janela.

```powershell
$env:ESTUDIO_DADOS = "saida/piloto-ritmo"
.\.venv\Scripts\python.exe -m estudio validar estudio/exemplos/lua-ritmo.json
.\.venv\Scripts\python.exe -m estudio produzir estudio/exemplos/lua-ritmo.json --modo teste
.\.venv\Scripts\python.exe -m estudio painel
```

Abra [o painel local](http://127.0.0.1:8765). Confira a duração, a média de pausas e as palavras por minuto em cada canal. O modo teste gera tons e não serve para avaliar dicção ou emoção. Para ouvir a narração, use os [perfis locais](../README.md#vozes-de-produção) com os pesos e perfis autorizados.

## Valores iniciais

A abertura reserva 0,05 s uma única vez. Os intervalos são escolhas editoriais para o piloto. A velocidade inicial é 1,06× para roteiros v2 sem valor explícito. O fluxo v1 continua com as regras anteriores, inclusive o campo `pausa_s`.

| Chave | Segundos | Uso automático |
|---|---:|---|
| continuacao | 0,10 | Frase sem pontuação final |
| virgula | 0,15 | Vírgula, dois-pontos ou ponto e vírgula |
| acao | 0,18 | Correr ou pular |
| ponto | 0,25 | Frase declarativa comum |
| exclamacao | 0,30 | Exclamação |
| interrogacao | 0,35 | Pergunta |
| suspense | 0,50 | Reticências em um ou três caracteres |
| emocao | 0,65 | Trilha calma, abraço ou personagem triste |
| encerramento | 0,80 | Tempo após a última fala |

A última cena sempre usa `encerramento`. Nas demais, a escolha manual do editor tem prioridade. Na ausência dela, o motor procura reticências, interrogação ou exclamação, depois vírgula ou separadores equivalentes. Em seguida avalia ação, emoção e, por fim, ponto ou continuação. A leitura do contexto usa os atributos do roteiro. Por exemplo, se um personagem triste aparece durante uma frase que precisa ser rápida, indique a pausa manualmente.

## Configurar uma cena

Adicione o campo abaixo dentro de uma cena intermediária. O português usa a duração de suspense definida para o canal. O inglês usa 0,28 segundo. Pode-se configurar apenas um idioma e deixar o outro automático.

```json
{
  "pausa_apos": {"pt": "suspense", "en": 0.28}
}
```

Os intervalos aceitos vão de 0,10 a 0,80 s. Configure o encerramento no idioma, entre 0,30 e 1,50 s. A abertura pode variar de 0 a 0,50 s. O controle de qualidade reprova pausas entre falas acima de 0,80 s e exclui abertura e encerramento desse limite.

## Configurar cada canal

O objeto `narracao` fica na raiz do episódio. Todas as chaves são opcionais. Os campos omitidos preservam o padrão.

```json
{
  "narracao": {
    "pt": {
      "velocidade": 1.06,
      "palavras_por_minuto": 175,
      "ajustar_ppm": true,
      "atraso_inicial": 0.05,
      "pausas": {"ponto": 0.25, "suspense": 0.50, "encerramento": 0.80}
    },
    "en": {
      "palavras_por_minuto": 170,
      "ajustar_ppm": true,
      "pausas": {"interrogacao": 0.40}
    }
  }
}
```

A meta de 175 palavras por minuto inclui abertura, pausas e encerramento. O sistema conta as palavras do texto enviado à voz depois de expandir os números. A medida é uma estimativa de ritmo global. A quantidade de palavras varia com o idioma.

Por padrão a meta serve para monitoramento. Para economizar sínteses e preservar o cache, a recalibração é opcional. Com `ajustar_ppm` ativo e erro maior que 5%, o motor estima a velocidade da parte falada, desconta os intervalos e experimenta no máximo uma velocidade adicional para a meta. A faixa automática vai de 0,90× a 1,12×. O sistema conserva a primeira versão se a alternativa não aproximar o resultado da meta, falhar no controle de voz ou exceder 60 s. A meta aceita de 100 a 220 palavras por minuto e pode ser inalcançável com algumas combinações de texto e voz.

A regra de encaixe em 60 s continua independente. Ela pode tentar velocidades maiores e pedir para encurtar o roteiro. Alterar apenas as pausas reutiliza o áudio quando a velocidade permanece igual. Alterar a velocidade pode regerar todas as falas daquele idioma.

## O que verificar na saída

- `timeline.json` registra por cena `tipo_pausa`, `pausa_alvo_s` e `pausa_medida_s`. Na última cena o intervalo representa o encerramento.
- `qc.json` registra o resumo em `ritmo`. A ficha do canal o inclui em `qc.voz.ritmo`. Em uma única cena não há média entre falas.
- O motor mede as bordas do sinal tratado a −45 dB em relação ao pico da frase. Mantém as margens dos arquivos e desconta esse silêncio da espera. Não corta sílabas para forçar um intervalo. A posição da voz é calculada em amostras e os cortes visuais em quadros. Uma margem longa ou o arredondamento de um corte podem aumentar a espera.
- O MP4 usa a razão entre quadros e FPS para calcular a duração da mixagem. Compare os quadros do arquivo final com a linha do tempo. A legenda SRT permanece até pelo menos o fim audível da frase.

## Medições no piloto

No exemplo básico da Lua, com o motor sintético, a média medida diretamente no WAV caiu de 0,599 para 0,370 s em português e de 0,600 para 0,370 s em inglês. A referência foi a versão 589ecd7 do PR 1. No exemplo lua-ritmo, com duas pausas explícitas e ajuste de velocidade ligado, o resultado foi 175,0 palavras/min em português (12 s) e 174,5 em inglês (11 s). Os valores indicam a temporização dos testes. A avaliação com as vozes do estúdio e a medição de retenção no canal continuam pendentes.

Para repetir a verificação automatizada, execute `python -m pytest -q`. Os testes de ritmo incluem a leitura do WAV, idiomas independentes, validação de limites, preservação do cache e retorno à velocidade inicial quando a segunda tentativa excede a duração.
