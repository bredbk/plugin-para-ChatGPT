# Paridade com o vidIQ no ChatGPT: o que o plugin privado consegue cobrir

**Data**: 18/12/2026
> **Atualização de 24/12/2026:** a primeira ferramenta de leitura está pronta em [integração com o YouTube](integracao-youtube.md). As páginas oficiais mudam três pontos deste documento. Impressões e CTR existem pela Reporting API. `outliers` e notas próprias exigem aceitar uma emenda da política, e os dados dos dois canais não podem ser somados. A busca tem cota própria de 100 chamadas por dia, e `mostPopular` mostra só música, filmes e jogos, então não serve para achar tendências de gatos.

**Objetivo do dono**: substituir o app do vidIQ no ChatGPT, que funciona por créditos, por um plugin **privado** com as mesmas funções, usando apenas recursos gratuitos.

## 1. O que o vidIQ oferece no ChatGPT

Fontes: a tela do app no ChatGPT (versão 9.0.6, enviada pelo dono), a página do vidIQ e diretórios de terceiros. As páginas oficiais não puderam ser abertas deste ambiente, então os nomes e custos abaixo vêm sobretudo de listagens de terceiros e precisam ser conferidos no app.

| Habilidade do vidIQ | O que faz (segundo as listagens) |
|---|---|
| **Channel Audit** | Analisa os últimos 30, 60 ou 90 dias do **seu** canal com dados privados. Exige ligar o canal. |
| **Trend Radar** | Avalia tendências por urgência, duração, saturação e acesso para canais pequenos. |
| **Video Breakdown** | "Raio-X" de qualquer vídeo público: histórico e velocidade de views, mudanças de título e miniatura, ganchos e estrutura da transcrição, temas dos comentários, vídeos parecidos. |
| **Video Metadata** | Título, data, miniatura e dados públicos de um vídeo (cerca de 5 créditos por chamada). |
| **YouTube SEO** | Pesquisa de palavras-chave: estimativa de volume de busca, concorrência, termos relacionados e views por hora. |
| **Packaging Studio** | Escreve, pontua e compara títulos e miniaturas, e opcionalmente o roteiro. |
| **Outliers** | Vídeos que bateram muito acima da média do próprio canal. |
| Canais parecidos, transcrição | Encontrar canais semelhantes e ler a transcrição de vídeos (cerca de 5 créditos). |

**Limites do plano gratuito** (segundo as listagens): **150 créditos por mês**, compartilhados entre o ChatGPT e o MCP, o que dá cerca de 30 consultas simples. Os créditos não acumulam.

**Privacidade**: a própria tela do app avisa que, conectado, "o ChatGPT pode compartilhar chats e memórias relevantes com este aplicativo". No plugin privado, os dados ficam no PC do dono.

## 2. Com o que o plugin privado trabalha (de graça)

| Fonte | O que dá | Custo e limite |
|---|---|---|
| **YouTube Data API v3** (chave de API) | Dados públicos de vídeos, canais, playlists, comentários, busca e vídeos em alta por país. | Gratuita: **10.000 unidades por dia**, ou seja, até cerca de 10.000 consultas simples por dia, contra cerca de 30 por mês no plano gratuito do vidIQ. `videos.list` custa 1 unidade, `search.list` custa 100. A documentação tem versões que divergem sobre um limite separado para buscas. |
| **YouTube Analytics API** (OAuth do dono) | Dados privados dos **seus** canais: views, tempo de exibição, duração média, retenção, origem do tráfego e inscritos. | Gratuita. Impressões e CTR **não** vêm por API; ficam no Studio. |
| **Coletor próprio** | Fotografias periódicas das estatísticas (views, título, miniatura) dos vídeos acompanhados, para medir velocidade e mudanças. | Gratuito. O histórico começa a partir do primeiro dia de coleta. |
| **ChatGPT Plus** | A parte criativa: interpretar os números, propor títulos, ganchos, miniaturas e roteiros. | Já assinado. |
| **Motor do estúdio** | Gera a miniatura a partir do quadro-chave do episódio. | Local. |

## 3. Paridade, habilidade por habilidade

Legenda: ✅ cobre igual ou melhor · 🟡 cobre em parte · ❌ não cobre

| vidIQ | Equivalente no plugin privado | Paridade | Observação |
|---|---|---|---|
| **Video Metadata** | `video_metadados`: `videos.list` (1 unidade). | ✅ | Os mesmos dados públicos, sem crédito. |
| **Channel Audit** | `canal_auditoria`: Analytics API dos 2 canais, 30/60/90 dias, comparando GatoDrama e KittyDrama. | ✅ / 🟡 | Melhor para os dois canais juntos. Falta CTR e impressões, que o dono anota do Studio. |
| **Outliers** | `outliers`: para uma lista de canais acompanhados (gatos, histórias reais, PT e EN), views de cada vídeo ÷ mediana do canal. | ✅ | Só para os canais da lista, que é curada pelo dono. Não varre o YouTube inteiro. |
| **Video Breakdown** | `video_raio_x`: metadados + comentários (`commentThreads.list`, 1 unidade) + velocidade pelas fotografias do coletor + análise da estrutura pelo ChatGPT. | 🟡 | Velocidade e mudanças de título só existem para vídeos que o coletor já acompanhava. A transcrição de vídeos de terceiros não tem API oficial (só legendas dos próprios vídeos). Para os seus vídeos, o roteiro já está no `episodio.json`. |
| **Trend Radar** | `tendencias`: vídeos em alta por país e categoria (`chart=mostPopular`, 1 unidade, BR e US) + aceleração dos vídeos dos canais acompanhados + busca recente por termos do nicho. | 🟡 | Mostra o que está subindo no nicho, mas sem a nota proprietária de "saturação". |
| **YouTube SEO** | `seo_termos`: concorrência real (quantos vídeos, de quem, com quantas views, de quando) por termo, nos dois idiomas, e termos relacionados sugeridos pelo ChatGPT. | 🟡 | **Volume de busca absoluto não existe em fonte oficial gratuita.** O plugin mede a concorrência e a demanda indireta (views recentes dos primeiros resultados), não o número de buscas. Autocomplete e Google Trends não têm API oficial aberta e ficam de fora. |
| **Packaging Studio** | `embalagem`: o ChatGPT propõe 5 títulos e 3 ideias de miniatura com uma régua fixa (clareza, curiosidade, tamanho, coerência com o vídeo, palavra do nicho). O motor gera as miniaturas, e o painel guarda qual versão foi usada e como foi. | ✅ / 🟡 | A nota é nossa, não do vidIQ. Com o tempo, o histórico dos dois canais calibra a régua. |
| Canais parecidos | `canais_parecidos`: `search.list` por canal (100 unidades) + a lista curada. | 🟡 | Mais caro em cota; usar pouco. |
| Transcrição | Seus vídeos: o próprio roteiro. Outros: não. | 🟡 | Usar transcrição não oficial vai contra as regras de uso, então fica fora. |

**Resumo**: cerca de 4 das 9 funções ficam iguais ou melhores (metadados, auditoria do canal, outliers da lista, embalagem), 5 ficam parciais, e **nenhuma fica sem equivalente**. A diferença está nos **números proprietários do vidIQ**: volume de busca estimado, notas de tendência e histórico antigo de views de qualquer vídeo. Nada disso existe em fonte oficial gratuita.

## 4. Como o plugin aparece no ChatGPT

São as mesmas ferramentas, em três formas, conforme a ponte (seção 9.1 do plano):

1. **Hoje, sem integração**: `estudio relatorio outliers` (ou `auditoria`, `raio-x`, `seo`) gera um relatório em Markdown. O dono cola no ChatGPT com o prompt correspondente do pacote de prompts.
2. **Plugin MCP privado** (se P39 confirmar): as ferramentas viram comandos dentro do ChatGPT, como no vidIQ. Todas são **somente leitura**: consultam o banco local e a API, nunca publicam nem alteram vídeos.
3. **Sem ChatGPT no meio** (se P40 confirmar): o núcleo pede a análise ao modelo e mostra no painel.

## 5. Regras e cuidados

- **Só APIs oficiais.** Nada de raspar páginas do YouTube nem de usar transcrições não oficiais: isso viola os termos e pode bloquear o projeto.
- **Retenção de dados da API**: as políticas do YouTube para desenvolvedores limitam por quanto tempo dados da API podem ficar guardados sem atualização. O coletor precisa respeitar isso: atualizar ou apagar fotografias antigas e guardar só números agregados (pendência P44).
- **Cota**: priorizar chamadas de 1 unidade. A busca (100) fica para pesquisas de termo pedidas pelo dono. O painel mostra a cota gasta no dia.
- **Credenciais**: a chave da API e o token OAuth ficam fora do repositório e fora do chat, num arquivo local protegido.
- **Projeto do Google Cloud**: um projeto só para leitura (Data API + Analytics API), sem cobrança ativada. O envio de vídeos continua manual, então a verificação para upload (P01–P04) não bloqueia esta fase.

## 6. Ordem de implementação (fase V)

| Passo | Entrega | Precisa de |
|---|---|---|
| V-1 | Projeto do Google Cloud, chave da API e `video_metadados`. | Conta Google do dono |
| V-2 | Lista de canais acompanhados + coletor diário + `outliers`. | V-1 |
| V-3 | `canal_auditoria` dos 2 canais (OAuth, Analytics API). | Os canais já existem e têm vídeos (18/12/2026), então a auditoria já tem dados para mostrar. |
| V-4 | `video_raio_x` e `tendencias` (BR e US). | V-2 |
| V-5 | `seo_termos` e `embalagem` com a régua e as miniaturas do motor. | Pacote de prompts (P-3) |
| V-6 | Expor tudo como plugin MCP somente leitura. | P39 e P41 |

Os passos V-1, V-2 e V-4 não dependem dos canais existirem e já ajudam a escolher a pauta: quais histórias de gatos estão rendendo no nicho, em PT e EN.

## Fontes

- [vidIQ: How to use vidIQ in ChatGPT](https://vidiq.com/how-to-use-vidiq-in-chatgpt/) e [vidIQ: ChatGPT for YouTube](https://vidiq.com/chatgpt/)
- [vidIQ no diretório de plugins do ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_69dd11f3e50c8191b1ca48d03cf7e2ad)
- [vidIQ MCP (central de ajuda)](https://support.vidiq.com/en/articles/15082430-vidiq-mcp) e [vidIQ Agent Skills](https://vidiq.com/agent-skills/)
- [Activepieces: vidIQ MCP, créditos e preços](https://www.activepieces.com/blog/vidiq-mcp-setup-credits-pricing-2026-guide)
- [Storyflow: plugins do ChatGPT para YouTubers](https://storyflow.so/blog/best-chatgpt-plugins-for-youtubers-2026)
- [Paul Breit: análise do vidIQ 2026](https://blog.paulbreit.com/vidiq-review/)
- [Grok marketplace: plugin vidIQ](https://grok.com/marketplace/plugins/vidiq/vidiq)
- [Google: custo de cota da YouTube Data API](https://developers.google.com/youtube/v3/determine_quota_cost)
