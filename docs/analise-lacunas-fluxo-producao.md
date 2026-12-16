# Análise de lacunas: Plano Completo v2.0 do estúdio

Data: 16/12/2026. Documentos analisados: `docs/Estudio-YouTube-Plano-Completo-v2.pdf` (20 páginas) e `docs/Estudio-YouTube-Acompanhamento-v2.xlsx` (abas Resumo, Roadmap, Pendências, Testes, Piloto, Fichas e Custos).

## 1. Diagnóstico geral

O plano v2.0 é sólido na parte de **governança da publicação**: identidade do dono, OAuth, escopos mínimos, envio privado, preservação de metadados, cotas, falhas, políticas e testes de aceitação. A disciplina de "medir antes de investir" está bem aplicada.

A lacuna principal é outra. O plugin deveria **coordenar o fluxo de produção do estúdio inteiro**, mas o plano cobre quase só a etapa final (ficha → envio → agenda). A máquina de estados tem cinco passos, de "Rascunho" a "Agendado". Tudo o que acontece **antes** da ficha não tem módulo, estado, automação nem teste: pauta, roteiro, gravação, ingest, edição, áudio, legendas, controle de qualidade, capa e cortes para Shorts. É nessas etapas que uma pessoa sozinha costuma perder mais tempo.

Essas etapas também são as de **menor risco**. Elas rodam localmente e não exigem escopos de escrita no YouTube nem decisões de política (P01–P06). Por isso podem gerar ganho de tempo antes das fases F3–F5.

## 2. O que falta, por área

### 2.1 Orquestração do fluxo completo (lacuna estrutural)
- **Máquina de estados de ponta a ponta**: Ideia → Pauta → Roteiro aprovado → Pré-produção → Gravado → Ingerido → Em edição → Corte final → QC técnico → Pacote pronto → (estados atuais do plano: Revisado → Envio privado → Conferido → Agendado) → Publicado → Análise 48 h/7 d/28 d → Reaproveitado.
- **Registro automático de data e hora em cada transição.** Isso mede o tempo por etapa (lead time) sem cronômetro manual e responde à P15 (economia de tempo) com dados contínuos, além dos três episódios do piloto.
- **Quadro Kanban** como visão única. Pode começar como uma aba no Google Sheets que o dono já usa, antes de qualquer painel web.
- **Bloqueio por gargalo e WIP**: limitar quantos episódios ficam ao mesmo tempo em "Em edição". Com a meta de 5 episódios por semana (p. 4), isso evita acúmulo.

### 2.2 Pré-produção
- Banco de ideias e pautas com status e prioridade.
- **Bíblia da série** (personagens, locais, continuidade). O plano cita o NotebookLM, mas não define formato nem onde a bíblia fica guardada.
- Roteiro com campos estruturados (cenas, falas, planos, recursos necessários). A partir dele, gerar **lista de tomadas**, **checklist de gravação** e **texto para teleprompter**.
- **Calendário de produção** além da publicação: blocos de gravação em lote, edição e revisão no Google Calendar, com datas-limite calculadas de trás para frente a partir da publicação.

### 2.3 Gravação
- Checklist pré-gravação gerado do roteiro (baterias, cartão, áudio, luz, cenário).
- **Automação do OBS via obs-websocket** (iniciar e parar gravação, trocar cena, marcar tomadas), se o estúdio gravar pelo computador. *Não verificado na pesquisa; depende do equipamento.*
- Marcadores de tomada boa ou ruim durante a gravação, para acelerar a edição.

### 2.4 Ingest e armazenamento (lacuna crítica)
O plano trata o Drive de 5 TB como depósito, mas não diz como os arquivos chegam lá.
- **Ingest automático** a partir de uma pasta monitorada ou do cartão: renomear no padrão `SERIE_T01_EP015_CAM-A_TK03`, copiar com **verificação de checksum** (xxHash ou SHA-256, que o plano já usa na aprovação), extrair metadados com `ffprobe` e registrar no banco.
- **SSD local como área de trabalho e Drive como arquivo.** Editar direto do Drive em nuvem costuma ser lento para material bruto.
- **Limite de envio do Drive**: fóruns do rclone relatam um teto **não oficial de cerca de 750 GB por dia por usuário**. Com pacotes de 25–50 GB e 5 episódios por semana, isso não deve bloquear, mas a **banda de upload** pesa: 50 GB a 50 Mbit/s levam cerca de 2 h 15 min. Medir a banda real no piloto. O `rclone` tem `--drive-stop-on-upload-limit` e `--max-transfer`.
- **Backup não é sincronização.** O Drive sozinho é uma cópia única: uma exclusão ou corrupção se propaga. Adotar a regra **3-2-1**: cópia de trabalho local, um HD externo e o Drive. O plano cita "cópia de segurança independente" (p. 6), mas não define qual.
- **Política de descarte**: depois de publicado, manter só o máster, o projeto de edição e as licenças? Isso altera muito o cálculo de "episódios por temporada" da p. 4.

### 2.5 Pós-produção
- **Transcrição local** com faster-whisper ou WhisperX (timestamps por palavra). Uma única transcrição alimenta legendas SRT temporizadas (o plano exige "legenda já temporizada", mas não diz de onde ela vem), capítulos, rascunho de descrição, busca no acervo e escolha de trechos para Shorts. Rodar **localmente** também resolve boa parte da P04: o áudio não sai da máquina.
- **Integração com o editor**. Exemplo: a API de scripts do DaVinci Resolve (Python) importa mídia, cria timelines, insere marcadores e enfileira renders com presets. *Atenção*: uma fonte secundária diz que scripts avançados exigem o Resolve **Studio** (pago) a partir da 21.1. Confirmar. É preciso saber qual editor o estúdio usa.
- **Corte de silêncios e respiros** para falas (ferramentas como auto-editor; não verificado na pesquisa).
- **Biblioteca de recursos** (vinhetas, lower thirds, trilhas) com **licença e validade** registradas. Isso liga a P05 ao recurso efetivamente usado em cada episódio.

### 2.6 Controle de qualidade técnico automático (lacuna importante)
Os testes T01–T12 verificam o software, não o vídeo. Falta um **portão de QC** antes de "Revisado", rodando `ffmpeg`/`ffprobe` sobre o máster:
- resolução, fps, codec, duração (e regra de mais de 15 minutos / `longUploadsStatus`, p. 7);
- **loudness**: medir com o filtro `ebur128` e normalizar em duas passagens com `loudnorm` (`linear=true`). Alvo de referência de cerca de −14 LUFS integrado e true peak de cerca de −1 dBTP. O YouTube reduz o volume do que vem acima disso; o valor exato deve ser confirmado na ajuda oficial;
- quadros pretos (`blackdetect`), silêncio longo (`silencedetect`) e imagem congelada (`freezedetect`);
- capa: dimensões, peso e proporção; legenda: arquivo válido e idioma;
- metadados: limites que o plano já lista (100 caracteres no título, 500 nas tags).
Resultado: um relatório anexado à ficha. Uma falha bloqueia a transição de estado.

### 2.7 Capa, título e testes
- Modelos de capa por série, com variações geradas do mesmo template.
- Uso do **"Testar e comparar"** do Studio para capas e títulos. O plano só cita esse recurso como risco para o `videos.update` (p. 7), não como etapa do fluxo.

### 2.8 Reaproveitamento (Shorts)
- O plano cita "versões para Shorts" (p. 3), mas sem fluxo definido. Proposta: candidatos a corte a partir da transcrição, reenquadramento 9:16, legenda embutida e uma **ficha própria por Short, vinculada ao episódio-mãe**, com as mesmas decisões de direitos e de público infantil.

### 2.9 Ciclo pós-publicação
- O plano lê o Analytics (F3), mas não **devolve o aprendizado à pauta**. Proposta: relatórios automáticos em D+2, D+7 e D+28 por episódio (só métricas confirmadas na P11), com uma nota editorial do dono que fica ligada à série e à próxima pauta.

### 2.10 Notificações e operação
- Alertas ativos (e-mail, push ou mensagem) para render concluído, ingest com falha de checksum, QC reprovado, upload concluído ou falho, token prestes a expirar e Drive acima de X % de uso. O plano fala em "alertas" (F6) sem definir canal nem gatilhos.
- **Manual de operação para uma pessoa só**: se o dono ficar indisponível, o que se pausa e quem tem acesso de emergência. O plano supõe uma "pessoa desenvolvedora" separada do dono; se for a mesma pessoa, a documentação precisa ser ainda mais simples.

## 3. Atualizações da pesquisa que afetam o plano

| Tema | Achado (dez/2026) | Efeito no plano |
|---|---|---|
| ChatGPT + MCP (P07) | Fontes secundárias dizem que o Modo Desenvolvedor / "Add custom MCP server" funciona nos planos pagos, **incluindo o Plus**, com confirmação a cada ação de escrita. Há relatos de que os "apps" passaram a se chamar "plugins" em jul/2026. Não há confirmação oficial de escrita no Plus pessoal. | Ganha força o cenário "MCP disponível" (p. 5). O servidor MCP precisa estar acessível por **HTTPS público**: com orquestrador local, seria preciso um túnel autenticado. Testar na conta antes de desenhar. |
| Uploads de projetos não verificados (P02) | A revisão de **02/11/2026** do histórico da YouTube Data API diz que vídeos enviados por projetos não verificados **não são mais forçados ao privado**, revertendo a regra de 2020. O aumento de cota passa por auditoria por método. | Confirma o alerta da p. 2: `privacyStatus=private` **explícito** é obrigatório (T06). A auditoria deixa de bloquear o envio, mas segue relevante para cota. |
| OAuth sensível | Apps não verificados com escopo de upload ficam limitados a 100 usuários de teste e mostram aviso. | Para um único dono, isso é aceitável. Continua valendo o problema de expiração do token em 7 dias no modo Testing (P09). |
| Arquitetura | Para uma pessoa só, **SQLite** com backup por arquivo deve bastar, em vez de PostgreSQL (p. 10). | Reduz custo e complexidade da F2 e facilita a P16 (recuperação). |

## 4. Proposta: nova fase "F1.5 • Pipeline local" (sem APIs do Google)

Encaixe entre F1 e F2. Trabalho estimado de 5 a 8 dias. Não depende de P01–P04 nem de P09–P12.

1. Banco SQLite + máquina de estados completa (seção 2.1) + espelho somente leitura no Sheets.
2. Ingest com renomeação, checksum e `ffprobe` (2.4).
3. Transcrição local para SRT, capítulos e rascunho de descrição (2.5).
4. Portão de QC técnico com relatório (2.6).
5. Exportação da ficha copiável já preenchida com os dados acima, entregue ao ChatGPT por cópia ou, depois, por MCP.
6. Registro automático de tempo por etapa, que alimenta a aba Piloto (P15).

**Novos testes sugeridos**
- T13: o checksum detecta uma cópia corrompida.
- T14: o QC reprova áudio acima do alvo de loudness e quadro preto longo.
- T15: a transcrição gera SRT válido e sincronizado em um trecho de 5 minutos.
- T16: uma transição de estado sem os requisitos é recusada.
- T17: a restauração do backup 3-2-1 recupera um episódio completo.

**Novas pendências**: ver 5.6.

## 5. Perfil do estúdio (respostas do dono em 16/12/2026)

| Pergunta | Resposta | Consequência |
|---|---|---|
| Editor e sistema | Família **ArtCraft** no **Windows** (ArtCraft para gerar imagem e vídeo, FilmCraft para editar) | Ver 5.1 |
| Gravação | **Pouca gravação** | A automação do OBS (2.3) sai da prioridade. O "ingest" passa a ser de **clipes gerados** e narração, não de cartões de câmera. |
| Conteúdo | Minidramas, vídeo gerado por IA, narração e Shorts | A cadeia de geração por IA vira o centro do fluxo (5.2). |
| Atores e vozes | **Personagens gerados por IA**, **voz gerada por IA** e **voz própria** | Divulgação de conteúdo sintético, termos de cada gerador e consistência de personagem ficam críticos (5.3). |
| Volume | **Diário ou mais** | Produção em lote e agenda passam a ser a automação mais valiosa (5.4). |
| Internet | Fibra de 600 Mbit/s, sem limite de tráfego | Não é gargalo. Clipes gerados por IA são pequenos (poucos GB por episódio). Medir o **upload** no speedtest, porque a fibra residencial pode ser assimétrica. |
| Desenvolvimento | O dono, com ajuda do Claude | Código simples, local, em Python, sem servidor. Ver 5.5. |
| Estágio | Estúdio iniciante, não profissional | Começar pelo mínimo gratuito. Contratar serviço só depois do piloto. |

### 5.1 ArtCraft e FilmCraft
Pesquisa nos repositórios oficiais (`storytold/artcraft` e `storytold/filmcraft`, ambos MIT ou Apache-2.0):
- **ArtCraft** é um "IDE" de geração de imagem e vídeo, com composição 2D e 3D, pose de personagem e transferência de identidade. Ele dá acesso a vários modelos: Nano Banana, GPT Image, FLUX, **Veo 3.1**, **Kling**, **Seedance**, Sora, Grok, Midjourney e outros, pelo próprio ArtCraft ou por outros provedores. **Custo, créditos e termos comerciais de cada modelo não estão no README**: isso precisa ser verificado na conta e entra na P06.
- **FilmCraft** é um editor não linear (linha do tempo, cor, áudio, legendas). O ponto mais importante para o plugin: **todas as ações são comandos** (mais de 650), acessíveis por **linha de comando (`filmcraft-cli`), canal JSON por TCP e servidor MCP**. Na prática, o orquestrador pode **montar um primeiro corte sozinho**: colocar os clipes na ordem da lista de cenas, importar a legenda SRT, aplicar a trilha e exportar.
- Outros recursos úteis: medidor de loudness EBU R128 (o README diz que bate com o `ebur128` do ffmpeg), importação e exportação de SRT e WebVTT, exportação H.264 em segundo plano e intercâmbio por OpenTimelineIO, FCP XML e EDL.
- **Riscos**: o próprio projeto se declara **alfa**, com cerca de 56 % de "prontidão para trabalho real" (medição de 10/10/2026), e diz que o **Windows é menos testado** que o macOS. Mitigações:
  1. fixar a versão usada e só atualizar entre temporadas;
  2. salvar cada projeto também em **OpenTimelineIO**, para poder abrir em outro editor;
  3. manter um editor reserva instalado (por exemplo, CapCut ou DaVinci Resolve gratuito);
  4. rodar o QC por ffmpeg (2.6) no arquivo exportado, sem depender só do medidor interno.

### 5.2 A cadeia de produção vira "geração", não "gravação"
Fluxo revisado de um episódio:

Ideia → Roteiro → **Lista de cenas** (texto, personagens, enquadramento, duração, formato 16:9 ou 9:16) → **Prompts por cena** com referências da bíblia → **Geração no ArtCraft** → **Seleção de tomadas** → Narração ou diálogo (voz IA ou própria) → **Montagem automática** no FilmCraft → Legenda (WhisperX) → QC → Pacote e ficha → Agenda.

Novos elementos que o plano v2.0 não tem:
- **Bíblia visual da série**: para cada personagem e cenário, imagens de referência aprovadas, descrição fixa e "prompt base". Isso garante consistência entre episódios e serve de entrada para a transferência de identidade do ArtCraft.
- **Registro de proveniência por tomada**: modelo, provedor, versão, prompt, imagens de referência, semente (se houver), data, custo em créditos e termos de uso vigentes. Esse registro alimenta a P05 e a P06 e a decisão de divulgação de conteúdo sintético (`containsSyntheticMedia`).
- **Taxa de aproveitamento**: tomadas geradas ÷ tomadas usadas, e **custo por segundo aprovado**. Com publicação diária, este deve ser o **maior custo variável do estúdio**, muito acima da hospedagem. A meta de R$ 100 por mês da p. 18 provavelmente não cobre geração de vídeo; medir no piloto.

### 5.3 Políticas que ganham peso com IA e volume diário
- **Divulgação de conteúdo alterado ou sintético** realista no YouTube: decisão por episódio, registrada na ficha.
- **Conteúdo repetitivo ou produzido em massa**: o YouTube restringe a monetização de conteúdo "inautêntico" ou produzido em massa (regra atualizada em 2025; **conferir o texto vigente**). Com minidramas diários gerados por IA, a variação real entre episódios (roteiro, personagens, arco) precisa ficar documentada. Isso amplia a P05.
- **Voz gerada por IA**: termos do provedor de TTS. Clonar a **própria** voz é a opção mais segura. Nunca imitar vozes de terceiros.
- **Termos de cada modelo** acessado pelo ArtCraft (uso comercial, marca-d'água, atribuição). Isso é a P06, agora com muitos modelos.

### 5.4 Volume diário: o que automatizar primeiro
- **Produção em lote**: gerar e montar a semana em 1 ou 2 dias e manter uma **fila com 7 a 14 dias de folga** de vídeos prontos. O quadro de estados (2.1) mostra quantos dias de folga existem.
- **Shorts nativos em 9:16**: gerar já no formato vertical, em vez de recortar um 16:9. Cortes de episódios longos continuam possíveis pela transcrição.
- **Agenda**: no começo, agendar a semana inteira **manualmente no Studio** em uma sessão. O plano já prevê isso e a cota não é problema (100 envios por dia por projeto). A agenda via API (F5) só compensa depois que o resto do fluxo estiver estável.

### 5.5 Desenvolvimento pelo dono com ajuda do Claude
- Tudo em **Python no Windows**, com **SQLite** e scripts de linha de comando, sem servidor e sem domínio. É o caminho "Nenhum dos dois / local" que o plano já admite (p. 5 e p. 10).
- O Claude Code pode **controlar o FilmCraft pelo MCP** durante o desenvolvimento, para testar a montagem automática antes de transformá-la em script.
- O ChatGPT Plus continua com o papel editorial (ideias, roteiro, lista de cenas, ficha). A integração dele por MCP (P07) fica para depois do piloto, porque exigiria servidor HTTPS público.

### 5.6 F1.5 revisada para este perfil
1. Estrutura de pastas por série e episódio + bíblia visual + banco SQLite com os estados.
2. Modelo de roteiro → **lista de cenas em JSON** (gerada no ChatGPT por um prompt fixo e validada por script).
3. Monitor da pasta de saída do ArtCraft: registra cada tomada gerada e a proveniência.
4. Narração: normalização de loudness com ffmpeg (voz própria ou TTS).
5. **Montagem automática do primeiro corte no FilmCraft** pela CLI ou MCP, a partir da lista de cenas.
6. Legenda com WhisperX e importação no FilmCraft.
7. QC por ffmpeg no arquivo exportado e ficha copiável preenchida.
8. Fila de publicação no Sheets, com dias de folga visíveis. Agenda manual no Studio.

**Novas pendências que substituem as perguntas**
- P19: preço, créditos e termos comerciais do ArtCraft e de cada modelo usado.
- P20: medir o upload real da fibra.
- P21: política de descarte. Os brutos gerados são pequenos, então a prioridade passa a ser guardar a proveniência.
- P22: backup fora do Drive (HD externo).
- P23: estabilidade do FilmCraft no Windows com o material real (teste com 3 episódios).
- P24: confirmação oficial de MCP com escrita no ChatGPT Plus.
- P25: texto vigente da política do YouTube sobre conteúdo inautêntico ou produzido em massa.

## Fontes da pesquisa complementar
- YouTube Data API, histórico de revisões: https://developers.google.com/youtube/data/revision_history
- Resumo sobre uploads privados: https://qpost.dev/guides/youtube-api-uploads-private/
- OpenAI Devs sobre MCP com escrita no Modo Desenvolvedor: https://x.com/OpenAIDevs/status/1965807401745207708
- ChatGPT MCP em 2026 (secundária): https://eseospace.com/blog/chatgpt-developer-mode-mcp/ e https://coworker.ai/blog/chatgpt-mcp
- API de scripts do DaVinci Resolve: https://resolvedevdoc.readthedocs.io/en/latest/API_intro.html e https://davinciresolveclub.com/davinci-resolve-scripting-api/
- Loudness para YouTube: https://workflow.frame.io/guide/loudness-for-youtube e https://github.com/slhck/ffmpeg-normalize
- ArtCraft: https://github.com/storytold/artcraft · FilmCraft: https://github.com/storytold/filmcraft
- WhisperX e LeGen (legendas locais): https://github.com/NorSC/whisperX e https://github.com/matheusbach/legen
- Limite de envio do Drive (fórum rclone): https://forum.rclone.org/t/limit-uplooad-to-750gb-per-day-with-gdrive/21652
