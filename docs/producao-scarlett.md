# Produção com Scarlett e Rafael 24L

O Estúdio usa o campo `visual` do roteiro para escolher o desenho. O valor `simples` continua disponível com o ritmo narrativo do MVP. O valor `scarlett` ativa a animação vetorial a 60 fps, os efeitos de cena e a narração em ritmo natural. Os dois caminhos usam o mesmo contrato de episódio. Consulte o [esquema](../estudio/episodio.schema.json) e o [exemplo da Winnie V1.1](../estudio/exemplos/winnie-v1.1.json).

## Primeira prévia

Execute na raiz do repositório com Python 3.12 em um ambiente virtual. A primeira sequência usa tons de teste e dispensa os modelos de voz.

```sh
python -m pip install -r requirements.txt
python -m estudio validar estudio/exemplos/quilty.json
python -m estudio previa estudio/exemplos/quilty.json --modo teste --pasta saidas/Ensaio/V1
```

Para usar o perfil local em português, siga a [preparação do Pocket](../README.md#preparar-a-produção-com-voz). Confira os direitos de uso do perfil antes de publicar. Os pesos e perfis ficam fora do Git. A variável `ESTUDIO_MODELOS` permite escolher outra pasta de modelos. Na configuração padrão, selecione o motor Pocket em PT e use o perfil autorizado em `modelos/pt.safetensors`. Quando existe um `pt.yaml` ao lado do perfil, o carregador usa essa configuração local.

```sh
python -m estudio validar estudio/exemplos/winnie-v1.1.json
python -m estudio.direcao_pt estudio/exemplos/winnie-v1.1.json saidas/Audicao/Winnie --cenas nome calendario --quantidade 4
python -m estudio previa estudio/exemplos/winnie-v1.1.json --lang pt --modo local --pasta saidas/Winnie/V1.1
```

A prévia é independente da fila. Ela recusa uma pasta que já contém o MP4 daquele idioma. Para repetir, use uma versão nova. Uma história real com voz local precisa de referências de dois domínios diferentes.

## Escolha da leitura

1. Confira cada fala isolada e na sequência. Escute o encontro de vogais e palavras curtas. Em “O nome dela é Winnie”, o “é” deve aparecer uma única vez. Mantenha o nome escrito na legenda e ajuste a pronúncia pelo campo `nomes_foneticos` se necessário.
2. Ouça pergunta e resposta juntas. A pergunta ganha uma subida leve. A explicação usa um tom de conversa. Na leitura de “Cento e noventa e cinco dias!”, deixe a expectativa antes da resposta e mantenha o número e a unidade em um fluxo contínuo.
3. Use `tom_pt` com `auto`, `pergunta`, `explicacao` ou `natural`. A [análise de entonação](../estudio/voz/entonacao.py) ajuda a escolher candidatas. Uma frase aprovada na verificação técnica ainda pode ter uma repetição ou pronúncia ruim.
4. Se a dicção falhar, compare novas tomadas apenas dessa cena. Use `--inicio` para experimentar outros índices. Fixe a escolhida em `tomada.pt`. Com a semente 43, a Winnie usa a tomada 3 em `nome` e a 1 em `calendario`. Escolha de novo para cada roteiro.
5. Confira a nova duração em `timeline.json`, as legendas e a transição no MP4 com música e efeitos. Preserve as tomadas das demais falas. Quando os cortes mudarem, compare as amostras do WAV por cena, tomando como referência a taxa de amostragem e os quadros inicial e final da respectiva versão.

Em Scarlett, o padrão PT usa velocidade 1,0 e tratamento `puro`. A seleção de ritmo compara leituras. A montagem mantém o fim das sílabas e aplica ganho fixo na mixagem, limitado pela margem de pico. Se ficar longa demais, encurte a fala. Para deixar a leitura livre, use `ritmo: "livre"` na cena. O campo `pausa_s` indica o intervalo entre o fim audível da fala e o corte. A voz seguinte entra após o início da próxima cena. O [ritmo do visual simples](ritmo-narrativo.md) mantém o planejamento de pausas por idioma.

## Direção de arte e movimento

- Use o mesmo gato para vídeo e capa. Confira pelagem, olhos, pontas das orelhas, contornos, posição do nariz e da boca. A narração em terceira pessoa não deve movimentar a boca do gato. Reserve a articulação para o miado.
- Aproxime o corpo antes do gesto curto da pata. A cauda pode ficar oculta. Compare o alvo e o contato nos quadros vizinhos. Em [Larry](../estudio/exemplos/larry-v2.json), a porta libera o caminho antes da entrada. Em [Flame](../estudio/exemplos/flame.json), a borda do bueiro controla a parte visível do resgate.
- Varie os cabelos, os tons de pele e a roupa. Mantenha os braços em repouso na vertical. Confira o apoio das mãos e o jaleco branco com cruz. Fixe acessórios ao personagem desde a entrada. Compartilhe a projeção do piso entre os objetos fixos para evitar deslizamento de cenário.
- Confira [geometria](../estudio/geometria.py), [desenho](../estudio/scarlett.py) e [efeitos](../estudio/efeitos.py). O convite para curtir deve deixar a ação visível. O convite de inscrição acontece no fim. Mantenha a tela livre da barra de progresso duplicada.

Os exemplos de Strawberry, Presépio, Victor, Chaminé e Winnie usam cenas próprias selecionadas pelo identificador do episódio. Para uma história nova, atribua outro identificador e comece pelos cenários gerais de Quilty ou Flame. Os roteiros reproduzem o material de trabalho e podem ter revisões editoriais posteriores fora do repositório.

## Capa, painel e 4K

```sh
python -m estudio.capas winnie saidas/Winnie/V1.1/pt
python -m estudio.painel_local saidas/Winnie/V1.1/pt
```

A prévia PT em modo local e com verificação técnica aprovada atualiza o painel quando o destino segue `saidas/Nome/V1/pt` ou `saidas/Nome/V1.1/pt`. Depois de criar a capa especial, rode o segundo comando para atualizar a referência. O painel também aceita uma pasta de teste por cadastro explícito. O comando de capas oferece composições para Larry, Dewey, Willow, Stubbs, Truffles, Victor, Chaminé e Winnie. Para outros episódios o painel usa a capa gerada pelo motor.

Abra `saidas/Publicacao-PT/00-Painel.html` para encontrar o MP4, a capa, o SRT, título, descrição, hashtags, tags e fontes. O índice aponta para os arquivos originais. Quando uma versão mais recente entra, a anterior continua no disco. O painel não cria cópias ou ZIP. A avaliação e a aprovação editorial ficam separadas do [envio ao YouTube](integracao-youtube.md).

Após a aprovação, use o mesmo roteiro e uma pasta vazia para redesenhar em 2160 × 3840. O comando compara os dados de áudio antes e depois de copiar a faixa sem recodificação.

```sh
python -m estudio 4k estudio/exemplos/winnie-v1.1.json saidas/Winnie/V1.1/pt --pasta saidas/Winnie/V1.1-4K/pt
```

## Verificação

Execute `python -m pytest -q`. Os testes de desenho e voz sintética dispensam o perfil do Rafael. A comparação com uma narração real depende do acesso local ao perfil, à configuração e às tomadas de referência.
