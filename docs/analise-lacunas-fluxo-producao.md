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

**Novas pendências sugeridas**
- P19: editor, sistema operacional e hardware do estúdio.
- P20: banda de upload real e tempo de envio ao Drive.
- P21: política de descarte de brutos depois da publicação.
- P22: estratégia de backup fora do Drive.
- P23: licença do editor para scripts (por exemplo, Resolve Studio).
- P24: confirmação oficial de MCP com escrita no ChatGPT Plus (complementa a P07).

## 5. Perguntas para fechar o desenho
1. Qual editor de vídeo e qual sistema operacional você usa? Grava pelo OBS ou com câmera e cartão?
2. Que tipo de conteúdo é? Minidramas com atores, narração ou vídeo gerado por IA? Isso muda o peso da gravação em relação à geração de mídia.
3. Qual é a sua velocidade de upload?
4. Você será também a pessoa desenvolvedora?
5. Os 5 episódios por semana são uma meta real ou só um exemplo de cálculo?

## Fontes da pesquisa complementar
- YouTube Data API, histórico de revisões: https://developers.google.com/youtube/data/revision_history
- Resumo sobre uploads privados: https://qpost.dev/guides/youtube-api-uploads-private/
- OpenAI Devs sobre MCP com escrita no Modo Desenvolvedor: https://x.com/OpenAIDevs/status/1965807401745207708
- ChatGPT MCP em 2026 (secundária): https://eseospace.com/blog/chatgpt-developer-mode-mcp/ e https://coworker.ai/blog/chatgpt-mcp
- API de scripts do DaVinci Resolve: https://resolvedevdoc.readthedocs.io/en/latest/API_intro.html e https://davinciresolveclub.com/davinci-resolve-scripting-api/
- Loudness para YouTube: https://workflow.frame.io/guide/loudness-for-youtube e https://github.com/slhck/ffmpeg-normalize
- WhisperX e LeGen (legendas locais): https://github.com/NorSC/whisperX e https://github.com/matheusbach/legen
- Limite de envio do Drive (fórum rclone): https://forum.rclone.org/t/limit-uplooad-to-750gb-per-day-with-gdrive/21652
