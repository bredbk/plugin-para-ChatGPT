# Falhas do MVP do Estúdio

**Data**: 21/12/2026
**Versão analisada**: branch `develop/estudio-mvp`, commit `93d7a92`
**Revisão completa**: `revisao-mvp-2026-12-20.md` (estas são as falhas 1 e 2 de lá)
**Como reproduzir**: `python tests/reproduzir_falhas_mvp.py` (cerca de 1,5 minuto; cobre F1 a F5 e termina com código 1 se alguma voltar)
**Correções**: F1 a F6 corrigidas em 21/12/2026 na branch `claude/lucid-ritchie-1gvne1` (seção "Correções aplicadas" no fim).

| ID | Falha | Gravidade | Situação |
|---|---|---|---|
| **F1** | A trilha musical é a mesma em todos os episódios de cada canal. | Alta: risco de monetização do canal inteiro | Corrigida em 21/12/2026 |
| **F2** | O contrato v2 não aceita correção de pronúncia. | Alta: erro audível de nomes e o mesmo tipo de falha que tirava engajamento | Corrigida em 21/12/2026 |
| **F3** | A semente da voz depende da posição da cena: inserir ou tirar uma cena muda a voz de todas as seguintes. | Média | Corrigida em 21/12/2026 |
| **F4** | O contrato v2 não tem controle de voz; um take ruim não tem como ser refeito. | Média-alta | Corrigida em 21/12/2026 |
| **F5** | Um episódio pode ficar parado em "fila" até alguém clicar em Retomar. | Média-baixa | Corrigida em 21/12/2026 |
| F6 | Validações que só avisam tarde: história real sem fontes e atores sobrepostos. | Baixa | Corrigida em 21/12/2026 |
| **F7** | Um nome fonético pode inserir uma negação e inverter o sentido da fala. | Alta | Corrigida em 22/12/2026 |
| **F8** | Um roteiro antigo incompatível impede listar a fila e salvar a própria correção. | Alta | Corrigida em 22/12/2026 |

---

## F1 · Mesma trilha em todos os episódios de cada canal

### O que acontece
Todo Short do GatoDrama sai com a mesma música, e todo Short do KittyDrama sai com outra música, também sempre igual. A trilha não depende do episódio: só do idioma e da duração.

Ao contrário, o mesmo episódio sai com **músicas diferentes** em PT e em EN, o que é o oposto do desejado (a identidade do episódio deveria ser a mesma nos dois canais).

### Evidência
Dois episódios diferentes (`lua` e `lua2`, com nomes e títulos trocados) produzidos no modo teste, com a mesma duração (12,60 s). Comparando só a trilha (`--instrumental`):

| Comparação | Resultado |
|---|---|
| `lua` PT × `lua2` PT (episódios diferentes, mesmo canal) | correlação **1,0000**, diferença máxima **0,00000**: o áudio é idêntico amostra por amostra |
| `lua` PT × `lua` EN (mesmo episódio, canais diferentes) | correlação −0,0229: músicas diferentes |

Quando as durações diferem, a música continua a mesma (mesmos acordes, melodia e semente), só esticada ou encurtada.

### Causa
- `estudio/producao.py`, linha 58: a mixagem é chamada com `"0" if idioma == "pt" else "1"`. Esse número é o **índice do episódio antigo** do kit (0 = Tara, 1 = Masha), não o episódio atual.
- `producao/mix_sync.py`: esse índice `N` decide tudo na música:
  - a semente do ruído (`default_rng(783 + N)`, linha 53);
  - o tom (`[2, -2, 0, 3][N]`, linha 64);
  - o tipo de harmonia (`bird = N % 2`, linha 27);
  - a melodia (`(b + N) % 4`).
- Nenhum dado do episódio (id, título, tom da história) chega à mixagem. Só a duração e o tempo das falas.
- Com `--livre`, os "trechos calmos" viram frações fixas da duração (33–48% e 65–74%), também iguais em todo episódio.

### Por que é grave
- A política de "conteúdo inautêntico" do YouTube (renomeada em 15/07/2025) aceita série com personagens fixos, mas não **conteúdo produzido em massa a partir de um modelo repetido**. A avaliação é do **canal inteiro**. Com publicação diária, a mesma música em todo vídeo é um padrão fácil de detectar e soma com o visual padronizado.
- Para quem assiste vários Shorts seguidos, a trilha idêntica cansa e reduz a retenção.
- Os dois canais publicam o mesmo episódio com trilhas diferentes, quebrando a identidade do episódio.

### Correção proposta
1. A produção passa o **episódio** para a mixagem: no mínimo o `id`; idealmente um campo novo `trilha` no contrato (por exemplo, `{"humor": "heroico" | "divertido" | "emocionante", "andamento": "lento" | "medio" | "rapido"}`).
2. A semente da música vem de um hash estável do `id` (não do `hash()` do Python, que muda a cada execução). Assim o mesmo episódio tem **a mesma trilha em PT e EN**, e episódios diferentes têm trilhas diferentes.
3. Tom, escala, progressão de acordes, padrão da melodia e instrumentação são escolhidos a partir da semente e do humor, dentro de um conjunto de variações.
4. Os trechos calmos acompanham as cenas que o roteiro marcar (por exemplo, `"musica": "calma"` na cena), não frações fixas da duração.

### Critério de aceite
- Dois episódios diferentes, com a mesma duração: correlação da trilha **abaixo de 0,3**.
- O mesmo episódio em PT e EN: a mesma progressão e o mesmo tom. Só o tempo muda, pois as durações diferem.
- O mesmo episódio produzido duas vezes: trilha idêntica (reprodutível).
- `tests/reproduzir_falhas_mvp.py` termina com "corrigida" na F1.

---

## F2 · Pronúncia fora do contrato v2

### O que acontece
O módulo de voz sabe corrigir a pronúncia sem mudar a legenda: `pronuncia` por cena e `dicionario_pronuncia` por episódio (ex.: legenda "Obninsk", voz "Óbninsk"). O contrato v2 (`estudio/episodio.py`) **não tem esses campos** e recusa qualquer campo extra (`extra="forbid"`). Por isso:
- o roteiro não consegue pedir a pronúncia;
- a voz lê o nome do jeito que está escrito;
- o episódio Masha do pacote v1 perde a correção "Obninsk → Óbninsk" ao migrar para o v2.

### Evidência

| Teste | Resultado |
|---|---|
| Roteiro com `pronuncia` numa cena | recusado: `extra_forbidden` em `cenas.0.pronuncia` |
| Roteiro com `dicionario_pronuncia` | recusado: `extra_forbidden` em `dicionario_pronuncia` |
| Fala gerada para a legenda "Masha vivia em Obninsk." | "Masha vivia em Obninsk." (sem a correção) |

### Causa
- `estudio/episodio.py`: as classes `Cena` e `Episodio` não declaram os campos, e `Contrato` usa `extra="forbid"`.
- `Episodio.voz()` monta o dicionário para o módulo de voz só com os campos do contrato, então `fala_da_cena` recebe o dicionário vazio.
- O `pedido.md` ainda manda escrever sem dígitos, mas não tem como orientar a pronúncia de nomes estrangeiros.

### Por que é grave
- Os canais contam **histórias reais com nomes de pessoas, gatos e lugares estrangeiros**: Obninsk, Talkeetna, Kishi, Glenturret, Downing Street. No PT, o motor lê pela grafia e erra. No EN, nomes em português e russo também saem errados.
- Nome errado logo no gancho é exatamente o tipo de "pequena falha" que o dono apontou como causa de perda de engajamento.
- É uma **regressão**: a função existia no fluxo v1, testada em `tests/test_voz.py`, e sumiu no v2.

### Correção proposta
1. Em `Cena`: `pronuncia: Bilingue | None` com cada idioma opcional (um modelo próprio, já que `Bilingue` exige os dois).
2. Em `Episodio`: `dicionario_pronuncia: dict[Literal["pt","en"], dict[str, str]] = {}`, com limite de tamanho e chaves sem caracteres de controle.
3. `Episodio.voz()` passa os dois adiante. A validação existente (`validar_cena`) já confere que a pronúncia diz as mesmas palavras que a legenda.
4. `pedido.md` e o esquema explicam quando usar o dicionário (nomes) e quando usar `pronuncia` (raro).
5. Migrar o `masha.json` do v1 para o v2 com o dicionário.

### Critério de aceite
- Roteiro com `dicionario_pronuncia: {"pt": {"Obninsk": "Óbninsk"}}` é aceito, e a fala gerada contém "Óbninsk", com a legenda mantendo "Obninsk".
- `pronuncia` que muda as palavras da legenda continua recusada, com a cena e o motivo.
- Os testes de `tests/test_voz.py` sobre pronúncia passam também pelo contrato v2.
- `tests/reproduzir_falhas_mvp.py` termina com "corrigida" na F2.

---

## F3 · A semente da voz depende da posição da cena

**O que acontece**: inserir uma cena no início do roteiro fez o motor gerar de novo **as 6 falas**, e não só a nova. Como cada fala usa outra semente, **todas as vozes seguintes mudam** de entonação, mesmo com o texto igual. Isso faz perder falas já aprovadas de ouvido e gasta CPU.

**Causa**: `estudio/voz/timeline.py`, em `sintetizar_fala`: `semente = semente_base + indice * 1000 + tentativa`. O `indice` é a posição da cena na lista. A chave do cache inclui essa semente. *(Esta falha é do módulo de voz que eu escrevi em 16/12, e não do código novo do MVP.)*

**Correção**: derivar a semente de um hash estável do **id da cena** e do texto falado (ex.: SHA-256 de `id|texto`), e não da posição. **Aceite**: inserir uma cena gera só 1 fala nova; as outras saem iguais do cache.

## F4 · Sem controle de voz no contrato v2

**O que acontece**:
- `Episodio.voz()` entrega `idiomas = {"pt": {}, "en": {}}`. Velocidade, semente e passos ficam sempre nos padrões: velocidade 1,0, contra 1,04 do kit; semente 75; 8 passos.
- Produzir de novo o mesmo roteiro gerou **0 falas novas**: tudo vem do cache, com as mesmas sementes. Se uma frase sair ruim mas passar no QC, ou se o QC reprovar as 3 tentativas, **produzir de novo devolve exatamente o mesmo áudio**. A única saída é reescrever o texto.

**Causa**: `estudio/episodio.py` (`voz()`) monta `idiomas` vazio, e o contrato não tem campo para isso. O painel não tem um botão "regravar esta fala".

**Correção**:
1. Campo opcional no episódio, `voz: {pt: {velocidade, semente}, en: {...}}`, com limites (velocidade 0,9 a 1,15).
2. Campo opcional `tomada` por cena (número inteiro que entra na semente), para regravar só aquela fala.
3. No painel, um botão "regravar" por cena, que cria uma nova versão com `tomada + 1`.

**Aceite**: mudar a `tomada` de uma cena gera só aquela fala de novo, e o restante sai igual do cache.

## F5 · Episódio parado na fila

**O que acontece**: se o painel pede uma produção bem quando o produtor está terminando o item anterior, a nova execução encontra a trava ocupada e desiste (`executar()` devolve `False`). O item fica em **"fila"** sem ninguém para produzi-lo. O painel continua mostrando "fila" a cada 5 s, sem avançar, até alguém clicar em **Retomar**.

**Causa**: `estudio/fila.py`, `executar()`: o laço `while self.proximo()` termina antes de soltar a trava, e quem chega nesse intervalo recebe `Timeout`. `painel.py` ignora o `False`.

**Correção**: depois de soltar a trava, conferir se ainda há item em "fila" e repetir. Alternativa: o painel mostra "aguardando produtor" e tenta de novo sozinho quando um item fica em "fila" sem lote por mais de alguns segundos. **Aceite**: o roteiro do script de reprodução termina com o item produzido, sem Retomar.

## F6 · Validações que só avisam tarde

- **História real sem fontes** é aceita no cadastro e produzida (gasta CPU), e só é barrada na aprovação. Sugestão: aviso já no cadastro; bloquear a produção em modo de voz real se `genero="real"` e houver menos de 2 fontes.
- **Dois atores na mesma posição** são aceitos, o que deixa um personagem escondido atrás do outro. O pedido para a IA diz "evite sobrepor", mas o validador não confere. Sugestão: avisar quando dois atores da mesma cena terminam a menos de 0,15 da largura um do outro no mesmo plano.

## Outras falhas já registradas (sem novidade)

Estão em `revisao-mvp-2026-12-20.md`, seção 2:
- 3: duplicata não confere o catálogo publicado;
- 4: ficha sem campos de publicação;
- 5: área segura do Short;
- 7: fonte padrão no Windows;
- 8: capa com legenda;
- 9: dependências sem versão fixa.

## Riscos não verificados (dependem do PC do estúdio)

- O controle de qualidade da voz (estalo, ritmo de 8 a 20 letras/s) foi calibrado só com a voz sintética. Com Supertonic, Kokoro e Pocket, pode reprovar falas boas ou deixar passar falas ruins.
- O Pocket muda a velocidade por reamostragem, o que altera o tom. Com a aceleração automática até 1,12× para caber em 60 s, a voz pode ficar aguda.
- Desempenho e memória no i7-3770 e o pacote `skia-python` no Windows ainda não foram testados.

## Correções aplicadas (21/12/2026)

`python tests/reproduzir_falhas_mvp.py` agora termina com "corrigida" em F1 a F5 (código 0), e `pytest` passa com 39 testes (eram 32), incluindo o da F6.

| ID | O que mudou | Resultado medido |
|---|---|---|
| F1 | `producao.py` grava `trilha.json` por idioma: semente = SHA-256 do id do episódio, humor do campo novo `trilha` (heroico, divertido, emocionante) e trechos calmos nas cenas com `musica: "calma"`. `mix_sync.py --trilha` escolhe tom, progressão, andamento e melodia pela semente. Sem `--trilha`, o comportamento antigo do pacote v1 fica igual. | Correlação entre dois episódios caiu de 1,0000 para 0,23. PT e EN do mesmo episódio usam o mesmo tom e a mesma progressão. |
| F2 | Campos novos `Cena.pronuncia` (pt/en) e `Episodio.dicionario_pronuncia` (até 60 palavras por idioma). A validação já existente impede que a pronúncia mude o sentido da legenda. `pedido.md` explica os campos à IA. | "Obninsk" vira "Óbninsk" na fala, e a legenda fica igual. |
| F3 | A semente vem de SHA-256 de `semente_base`, id da cena e tomada, e não mais da posição. | Inserir uma cena gerou 1 fala nova, e não 6. |
| F4 | `Episodio.narracao` (velocidade de 0,9 a 1,15 e semente, por canal) e `Cena.tomada` (0 a 99, por idioma). `Fila.regravar(id, cena, idioma)` sobe a tomada e volta o item a rascunho. Há também o comando `python -m estudio regravar ID CENA pt|en`, o endpoint `POST /fila/{id}/regravar` e o botão "Regravar uma fala" no painel. O MCP não expõe nada disso. | Mudar a tomada de uma cena gerou só 1 fala nova. |
| F5 | `Fila.executar()` confere de novo a fila depois de soltar a trava e repete se houver item novo. Devolve `False` só quando outro produtor já estava ativo. | O item enfileirado na saída do produtor foi produzido sem Retomar. |
| F6 | `Episodio.avisos()` aponta história real sem fontes de dois domínios e atores do mesmo plano a menos de 0,15 um do outro no início ou no fim da cena (exceto ao abraçar). Os avisos saem no `validar` do MCP, no CLI e no painel. `Fila.enfileirar` recusa voz real para história real sem as fontes; o modo teste continua liberado. | A produção sem fontes é recusada antes de gastar CPU. A sobreposição só avisa, para não invalidar roteiros já cadastrados. |

Observações:
- `SinteticoTTS` agora injeta o estalo só na primeira síntese do texto, e não pela paridade da semente. O teste de regravação por estalo continua valendo.
- O cache de voz antigo deixa de ser aproveitado (as sementes mudaram); a primeira produção depois da atualização gera todas as falas de novo.
- **Não verificado**: vozes reais (Supertonic, Kokoro, Pocket) e o som das trilhas novas no PC do estúdio. Vale ouvir um episódio de cada humor antes de publicar.

## Ajustes da revisão do PR 1 (22/12/2026)

Esta seção substitui o que a tabela acima diz sobre F1, F2, F4 e F6 onde houver diferença. Testes em `tests/test_revisao_pr.py`.

| ID | O que mudou |
|---|---|
| F1 | A composição foi para `estudio/trilha.py`, com 12 tons, andamento contínuo, 8 progressões por humor (duas por episódio), melodia própria e padrões sorteados de baixo, acordes, bumbo, caixa, suingue e timbre. A partitura não depende da duração: PT e EN têm a mesma. |
| F2 | `dicionario_pronuncia` só aceita acentos e números por extenso (até 9999). O som de nomes próprios vai em `nomes_foneticos`, que exige maiúscula, som parecido e que a pronúncia não seja outra palavra da história, e gera um aviso para o editor ouvir. |
| F4 | `produzir ID` usa a versão salva. Regravar limpa lote, fichas e aprovações, e guarda a versão anterior na tabela `historico`. CLI e painel avisam que o Kokoro ignora a semente. |
| F6 | `revisar` troca o roteiro pelo mesmo ID, com validação, histórico e detecção de duplicatas; recusa se um idioma já foi aprovado. `avisos()` detecta cruzamentos no meio da cena. |
| Mixagem | `-shortest` cortava às vezes o último quadro (4 de 150 junções; 0 de 150 sem ele) e o QC reprovava. Removido, como no commit `58017d5`. |

Correlação da trilha (linha do tempo da Lua em PT, 12,60 s, heroico, só o ID muda):

| IDs | Antes | Agora |
|---|---:|---:|
| lua / lua2 | 0,2329 | 0,0285 |
| winnie / floquinho | 0,9867 | 0,0073 |
| mia / sam | 0,9860 | 0,0300 |
| lua / scarlett | 0,8245 | 0,0102 |

**Limite conhecido**: entre 120 IDs (7.140 pares por humor, 12,6 s), cerca de 0,6% dos pares ainda passam de 0,30, com máximo de 0,79, quando tom e andamento coincidem. O sorteio não compara com episódios anteriores.

## Revisão complementar do PR 1 em 22/12/2026

**F7 e F8 foram corrigidas** no [PR 1](https://github.com/bredbk/plugin-para-ChatGPT/pull/1); ver "Correção de F7 e F8" no fim. As seções abaixo registram o estado anterior. Os resultados abaixo foram reproduzidos no [commit 787ebe0](https://github.com/bredbk/plugin-para-ChatGPT/commit/787ebe01b7bb5b29acc21804875e1db05f985ac1169358788782d0dcc8e29ed7) em Linux com Python 3.12. A suíte passou nos 65 testes do PR e nos 88 testes da integração local com `feat/ritmo-narrativo`. Os dois casos adicionais agora têm testes de regressão.

### F7 · Um nome fonético pode alterar o sentido da narração

**Impacto.** O público pode ouvir o oposto do que está escrito na legenda. O teste usou voz sintética e conferiu o texto enviado ao motor em `timeline.json`.

**Como reproduzir**

1. Em uma cópia de `estudio/exemplos/lua.json`, adicione à raiz `"nomes_foneticos": {"pt": {"Bia": "Bia não"}}`.
2. Valide a cópia e produza em modo `teste` usando uma pasta temporária vazia em `ESTUDIO_DADOS`.
3. Compare os campos da cena `fuga` em `pt/timeline.json` e consulte `pt/qc.json`.

| Campo | Resultado observado |
|---|---|
| Legenda | A bola da Bia sumiu na chuva. |
| Fala enviada ao motor | A bola da Bia não sumiu na chuva. |
| Validação | Aceita o roteiro e recomenda ouvir o nome. |
| Controle de voz | Aprovado. |

**Causa.** Em [validar_dicionario](https://github.com/bredbk/plugin-para-ChatGPT/blob/787ebe01b7bb5b29acc21804875e1db05f985ac1169358788782d0dcc8e29ed7/estudio/voz/texto.py#L149-L172), a validação compara a semelhança sonora das expressões completas. A parte comum permite que uma palavra adicional passe pelo filtro. O controle acústico não verifica a equivalência de sentido.

**Correção sugerida.** Validar a substituição por componente do nome antes da síntese. Rejeitar inserções de palavras independentes e tratar explicitamente nomes compostos, hífens e apóstrofos. Preservar a revisão auditiva de grafias fonéticas válidas.

**Critérios de aceite**

- [x] Recusar `Bia → Bia não` em PT e o caso equivalente `Bea → Bea not` em EN antes de chamar o motor. Indicar idioma e entrada problemática.
- [x] Continuar aceitando `Talkeetna → Talquítna` em `nomes_foneticos` e `Obninsk → Óbninsk` em `dicionario_pronuncia`. Preservar o texto original na legenda.
- [x] Cobrir um nome composto legítimo e uma tentativa de inserir palavras em um nome composto.

### F8 · Roteiro antigo bloqueia a fila e a própria revisão

**Impacto.** Um único registro gravado com uma regra anterior impede o painel de listar inclusive os episódios válidos. A leitura individual do roteiro continua disponível. Não houve evidência de perda dos dados.

**Como reproduzir em uma base descartável**

1. Use o commit `589ecd7` e uma pasta temporária vazia em `ESTUDIO_DADOS`. Mantenha o mesmo caminho absoluto ao trocar de versão.
2. Em uma cópia do roteiro da Lua, mantenha o ID `lua`, troque o texto PT da primeira cena por `Bia chegou a Talkeetna.` e adicione `"dicionario_pronuncia": {"pt": {"Talkeetna": "Talquítna"}}` na raiz. Importe a cópia.
3. Importe outro roteiro válido com ID e texto PT diferentes, sem o dicionário. Abra a mesma base no commit `787ebe0`.
4. Consulte a fila e recupere o roteiro individual. Mova a entrada de `dicionario_pronuncia` para `nomes_foneticos` e envie o JSON completo corrigido com o mesmo ID. Na API local, use o cabeçalho `X-Estudio: local` no POST.

| Operação | Resultado observado |
|---|---|
| `GET /fila` | HTTP 409. A listagem inteira falha. |
| `GET /fila/lua/roteiro` | HTTP 200. O JSON anterior pode ser lido. |
| `Episodio.model_validate` sobre o JSON corrigido | Aprovado. |
| `POST /fila/lua/revisar` com o JSON corrigido | HTTP 409. O erro ainda aponta para o dicionário antigo. |

**Causa.** [Fila.listar e Fila.status](https://github.com/bredbk/plugin-para-ChatGPT/blob/787ebe01b7bb5b29acc21804875e1db05f985ac1169358788782d0dcc8e29ed7/estudio/fila.py#L74-L83) validam cada registro com o contrato atual e propagam o primeiro erro. [Fila.revisar](https://github.com/bredbk/plugin-para-ChatGPT/blob/787ebe01b7bb5b29acc21804875e1db05f985ac1169358788782d0dcc8e29ed7/estudio/fila.py#L196-L216) também exige que a versão antiga passe na validação antes de substituí-la.

**Correção sugerida.** Isolar erros de validação por episódio, identificar os itens que precisam de revisão e bloquear sua produção até a correção. Permitir que o editor salve uma versão válida pelo mesmo ID, arquivando o JSON anterior em uma transação. Preservar tomadas compatíveis e as proteções de aprovação e duplicidade. Evitar conversão automática de grafias sem revisão.

**Critérios de aceite**

- [x] Com um roteiro incompatível e um válido, `GET /fila` retorna HTTP 200, identifica o item afetado e permite operar o restante da fila.
- [x] O painel e o CLI permitem corrigir o rascunho pelo mesmo ID. Após reiniciar, a nova versão permanece válida e a anterior consta uma única vez no histórico.
- [x] Uma correção inválida ou duplicada mantém o registro e o histórico intactos. Versões aprovadas ou em produção continuam protegidas.
- [x] Adicionar um teste de atualização com os dois registros e verificar que repetir a operação sem mudanças não cria nova revisão.

### Correção de F7 e F8 (22/12/2026)

- **F7:** `nomes_foneticos` é conferido parte por parte. Espaço e hífen separam as partes; o apóstrofo fica dentro delas. O número de partes precisa ser igual, partículas como "da" não mudam, e são recusadas negações, outras palavras da história e palavras coladas ao nome ("Bianão"). O erro indica idioma e entrada, antes da síntese. O aviso para ouvir o nome continua.
- **F8:** cada registro é lido separadamente. `GET /fila` devolve o campo `incompativel` com o motivo, e o item não pode ser produzido até a revisão. `revisar` aceita a correção pelo mesmo ID, arquiva o JSON anterior na mesma transação e mantém as tomadas válidas. Nada é convertido automaticamente. O comando novo `python -m estudio roteiro ID` mostra o JSON salvo, para corrigir pelo terminal.
- **Testes:** em `tests/test_revisao_pr.py`. A reprodução da F8 também foi refeita com uma base criada no commit `589ecd7` e corrigida pelo painel.
- **Limite da F7:** a semelhança de som é uma aproximação pela grafia. Uma grafia válida muito diferente pode ser recusada, e uma troca por nome parecido ainda depende de ouvir a prévia.

## Teste com voz real (22/12/2026)

Primeira produção com modelo de verdade: Kokoro 1.0, PT (`pm_alex`) e EN (`af_heart`), Linux. Antes dos ajustes, o exemplo da Lua era **reprovado nos dois idiomas**. A voz sintética dos testes escondia as causas.

| Problema | Causa | Ajuste | Resultado |
|---|---|---|---|
| Volume em −15,1 LUFS (PT) e −14,7 (EN) e áudio até 2 quadros mais longo que o vídeo | Com os picos de uma voz real, o `loudnorm` sai do modo linear | Ganho fixo com limitador só nos picos, sem mudar a duração | Lua: −14,1 e −14,0. Durações iguais |
| Estalo falso em 9 de 10 falas EN dos exemplos | Consoantes "t" e "k" confundidas com estalo | O detector compara com o som em volta | De 77 para 0 falas marcadas, em 172. Em troca, estalos fracos passam mais: com estalos simulados de amplitude 0,1, 0,2 e 0,4, acha 57, 102 e 142 de 172 (antes 116, 141 e 154). Ouça a prévia |
| Falta de um modelo só aparecia depois de renderizar o outro idioma | Vozes carregadas uma de cada vez | Os dois idiomas são conferidos antes | Erro imediato, com o caminho do arquivo |
| Fonte do sistema diferente no Windows | DejaVu não vem no Windows | Fonte incluída no repositório | Vídeo igual em qualquer PC |
| Legenda na área dos botões do Shorts | Largura de 302 em 360 | Máximo de 264, com o mesmo tamanho nas duas linhas | Conferir num celular |

Um episódio de 14 cenas (40,2 s PT e 36,0 s EN) foi aprovado no QC nos dois idiomas. **Não testado:** Windows e i7-3770. Supertonic e Pocket estão na seção seguinte.

## Teste do Supertonic e do Pocket TTS 24L (22/12/2026)

37 falas em português (Masha, Lua e um roteiro de 14 cenas) e 19 em inglês, Linux, 4 núcleos. “Palavras diferentes” compara o texto com a transcrição automática do Whisper small. O transcritor também erra, então o número serve só para comparar as vozes. 

**Decisão do dono (22/12/2026), depois de ouvir as amostras:** Pocket 24L com `rafael` no GatoDrama e `alba` no KittyDrama. A qualidade compensa o tempo maior. A transcrição favorecia o Supertonic em português, mas não mede naturalidade.

| Voz | Falas marcadas no QC | Palavras diferentes | Síntese por segundo de fala | Memória |
|---|---:|---:|---:|---:|
| PT Supertonic M1 | 0 de 37 | 5,3% | 0,58 s | 0,5 GB |
| PT Supertonic F1 | 0 de 37 | 4,9% | 0,53 s | 0,5 GB |
| PT Kokoro pm_alex | 0 de 37 | 6,0% | 0,40 s | 0,6 GB |
| PT Pocket 24L rafael (padrão) | 2 de 37 | 13,1% | 1,76 s | 2,7 GB |
| PT Pocket 24L eponine | 0 de 37 | 16,6% | 1,59 s | 2,7 GB |
| PT Pocket 24L marius | 2 de 37 | 39,6% | 1,73 s | 2,7 GB |
| EN Kokoro af_heart | 0 de 19 | 3,7% | 0,48 s | 0,5 GB |
| EN Pocket 24L alba (padrão) | 0 de 19 | 2,2% | 1,75 s | 3,3 GB |
| EN Supertonic M1 | 0 de 19 | 5,1% | 0,88 s | 0,5 GB |

As falas marcadas são refeitas com outra semente na produção. O exemplo da Lua foi aprovado nos dois idiomas com Supertonic + Kokoro e com Pocket nos dois. O roteiro de 14 cenas foi aprovado com Supertonic + Kokoro e com Pocket nos dois (33,4 s PT, 39,3 s EN).

Defeitos encontrados e corrigidos no adaptador Pocket, que **não gerava nenhuma fala**:

- `tokenizers` 1.0 é incompatível com `pocket-tts` 4.0.1. `requirements-pocket.txt` fixa a versão anterior.
- `inference_mode` no adaptador causava erro na thread de decodificação da biblioteca.
- A biblioteca usava um núcleo. Com dois, o tempo caiu de 2,08 para 1,37 s por segundo de fala.
- O ajuste de velocidade mudava o tom da voz. Agora usa `atempo`.

Também corrigido: o ajuste de volume podia parar antes da meta. O roteiro de 14 cenas em inglês saiu com −14,84 LUFS, perto do limite de −15. Depois do ajuste, os seis vídeos deste teste ficaram entre −13,99 e −14,15.

Pontos em aberto:

- **O QC não confere palavras.** A voz `marius` quase não foi marcada, embora pouco compreensível para o transcritor. Ouça a prévia inteira antes de aprovar, sobretudo com uma voz nova.
- No Pocket `rafael`, o transcritor ouviu sons extras no início de algumas falas (“A Masha…”, “E a família…”).
- A Kyutai não documenta a licença da voz `rafael`. `alba` é CC BY 4.0 e pede crédito. Vozes dos conjuntos Expresso e EARS (`cosette`, `jean`) são só para uso não comercial.
- A licença do Supertonic 3 (OpenRAIL-M) exige avisar que o conteúdo é gerado por máquina.
