# Revisão do MVP do Estúdio (branch `develop/estudio-mvp`)

**Data**: 20/12/2026 · **Revisado**: commits `0ada148`, `80f7616` e `93d7a92` (do dono)

As falhas graves (1 e 2) estão documentadas com evidência e critério de aceite em `falhas-graves-mvp.md`.

## 1. O que foi feito (e conferido aqui)

| Entrega | Situação | Conferido nesta revisão |
|---|---|---|
| **Contrato v2** do episódio (`episodio.py` e `episodio.schema.json`): pydantic, PT e EN, elenco, ações, cenário, câmera, fontes, gênero real ou ficção. | ✅ Feito | Recusa ator fora do catálogo, ID reservado do Windows e campo extra. É o passo P-1 do plano. |
| **Motor visual por classes** (`arte.py`, `video.py`, skia): qualquer número de cenas (1 a 45), sem tabela fixa de episódios. Câmera, dissolve, expressões e boca pela voz. | ✅ Feito | O exemplo `lua` renderizou em 1080 × 1920 nos dois idiomas (cerca de 23 s nesta máquina). Ver `relatorios/mvp-lua-quadros.png`. Resolve a lacuna L4, o maior risco do plano. |
| **Voz sincronizada** reaproveitada (`estudio/voz`) e motores locais por idioma, incluindo o adaptador Pocket 24L. | ✅ Feito | QC da voz e loudness final: −14,04 LUFS, pico −2,6 dBTP. |
| **Fila SQLite** com retomada, trava de um produtor só, bloqueio de duplicata (ID e texto PT) e lotes separados. | ✅ Feito | Testes de reinício e duplicata passam. |
| **Painel local** (FastAPI em 127.0.0.1), com prévia, ficha e aprovação vinculada ao hash. A aprovação exige voz real, história real e fontes de 2 domínios. | ✅ Feito | Proteções corretas: só localhost, cabeçalho próprio contra formulários de fora, nada de iframe. O texto vindo do roteiro é mostrado como texto, sem risco de injeção. |
| **MCP local por stdio** com 4 ferramentas (`catalogo`, `validar`, `rascunho`, `pauta`), sem aprovar nem publicar. | ✅ Feito | O teste com cliente MCP passa. |
| Testes | ✅ 32 passaram | Em Linux, Python 3.13. No Linux, o skia precisa da biblioteca do sistema `libEGL`; no Windows o pacote já traz tudo. |

O MVP cumpre o "primeiro indicador" do `mvp.md`: **trocar a história sem editar Python**.

## 2. Problemas encontrados (corrigir antes da homologação)

| # | Gravidade | Problema | Onde | Correção sugerida |
|---|---|---|---|---|
| 1 | **Alta** | **A trilha é igual em todos os episódios de cada canal.** A produção chama `mix_sync.py` com índice 0 (PT) ou 1 (EN). O índice escolhe a semente e a harmonia, então todo Short do GatoDrama tem a mesma música, e a do KittyDrama é outra. Isso vai contra a regra de variedade (repetição avaliada no canal inteiro). | `producao.py`, `mix_sync.py` | Derivar a trilha do **episódio**: semente a partir do `id`, e escala/andamento pelo tom da história. A mesma música nos dois idiomas do mesmo episódio. |
| 2 | **Alta** | **Pronúncia some no contrato v2.** O esquema não tem `pronuncia` nem `dicionario_pronuncia` (e `extra=forbid` recusa os campos). O módulo de voz sabe tratar nomes como Obninsk→Óbninsk, mas o roteiro v2 não consegue pedir. | `episodio.py` | Acrescentar `pronuncia` opcional por cena e `dicionario_pronuncia` por episódio e idioma, passando os dois para `voz()`. |
| 3 | **Média** | **Duplicata só olha o texto PT exato e a própria fila.** Não confere o **catálogo já publicado** nos dois canais (29 Shorts) nem histórias recontadas com outras palavras. A Masha já saiu duas vezes no BR. | `fila.importar` | Tabela `publicado` (canal, vídeo, história), importada dos diagnósticos e depois da API (V-1). Campo `historia` no roteiro (ex.: `masha-obninsk-2015`) checado **por canal**. |
| 4 | **Média** | **A ficha não tem o que a publicação precisa**: descrição, hashtags, público infantil, divulgação de IA, idioma, horário. | `producao.py` (ficha) | Incluir esses campos no contrato (`publicacao.pt/en`) e na ficha, para a fase U ler direto. |
| 5 | **Média** | **Área segura do Short.** A legenda ocupa quase toda a largura (8% a 92%) a cerca de 75% da altura. Os botões do YouTube ficam à direita e podem cobrir o fim das linhas. | `video.py` | Limitar a legenda a uns 75% da largura, deslocada para a esquerda, e conferir num celular com uma máscara da interface. |
| 6 | Baixa | **Item pode ficar parado na fila.** Se o painel enfileira bem quando o produtor está terminando, a nova execução encontra a trava ocupada e desiste; o item fica em "fila" até alguém clicar em Retomar. | `fila.executar` | Depois de soltar a trava, conferir se sobrou item em "fila" e rodar de novo, ou o painel mostrar "na fila, aguardando". |
| 7 | Baixa | **Fonte**: sem `GATOS_FONTE`, o motor pede "DejaVu Sans". No Windows ela não existe e o skia cai numa fonte qualquer do sistema. | `arte.py` | Incluir no repositório uma fonte de licença livre (OFL), o que também fecha a P37. |
| 8 | Baixa | `capa.png` é o quadro do meio, com legenda. Serve de pôster no painel, mas não como miniatura. | `video.py` | Gerar a miniatura sem legenda e com título grande (L5), quando chegar o 16:9. |
| 9 | Baixa | Dependências com faixas largas (ex.: `av>=14,<20`). Duas instalações podem sair diferentes. | `requirements.txt` | Gerar um arquivo de versões travadas para o PC do estúdio. |

## 3. O que ainda falta do plano

| Plano | Situação no MVP |
|---|---|
| **Ponte com o ChatGPT** (P39–P41) | O MCP é só local (stdio). O ChatGPT web exige um servidor HTTPS. O FastMCP já tem transporte HTTP; falta a autenticação, o túnel e a verificação da conta (chatgpt.com/plugins). Enquanto isso, o nível 1 (copiar e colar com `pedido` e `schema`) funciona. |
| **Pauta e estoque** (L6, P6) | A ferramenta `pauta` lista a **fila de roteiros**, não a **pauta de histórias**. Falta cadastrar ideias com fontes antes do roteiro e mostrar os dias de estoque. |
| **Paridade com o vidIQ** (fase V) | Não começou. O primeiro passo útil é V-1/V-2: chave de API, importar os 29 Shorts dos dois canais e calcular os outliers. Isso também alimenta o item 3. |
| **Publicação automática** (fase U) | Não começou, como previsto. Depende dos itens 3 e 4. |
| **Formato 16:9 e compilações** (A5) | Não começou. |
| **Migração dos 4 roteiros v1** | Pendente: Tara, Masha, Piran e Lilly ainda estão só no `gatos.py`. |
| **Homologação no PC do estúdio** | Pendente: vozes reais, desempenho no i7-3770 e Windows. |

## 4. Ordem sugerida

1. Itens **1 e 2** (trilha por episódio e pronúncia): pequenos, e afetam todo vídeo que sair.
2. Item **3 + V-1/V-2**: catálogo publicado dos dois canais no banco, com bloqueio por história e canal, e outliers.
3. Item **4**: campos de publicação no contrato e na ficha. Prepara a fase U.
4. Item **5**: área segura, conferida no celular.
5. Ponte HTTP do MCP, depois de verificar P39 na conta.
