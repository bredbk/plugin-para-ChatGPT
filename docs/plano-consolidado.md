# Plano consolidado do estúdio GatoDrama / KittyDrama

**Guia de execução vigente** — [MVP 4.0 e requisitos de aceite](mvp.md). Para A6 consultar o [protocolo Pocket TTS](plano-voz-pocket-tts-24l.md) e a [ficha de avaliação](ficha-piloto-voz.md). As prioridades e próximas ações abaixo registram a versão anterior.

**Histórico**: 3.1, de 18/12/2026 (3.0 de 16/12/2026; a 3.1 acrescenta a seção 9, sobre o plugin)
**Substitui** como guia de execução: o "Plano Completo v2.0" (PDF) e as conclusões espalhadas em `analise-lacunas-fluxo-producao.md`. Este arquivo fica como **histórico da pesquisa** e das evidências.
**Base técnica**: o kit de animação programática do dono (`docs/relatorios/gatodrama-masha-m1/`) e o relatório do PC RX 580 (`docs/relatorios/projeto4-rx580/`).

---

## 1. Decisões tomadas

| Tema | Decisão |
|---|---|
| Canais | Dois canais com o **mesmo episódio**: **GatoDrama** (português do Brasil) e **KittyDrama** (inglês dos EUA). |
| Formatos | **Shorts verticais de até 60 s** e **vídeos longos horizontais** (16:9). |
| Tema | **Histórias reais com gatos como protagonistas**: heroísmo, situações engraçadas e histórias emocionantes. A pauta inicial está em `docs/pauta-historias-gatos.md`. |
| Produção do vídeo | **Animação programática local**: personagens, cenários, movimento e legendas desenhados por código (motor derivado do `gatos.py`). Roda na CPU, sem créditos e sem depender da placa de vídeo. |
| Voz | Modelos locais (Supertonic e Kokoro) ou a voz do dono. Desde 22/12/2026 o padrão é o Pocket TTS 24L (rafael e alba). |
| Trilha | Composta por código (`mix.py`), original. |
| Custo | **Zero por episódio**, além da energia do PC. Sem créditos pagos. |
| Hardware | Windows 10, i7-3770, RX 580 8 GB, 24 GB de RAM. A RX 580 é opcional: pode gerar fundos estáticos por Vulkan (`sd-cli`). |
| Desenvolvimento | O dono, com ajuda do Claude. Python local, SQLite, sem servidor. |
| Publicação | **Automática e agendada pela API** (fase U, em `docs/publicacao-automatica.md`): envio privado com data marcada, e o YouTube publica sozinho. Cada vídeo só sobe depois de aprovado no painel. Até a fase U ficar pronta, o envio é manual no Studio. |
| Complementos | Flow (Google AI Pro) e Wan local ficam como recursos opcionais, fora do fluxo principal. |

---

## 2. Como um episódio é produzido

```
Pauta (história real + fontes)
  → Roteiro PT-BR e EN-US (ChatGPT, revisado pelo dono)
  → episodio.json (cenas, falas, legendas, personagens, fontes)   ← validado por script
  → Voz PT-BR  |  Voz EN-US                                        (CPU)
  → Tempo das cenas calculado pela duração real das falas           (um por idioma)
  → Render: Short 9:16 PT, Short 9:16 EN, trecho 16:9 PT, trecho 16:9 EN
  → Trilha + mixagem + normalização
  → QC técnico (resolução, duração, loudness, quadros pretos, legendas)
  → Ficha de publicação por canal (título, descrição, fontes, decisões)
  → Fila de publicação → agenda manual no Studio de cada canal
```

**Estados no banco** (um registro por episódio e idioma): Pauta → Fatos conferidos → Roteiro aprovado → JSON válido → Voz pronta → Renderizado → QC aprovado → Ficha pronta → Agendado → Publicado → Analisado (D+2, D+7, D+28). Cada transição grava data e hora, e assim o pipeline mede o tempo do dono em cada etapa.

---

## 3. Um episódio, dois canais

- **Um único `episodio.json`** guarda a estrutura visual (cenas, personagens, ações) e os **textos nos dois idiomas** (falas, legendas, cartelas, título e descrição).
- **A voz de cada idioma comanda o tempo** daquele idioma. Português e inglês têm durações diferentes, então cada versão é renderizada com sua própria programação de cenas. As imagens são as mesmas e só o tempo se ajusta.
- **Adaptação, não só tradução**: unidades (km e milhas), formato de data, expressões e humor. O ChatGPT propõe e o dono revisa. A ficha registra quem revisou.
- **Legendas embutidas** em cada idioma, mais um arquivo SRT para o YouTube.
- **Controle de identidade dobrado**: o plano v2.0 previa um único canal e deixava "múltiplos canais" para depois da F6 (P18). Agora, desde o primeiro dia:
  - cada canal tem a sua ficha, a sua fila e o seu **ID de canal fixado**;
  - o envio manual exige conferir o canal certo no Studio. Na fase de API, cada canal tem a sua autorização OAuth separada, e o sistema recusa enviar a versão EN ao canal BR e vice-versa;
  - os testes T01 e T06 do plano passam a ser feitos **por canal**.
- **Políticas valem por canal**: cada canal é avaliado inteiro para monetização (seção 6). Publicar o mesmo episódio nos dois canais não é conteúdo reutilizado, porque são públicos e idiomas diferentes e a obra é própria. Os dois canais devem manter a mesma regra de variedade.

---

## 4. Formatos

### 4.1 Short vertical (até 60 s)
- 1080 × 1920, 30 fps, uma história por Short.
- Gancho nos primeiros 2 a 3 segundos, cartela "HISTÓRIA REAL" (ou "TRUE STORY"), legenda grande, como no kit atual. Sem barra de progresso (decisão do dono em 24/12/2026).
- A duração vem da narração (de 45 a 60 s), não de 18 blocos fixos.

### 4.2 Vídeo longo horizontal (16:9)
- 1920 × 1080, 30 fps.
- **Proposta de formato** (a validar no piloto): **compilação temática** de 5 a 8 histórias, com 6 a 12 minutos. Exemplos: "Gatos que salvaram vidas", "Gatos que viraram autoridade", "Gatos que voltaram para casa".
  - Cada história é **re-renderizada em 16:9**, não esticada do vertical. O motor precisa de layouts para os dois formatos.
  - O vídeo tem **abertura e transições narradas**, que ligam as histórias e acrescentam contexto. Isso dá valor próprio à compilação.
  - **Capítulos** na descrição, gerados automaticamente a partir dos tempos de cada história.
- Variante futura: um episódio longo de uma única história, com mais detalhes, quando houver material.

### 4.3 Reaproveitamento entre formatos
Cada história nasce uma vez (pauta, roteiro e JSON) e rende **4 arquivos**: Short PT, Short EN, trecho 16:9 PT e trecho 16:9 EN. Os trechos 16:9 se juntam nas compilações.

---

## 5. Ferramentas

| Função | Ferramenta | Situação |
|---|---|---|
| Roteiro, tradução, JSON e ficha | ChatGPT Plus (prompts fixos) | Em uso |
| Animação | Motor programático em Python (Pillow + PyAV), derivado do `gatos.py` | Funciona. Vai ser refatorado. |
| Voz PT-BR | Pocket TTS 24L, voz rafael (escolha do dono em 22/12/2026) | Funciona; confirmar licença da voz |
| Voz EN-US | Pocket TTS 24L, voz alba (escolha do dono em 22/12/2026) | Funciona |
| Trilha | `mix.py` (síntese por código) | Funciona. Vai ganhar variação. |
| Mixagem e codificação | FFmpeg (imageio-ffmpeg) e PyAV | Funciona |
| Legendas SRT | Geradas a partir do JSON e dos tempos das falas (sem transcrição) | A fazer |
| QC | ffmpeg/ffprobe (`ebur128`, `blackdetect` etc.) | A fazer |
| Banco e fila | SQLite + espelho no Google Sheets | A fazer |
| Fundos opcionais | `sd-cli` com Vulkan na RX 580 | Opcional |
| Acabamento manual | FilmCraft | Opcional |
| Armazenamento | SSD local (trabalho), Drive 5 TB (arquivo) e HD externo (backup) | HD externo a definir |

**Observação**: as legendas e o SRT podem sair **direto do JSON**, porque o texto é conhecido e os tempos vêm da voz. O WhisperX deixa de ser necessário no fluxo principal.

---

## 6. Regras de conteúdo e política (resumo)

Detalhes e citações na seção 8 de `analise-lacunas-fluxo-producao.md`.

1. **Cada episódio com enredo, foco e desfecho próprios.** A política de conteúdo inautêntico do YouTube aceita séries com personagens recorrentes desde que cada vídeo seja distinto. O que impede a monetização é "the same situation over and over again with the same outcome". A pauta mistura heroísmo, humor e emoção.
2. **Variedade visual e sonora**: cenários, props, paletas e trilhas diferentes por história.
3. **Fatos conferidos** em pelo menos duas fontes. Citar as fontes na descrição. Não expor pessoas reais: sem nomes de crianças, sem endereços e sem imagens de pessoas reais.
4. **Divulgação de IA**: animação não realista e voz não realista **não exigem** a marcação "Uso de IA". Registrar a decisão na ficha.
5. **Público infantil**: decidir por episódio se é "feito para crianças" (P34). O estilo de desenho pode levar a essa classificação. Temas como bebê abandonado e acidentes pedem cuidado na narração.
6. **Sem personagens de IA dando conselhos** de saúde, direito ou finanças.
7. **Personagens próprios**: nunca imitar personagens de outras obras. Evitar gatos ligados a marcas ou obras protegidas (por exemplo, memes registrados ou personagens de livros e filmes). Contar o **fato público**, não o livro ou o filme.
8. **Fonte tipográfica livre** (licença OFL) no lugar da Segoe UI Black (P37).

---

## 7. Roteiro de desenvolvimento

### Fase A: motor e piloto local (sem APIs). Substitui a F1.5.
| Passo | Entrega | Critério de pronto |
|---|---|---|
| A1 | **Motor + `episodio.json`**: o `gatos.py` vira um motor que lê o JSON. Os 4 episódios atuais (Tara, Masha, Piran, Lilly) são migrados para JSON. | O motor reproduz o Masha a partir do JSON, sem texto no código. |
| A2 | **A voz comanda o tempo**: gerar a voz primeiro e calcular a duração das cenas. **Código pronto em `estudio/voz/`** (ver `estudio/voz/LEIAME.md`), testado com o motor sintético. Falta rodar com o Supertonic no PC. | Nenhuma fala cortada e nenhuma pausa maior que 0,8 s. Legenda e voz com o mesmo texto. QC por frase aprovado. |
| A3 | **Bilíngue**: textos PT e EN no JSON, uma voz por idioma e um render por idioma. | O mesmo JSON gera o Short PT e o Short EN. |
| A4 | **Qualidade visual**: render em 2× (antisserrilhado) e saída em 1080 × 1920, boca sincronizada pela intensidade da voz, zoom e pan suaves e transições. | O dono aprova a fluidez num episódio de teste. |
| A5 | **Formato 16:9 e compilação**: layouts horizontais, abertura e transições narradas, capítulos automáticos. | Uma compilação de 4 histórias em 16:9, nos dois idiomas. |
| A6 | **Voz natural**: comparar Supertonic, Kokoro PT-BR e voz própria. Escolher a voz padrão de cada canal. | Nota do dono registrada para cada opção. |
| A7 | **Áudio e QC**: normalização final medida, trilha com variação, relatório de QC. | O QC reprova um arquivo de teste com problema e aprova o correto. |
| A8 | **Banco, estados e fila**: SQLite, estados da seção 2, espelho no Sheets e ficha por canal com título, descrição, fontes, capítulos e decisões. | Uma semana de episódios acompanhada pelo quadro. |

**Piloto da fase A**: 3 histórias novas da pauta, produzidas de ponta a ponta nos 2 idiomas e nos 2 formatos. Medir o **tempo do dono** e o **tempo de máquina** por episódio (P15 e P33).

### Fase P: o plugin
Roda em paralelo à fase A. Os passos estão na seção 9.3.

### Fases seguintes (do plano v2.0, agora por canal)
- **F2 Base privada** → **F3 Leitura** (catálogo e Analytics) → **F4 Envio privado** → **F5 Agenda** → **F6 Operação**. Mantêm os controles do plano v2.0 (identidade, privado explícito, aprovação por versão, testes T01–T12), aplicados **a cada canal**.
- Só começar a F2 depois que o piloto da fase A mostrar que a publicação manual virou o gargalo.

---

## 8. Pendências ativas

| ID | Tema | O que falta |
|---|---|---|
| P05 | Direitos e avisos | Ficha por episódio: fontes da história, público infantil e decisão sobre IA. |
| P09–P10 | OAuth e canais | Só na fase de API: uma autorização por canal e o ID fixado de cada um. |
| P14 | Segurança e LGPD | Fluxo de dados local. Nenhum dado pessoal de terceiros nas histórias. |
| P15 / P33 | Tempo | Medir o tempo do dono e o de máquina no piloto da fase A. |
| P16 / P22 | Recuperação e backup | Backup do código, dos JSON e das vozes (Git + HD externo + Drive). |
| P20 | Upload | Medir o upload da fibra (não bloqueia). |
| P32 | Testes técnicos | Voz (A6). O teste de escala do Wan virou opcional. |
| P34 | Público infantil | Decidir por episódio. |
| **P35** | **Dois canais** | **Fechada em grande parte (18/12/2026)**: BR = @gatodramatv (`UCCFBCD2LdJPFt3J1SVF3GWg`, 16 Shorts); EN = @kittydramatv0 (`UCL_0Cmnbpr16oeAvB_PY-nw`, 12 vídeos). O dono acredita que estão em **contas Google separadas** (20/12/2026); o primeiro login da fase U confirma. Com isso, são um projeto Google, um login e um token por conta, e dois logins por semana no modo Testing (`docs/publicacao-automatica.md`, seção 3.1). Os IDs ficam fixados na trava de canal. |
| **P36** | **Tradução** | Definir quem revisa o inglês e o padrão de adaptação (unidades, humor). |
| **P37** | **Fonte tipográfica** | Trocar a Segoe UI Black por uma fonte de licença livre. |
| **P38** | **Checagem das histórias** | Conferir cada história da pauta em duas fontes antes do roteiro. |

Pendências do v2.0 que **deixam de ser críticas** com a animação programática: P06 (geradores de mídia), P19 (créditos do ArtCraft), P26 (Flow), P23 (FilmCraft), P27 e P29 (hardware). Elas continuam registradas na análise.

---

## 9. O plugin: o que ainda falta no planejamento (revisão de 18/12/2026)

As fases A1–A8 cuidam da **fábrica**: voz, render, mixagem e QC. O plano ainda **não define o plugin**, que é a peça que o dono usa para criar o conteúdo e acompanhar o fluxo. Ele aparece só como "ChatGPT com prompts fixos" e "SQLite + Sheets". Esta seção registra as lacunas e propõe como fechá-las.

### 9.1 O que o plugin é (proposta)

Um **coordenador local em Python** (`estudio`), com três camadas:

| Camada | O que faz | Onde roda |
|---|---|---|
| **Núcleo** | Banco SQLite, estados do episódio, validação do `episodio.json`, fila de produção, chamada da fábrica (`estudio.voz`, motor, mixagem) e fichas de publicação. | PC do estúdio |
| **Ponte com o ChatGPT** | Leva o trabalho criativo (pauta, roteiro, adaptação PT/EN, títulos) para o ChatGPT e traz de volta um JSON válido. | ChatGPT Plus + PC |
| **Painel do dono** | Mostra a fila, as pendências de aprovação, o QC e os vídeos prontos. Nenhuma ação sensível sai do chat sem passar por aqui. | Navegador local (HTML gerado) |

A ponte com o ChatGPT tem **três níveis**. O plugin funciona desde o primeiro nível, e os outros só tiram trabalho manual:

1. **Pacote de prompts + ficha copiável** (funciona hoje). O núcleo gera o pedido pronto (história, fontes, regras, esquema JSON). O dono cola no ChatGPT, cola a resposta de volta, e o núcleo valida. Sem servidor e sem conta extra.
2. **Plugin MCP no ChatGPT.** Em out/2026 o "modo desenvolvedor" deixou de existir e servidores MCP próprios passaram a ser adicionados em **chatgpt.com/plugins → Add**, segundo fontes de terceiros e um post no fórum da OpenAI. As fontes divergem sobre o nome do botão e sobre quais ações cada plano permite, e há relatos de contas pessoais sem a opção. Exige um **endereço HTTPS público** (por exemplo, um túnel gratuito para o PC) e autenticação. Fica condicionado à pendência P39.
3. **Login com ChatGPT no próprio núcleo.** O *Sign in with ChatGPT* da OpenAI permite que **projetos pessoais que rodam localmente** usem a cota do plano (Plus) sem chave de API, segundo o cookbook oficial. Não está claro se um app local de código fechado se qualifica. Com isso, o núcleo poderia gerar roteiro, tradução e títulos sozinho, deixando o chat para revisão. Fica condicionado à pendência P40.

### 9.2 Lacunas encontradas

| # | Lacuna | Por que importa | Proposta |
|---|---|---|---|
| L1 | **O plugin não tem especificação**: comandos, telas e ferramentas não estão definidos. | Sem isso não há o que implementar nem testar. | Fase P abaixo. Comandos mínimos: `estudio pauta`, `estudio novo`, `estudio pedido`, `estudio importar`, `estudio produzir`, `estudio ficha`, `estudio status`. |
| L2 | **Não há esquema formal do `episodio.json`.** O `masha.json` é só um exemplo. | O ChatGPT precisa de um contrato para devolver JSON válido, e o motor A1 precisa saber o que ler. | JSON Schema versionado (`schema/episodio-v1.json`), com cenas, textos PT/EN, pronúncia, personagens, cenário, ações, fontes e ficha. |
| L3 | **Os prompts não existem.** "Prompts fixos" está no plano, mas nenhum foi escrito. | O roteiro e a adaptação são o coração do conteúdo e definem a qualidade. | Pacote versionado em `prompts/`: pauta, checagem de fatos, roteiro do Short, adaptação EN-US, título/descrição/tags, roteiro da compilação 16:9. Cada um com exemplo e saída em JSON. |
| L4 | **O motor visual não compõe histórias novas.** O `gatos.py` tem 4 histórias desenhadas à mão, cena a cena. | Sem isso, cada história nova exige programar desenhos. O plugin não consegue criar conteúdo sozinho. **É o maior risco técnico.** | O A1 precisa de uma **biblioteca de cenários, objetos e ações** (casa, rua, hospital, caixa, ambulância, gato pulando, pessoa chegando) que o JSON combina. O ChatGPT escolhe das listas; não inventa desenhos. |
| L5 | **Não há miniatura (thumbnail).** | O Short dispensa, mas o vídeo longo 16:9 depende dela para ser clicado. | Gerar a miniatura pelo próprio motor (quadro-chave + título grande) em 1280 × 720, PT e EN. |
| L6 | **O volume de pauta não fecha com a meta.** A meta é publicação diária; a pauta tem 19 histórias, 10 com fontes. | Em menos de um mês a pauta acaba, e cada história ainda precisa de checagem em duas fontes. | O plugin precisa de um **funil de pauta**: o ChatGPT sugere histórias com links, o dono marca a checagem, e o banco mostra quantos dias de estoque existem. Meta: 14 dias de histórias aprovadas à frente. |
| L7 | **Banco e estados sem desenho de tabelas.** | Sem isso não há fila, nem medida do tempo do dono (P15). | Tabelas: `historia`, `fonte`, `episodio`, `versao` (idioma × formato), `transicao`, `aprovacao`, `arquivo`, `publicacao`. Uma linha por mudança de estado, com data e hora. |
| L8 | **Aprovações sem regra.** O PDF exige aprovar o arquivo e o horário, e o plano atual não diz onde isso acontece. | Com dois canais, o erro mais provável é publicar no canal ou idioma errado. | Aprovação no painel local, gravada com o hash do arquivo. Mudar o arquivo invalida a aprovação. A ficha mostra o canal e o idioma em destaque. |
| L9 | **Segurança da ponte.** | Um plugin MCP exposto na internet pode receber comandos de qualquer um. | Só ferramentas de **leitura e rascunho** no MCP (listar pauta, criar rascunho, validar JSON, ver status). Produzir, aprovar e publicar ficam **só no painel local**. Token próprio e túnel desligado quando não estiver em uso. |
| L10 | **Os testes do plano v2.0 (T01–T12) são da fase de API.** | A fase A e o plugin não têm critério de aceite. | Testes novos: JSON inválido é recusado; o pedido gerado contém o esquema; a importação registra a versão; a aprovação cai quando o arquivo muda; a ficha do canal EN não aceita o arquivo PT. |
| L12 | **Substituir o vidIQ.** O dono usa o app do vidIQ no ChatGPT, que tem só 150 créditos grátis por mês e compartilha chats com o vidIQ. | É a referência de funções que o plugin privado precisa cobrir. | Fase V, detalhada em `docs/paridade-vidiq.md`: as mesmas funções com YouTube Data API e Analytics API gratuitas, coletor próprio e ChatGPT. Nenhuma função fica sem equivalente; volume de busca e notas proprietárias ficam parciais. |
| L13 | **Postagem automática.** O plano deixava o envio para o fim (F4/F5) e manual até lá. | A meta é publicação diária em dois canais. | Fase U em `docs/publicacao-automatica.md`: envio privado com `publishAt`, um token por canal com conferência do ID, aprovação por hash e envio semanal em lote. Cota padrão de cerca de 100 envios por dia, sem auditoria. |
| L14 | **Catálogo existente e repetição.** O canal BR já tem 16 Shorts, com a Masha publicada duas vezes e dois vídeos fora do tema (`docs/canal-gatodrama-diagnostico.md`). | A regra contra conteúdo repetitivo vale para o canal inteiro. | Importar o catálogo para o banco (primeira tarefa da fase V) e recusar pauta já publicada no mesmo canal, salvo nova versão justificada. |
| L11 | **Retorno dos resultados.** A leitura de Analytics ficou para a F3. | Sem saber o que funcionou, a pauta não melhora. | Até a F3: o dono anota views e retenção em D+2 e D+7 no painel, e o plugin cruza com o tom da história (herói, humor, emoção). |

### 9.3 Fase P: o plugin (em paralelo à fase A)

| Passo | Entrega | Critério de pronto |
|---|---|---|
| P-1 | **Esquema do episódio** (L2) e validação com mensagens em português. | O `masha.json` passa; um JSON com cena sem texto EN é recusado com a linha do erro. |
| P-2 | **Banco e comandos básicos** (L1, L7): `pauta`, `novo`, `status`. | Uma história entra na pauta e aparece no `status` com o estado e o tempo parado. |
| P-3 | **Pacote de prompts** (L3) + `pedido` e `importar` (ponte nível 1). | Do zero ao `episodio.json` válido de uma história nova da pauta, só colando no ChatGPT. |
| P-4 | **Painel local** (L8): fila, QC, aprovação com hash e ficha por canal. | Aprovar, trocar o arquivo e ver a aprovação cair. |
| P-5 | **Ponte nível 2 ou 3**, conforme P39 e P40. | O ChatGPT cria um rascunho no banco sem copiar e colar, ou o núcleo gera o roteiro sozinho. |
| P-6 | **Funil de pauta e retorno** (L6, L11). | O painel mostra os dias de estoque e a tabela de desempenho por tom. |

A **fase V** (paridade com o vidIQ, passos V-1 a V-6 em `docs/paridade-vidiq.md`) entra junto: V-1, V-2 e V-4 só leem dados públicos e já ajudam a escolher a pauta. Ela antecipa a F3 do plano v2.0.

A ordem sugerida é **P-1 → V-1 → A1 → P-2 → V-2 → P-3**: o esquema define o que o motor A1 lê e o que o ChatGPT escreve, então vem primeiro.

### 9.4 Pendências novas

| ID | Tema | O que falta |
|---|---|---|
| **P39** | **Plugin MCP no Plus** (substitui P07 e P24) | No ChatGPT web do dono, abrir chatgpt.com/plugins e ver se existe a opção de adicionar servidor MCP próprio, e se aceita ações de escrita. Anotar o nome exato do botão e a data. |
| **P40** | **Login com ChatGPT** | Ler os termos atuais do *Sign in with ChatGPT* e confirmar se um app pessoal local, de código fechado, pode usar a cota do Plus. Se não puder, o nível 3 sai do plano. |
| **P41** | **Túnel HTTPS** | Só se P39 der certo: escolher um túnel gratuito, testar com o PC ligado e definir quando ele fica desligado. |
| **P42** | **Miniaturas** | Definir o modelo de miniatura do vídeo longo nos dois idiomas. |
| **P43** | **Estoque de pauta** | Definir a meta de histórias aprovadas à frente e quem checa as fontes. |
| **P44** | **Regras da API do YouTube** | Ler as políticas atuais para desenvolvedores: por quanto tempo o coletor pode guardar dados públicos, como atualizar ou apagar, e se a cota padrão tem limite separado para buscas. |

Fontes desta revisão (secundárias, exceto o cookbook): [OpenAI Cookbook: Sign in with ChatGPT](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt), [OpenAI DevKit](https://github.com/openai/sign-in-with-chatgpt-devkit), [Fórum da OpenAI: Developer Mode ausente](https://community.openai.com/t/developer-mode-missing-and-mcp-app-creation-unavailable-across-multiple-chatgpt-accounts/1402294), [Fórum: app local de código fechado](https://community.openai.com/t/sign-in-with-chatgpt-are-free-closed-source-local-apps-eligible/1423994), [DEV: MCP sem developer mode](https://dev.to/kinzarra/chatgpt-mcp-how-to-add-an-mcp-server-now-that-developer-mode-is-gone-4ia).

---

## 10. Próxima ação
Pacote para o PC de produção: `entregas/GatoDrama-Producao-v1.zip` (montado por `producao/empacotar.py`).
1. **No PC do estúdio**: instalar o pacote, rodar `produzir.bat episodios\masha.json pt` e mandar o `qc.json`.
2. **Na conta do ChatGPT**: verificar P39 (chatgpt.com/plugins) e P40 (termos do login com ChatGPT). São verificações de minutos e definem o nível da ponte.
3. **Começar o passo P-1**: o esquema do `episodio.json`, que destrava o A1 e os prompts.
