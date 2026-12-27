# Convites para curtir e se inscrever

**Situação em 22/12/2026:** implementado e ligado por padrão nos dois canais. Testado em vídeo e numa simulação da tela do app. Falta conferir num Short publicado.

[Uso no README](../README.md) · [Código](../estudio/convites.py) · [Testes](../tests/test_convites.py) · [Vozes escolhidas](falhas-graves-mvp.md)

## O que aparece no vídeo

| Convite | Quando | Como |
|---|---|---|
| Like | 2,2 s, perto de 65% do episódio, na mesma cena em PT e EN | Um coração acende atrás do botão de curtir, na lateral direita. A patinha toca nele duas vezes e some |
| Inscrição | 2,4 s, depois da última fala | “Inscreva-se no GatoDrama” ou “Subscribe to KittyDrama”, com a patinha apontando para baixo |

- A patinha usa a cor do primeiro animal da história.
- Não há fala nem som. O tempo do convite final conta no limite de 60 s.
- A escolha automática evita cenas com `"musica": "calma"` ou emoção triste, assustada, preocupada ou brava. Ela depende do que o roteiro marca: no episódio de teste, caiu em “um cachorrinho tremia de frio”, que estava marcada como “curioso”.
- Episódios com menos de três cenas não têm o convite de like.

## Como ajustar no roteiro

| Objetivo | Campo no JSON |
|---|---|
| Escolher a cena do like | `"convites": {"cena": "id"}` |
| Desligar só o like (história triste) | `"convites": {"curtir": false}` |
| Desligar os dois | `"convites": {"curtir": false, "inscrever": false}` |

O pedido para o ChatGPT já traz essas regras. A `ficha.json` registra o que cada vídeo usou.

## Decisões do dono

1. **Braço esticado do gato:** recusado, ficou estranho.
2. **Gato que vai até o botão e volta (opção A):** prototipado, não adotado.
3. **Só a patinha (opção B):** escolhida para o teste.
4. **Like mais na lateral:** o coração saiu do lado do botão e passou para trás dele.

## Posições no app

Medidas num print do app para iPhone (tela de 1320 × 2868), em unidades do palco de 360 × 640. Para pixels em 1080 × 1920, multiplique por 3.

| Elemento | Posição |
|---|---|
| Área visível na largura | de 19 a 341. O app amplia o vídeo e corta cerca de 5% de cada lado |
| Coração | centro em (318, 389) |
| Comentar, salvar, compartilhar e remix | x de 310 a 324, y de 426 a 572 |
| Nome do canal | y = 598, até x = 134 |
| Botão de inscrição | **estimado** à direita do nome. Não aparece no print |
| Ícones do topo | y de 55 a 72 |

A largura máxima da legenda caiu de 264 para 252, para não encostar nos botões. Em outros aparelhos as posições mudam um pouco. Por isso o coração desenhado é bem maior que o do app.

## O que a pesquisa mostrou

- O YouTube trocou o joinha por um coração nos Shorts e retirou o “não gostei” em junho de 2026 ([anúncio](https://blog.youtube/news-and-events/youtube-shorts-experience-updates-features/), [9to5Google](https://9to5google.com/2026/06/25/youtube-shorts-clear-screen-more/)). Vídeos longos precisariam de outro desenho.
- Pedir like e inscrição é permitido. Oferecer recompensa ou troca de inscrições não é ([política](https://support.google.com/youtube/answer/3399767?hl=en)).
- Não encontramos estudo confiável sobre o melhor momento. Os 65% e o final são uma hipótese de trabalho, a confirmar no canal.

## Como medir

1. Publicar cerca de 10 vídeos com convites e 10 sem, alternando os dias e mantendo o mesmo tipo de história.
2. Comparar likes e inscritos por mil visualizações, por canal.
3. Ver no gráfico de retenção se há queda perto de 65% e nos 2,4 s finais.
4. Se houver queda sem ganho de likes ou inscritos, desligar o convite correspondente ou mudar o momento.

Com 10 vídeos de cada lado, só diferenças grandes são confiáveis.

## Verificação

- 111 testes passam. Os novos conferem o momento, a cena escolhida, o limite de tempo e se a arte fica fora da legenda e do corte lateral.
- Um episódio de 14 cenas com as vozes Rafael e Alba foi aprovado no QC: 35,8 s em PT e 41,7 s em EN.

### Integração com o ritmo e os 60 fps (24/12/2026)

- Os convites duram o mesmo tempo na prévia a 30 fps e no vídeo final a 60 fps.
- Os 2,4 s finais não entram na conta de palavras por minuto. Sem isso, o ajuste de ritmo aceleraria a voz para compensar o trecho sem fala.
- O `episodio.schema.json` passou a incluir o campo `convites`, que faltava.
- 143 testes passam. O episódio de 14 cenas foi aprovado a 60 fps em PT e EN. Com as pausas do ritmo narrativo, a versão PT caiu de 35,8 s para 30,8 s.

## Pendente

- Conferir num vídeo não listado, no celular, com uma conta que não seja inscrita, para ver o botão de inscrição.
- Conferir num Android.
- Decidir se o nome do canal desce no quadro. Hoje ele começa no limite do corte lateral e fica sob a seta de voltar do app.
- Se os convites funcionarem, variar frases e animações para não cansar quem assiste todo dia.
