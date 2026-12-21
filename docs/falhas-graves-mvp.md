# Falhas graves do MVP do Estúdio

**Data**: 21/12/2026
**Versão analisada**: branch `develop/estudio-mvp`, commit `93d7a92`
**Revisão completa**: `revisao-mvp-2026-12-20.md` (estas são as falhas 1 e 2 de lá)
**Como reproduzir as duas**: `python tests/reproduzir_falhas_mvp.py` (cerca de 1 minuto; termina com código 1 enquanto as falhas existirem)

| ID | Falha | Gravidade | Situação |
|---|---|---|---|
| **F1** | A trilha musical é a mesma em todos os episódios de cada canal. | Alta: risco de monetização do canal inteiro | Reproduzida em 21/12/2026 |
| **F2** | O contrato v2 não aceita correção de pronúncia. | Alta: erro audível de nomes e o mesmo tipo de falha que tirava engajamento | Reproduzida em 21/12/2026 |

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
