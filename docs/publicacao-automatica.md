# Publicação automática nos canais

**Data**: 18/12/2026
> **Atualização de 24/12/2026:** cota de 100 envios por dia e fim do privado forçado confirmados nas páginas oficiais. O modo OAuth **Personal** dispensa o login semanal, com um projeto por conta. Shorts já aceitam miniatura pela API. O envio privado com agendamento está pronto e aguarda o primeiro teste real. Detalhes em [integração com o YouTube](integracao-youtube.md).

**Pergunta do dono**: o plugin pode postar sozinho nos canais (GatoDrama PT e KittyDrama EN)?
**Resposta curta**: sim, de graça, pela **YouTube Data API**. O jeito seguro é o plugin **enviar como privado e agendado**. Quem publica na hora marcada é o próprio YouTube, então o PC não precisa estar ligado nesse momento.

## 1. Como funciona

```
episódio aprovado no painel (hash do arquivo)
  → plugin confere o canal (channels.list mine=true → ID fixado do canal)
  → videos.insert com privacyStatus=private + publishAt=data/hora   (envio retomável)
  → legendas SRT (captions.insert), miniatura do vídeo longo (thumbnails.set), playlist
  → confere o resultado (videos.list): canal, privado, agendado, processado
  → o YouTube publica sozinho na data marcada
```

- **Envio em lote**: por exemplo, no domingo o plugin envia os 14 vídeos da semana (7 em PT e 7 em EN), cada um com a sua data. A meta de publicação diária fica garantida mesmo com o PC desligado.
- **Shorts**: um vídeo vertical de até 60 s já vira Short. Não é preciso marcar nada.
- **Campos obrigatórios em cada envio**:
  - `privacyStatus=private` explícito, com `publishAt`;
  - `selfDeclaredMadeForKids` (decisão P34);
  - `containsSyntheticMedia` (divulgação de conteúdo alterado ou sintético; para a animação não realista do estúdio, `false`, registrado na ficha);
  - categoria, idioma do vídeo (`defaultLanguage`) e idioma do áudio (`defaultAudioLanguage`).

## 2. O que mudou nas regras (e por que isso importa)

| Item | Situação atual | Consequência para o plugin |
|---|---|---|
| **Cota de envio** | Desde 04/12/2025 o envio ficou mais barato. Desde 01/06/2026, envios e buscas têm cotas próprias, separadas das 10.000 unidades diárias, com padrão de cerca de **100 envios por dia** por projeto. Isso vem de fontes de terceiros; a página oficial não pôde ser aberta daqui. | Dois canais com 1 a 3 vídeos por dia cabem com folga. **Não é preciso pedir auditoria nem aumento de cota.** |
| **Projetos não verificados** | Desde a revisão de 02/11/2026 do histórico da API, os vídeos enviados por projetos não verificados **não são mais forçados ao privado** (antes eram). | Um erro no código pode publicar na hora. Por isso o plugin **sempre** envia `private` com `publishAt` e confere depois (teste T06). |
| **Login (OAuth) do app** | Um app no modo "Testing" do Google tem o token renovável vencendo a cada **7 dias**. Apps não verificados mostram um aviso no login e aceitam até 100 usuários. | Duas saídas: refazer o login uma vez por semana (o painel avisa antes de vencer), ou passar o app para "produção" sem verificação, se o escopo de envio permitir isso sem revisão do Google (P09). |

## 3. Dois canais sem trocar um pelo outro

É o maior risco da automação: publicar o vídeo em português no canal americano.

- **Um token por canal**, cada um guardado com o **ID do canal** que ele representa.
- **Antes de cada envio**, o plugin pergunta ao YouTube "qual canal é este token?" (`channels.list mine=true`). Se o ID não bater com o canal da ficha, **para tudo**.
- A ficha e o arquivo carregam o idioma. O plugin **recusa** enviar um arquivo `-PT` ao KittyDrama ou `-EN` ao GatoDrama, e também recusa se o idioma da legenda não bater.
- Se os dois canais forem **contas de marca** sob a mesma conta Google, a escolha do canal acontece na tela de login. Esse é mais um motivo para conferir o ID a cada envio (P35).

### 3.1 Canais em contas Google diferentes (situação informada em 20/12/2026)

O dono acredita que o GatoDrama e o KittyDrama estão em **contas Google separadas**. O primeiro login de cada conta no passo U-1 confirma isso, porque o YouTube responde qual canal pertence a cada conta.

| Ponto | Com contas separadas |
|---|---|
| **Projeto do Google Cloud** | Continua **um só**, criado na conta principal. A outra conta entra como "usuário de teste" do app. A chave de API (leituras públicas da fase V) também é uma só. |
| **Login** | **Um login por conta**: entrar com a conta do BR gera o token do BR; entrar com a do EN gera o do EN. Cada token só enxerga o próprio canal. Isso é **mais seguro**: o token do EN não consegue publicar no BR, nem por erro de código. A conferência do ID continua. |
| **Renovação semanal** | No modo "Testing", são **dois logins por semana** (um por conta). O painel avisa qual vence primeiro. Para não entrar na conta errada, cada login abre num perfil separado do navegador, e o plugin recusa o token se o canal não for o esperado. |
| **Escopos** | Cada login pede, de uma vez, envio e leitura de Analytics, para não dobrar os logins. Em troca, o token de cada conta fica mais poderoso, então ele vive só num arquivo local protegido, nunca no chat ou no repositório. |
| **Cota** | É do projeto, então os dois canais dividem os cerca de 100 envios por dia. Ainda sobra muito. |
| **Trabalho manual no Studio** | Trocar de conta para cuidar de cada canal. Opcional: dar à conta principal a permissão de gerente do outro canal (Studio → Configurações → Permissões), para ver os dois no mesmo Studio. **O plugin não depende disso**: a API continua usando o token de cada conta. |
| **Armazenamento** | Os 5 TB do Google AI Pro ficam numa conta só. Os arquivos de trabalho e o arquivo morto dos dois canais vão para o Drive dessa conta. A outra conta não precisa de espaço, porque o envio ao YouTube sai do PC. |
| **Juntar as contas?** | Não é necessário. Mover um canal para uma conta de marca é possível, mas é uma operação delicada num canal com histórico. Fica como opção futura, não como requisito. |

## 4. O que o plugin faz sozinho e o que continua com o dono

| Automático | Continua manual (por agora) |
|---|---|
| Envio, agendamento, título, descrição, tags, capítulos (na descrição), idioma, legendas SRT, miniatura do vídeo longo, playlist. | **Aprovar** cada vídeo no painel (o plugin só envia o que foi aprovado, pelo hash). |
| Conferir se o vídeo foi processado e está agendado no canal certo. | Telas finais, cards e o vídeo relacionado do Short: ficam no Studio. |
| Avisar se o token vai vencer, se a cota acabou ou se um envio falhou. | Responder comentários e cuidar de reclamações de direitos. |
| Tentar de novo um envio interrompido, sem duplicar (chave por canal, episódio, versão e tentativa). | Decidir o público infantil de cada episódio (P34). |

**Regra de segurança**: o ChatGPT (plugin MCP ou cópia de texto) **nunca** envia nem agenda. No máximo, cria uma **proposta** de agenda que aparece no painel para o dono aprovar. A credencial do YouTube fica só no PC, fora do chat e do repositório.

**Cuidado com a política**: publicar automaticamente é permitido. O que derruba a monetização é conteúdo repetitivo ou produzido em massa. A automação acelera o envio, mas a regra de variedade entre episódios (seção 6 do plano) continua valendo e o painel deve exibir o tom das últimas histórias publicadas.

## 5. Passos (fase U, antiga F4/F5 do plano v2.0)

| Passo | Entrega | Critério de pronto |
|---|---|---|
| U-1 | Projeto Google (pode ser o mesmo da fase V), escopo de envio, um token por canal e conferência do ID. | O plugin lista "GatoDrama = UC…" e "KittyDrama = UC…" e recusa o token trocado. |
| U-2 | Envio retomável **privado** de um vídeo de teste, sem agenda. | O vídeo aparece privado no canal certo (T06). |
| U-3 | Agenda com `publishAt`, legendas, miniatura e playlist. | Um vídeo de teste agendado publica sozinho, com SRT e no canal certo. |
| U-4 | Fila semanal no painel: aprovar por hash, enviar em lote, conferir, avisar. | Uma semana inteira (14 vídeos) agendada com um clique depois das aprovações. |
| U-5 | Retomada sem duplicar e parada segura. | Cortar a internet no meio do envio e retomar sem criar vídeo duplicado. |

**Pré-requisitos**: IDs dos dois canais anotados (P35; os canais já existem, o BR é @gatodramatv), decisão de público infantil (P34), modo do OAuth (P09) e a regra de agenda (horário de cada canal: Brasil e EUA têm fusos diferentes).

**Quando começar**: a fase U pode vir logo depois do piloto da fase A. Assim que existirem vídeos aprovados toda semana, o envio manual vira o gargalo, que era o gatilho previsto no plano para começar a F2.

## Fontes

- Histórico de revisões da YouTube Data API (02/11/2026, uploads de projetos não verificados): registrado em `analise-lacunas-fluxo-producao.md`, seção 5.
- [Blotato: preços da YouTube API 2026](https://www.blotato.com/blog/youtube-api-pricing)
- [Tesselith: envio pela YouTube Data API 2026](https://tesselith.com/blog/youtube-data-api-upload)
- [Social Fetch: limites de cota 2026](https://www.socialfetch.dev/blog/youtube-data-api-quota-limits)
- [Tryadeli: envio de vídeo pela API](https://www.tryadeli.com/blog/youtube-api-upload-video)
- [Google: custo de cota](https://developers.google.com/youtube/v3/determine_quota_cost)
