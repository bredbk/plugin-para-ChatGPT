# Estúdio GatoDramaTV e KittyDrama

O Estúdio transforma um roteiro bilíngue em vídeos verticais de histórias de gatos. A narração em português e em inglês define a duração das cenas de cada versão. O motor desenha personagens e cenários e sincroniza legendas, trilha e efeitos. O painel reúne o material para revisão e publicação no YouTube.

**Para produzir um episódio, use [`develop/estudio-mvp`][dev].** A branch padrão `main` reúne este guia, o [plano do projeto](docs/Estudio-YouTube-Plano-Completo-v2.pdf) e a [planilha de acompanhamento](docs/Estudio-YouTube-Acompanhamento-v2.xlsx). O código executável está na branch de desenvolvimento.

[Primeira prévia](#primeira-prévia) · [Produção](#como-produzimos-um-episódio) · [Ambientes](#ambientes-e-testes) · [Branches](#mapa-das-branches) · [Documentação](#documentação-técnica)

## Primeira prévia

Use Git e Python 3.12 de 64 bits. No PowerShell, execute os comandos em uma pasta nova. O exemplo do Quilty usa tons de teste para conferir a animação sem baixar os modelos de voz.

```powershell
git clone --branch develop/estudio-mvp https://github.com/bredbk/plugin-para-ChatGPT.git
Set-Location plugin-para-ChatGPT
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
& $python -m estudio validar estudio/exemplos/quilty.json
& $python -m estudio previa estudio/exemplos/quilty.json --modo teste --pasta saidas/Ensaio/V1
& $python -m estudio.painel_local saidas/Ensaio/V1/pt
```

Abra `saidas/Publicacao-PT/00-Painel.html` ou reproduza `saidas/Ensaio/V1/pt/final.mp4`. Para testar de novo, escolha outra versão, por exemplo `V1.1`. A prévia preserva o MP4 anterior.

### Com voz local

Na mesma janela, prepare o Pocket TTS com internet para a instalação inicial. As sínteses seguintes usam os modelos locais. Para aproveitar uma instalação existente, configure `ESTUDIO_MODELOS` com a pasta dos perfis e confira a [preparação de voz][instalacao].

```powershell
& $python -m pip install -r requirements-pocket.txt
& $python -m estudio baixar-vozes
& $python -m estudio verificar
& $python -m estudio previa estudio/exemplos/winnie-v1.1.json --lang pt --modo local --pasta saidas/Winnie/V1.1
& $python -m estudio.capas winnie saidas/Winnie/V1.1/pt
& $python -m estudio.painel_local saidas/Winnie/V1.1/pt
```

Cada prévia gera uma ficha técnica. O cadastro automático no painel exige verificação técnica aprovada e o formato de pasta `saidas/Nome/Versao/pt`. O último comando acima atualiza a referência após a criação da capa.

## Como produzimos um episódio

### 1. Pesquisa e roteiro

- Confira o fato, a aparência do gato e as fontes. Para histórias reais, o motor exige dois domínios diferentes ao usar voz local. Verifique se os relatos são independentes e indique na descrição o que foi dramatizado.
- Use o [pedido para o ChatGPT][pedido] e o [contrato JSON][contrato]. O roteiro v2 aceita até 45 cenas. Cada cena associa fala, elenco, expressão, movimento, câmera e objetos. O caractere `|` quebra a linha da legenda.
- Para uma nova história, escolha um identificador próprio. [Quilty][quilty] e [Flame][flame] usam recursos gerais do motor. Winnie, Chaminé, Victor, Presépio e Strawberry têm cenas específicas ligadas aos seus identificadores.

### 2. Narração e ritmo

| Canal | Voz de referência | Direção |
|---|---|---|
| GatoDramaTV · PT-BR | Rafael, Pocket TTS 24L | Ritmo de conversa, perguntas com subida leve, explicações suaves e suspense moderado |
| KittyDrama · EN | Alba, Pocket TTS 24L | Adaptação em inglês com duração e legendas próprias |

O visual `scarlett` usa velocidade natural em português e preserva o final das sílabas. A mixagem com tratamento `puro` usa ganho fixo. O visual `simples` mantém o [planejamento de pausas por idioma][ritmo] e a opção de ajustar palavras por minuto. Supertonic e Kokoro são alternativas configuráveis.

**Revisão da Winnie V1.1.** Em “O nome dela é Winnie”, confira se o “é” aparece uma única vez. Em “Cento e noventa e cinco dias!”, ouça a pergunta junto com a resposta e mantenha o número e a unidade no mesmo fluxo. Compare novas leituras só nas cenas afetadas.

```powershell
& $python -m estudio.direcao_pt estudio/exemplos/winnie-v1.1.json saidas/Audicao/Winnie --cenas nome calendario --quantidade 4
```

Registre a escolha em `tomada.pt`. Com a semente 43, o [roteiro da Winnie][winnie] usa a tomada 3 em `nome` e a 1 em `calendario`. Esses índices valem para esse roteiro. Ouça a voz isolada e depois o MP4 com a trilha. O controle automático pode deixar passar uma repetição.

### 3. Animação, som e acabamento

| Elemento | O que conferir |
|---|---|
| Gatos | Pelagem inspirada no animal real, orelhas e preenchimentos alinhados, focinho centralizado e boca em repouso durante a narração. A pata faz um gesto curto após a aproximação. A cauda pode ficar oculta e tem uma única ponta. |
| Pessoas | Variação de cabelo, roupas e proporções. Braços verticais em repouso, mãos apoiadas nos objetos e acessórios presentes desde a entrada em cena. |
| Cenários | Piso e objetos fixos compartilham a mesma perspectiva. A porta abre antes de [Larry][larry] entrar. No resgate de Flame, a borda do bueiro controla a passagem do gato e do socorrista. |
| Trilha e efeitos | Música gerada por código com variação por episódio, volume reduzido nas cenas calmas e efeitos sincronizados com as ações. Ouça o fim das frases e as transições. |
| Tela e capa | Legendas sincronizadas, sem barra de tempo duplicada. Os [convites][convites] de curtida e inscrição são opcionais. As capas usam os mesmos desenhos da animação. |

A prévia Scarlett é vertical em **1080 × 1920 a 60 fps**. No visual simples, o modo de teste usa 30 fps e a produção usa 60 fps. Após a aprovação, o comando `4k` redesenha a imagem Scarlett em 2160 × 3840 e confere se o áudio copiado permanece idêntico. Veja o [guia de produção e exportação][scarlett].

### 4. Revisão, publicação e resultados

Há dois painéis com funções diferentes.

| Onde abrir | Para que serve |
|---|---|
| `saidas/Publicacao-PT/00-Painel.html` | Avaliar a versão em português, acessar MP4, capa e SRT, copiar título, descrição, hashtags, tags e fontes. O índice referencia os originais sem duplicar o vídeo ou criar ZIP. |
| `python -m estudio painel` em `127.0.0.1:8765` | Importar e validar roteiros, acompanhar a fila bilíngue, revisar versões e consultar os resultados dos canais. |

Uma prévia avulsa fica fora da fila. A publicação integrada requer a versão aprovada na fila, o canal conectado e a classificação de público definida pelo responsável. O envio começa privado e permite agendamento. A rotina diária atualiza métricas e pendências. A equipe pode acompanhar retenção nos momentos dos convites, origem das visualizações e desempenho por canal. Veja a [integração com o YouTube][youtube].

Antes de publicar, confirme os direitos do perfil de voz. A [documentação de produção][instalacao] registra a licença do Rafael como pendente e orienta creditar Alba MacKenna / Kyutai no uso de Alba. Mantenha perfis, pesos, credenciais, banco de dados e arquivos de produção fora do Git.

## Ambientes e testes

As placas identificam as estações. Nos ensaios do Estúdio, a voz, o desenho vetorial e a codificação com libx264 rodaram na CPU.

| Ambiente | Evidência e alcance |
|---|---|
| [RX 580 2048SP de 8 GiB · PC atual][rx] | Windows 11 Pro, i5-11400, 16 GiB DDR4. Em clone limpo, 263 testes passaram. A prévia reduzida da Winnie com cache reproduziu 2.350 quadros. WAV, SRT e capa coincidiram byte a byte com os arquivos de referência. |
| [RX 580 · registro histórico][antigo] | Windows 10, i7-3770. Testes anteriores de Supertonic, ComfyUI, Vulkan e Wan 2.1. O ensaio de cinco quadros a 192 × 256 foi experimental. |
| [RTX 3060 de 12 GiB][rtx] | Windows 11, 32 GiB de RAM. Na base `45ba27b`, o exemplo Lua em PT e EN a 60 fps levou 159,793 s sem cache de falas e 138,504 s com cache. O teste de NVENC foi separado. |

Os roteiros, versões e resoluções diferem entre os ensaios. Para comparar desempenho, repita o [protocolo comum][protocolo] nas mesmas condições.

**Pesquisa de animação por IA.** O [comparativo de AniSora e Wan 2.2][anime] acompanha uma pata tocando uma bola em 49 quadros. Ele registra tempo, memória, deslocamento e falhas de continuidade. Os [estudos de IA local][ia] também avaliam geração de cenários, vetorização, voz, música e efeitos. A animação vetorial continua sendo a base dos episódios Scarlett.

## Mapa das branches

Levantamento de 27/12/2026. A referência de integração é [`develop/estudio-mvp` em `7255217`][base], após o [PR #4][pr4]. Os links de pesquisa apontam para as revisões consultadas.

| Branch | Situação | Contribuição |
|---|---|---|
| [`main`][main] | Página inicial | Guia do projeto, plano e acompanhamento. |
| [`develop/estudio-mvp`][dev] | Código integrado | Motor bilíngue, validação, fila, painel, MCP, produção Scarlett, métricas e agendamento. |
| [`planejamento/pocket-tts-24l`][bp] | Integrada | [Plano de avaliação][pocket] e critérios de escolha das vozes. A adoção do Pocket ocorreu depois. |
| [`feat/ritmo-narrativo`][br] | Integrada | Pausas por cena e idioma, medição de ritmo e sincronização da mixagem. |
| [`feat/animacao-fluida`][ba] | Integrada | Poses, expressões, movimento articulado e interpolação para produção a 60 fps. |
| [`feat/scarlett-rafael-estudio-local`][bs] | Integrada no PR #4 | Estilo Scarlett, direção de voz, 13 roteiros de exemplo, oito composições de capa, painel HTML e exportação 4K. |
| [`claude/lucid-ritchie-1gvne1`][bc] | Integração parcial | Os PRs [#1][pr1], [#2][pr2] e [#3][pr3] trouxeram voz, convites e recursos de canal. Os estudos de IA e planos para [RX 580][planorx] e [RTX 3060][planortx] ficaram nesta branch. |
| [`planejamento/homologacao-rtx3060`][bt] | Documentação separada | Protocolo, medições, evidências e amostras experimentais de animação. |

## Documentação técnica

- **Arquitetura e operação** — [Manual do Estúdio][instalacao], [critérios do MVP][mvp], [plano consolidado][plano] e [pacote histórico v1][v1].
- **Qualidade** — [Falhas reproduzidas e correções][falhas], [ficha de avaliação da voz][ficha] e [testes automatizados][testes]. Execute `python -m pytest -q` no ambiente do projeto.
- **ChatGPT e MCP** — `python -m estudio config-mcp` gera a configuração local. A [ponte MCP][mcp] oferece catálogo, validação, rascunho e pauta. A API local aparece em `http://127.0.0.1:8765/docs` com o painel em execução.
- **Planejamento editorial** — [Pauta de histórias][pauta], [diagnóstico do canal][canal] e [comparação de funcionalidades com o vidIQ][vidiq]. Consulte a integração com o YouTube para distinguir recursos disponíveis de propostas.

[main]: https://github.com/bredbk/plugin-para-ChatGPT/tree/main
[dev]: https://github.com/bredbk/plugin-para-ChatGPT/tree/develop/estudio-mvp
[bp]: https://github.com/bredbk/plugin-para-ChatGPT/tree/planejamento/pocket-tts-24l
[br]: https://github.com/bredbk/plugin-para-ChatGPT/tree/feat/ritmo-narrativo
[ba]: https://github.com/bredbk/plugin-para-ChatGPT/tree/feat/animacao-fluida
[bs]: https://github.com/bredbk/plugin-para-ChatGPT/tree/feat/scarlett-rafael-estudio-local
[bc]: https://github.com/bredbk/plugin-para-ChatGPT/tree/claude/lucid-ritchie-1gvne1
[bt]: https://github.com/bredbk/plugin-para-ChatGPT/tree/planejamento/homologacao-rtx3060
[base]: https://github.com/bredbk/plugin-para-ChatGPT/tree/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d
[testes]: https://github.com/bredbk/plugin-para-ChatGPT/tree/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/tests
[pr1]: https://github.com/bredbk/plugin-para-ChatGPT/pull/1
[pr2]: https://github.com/bredbk/plugin-para-ChatGPT/pull/2
[pr3]: https://github.com/bredbk/plugin-para-ChatGPT/pull/3
[pr4]: https://github.com/bredbk/plugin-para-ChatGPT/pull/4
[instalacao]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/README.md
[pedido]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/pedido.md
[contrato]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/episodio.schema.json
[quilty]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/exemplos/quilty.json
[flame]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/exemplos/flame.json
[ritmo]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/ritmo-narrativo.md
[winnie]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/exemplos/winnie-v1.1.json
[larry]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/exemplos/larry-v2.json
[convites]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/convites-like-inscricao.md
[scarlett]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/producao-scarlett.md
[youtube]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/integracao-youtube.md
[rx]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/homologacao/RX580/2026-12-27-i5-11400/README.md
[antigo]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/relatorios/projeto4-rx580/README_Arquitetura_Projeto4.md
[pocket]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/plano-voz-pocket-tts-24l.md
[mvp]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/mvp.md
[plano]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/plano-consolidado.md
[v1]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/producao/LEIAME.md
[falhas]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/falhas-graves-mvp.md
[ficha]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/ficha-piloto-voz.md
[mcp]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/estudio/ponte.py
[pauta]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/pauta-historias-gatos.md
[canal]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/canal-gatodrama-diagnostico.md
[vidiq]: https://github.com/bredbk/plugin-para-ChatGPT/blob/725521730e80eeced43e58123182c55bd883e2203d7abcd735d2f4cc20022f9d/docs/paridade-vidiq.md
[rtx]: https://github.com/bredbk/plugin-para-ChatGPT/blob/195a20a8bab38c806f264819976ae15a58e41c14cbde615b548d071e316f4d49/docs/homologacao/RTX3060/RESULTADOS.md
[protocolo]: https://github.com/bredbk/plugin-para-ChatGPT/blob/195a20a8bab38c806f264819976ae15a58e41c14cbde615b548d071e316f4d49/docs/homologacao/PLANO.md
[anime]: https://github.com/bredbk/plugin-para-ChatGPT/blob/195a20a8bab38c806f264819976ae15a58e41c14cbde615b548d071e316f4d49/docs/homologacao/RTX3060/anime-20261226/README.md
[ia]: https://github.com/bredbk/plugin-para-ChatGPT/blob/9ec014f4e4e933e4ef802977d6c6056f0a99e4f1a4da26ae5907bd7d01c3038b/docs/ia-local/descobertas.md
[planorx]: https://github.com/bredbk/plugin-para-ChatGPT/blob/9ec014f4e4e933e4ef802977d6c6056f0a99e4f1a4da26ae5907bd7d01c3038b/docs/ia-local/plano-rx580.md
[planortx]: https://github.com/bredbk/plugin-para-ChatGPT/blob/9ec014f4e4e933e4ef802977d6c6056f0a99e4f1a4da26ae5907bd7d01c3038b/docs/ia-local/plano-rtx3060.md
