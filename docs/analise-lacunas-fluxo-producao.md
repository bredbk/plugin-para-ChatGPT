# Análise de lacunas: Plano Completo v2.0 do estúdio

> **Aviso (16/12/2026):** este documento é o **histórico da pesquisa**. O guia de execução atual é [`plano-consolidado.md`](plano-consolidado.md), e a pauta de histórias está em [`pauta-historias-gatos.md`](pauta-historias-gatos.md). Algumas conclusões das seções 3 a 7 foram superadas pelas seções 9 e 10.


**Data**: 16/12/2026
**Documentos analisados**: `docs/Estudio-YouTube-Plano-Completo-v2.pdf` (20 páginas) e `docs/Estudio-YouTube-Acompanhamento-v2.xlsx` (abas Resumo, Roadmap, Pendências, Testes, Piloto, Fichas e Custos).
**Convenção**: os códigos P01–P18 e T01–T12 vêm do plano. P19 em diante e T13 em diante são propostos aqui.

## 1. Diagnóstico

O plano v2.0 é sólido na **governança da publicação**: identidade do dono, OAuth, escopos mínimos, envio privado, preservação de metadados, cotas, falhas, políticas e testes de aceitação. A regra "medir antes de investir" está bem aplicada e deve ser mantida.

A lacuna principal é de **escopo**. O plugin deveria coordenar o fluxo do estúdio inteiro, mas o plano cobre quase só a etapa final. Sua máquina de estados tem cinco passos, de "Rascunho" a "Agendado". O que acontece antes da ficha não tem módulo, estado, automação nem teste: roteiro, geração das cenas por IA, narração, montagem, legendas, controle de qualidade, capa e Shorts.

No perfil deste estúdio (seção 2), essas etapas concentram a maior parte do trabalho diário. Também são as de **menor risco**: rodam no computador do dono, não exigem permissão de escrita no YouTube e quase não dependem das pendências de política. Por isso podem gerar ganho de tempo antes das fases de integração F3–F5.

## 2. Perfil do estúdio (informado pelo dono em 16/12/2026)

| Tema | Resposta | Consequência para o desenho |
|---|---|---|
| Ferramentas | Família **ArtCraft** no **Windows**: ArtCraft para gerar imagem e vídeo, FilmCraft para editar | O FilmCraft pode ser controlado por script (3.5). |
| Gravação | **Pouca gravação** | Não é preciso automatizar câmera nem OBS. Os arquivos que entram são **clipes gerados** e narração. |
| Conteúdo | Minidramas, vídeo gerado por IA, narração e Shorts | A geração por IA é o centro do fluxo (3.3). |
| Personagens e vozes | **Personagens gerados por IA**, **voz gerada por IA** e **voz própria** | Consistência de personagem, proveniência e divulgação de conteúdo sintético viram requisitos (3.3 e 4). |
| Volume | **Diário ou mais** | Produção em lote e uma fila com dias de folga são as automações de maior valor (3.11). |
| Internet | Fibra de 600 Mbit/s, sem limite de tráfego | Não deve ser gargalo. Falta medir o **upload**, porque fibra residencial pode ser assimétrica (P20). |
| Desenvolvimento | O próprio dono, com ajuda do Claude | Python local, SQLite e scripts, sem servidor no começo (5.4). |
| Estágio | Estúdio iniciante | Começar pelo mínimo gratuito. Contratar qualquer serviço só depois do piloto. |
| Assinaturas (do plano) | ChatGPT Plus e Google AI Pro com 5 TB | O ChatGPT fica com o trabalho editorial e o Drive com o arquivo. |

## 3. O que falta no plano

### 3.1 Orquestração do fluxo completo (lacuna estrutural)
- **Estados de ponta a ponta para um episódio**: Ideia → Roteiro aprovado → Lista de cenas → Em geração → Tomadas selecionadas → Narração pronta → Montado → Legendado → QC aprovado → Pacote pronto → *(estados do plano: Revisado → Envio privado → Conferido → Agendado)* → Publicado → Analisado (D+2, D+7, D+28).
- **Regras de transição**: um episódio só avança se os requisitos da etapa existirem. Exemplos: não sai de "Tomadas selecionadas" sem proveniência registrada; não sai de "QC" com reprovação.
- **Data e hora automáticas em cada transição.** Isso mede o tempo real por etapa sem cronômetro e responde à P15 com dados contínuos, além dos três episódios do piloto.
- **Quadro de acompanhamento**: começar como uma aba no Google Sheets, apenas espelhando o banco local, antes de qualquer painel web.
- **Limite de trabalho em andamento**: com publicação diária, limitar quantos episódios ficam ao mesmo tempo em "Em geração" e "Montado", para evitar uma pilha de episódios inacabados.

### 3.2 Pré-produção: roteiro e bíblia da série
- **Banco de ideias** com série, prioridade e status.
- **Bíblia visual da série**: para cada personagem e cenário, imagens de referência aprovadas, descrição fixa, "prompt base" e voz associada. O plano cita o NotebookLM para continuidade (p. 4), mas não define formato nem local. A bíblia é a entrada da transferência de identidade do ArtCraft e a principal defesa contra personagens que mudam de rosto entre episódios.
- **Roteiro estruturado e lista de cenas em JSON**: para cada cena, texto, personagens, cenário, enquadramento, duração, formato (16:9 ou 9:16) e falas. O ChatGPT gera a lista a partir de um prompt fixo e um script valida antes de seguir.
- **Calendário de produção**: blocos de geração, montagem e revisão no Google Calendar, com datas-limite contadas de trás para frente a partir da data de publicação.

### 3.3 Geração por IA (centro do fluxo, ausente do plano)
- **Prompts por cena** montados a partir da lista de cenas e da bíblia.
- **Geração no ArtCraft**. Segundo o README oficial, ele dá acesso a modelos de imagem (Nano Banana, GPT Image, FLUX, Midjourney) e de vídeo (Veo 3.1, Kling, Seedance, Sora, Grok, entre outros), pelo próprio ArtCraft ou por outros provedores. **O README não informa custos, créditos nem termos comerciais**: isso é a P19.
- **Monitor da pasta de saída**: cada tomada gerada entra no banco com nome padronizado (`SERIE_T01_EP015_C03_TK02`), checksum e metadados técnicos (`ffprobe`).
- **Registro de proveniência por tomada**: modelo, provedor, versão, prompt, imagens de referência, semente (se houver), data, custo e termos vigentes. Esse registro sustenta as decisões de direitos (P05 e P06) e a divulgação de conteúdo sintético (`containsSyntheticMedia`, p. 8 do plano).
- **Métricas de geração**: tomadas geradas por tomada usada e **custo por segundo aprovado**. Com publicação diária, a geração é o **maior custo variável do estúdio**. Pelos preços oficiais do ArtCraft, a meta preliminar de R$ 100 por mês (p. 18) não cobre vídeo diário gerado por IA (estimativa na seção 8.3).

### 3.4 Narração e voz
- **Voz própria**: sem estúdio profissional, um microfone USB simples e um canto com tecidos já ajudam. Depois, **normalizar** a gravação com ffmpeg (3.7).
- **Voz por IA**: registrar provedor, voz e termos de uso. Clonar a **própria** voz é a opção mais segura. Nunca imitar terceiros.
- **Corte de silêncios e respiros** na narração (ferramentas como auto-editor; não verificado nesta pesquisa).

### 3.5 Montagem no FilmCraft
O README oficial do FilmCraft diz que **todas as ações do editor são comandos** (mais de 650), acessíveis por **linha de comando (`filmcraft-cli`), canal JSON por TCP e servidor MCP**. Isso permite:
- **montar o primeiro corte automaticamente** a partir da lista de cenas: tomadas na ordem, narração, trilha, legenda e exportação;
- deixar para o dono só o ajuste fino.

Outros recursos citados no README: medidor de loudness EBU R128, importação e exportação de SRT e WebVTT, exportação H.264 em segundo plano e intercâmbio por OpenTimelineIO, FCP XML e EDL.

**Riscos**: o projeto se declara **alfa**, com cerca de 56 % de "prontidão para trabalho real" (medição própria de 10/10/2026), e diz que o **Windows é menos testado**. Mitigações:
1. fixar a versão usada e só atualizar entre temporadas;
2. salvar cada projeto também em **OpenTimelineIO**, para poder abrir em outro editor;
3. manter um editor reserva instalado (por exemplo, CapCut ou DaVinci Resolve gratuito);
4. validar o arquivo exportado com o QC por ffmpeg (3.7), sem depender só do medidor interno.

### 3.6 Legendas e transcrição
- **Transcrição local** com faster-whisper ou WhisperX, com marcação de tempo por palavra. Uma transcrição alimenta a legenda SRT (o plano exige "legenda já temporizada", p. 7, mas não diz de onde ela vem), os capítulos, o rascunho de descrição e a busca no acervo.
- Rodar **no computador do dono** mantém o áudio fora de serviços externos, o que simplifica a P04.
- O SRT é importado no FilmCraft para revisão e, nos Shorts, embutido na imagem.

### 3.7 Controle de qualidade técnico automático
Os testes T01–T12 verificam o software, não o vídeo. Falta um **portão de QC** antes de "Revisado", com `ffmpeg` e `ffprobe` sobre o arquivo exportado:
- resolução, proporção (16:9 ou 9:16), fps, codec e duração (e a regra de mais de 15 minutos, `longUploadsStatus`, p. 7);
- **loudness**: medir com o filtro `ebur128` e normalizar em duas passagens com `loudnorm` (`linear=true`). Alvo de referência de cerca de −14 LUFS integrado e true peak de cerca de −1 dBTP. O valor exato deve ser conferido na ajuda oficial do YouTube;
- quadros pretos (`blackdetect`), silêncio longo (`silencedetect`) e imagem congelada (`freezedetect`), comuns em clipes gerados;
- capa (dimensões, peso, proporção) e legenda (arquivo válido, idioma);
- limites de metadados que o plano já lista (100 caracteres no título, 500 nas tags).

Resultado: um relatório anexado à ficha. Uma reprovação bloqueia a transição.

### 3.8 Arquivos, armazenamento e backup
- **Pastas por série e episódio**: adaptar a estrutura da p. 6 (`01 Roteiro / 02 Brutos / 03 Edição / 04 Aprovados / 05 Licenças`), trocando "Brutos" por **"Gerações"** e acrescentando **"Bíblia"** e **"Narração"**.
- **SSD local como área de trabalho e Drive como arquivo.** A sincronização acontece depois da aprovação.
- **Capacidade**: clipes gerados por IA tendem a ser bem menores que material de câmera, então o cálculo da p. 4 (10–50 GB por episódio) deve ficar folgado. **Medir** o tamanho real de três episódios antes de concluir.
- **Backup não é sincronização.** O Drive sozinho é uma cópia única: uma exclusão ou corrupção se propaga. Regra **3-2-1**: cópia local, um HD externo e o Drive (P22). A cópia mais importante é a dos itens difíceis de refazer: bíblia, roteiros, proveniência e másteres.
- O Drive tem um limite **não oficial** de envio de cerca de 750 GB por dia por usuário, segundo relatos de usuários do rclone. Com este volume de arquivos, não deve ser um problema.

### 3.9 Capa e título
- Modelos de capa por série, com variações geradas a partir da bíblia visual.
- Usar o **"Testar e comparar"** do Studio para capas e títulos. O plano cita o teste de título só como risco para o `videos.update` (p. 7), não como etapa do fluxo.

### 3.10 Shorts
- **Shorts nativos em 9:16**: gerar já na vertical, em vez de recortar um 16:9.
- **Cortes de episódios longos** escolhidos pela transcrição.
- **Ficha própria por Short**, ligada ao episódio de origem, com as mesmas decisões de direitos, público infantil e divulgação de IA.

### 3.11 Volume diário: lote e fila
- **Produção em lote**: gerar e montar a semana em 1 ou 2 dias.
- **Fila com dias de folga**: manter de 7 a 14 vídeos prontos e mostrar no quadro quantos dias de folga restam. Alertar quando ficar abaixo de um mínimo.
- **Agenda**: no começo, agendar a semana inteira **manualmente no Studio** numa única sessão, como o próprio plano recomenda (p. 7). A agenda por API (F5) só compensa quando o resto do fluxo estiver estável. A cota padrão de envio (100 por dia por projeto, p. 9) não limita este volume.

### 3.12 Pós-publicação
- O plano lê o Analytics (F3), mas não **devolve o aprendizado ao roteiro**. Proposta: relatórios automáticos em D+2, D+7 e D+28 (só com métricas confirmadas na P11) e uma nota editorial do dono ligada à série e ao próximo roteiro.

### 3.13 Alertas e operação para uma pessoa só
- Alertas por e-mail ou celular para: exportação concluída, QC reprovado, checksum divergente, fila com poucos dias de folga, Drive acima de um limite de uso e, nas fases de integração, token perto de expirar. O plano fala em alertas (F6) sem definir canal nem gatilhos.
- Como o dono também é o desenvolvedor, o **manual de operação** precisa ser curto: como pausar tudo, como retomar e onde estão as cópias.

## 4. Políticas que ganham peso com IA e volume diário
- **Divulgação de conteúdo gerado por IA**: decisão por episódio, registrada na ficha e baseada na proveniência (3.3). Regras oficiais na seção 8.2.
- **Monetização de conteúdo inautêntico, genérico ou repetitivo**: texto oficial lido em 16/12/2026 (seção 8.1). Com minidramas diários gerados por IA, a variação real entre episódios (roteiro, arco, desfecho) precisa ficar documentada. Isso amplia a P05.
- **Termos de cada modelo** usado pelo ArtCraft (uso comercial, marca-d'água, atribuição) e do provedor de voz. É a P06, agora com muitos modelos; ver P19 na seção 8.3.
- **Público infantil**: personagens animados ou gerados podem parecer conteúdo infantil. A decisão continua sendo por episódio (p. 8), sem inferir pelo estilo visual.

## 5. Atualizações da pesquisa que afetam o plano

| Tema | Achado (dez/2026) | Efeito no plano |
|---|---|---|
| Uploads de projetos não verificados (P02) | A revisão de **02/11/2026** do histórico da YouTube Data API diz que vídeos enviados por projetos não verificados **não são mais forçados ao privado**, revertendo a regra de 2020. O aumento de cota passa por auditoria por método. | Reforça o alerta da p. 2: indicar `privacyStatus=private` **explicitamente** é obrigatório (T06). A auditoria deixa de bloquear o envio, mas continua relevante para cota. |
| ChatGPT e MCP (P07) | Fontes secundárias dizem que servidores MCP personalizados funcionam nos planos pagos, **incluindo o Plus**, com confirmação a cada ação de escrita. Há relatos de que os "apps" passaram a se chamar "plugins" em jul/2026. Não há confirmação oficial de escrita no Plus pessoal. | O cenário "MCP disponível" (p. 5) ganha força, mas exige servidor **HTTPS público**. Para um estúdio local e iniciante, fica para depois do piloto (P24). |
| OAuth com escopo de upload | Apps não verificados ficam limitados a 100 usuários de teste e mostram um aviso no consentimento. | Aceitável para um único dono. Continua valendo a expiração do token em 7 dias no modo Testing (P09). |
| Banco de dados | Para uma pessoa só, **SQLite** com backup por arquivo deve bastar, em vez do PostgreSQL proposto (p. 10). | Reduz custo e complexidade e facilita a recuperação (P16). |
| Editor | O FilmCraft expõe CLI, canal JSON e MCP. | A montagem automática passa a ser possível sem automação de interface. |

## 6. Proposta: fase "F1.5 • Pipeline local"

Encaixe entre F1 e F2. Não usa APIs do Google e não depende de P01–P04 nem de P09–P12. Estimativa inicial de **6 a 10 dias de trabalho**, a reestimar depois do primeiro passo. Tudo em **Python no Windows**, com **SQLite** e scripts de linha de comando.

1. **Base**: estrutura de pastas (3.8), banco SQLite com os estados e as regras de transição (3.1) e registro automático de tempo por etapa.
2. **Bíblia e lista de cenas**: modelo da bíblia visual (3.2) e um prompt fixo para o ChatGPT gerar a lista de cenas em JSON, validada por script.
3. **Registro de gerações e orçamento de créditos**: monitor da pasta de saída do ArtCraft e da pasta de downloads do Flow, saldo de créditos e previsão de episódios, com nome padronizado, checksum, `ffprobe` e proveniência (3.3).
4. **Narração**: normalização de loudness com ffmpeg (3.4).
5. **Montagem automática** do primeiro corte no FilmCraft pela CLI ou pelo MCP (3.5).
6. **Legenda** com WhisperX e importação no FilmCraft (3.6).
7. **QC** por ffmpeg no arquivo exportado e **ficha copiável** preenchida com os dados acima (3.7).
8. **Fila de publicação** no Sheets, com dias de folga visíveis e agenda manual no Studio (3.11).

O Claude Code pode controlar o FilmCraft pelo MCP durante o desenvolvimento, para testar a montagem antes de transformá-la em script. O ChatGPT Plus continua com o trabalho editorial: ideias, roteiro, lista de cenas e ficha.

### Novos testes
- **T13**: o checksum detecta uma cópia corrompida.
- **T14**: uma transição sem os requisitos da etapa é recusada.
- **T15**: uma tomada sem proveniência completa impede que o episódio avance.
- **T16**: a montagem automática gera, a partir de uma lista de cenas de teste, uma linha do tempo com as tomadas na ordem e a duração esperada.
- **T17**: a transcrição gera um SRT válido e sincronizado num trecho de 5 minutos.
- **T18**: o QC reprova áudio acima do alvo de loudness, quadro preto longo e proporção errada.
- **T19**: a restauração do backup recupera um episódio completo, com bíblia e proveniência.

### Novas pendências
| ID | Responsável | O que falta | Se ficar em aberto |
|---|---|---|---|
| P19 | Dono | **Em análise.** Preços oficiais lidos (8.3). Faltam os termos de uso: o site não publica uma página de termos. | Usar só modelos com termos conferidos. |
| P20 | Dono | **Aberta.** Medir o upload real da fibra (fast.com ou speedtest.net) e anotar na planilha. | Nenhum bloqueio previsto. |
| P21 | Dono | Política de descarte: o que guardar depois da publicação (máster, projeto, proveniência). | Guardar tudo até medir o uso. |
| P22 | Dono | Backup fora do Drive (HD externo) e rotina de cópia. | Não apagar nada do computador. |
| P23 | Dev | Estabilidade do FilmCraft no Windows com material real (3 episódios). | Usar o editor reserva. |
| P24 | Dono | Confirmação oficial de MCP com escrita no ChatGPT Plus. | Usar a ficha copiável. |
| P25 | Dono | **Resolvida em 16/12/2026** com o texto oficial (8.1 e 8.2). Revalidar a cada temporada. | — |
| P26 | Dono | **Aberta.** Créditos do Flow, duração dos clipes, marca-d'água e termos comerciais do Veo no Google AI Pro (8.4). | Não monetizar vídeos do Veo até confirmar. |

## 7. Próximos passos sugeridos
1. Concluir P19 (termos do ArtCraft e dos modelos) e P20 (medir o upload). A P25 foi resolvida (seção 8).
2. Decidido: usar só o limite gratuito (8.4). Fechar a P26 e medir, no piloto, os créditos gastos por episódio e o aproveitamento das tomadas.
3. Fazer o piloto F1 (p. 17) já com o fluxo de geração: três episódios, medindo tempo, custo de geração e tamanho dos arquivos.
4. Fazer os testes de hardware da P27 (seção 9) antes de escolher as ferramentas de voz e legenda da F1.5.
5. Implementar a F1.5 na ordem acima, começando pela base (passo 1).

## 8. Resultado das pendências P19, P20 e P25 (16/12/2026)

Fontes oficiais lidas nesta data: a central de ajuda do YouTube ("Políticas de monetização de canais do YouTube" e "Divulgação do uso de conteúdo de IA generativa") e a página de preços do ArtCraft (getartcraft.com/pricing). Os trechos citados estão em inglês, como no original.

### 8.1 P25: monetização de conteúdo inautêntico (resolvida)
- Em **15/07/2025**, a política "repetitious content" foi renomeada para **"inauthentic content"**. Segundo o YouTube, esse tipo de conteúdo "has always been ineligible for monetization".
- A regra geral diz que o conteúdo não pode ser "mass-produced, generic, repetitive, or manipulative".
- A avaliação é **do canal**, não só de um vídeo. Os revisores olham o tema principal, os vídeos mais vistos, os mais novos, os de maior tempo de exibição, os metadados e a seção "Sobre".
- **O que é permitido** e serve diretamente ao estúdio:
  - "a series following a set of characters across episodes [...] in which each video has a distinct storyline, focus, or concept";
  - "using AI to visualize a unique character and narrative you invented";
  - mesma abertura e encerramento em todos os vídeos, desde que o miolo mude.
- **O que impede a monetização** e funciona como alerta para minidramas diários:
  - "characters are put in the same situation over and over again with the same outcome";
  - "templated storylines";
  - "AI-generated content made with generic or unoriginal templates giving the impression of mass production";
  - na categoria "Unsatisfying or Off-putting Content": fórmulas emocionalmente manipuladoras, vídeos que "stitch together unrelated or inconsistent AI clips" e imagens realistas enganosas;
  - na categoria "AI Personas Related to Sensitive Topics": personagens de IA dando conselhos de saúde, direito, finanças ou política.

**Consequências para o fluxo:**
1. Cada episódio precisa de **enredo, foco e desfecho próprios**. A ficha ganha um campo "o que muda neste episódio", e o QC editorial confere se o desfecho não repete os últimos episódios.
2. A lista de cenas deve ter **arco narrativo**. Nada de juntar clipes soltos.
3. Nenhum personagem de IA dá conselhos de saúde, direito, finanças ou política.
4. Um modelo fixo de produção é aceitável (mesma abertura, mesma estrutura de pastas). O **enredo** não pode ser um modelo fixo.

### 8.2 Divulgação de IA no YouTube (complementa a P25)
- É obrigatório divulgar conteúdo de IA que **pareça realista**, incluindo quando ele "generates a realistic scene that didn't actually occur" ou cria "music that's the main focus of the video".
- **Não** exigem divulgação: conteúdo não realista ou animado, ajuda de IA no roteiro, título, capa e legendas, e **"cloning one's own voice to create voice overs or dubs"**.
- A divulgação é feita no Studio, em **Atributos → "Uso de IA"**. Ela **não reduz o alcance nem a monetização**: "won't limit a video's audience or impact its eligibility to earn money".
- O YouTube pode aplicar o rótulo **automaticamente** a conteúdo com metadados **C2PA** ou detectado pelos seus sistemas. Nesses casos, o rótulo **não pode ser removido**. Omitir a divulgação repetidamente pode levar à remoção do conteúdo ou à suspensão do Programa de Parcerias.

**Consequências para o fluxo:**
- Minidramas com **personagens fotorrealistas** gerados por IA devem ser marcados como "Sim" em "Uso de IA". Estilos claramente animados ou fantasiosos, não.
- Narração com a **própria voz clonada** não exige divulgação. Voz de IA de terceiros e **trilha musical gerada por IA** em destaque exigem.
- A ficha passa a ter um campo calculado "Divulgação de IA: Sim/Não", sugerido a partir da proveniência (estilo realista? música gerada?) e **confirmado pelo dono**.
- Na dúvida, divulgar: não há perda de alcance, e o rótulo automático pode ser aplicado de qualquer forma.

### 8.3 P19: custos e termos do ArtCraft (em análise)
**Preços oficiais** (em US$, com desconto promocional de 20 % "ends soon"):

| Plano | Mensal | Anual (por mês) | Créditos por mês | Exemplos da própria página |
|---|---|---|---|---|
| Basic | US$ 10 (US$ 8 na promoção) | US$ 8 (US$ 96/ano) | 1.000 | ~63 s de Seedance 2.0 ou 7 clipes Kling 4.0 (5 s, 1080p) |
| Pro | US$ 35 (US$ 28) | US$ 28 (US$ 336/ano) | 3.750 | ~234 s de Seedance 2.0 ou 28 clipes Kling 4.0 |
| Max | US$ 60 (US$ 48) | US$ 48 (US$ 576/ano) | 6.600 | ~413 s de Seedance 2.0 ou 50 clipes Kling 4.0 |

- Há pacotes avulsos de créditos que "never expire" (preço visível só com login), cancelamento a qualquer momento e "credits refunded if a generation fails".
- O programa é gratuito: "You can bring your own compute and third-party subscriptions". Ou seja, dá para usar o ArtCraft com assinaturas ou chaves próprias, por exemplo eventuais créditos de vídeo do Google AI Pro (P08), em vez dos créditos do ArtCraft.

**Estimativa de custo com volume diário** (hipóteses: **1 Short de 45 s por dia**, ou seja, 1.350 s aprovados por mês; Seedance 2.0 a cerca de 16 créditos por segundo; créditos ao preço do plano Max mensal, cerca de US$ 0,009 por crédito):

| Tomadas geradas por tomada usada | Segundos gerados por mês | Créditos | Custo aproximado |
|---|---|---|---|
| 1 : 1 (tudo aproveitado) | 1.350 | ~21.500 | ~US$ 195 |
| 2 : 1 | 2.700 | ~43.000 | ~US$ 390 |
| 3 : 1 | 4.050 | ~64.400 | ~US$ 585 |

Com Kling 4.0 (cerca de 29 créditos por segundo), os valores quase dobram. Um único plano Max cobre só cerca de **9 Shorts de 45 s por mês**, mesmo sem descartar nenhuma tomada. **Conclusão**: o ritmo diário com vídeo 100 % gerado por IA custa de **centenas de dólares por mês**, bem acima da meta preliminar de R$ 100. Formas de reduzir, sem cair na regra de "slideshows" da seção 8.1:
- usar **imagens geradas com movimento de câmera e narração** em parte das cenas, porque imagem custa uma fração do vídeo;
- gerar vídeo só nas cenas-chave e **reaproveitar cenários** da bíblia;
- planejar bem as tomadas para aumentar o aproveitamento (é para isso que servem a bíblia visual e a lista de cenas);
- testar os créditos do Google AI Pro (P08) e modelos mais baratos;
- começar com um volume menor (por exemplo, 3 a 4 vídeos por semana) e só aumentar quando o custo por segundo aprovado estiver medido.

**Termos de uso: não resolvidos.** O site não tem página pública de termos (`/terms`, `/tos` e `/legal` retornam 404), e a página de preços não fala de propriedade dos resultados nem de uso comercial. O contato publicado é **hello@storyteller.ai**. Para fechar a P19:
1. perguntar por escrito ao ArtCraft quem detém os direitos sobre os resultados, se o uso comercial é permitido e se há marca-d'água ou metadados C2PA;
2. conferir os termos de cada provedor de modelo efetivamente usado (por exemplo, ByteDance/Seedance, Kling, Google/Veo);
3. registrar as respostas, com data, na aba Pendências.

### 8.4 Decisão do dono: usar só o limite gratuito (16/12/2026)
O dono decidiu **não pagar créditos extras** e usar apenas o que é gratuito ou já está incluído nas assinaturas atuais.

**O que é gratuito no ArtCraft.** A página oficial de preços **não mostra nenhum plano gratuito com créditos de geração**. O que é gratuito é o **programa**: ArtCraft (composição 2D e 3D, pose, cenário), FilmCraft (edição) e os outros apps da família. A geração por modelos hospedados consome créditos pagos, exceto quando se usa assinatura ou chave própria ("bring your own compute and third-party subscriptions"). Fontes secundárias citam suporte a chave da FAL (cobrada por uso) e contas próprias de Midjourney, Grok e Sora. A integração com **Google** aparece no README como "planejada", não disponível. **Verificar no app** se existe algum bônus de cadastro.

**Onde está a geração "gratuita" deste estúdio.** Não há custo extra no que já está pago:

| Fonte | O que oferece (a confirmar na conta) | Uso no fluxo |
|---|---|---|
| **Google AI Pro → Flow (Veo)** | Fontes secundárias: **1.000 créditos por mês** + **50 créditos por dia**, que não acumulam. **Veo 3.1 Lite ≈ 10 créditos por clipe**. | Principal fonte de **vídeo**. |
| Google AI Pro → app Gemini (Nano Banana) | Geração de imagem dentro dos limites do plano. | Imagens de referência da **bíblia visual**, cenários e capas. |
| ChatGPT Plus | Geração de imagem dentro dos limites do plano. O Sora teria sido **descontinuado em abril de 2026**, segundo uma página da OpenAI citada em buscas (não confirmado). | Roteiro, lista de cenas, prompts e imagens de apoio. |
| ArtCraft (programa) | Composição 2D e 3D, pose de personagem, enquadramento. | Preparar a cena e a referência **antes** de gerar no Flow. |
| FilmCraft | Edição completa, legendas, loudness, exportação. | Montagem. |
| Voz própria | Gratuita e **sem obrigação de divulgação** no YouTube, inclusive clonada (8.2). | Narração e dublagem. |

**Capacidade estimada com o Flow** (hipótese a medir: clipe Veo 3.1 Lite de cerca de 8 s):
- 1.000 créditos mensais + 50 × 30 diários = cerca de **2.500 créditos por mês**, ou seja, cerca de **250 clipes Lite**, ou uns **2.000 s de vídeo gerado**;
- um Short de 45 s precisa de cerca de 6 clipes. Um por dia somam cerca de 180 clipes aproveitados por mês;
- **conclusão**: o ritmo diário só cabe se quase toda tomada for aproveitada (até cerca de 1,4 tomada gerada por tomada usada). Com 2 : 1, a capacidade dá para **3 a 4 Shorts por semana**. Começar nesse ritmo e subir quando o aproveitamento medido permitir.

**Mudanças no fluxo para caber no limite gratuito:**
1. **Orçamento de créditos no pipeline**: o banco registra o saldo do Flow (mensal e diário), o custo de cada tomada e uma **previsão de quantos episódios o saldo do mês ainda cobre**. Alertar quando o ritmo de gasto passar do planejado.
2. **Usar os 50 créditos diários todos os dias**, porque eles não acumulam: uma pequena sessão diária de geração (cerca de 5 clipes Lite), mais os dias de lote com o saldo mensal.
3. **Preparar antes de gerar**: compor a cena no ArtCraft e testar enquadramento e referência com imagens (mais baratas), e só então gastar créditos de vídeo.
4. **Menos segundos gerados por vídeo**: imagens geradas com movimento de câmera, cortes e narração em parte das cenas, e vídeo gerado nas cenas-chave, **sempre com arco narrativo** para não cair na regra de "slideshows" (8.1).
5. **Ingest do Flow**: os clipes são baixados do Flow manualmente. O monitor do passo 3 da F1.5 vigia a **pasta de downloads**, além da saída do ArtCraft, e registra a proveniência (modelo Veo, créditos, data).

**Nova pendência**
- **P26** (Dono): confirmar na conta do Google AI Pro os créditos do Flow (mensais e diários), o custo por modelo, a duração dos clipes, a **presença de marca-d'água visível** e os **termos de uso comercial** dos vídeos do Veo. Enquanto isso não for confirmado, não usar o vídeo em conteúdo monetizado.

### 8.5 P20: upload da fibra (aberta)
Depende de uma medição no computador do estúdio. No fast.com, clique em "Mais informações" para ver o upload. Anote o valor na planilha. Como os arquivos do estúdio são pequenos, a P20 não bloqueia nada.

## 9. Geração local no computador atual (16/12/2026)

**Objetivo do dono**: gerar com **modelos locais** e usar as ferramentas para chegar à **melhor qualidade possível**, com **fluidez na voz e no vídeo**.

**Hardware informado**: AMD **Radeon RX 580 8 GB**, Intel **Core i7-3770** e **24 GB de RAM**. Observação: o i7-3770 trabalha com memória DDR3, não DDR4. Vale conferir, embora não mude a análise.

### 9.1 Diagnóstico
| Ponto | Situação | Efeito |
|---|---|---|
| GPU RX 580 (arquitetura Polaris, 2017) | O ROCm, plataforma de IA da AMD, **abandonou a Polaris** na versão 5.x. Os guias oficiais de ComfyUI da AMD só cobrem placas RDNA3 ou mais novas. O DirectML tem relatos de falha nessa placa. O ZLUDA não tem suporte confirmado. A rota que funciona é **Vulkan**, com programas como o stable-diffusion.cpp. | Pela pesquisa, os modelos de vídeo grandes (Wan 2.2 14B, LTX-2, HunyuanVideo) visam placas NVIDIA. **Porém o dono já validou na prática a geração de animações curtas nesta placa** (ver 9.1.1). |
| Imagem local na RX 580 | Relato da comunidade (fonte única): SD 1.5 em cerca de **72 s por imagem de 512×512** via Vulkan, e FLUX em cerca de **14 min por imagem**. | Possível para testes e referências simples, mas lento. |
| CPU i7-3770 (2012) | Sem AVX2. Várias ferramentas de IA em CPU exigem ou dependem de AVX2 para ter bom desempenho. | Transcrição e voz por CPU podem funcionar, mas **devagar**. Testar antes de assumir. |
| 24 GB de RAM | Abaixo dos 32 GB recomendados para descarregar modelos grandes da placa para a RAM. | Limita ainda mais modelos maiores. |

#### 9.1.1 Validação prática do dono e relatório técnico (16/12/2026)
O dono informou que gera animações curtas na RX 580 e mostrou um Short publicado (https://www.youtube.com/shorts/IcIKYEaT6DM). O vídeo não pôde ser visto nesta sessão, porque a rede não acessa o YouTube. Em seguida, ele enviou o **relatório técnico gerado no próprio PC** (arquivado em `docs/relatorios/projeto4-rx580/`), que esclarece o que de fato roda:

| Parte | O que o relatório comprova | Status |
|---|---|---|
| Vídeo local | **Wan 2.1 T2V 1.3B** pelo `sd-cli` (stable-diffusion.cpp), com difusão e VAE na RX 580 via **Vulkan** e o codificador de texto UMT5 Q4 na CPU, chamado de dentro do ComfyUI por um nó próprio. | **Só um teste técnico**: 5 quadros em 192 × 256, com artefatos. O tempo de geração não foi registrado. |
| Voz PT-BR | Supertonic 3 (ONNX, CPU), voz M1: 29 s de fala em 20,4 s. | Rápida, mas o dono avaliou a voz como **robótica**. |
| Voz EN-US | Kokoro ONNX FP32, mistura de vozes. | Funciona. Qualidade não avaliada no relatório. |
| Montagem do Short de 60 s | FFmpeg: narração posicionada em 18 blocos, áudio normalizado (−16 LUFS, −1,5 dBTP) e AAC. | Funciona, mas **usou uma animação-base já existente** (`Masha-Final.mp4`). Segundo o próprio relatório, "não foi gerada pelo Wan local". |

**Conclusão corrigida (16/12/2026, após o segundo relatório)**: a animação-base de 60 s **não foi gerada por modelo de IA de vídeo**. Ela é **animação programática**: o script `gatos.py` desenha personagens, cenários, movimento e legendas quadro a quadro com Pillow, e a voz e a trilha são geradas e misturadas por `voz.py` e `mix.py` (seção 10). O Wan local do primeiro relatório continua sendo só um teste de 5 quadros. **A fonte principal de vídeo passa a ser a animação programática local**, que roda na CPU e não depende da RX 580. O Flow (8.4) e o Wan (9.6) ficam como complementos.

### 9.2 O que fazer localmente agora (sem custo)
| Etapa | Ferramenta local | Roda na RX 580? |
|---|---|---|
| Edição e montagem | **FilmCraft** (usa Vulkan ou DirectX 12) | Sim. Confirmar estabilidade (P23). |
| Composição de cena e pose | **ArtCraft** (parte gratuita) | Sim. A geração em si usa a nuvem. |
| Narração com a **própria voz** | Microfone + FilmCraft (DeNoise, EQ, compressor, limitador) + normalização com ffmpeg | Sim. **É o caminho mais fluido** neste hardware. |
| Voz clonada (TTS local) | Qwen3-TTS (Apache-2.0, inclui português, clonagem com cerca de 3 s de áudio) ou Chatterbox | Na **CPU**, com lentidão. Testar uma frase curta antes de adotar. |
| Legendas | whisper.cpp com Vulkan, ou faster-whisper na CPU | Provável. Testar a velocidade. |
| Fluidez de movimento | Interpolação de quadros (família RIFE, com versões Vulkan) | Provável, por Vulkan. Testar. |
| Aumento de resolução | Upscaler por Vulkan (família Real-ESRGAN) | Provável, mas lento em vídeo. Usar só nos trechos que precisarem. |
| Sincronia labial | LatentSync e MuseTalk exigem placa NVIDIA (CUDA) | **Não.** Ver 9.3. |

### 9.3 Fluidez da voz e do vídeo neste hardware
- **Vídeo**: gerar os clipes no **Flow (Veo) do Google AI Pro**, que já está pago (8.4). Localmente, só **acabar**: cortes, transições, cor, interpolação nos trechos com movimento travado, legenda e mixagem.
- **Voz**: a voz **própria gravada** é a mais natural e não exige divulgação (8.2). A voz clonada local serve para personagens extras, se o teste na CPU for aceitável.
- **Diálogo com boca sincronizada**: sem placa NVIDIA, não há sincronia labial local. Alternativas:
  1. formato com **narrador**, em que os personagens não falam para a câmera;
  2. cenas de diálogo geradas **já com áudio** pelo Veo, se ele gerar falas em português com qualidade (testar no Flow);
  3. enquadramentos que escondem a boca (costas, plano aberto, cortes para quem escuta).

### 9.4 Caminho de evolução (se o dono quiser investir no futuro)
- **O que mais faz diferença é a placa de vídeo.** Uma **NVIDIA com 12 GB ou mais** (por exemplo, uma RTX 3060 12 GB usada) já permite rodar localmente os modelos pequenos e quantizados de vídeo (Wan 2.2 5B, LTX quantizado), clonagem de voz na GPU e sincronia labial (LatentSync, MuseTalk). Com **16 a 24 GB** as opções crescem bastante.
- O i7-3770 não impede a geração na GPU, mas atrasa o resto do sistema. Conferir se a **fonte** comporta uma placa nova e, se possível, subir a RAM para **32 GB**.
- Os preços não foram pesquisados. Fazer um orçamento antes de decidir.
- Até lá, o desenho do pipeline **não muda**: o monitor de arquivos (passo 3 da F1.5) registra tomadas vindas do Flow hoje e de um gerador local amanhã, com o mesmo registro de proveniência.

### 9.5 Otimização da geração local
**Linha de base** (relatório técnico, 9.1.1): ComfyUI 0.48 em modo CPU servindo a interface e a API, e o nó "Kitsune" chamando `sd-cli` com Vulkan. Wan 2.1 T2V 1.3B FP16, UMT5 Q4_K_M na CPU, VAE em blocos de 128 × 128, `--max-vram 5 --offload-to-cpu --mmap`, 20 passos, CFG 5, flow shift 5, euler, 4 threads. Teste validado: 5 quadros em 192 × 256.

**Ideias a testar**, medindo uma de cada vez contra a linha de base:
1. **Gerar menos, completar depois**: gerar em resolução menor e com menos quadros por segundo. Depois, **interpolar** os quadros (RIFE por Vulkan) para ganhar fluidez e **aumentar a resolução** (Real-ESRGAN por Vulkan) só no clipe aprovado.
2. **Modelos quantizados** (GGUF ou FP8, quando o programa aceitar) e **decodificação VAE em blocos** (tiled), para caber nos 8 GB sem transbordar para a RAM.
3. **Prévia antes do final**: testar o prompt com poucos passos e baixa resolução, e só rodar a versão final na tomada escolhida.
4. **Fila noturna automática**: o orquestrador enfileira os prompts da lista de cenas e gera de madrugada, sem ninguém no computador. Isso transforma o tempo de geração em tempo ocioso, e é uma automação natural do plugin.
5. **Sistema**: fechar outros programas durante a geração, arquivo de paginação num SSD, driver da placa estável (registrar a versão que funciona), boa refrigeração e, se possível, RAM em 32 GB.
6. **Reaproveitar** cenários, poses e quadros-chave da bíblia visual, para gerar só o que muda em cada cena.

Cada ajuste vira uma linha num **registro de desempenho**: segundos por quadro, uso de VRAM, qualidade (nota do dono) e configuração. Assim o pipeline sabe qual predefinição usar para cada tipo de cena.

### 9.6 Análise do relatório e próximos testes
**O que está bom e deve ser mantido:**
- A **arquitetura** é engenhosa e é a rota certa para a RX 580: o ComfyUI organiza a interface, a fila e a API, e o trabalho pesado vai para o `sd-cli` por Vulkan, fora do PyTorch, que nessa placa não tem aceleração. O nó portátil lê a pasta por variável de ambiente, valida os arquivos e grava o log. Isso pode virar o "trabalhador de geração" do pipeline.
- A **voz na CPU deixa a placa livre**: voz e vídeo podem rodar em paralelo.
- A **montagem por FFmpeg** já segue um padrão técnico de loudness. O alvo do relatório (−16 LUFS) é aceitável. O documento usa cerca de −14 LUFS como referência; padronizar um único valor no QC.
- O próprio relatório separa o que é teste do que é produção. Isso é exatamente a disciplina do plano.

**Lacunas do relatório:**
1. **Falta o tempo** da geração Wan de 5 quadros. Sem ele não dá para projetar a escala.
2. **Falta o teste de escala**: o Wan 2.1 1.3B foi treinado para cerca de 832 × 480 e 81 quadros (cerca de 5 s a 16 fps). Entre 5 quadros em 192 × 256 e isso há um salto de cerca de 130 vezes em pixels × quadros.
3. Não há **imagem para vídeo** (o 1.3B é só texto para vídeo), e portanto não há **consistência de personagem** entre cenas.
4. A **voz PT-BR** foi reprovada como robótica, e a montagem deixou cerca de 21 s de pausas entre os blocos.

**Testes propostos** (P32), sempre registrando tempo, VRAM e nota de qualidade:
1. **Escada de escala do Wan 1.3B**: 192 × 256 × 5 quadros (medir a base), depois 320 × 448 × 17, 480 × 832 × 33 e 480 × 832 × 81. O número de quadros do Wan segue a forma 4n + 1. Parar no maior degrau que fique dentro de um tempo aceitável por clipe (por exemplo, até 30 min, rodando na fila noturna).
2. **Reduzir passos**: testar 8 a 12 passos e variar o sampler, comparando a qualidade com 20 passos.
3. **Gerar pequeno e completar depois**: gerar no menor degrau aceitável e aplicar **interpolação** (RIFE por Vulkan, por exemplo de 16 para 30 fps) e **aumento de resolução** (Real-ESRGAN por Vulkan, até 720 × 1280) só no clipe aprovado.
4. **Rota alternativa "imagem + movimento" com consistência**: gerar quadros-chave de personagens com um modelo de imagem leve pelo mesmo `sd-cli` Vulkan, usando referências da bíblia visual. Depois, animar com recursos do ArtCraft e do FilmCraft (câmera, parallax, cortes) e com interpolação. Garante personagem consistente e cabe na placa. Deve sempre ter **arco narrativo**, para não cair na regra de "slideshows" (8.1).
5. **Voz PT-BR**: testar o **Kokoro**, que já está instalado e tem vozes em português do Brasil (confirmar a lista no modelo usado). Testar também a **voz própria gravada** e, se o tempo na CPU permitir, um modelo com clonagem (Qwen3-TTS ou Chatterbox). Gerar a narração **contínua ou em blocos narrativos maiores** e fazer as cenas acompanharem a fala, como o próprio relatório sugere.

**Direitos da animação-base (P31, resolvida):** a "Masha" é uma **gata real** de uma notícia de 2015 (Obninsk, Rússia), sem relação com personagens de desenhos existentes. Os personagens são **desenhos originais feitos por código**. Cuidado que continua valendo: o visual e o nome de qualquer personagem não devem imitar personagens de outras obras.

### 9.7 Novas pendências
| ID | Responsável | O que falta | Se ficar em aberto |
|---|---|---|---|
| P27 | Dono e Dev | Testar no computador: FilmCraft, whisper.cpp com Vulkan, Qwen3-TTS ou Chatterbox na CPU, e interpolação por Vulkan. Anotar o tempo de cada um. | Usar a voz própria e o acabamento manual no FilmCraft. |
| P28 | Dono | Testar no Flow se o Veo gera diálogo em português com boa sincronia labial. | Usar o formato com narrador. |
| P29 | Dono | Decidir, quando houver orçamento, a troca da placa de vídeo. | Continuar com a geração local na RX 580 e o Flow como reserva. |
| P30 | Dono | **Resolvida em 16/12/2026** com os dois relatórios (9.1.1, 9.5 e seção 10). | — |
| P31 | Dono | **Resolvida em 16/12/2026**: personagem original desenhada por código, baseada numa gata real de notícia. | — |
| P32 | Dono e Dev | Rodar os testes de escala e de voz de 9.6 e registrar tempo, VRAM e nota de qualidade. | Vídeo pelo Flow e voz própria. |
| P33 | Dev | Medir o tempo de renderização do `gatos.py` (1.800 quadros) e de cada etapa do kit no PC do estúdio. | Estimar pela próxima produção. |
| P34 | Dono | Decidir, por episódio, se o conteúdo é "feito para crianças": o estilo de desenho infantil pode levar o YouTube a essa classificação (10.4). | Decidir episódio a episódio no Studio. |

## 10. Processo de animação programática (kit "GatoDrama • Masha", 16/12/2026)

Segundo relatório enviado pelo dono, arquivado em `docs/relatorios/gatodrama-masha-m1/` (scripts, LEIAME e quadros de amostra; o MP4 de 17 MB não foi versionado).

### 10.1 Como funciona
| Etapa | Script | O que faz |
|---|---|---|
| Animação | `gatos.py N` | Desenha 1.800 quadros (60 s a 30 fps, 720 × 1280) com Pillow: gata, pessoas, bebê, prédio, caixa, ambulância, neve, cartela "HISTÓRIA REAL", legendas e barra de progresso. São 18 blocos de 100 quadros. Codifica em H.264 com PyAV. O mesmo script já contém **4 episódios** (Tara, Masha, Piran, Lilly), cada um com local, ano, fonte e 18 legendas. |
| Voz | `voz.py` | Supertonic 3 (ONNX, CPU), voz M1, semente 75 e 8 iterações. Lê as 18 falas de `falas.txt`, encaixa cada uma no seu bloco de 3,33 s (corta se passar de 3,085 s), normaliza (−16 LUFS, −1,5 dBTP) e junta ao vídeo. |
| Trilha | `mix.py` | **Compõe uma trilha original por código** (acordes, melodia e percussão sintetizados com NumPy), abaixa 7 dB durante a fala, grava AAC a 48 kHz e confere que o vídeo não mudou (hash dos pacotes). |
| Verificação | `verificar.py` | Confere o SHA-256 dos 7 arquivos de peso da voz. |

### 10.2 Por que este é o melhor caminho para este estúdio
- **Roda em qualquer PC**: não depende da RX 580 nem de créditos. É o primeiro processo do estúdio que já entrega **um Short completo de 60 s** de ponta a ponta.
- **Personagens 100 % consistentes**: o personagem é código, então nunca muda de rosto. Isso resolve o maior problema da geração por IA (3.2).
- **Originalidade e direitos claros**: desenhos e trilha são gerados pelo próprio código. Não há imagem, modelo de vídeo nem música de terceiros. Isso simplifica P05, P06 e P19.
- **Divulgação de IA no YouTube**: animação não realista **não exige** marcação de "Uso de IA" (8.2). Se a voz for de IA, ela também não exige, por não ser realista. Registrar a decisão na ficha mesmo assim.
- **Reprodutível e versionável**: o mesmo código e a mesma semente geram o mesmo vídeo. Tudo cabe no Git e na proveniência (3.3).
- **Formato de série permitido**: "histórias reais de animais heróis", cada uma com enredo, local e desfecho próprios, é exatamente o exemplo que a política do YouTube aceita (8.1). A fonte de cada história já está no código.

### 10.3 Melhorias propostas (para a F1.5)
**A. Separar dados de código (prioridade 1).** Hoje falas, legendas, locais, fontes, cores e a programação das cenas estão **dentro do `gatos.py`** e repetidas no `falas.txt`. Proposta: um arquivo **`episodio.json`** por episódio (personagens, cenas, falas, legendas, duração, fonte da notícia, paleta) e um `gatos.py` que vira um **motor** lendo esse arquivo. Isso permite que o ChatGPT gere o JSON a partir do roteiro (passo 2 da F1.5) e que o pipeline produza episódios novos sem editar código.

**B. A voz comanda o tempo (prioridade 1).** Hoje cada fala precisa caber em 3,33 s fixos (corte acima de 3,085 s), e isso gerou cerca de 21 s de pausas na primeira versão. Proposta: **gerar a voz primeiro**, medir a duração real de cada fala e calcular a duração de cada cena a partir dela. O vídeo pode ter de 45 a 60 s, conforme a narração. Isso elimina cortes e silêncios.

**C. Fluidez da animação.**
1. **Bordas suaves**: as formas do Pillow não têm antisserrilhado. Desenhar em 2× (1440 × 2560) e reduzir para 1080 × 1920 deixa as bordas lisas e já entrega a resolução recomendada para Shorts.
2. **Boca sincronizada com a voz**: abrir e fechar a boca do personagem que fala pela **intensidade do áudio** (o envelope que o `mix.py` já calcula). É sincronia labial por código, sem GPU.
3. **Movimento de câmera e transições**: zoom e pan suaves por cena, e transições entre blocos (fusão, empurrar), com as curvas de suavização que o código já usa.
4. **Animação secundária**: respiração, piscadas variadas, cauda e orelhas com atraso, e objetos reagindo. Pequenos detalhes que dão vida.
5. **Variedade entre episódios**: novos cenários, props e paletas por história, para o canal não parecer "feito em série" (8.1).

**D. Voz mais natural.** A M1 foi avaliada como robótica. Testar, em ordem: o **Kokoro** com vozes PT-BR (já instalado para o canal EN), a **voz própria gravada** e, se o tempo na CPU permitir, um modelo com clonagem (Qwen3-TTS ou Chatterbox, 9.2). Com a melhoria B, a voz pode ser gerada **contínua**, o que soa mais natural do que 18 frases soltas.

**E. Áudio e QC.**
- O `voz.py` normaliza a voz em −16 LUFS, mas o `mix.py` acrescenta a trilha **depois**, e o volume final não é medido. Medir o arquivo final com `ebur128` no QC (3.7) e normalizar de novo se preciso.
- Variar a trilha entre episódios (andamento, tonalidade, instrumentação), porque hoje ela vem do mesmo gerador com poucos parâmetros.

**F. Portabilidade.** O caminho da fonte (`C:/Windows/Fonts/seguibl.ttf`) está fixo no código. Levar a fonte para dentro do projeto, com a licença conferida (a Segoe UI Black é da Microsoft e pode ter restrição de redistribuição), ou trocar por uma fonte livre (OFL).

**G. Onde a IA e a RX 580 entram.** Opcionalmente, gerar **fundos e texturas estáticos** com um modelo de imagem leve pelo `sd-cli` Vulkan (9.6), usados em camadas com parallax atrás dos personagens desenhados por código. A imagem é estática, então cabe na placa, e o personagem continua consistente.

### 10.4 Cuidados de conteúdo
- **Histórias reais**: conferir os fatos em mais de uma fonte, citar a fonte na descrição (o código já registra uma por episódio) e evitar expor pessoas reais. Nomes de crianças e endereços ficam de fora.
- **Público infantil (P34)**: o estilo de desenho e os animais podem levar o YouTube a considerar o vídeo "feito para crianças", o que desativa comentários e anúncios personalizados. Os temas (bebê abandonado, acidentes) também pedem cuidado. Decidir conscientemente por episódio.
- **Sem conselhos de saúde, direito ou finanças** na voz do narrador (8.1).

### 10.5 Impacto no plano
- **Fonte de vídeo**: a animação programática passa a ser a principal. O Flow e o Wan ficam como complementos.
- **F1.5**: o passo 5 ("montagem automática no FilmCraft") passa a ser **"motor de animação programática"** (melhorias A, B e C). O FilmCraft fica para acabamento manual opcional e para episódios que misturem vídeo gerado.
- **Custo**: zero por episódio, além da energia do PC.
- **Volume diário**: depende de dois tempos: o de render (P33) e o do dono para roteiro e revisão. O segundo é o que o pipeline deve reduzir.


## Fontes da pesquisa complementar
- YouTube Data API, histórico de revisões: https://developers.google.com/youtube/data/revision_history
- Resumo sobre uploads privados: https://qpost.dev/guides/youtube-api-uploads-private/
- OpenAI Devs sobre MCP com escrita: https://x.com/OpenAIDevs/status/1965807401745207708
- ChatGPT e MCP em 2026 (fontes secundárias): https://eseospace.com/blog/chatgpt-developer-mode-mcp/ e https://coworker.ai/blog/chatgpt-mcp
- ArtCraft: https://github.com/storytold/artcraft
- FilmCraft: https://github.com/storytold/filmcraft
- WhisperX e LeGen (legendas locais): https://github.com/NorSC/whisperX e https://github.com/matheusbach/legen
- Loudness para YouTube: https://workflow.frame.io/guide/loudness-for-youtube e https://github.com/slhck/ffmpeg-normalize
- YouTube, políticas de monetização: https://support.google.com/youtube/answer/1311392
- YouTube, divulgação de IA generativa: https://support.google.com/youtube/answer/14328491
- ArtCraft, preços: https://getartcraft.com/pricing
- Créditos do Flow no Google AI Pro (fontes secundárias): https://costgoat.com/pricing/google-flow e https://honeyvid.ai/learn/google-flow-pricing/
- Modelos locais de vídeo (fontes secundárias): https://insiderllm.com/guides/local-ai-video-generation/ e https://vdf.ai/blog/best-local-video-generation-models/
- RX 580 com Vulkan (relato da comunidade): https://huggingface.co/aivisionslab/ai-local-rx580-stack e https://dev.to/aivisionslab/everything-that-failed-before-vulkan-saved-our-rx-580-ai-setup-4apj
- ComfyUI no Windows com AMD (guia oficial, RDNA3 ou mais nova): https://rocm.blogs.amd.com/artificial-intelligence/comfyui-windows/README.html
- TTS local com clonagem: https://vdf.ai/blog/best-local-tts-models/ e https://github.com/wildminder/awesome-ai-voice
- Sincronia labial local: https://sync.so/blog/the-best-free-open-source-lipsync-tools-2
- Limite de envio do Drive (fórum do rclone): https://forum.rclone.org/t/limit-uplooad-to-750gb-per-day-with-gdrive/21652
