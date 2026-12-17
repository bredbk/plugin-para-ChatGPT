# Plano consolidado do estúdio GatoDrama / KittyDrama

**Versão 3.1 · Planejamento de voz**

[Plano A6 e protocolo de comparação](plano-voz-pocket-tts-24l.md) · [Ficha para o piloto](ficha-piloto-voz.md)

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
| Voz | M1 continua no pacote v1. Pocket TTS 24L é o candidato prioritário para PT-BR. A escolha é independente por canal e depende do piloto A6. |
| Trilha | Composta por código (`mix.py`), original. |
| Custo | **Zero por episódio**, além da energia do PC. Sem créditos pagos. |
| Hardware | Windows 10, i7-3770, RX 580 8 GB, 24 GB de RAM. A RX 580 é opcional: pode gerar fundos estáticos por Vulkan (`sd-cli`). |
| Desenvolvimento | O dono, com ajuda do Claude. Python local, SQLite, sem servidor. |
| Publicação | **Manual no YouTube Studio** no início. A automação por API fica para depois (seção 7, fases F3 a F5). |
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
- Gancho nos primeiros 2 a 3 segundos, cartela "HISTÓRIA REAL" (ou "TRUE STORY"), legenda grande e barra de progresso, como no kit atual.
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
| Voz PT-BR | Supertonic 3 M1 como referência. Comparar Pocket TTS português padrão e 24L, Kokoro PT-BR e, se disponível, voz própria. | Comparação planejada |
| Voz EN-US | Kokoro como referência. Avaliar Pocket TTS inglês separadamente com roteiro revisado em A3. | Piloto bilíngue pendente |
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
4. **Divulgação de IA.** Registrar a origem da voz e verificar uso autorizado, realismo e eventual imitação de pessoa identificável. Conferir as regras vigentes por episódio antes de decidir sobre o aviso no Studio.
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
| A6 | [Voz natural e Pocket TTS 24L](plano-voz-pocket-tts-24l.md). Antecipar levantamento e comparação de PT junto de A2. Manter A1 independente. | Ficha por idioma com direitos, custo de tempo, qualidade, sincronia e decisão do dono. Admitir manter a voz atual. |
| A7 | **Áudio e QC**: normalização final medida, trilha com variação, relatório de QC. | O QC reprova um arquivo de teste com problema e aprova o correto. |
| A8 | **Banco, estados e fila**: SQLite, estados da seção 2, espelho no Sheets e ficha por canal com título, descrição, fontes, capítulos e decisões. | Uma semana de episódios acompanhada pelo quadro. |

**Piloto da fase A**: 3 histórias novas da pauta, produzidas de ponta a ponta nos 2 idiomas e nos 2 formatos. Medir o **tempo do dono** e o **tempo de máquina** por episódio (P15 e P33).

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
| P16 / P22 | Recuperação e backup | Versionar código e configurações sem dados pessoais. Manter vozes, referências e autorizações em armazenamento privado com acesso restrito e cópia autorizada. |
| P20 | Upload | Medir o upload da fibra (não bloqueia). |
| P32 | Voz e testes técnicos | Resolver A6 por idioma com a [ficha de piloto](ficha-piloto-voz.md). O teste de escala do Wan continua opcional. |
| P34 | Público infantil | Decidir por episódio. |
| **P35** | **Dois canais** | Definir nomes finais, contas Google (uma ou duas) e como evitar publicar no canal errado. |
| **P36** | **Tradução** | Definir quem revisa o inglês e o padrão de adaptação (unidades, humor). |
| **P37** | **Fonte tipográfica** | Trocar a Segoe UI Black por uma fonte de licença livre. |
| **P38** | **Checagem das histórias** | Conferir cada história da pauta em duas fontes antes do roteiro. |

Pendências do v2.0 que **deixam de ser críticas** com a animação programática: P06 (geradores de mídia), P19 (créditos do ArtCraft), P26 (Flow), P23 (FilmCraft), P24 (MCP no ChatGPT) e P27 e P29 (hardware). Elas continuam registradas na análise.

---

## 9. Próxima decisão de produção

1. Recuperar a configuração do teste de voz bem-sucedido no outro projeto e preencher a primeira parte da [ficha](ficha-piloto-voz.md). Conferir direitos antes de importar qualquer material.
2. Planejar a referência com Masha e M1 no [pacote v1](../producao/LEIAME.md). O renderizador já lê a linha do tempo. A sincronização da boca continua como verificação independente em A4.
3. Na futura fase de execução, seguir o [protocolo A6](plano-voz-pocket-tts-24l.md). Decidir primeiro se vale desenvolver o adaptador PT-BR. A troca da voz padrão exige nova decisão após a integração.
4. Manter A1 em paralelo. A3 depende de tradução revisada e A5 precisa de uma prova de narração longa. Nenhum resultado de Masha, isoladamente, conclui o piloto da fase A.
