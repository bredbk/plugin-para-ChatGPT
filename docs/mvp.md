# Estúdio 4.0 • Plano de entrega e requisitos
20/12/2026 · Responsável pela revisão editorial, vozes e publicação — proprietário dos canais.

Esta revisão reúne o [plano 3.1](plano-consolidado.md) e o [piloto de voz A6](plano-voz-pocket-tts-24l.md). O escopo inicial é produzir e revisar um Short inédito em dois idiomas a partir de dados. O primeiro indicador de sucesso é conseguir trocar a história sem editar Python. Meta operacional posterior de uma pauta diária, com 14 histórias conferidas de reserva.

## Contrato da primeira versão

| ID | Entrega | Evidência exigida |
|---|---|---|
| R1 · P1 | JSON versionado com identificadores seguros, títulos, fontes, texto PT e EN, elenco, ações, cenário, objetos e câmera. | Recusar ID repetido, idioma ausente e ação desconhecida antes da síntese. Informar o campo. Continuar aceitando Masha no fluxo v1. |
| R2 · A1/A4 | Personagens em classes, expressões, piscar, movimento articulado, câmera e transição. | Renderizar histórias com quantidades distintas de cenas, sem vincular título, falas ou movimentos a um índice de episódio. Conferir primeiro, meio e fim. |
| R3 · A2/A3/A7 | Cada idioma usa seu próprio áudio local, cache, SRT, animação, mixagem e relatório. | 30 fps, 9:16, até 60 s, diferença A/V até um quadro, pausa entre frases até 0,8 s, alvo −14 ±1 LUFS e pico até −1 dBTP. Teste com tons nunca autoriza publicação. |
| R4 · P2/P3/A8 | SQLite local, cadastro, fila persistente, detecção de duplicidade e retomada. | Reiniciar e recuperar estado. Um erro de produção não pode aprovar uma saída parcial. Preservar arquivos anteriores. |
| R5 · P4 | Painel local de prévia, ficha por idioma e aprovação vinculada ao conteúdo revisado. | Exigir QC, confirmação editorial e duas fontes distintas para história real. Trocar o MP4 invalida a aprovação. |
| R6 · P5 | Ferramentas MCP locais para consulta, validação e criação de rascunho. | Testar um cliente local. Nenhuma ferramenta de aprovação, publicação, shell ou caminho arbitrário. A conexão na conta ChatGPT é uma homologação separada. |
| R7 · A6 | Perfis locais por idioma. Avaliar Pocket 24L com configuração reproduzível. | Registrar modelo, versão, voz autorizada, tempo e nota na [ficha](ficha-piloto-voz.md). Sem troca automática de narrador nem chamadas pagas. |

## Operação e decisões

1. O editor escolhe a pauta, confere duas fontes independentes, procura duplicatas nos dois canais e revisa a adaptação cultural EN. Ficção de teste deve ser identificada e impedida de ir ao ar.
2. O assistente usa o catálogo para compor o roteiro. Importação local e MCP compartilham o validador. Dados de fora não escolhem executáveis ou diretórios. Rascunhos são imutáveis na primeira versão. Usar outro ID para revisão.
3. Um operador no PC Windows dispara a produção. Um trabalho por vez na CPU. Falhas ficam visíveis e permitem nova tentativa. Modelos, banco, cache, amostras de voz e credenciais ficam fora do Git. Copiar o diretório privado com o serviço parado antes de atualizar e testar restauração. Manter o pacote v1 para reversão.
4. Conferir texto, naturalidade, sincronia, movimentos, direitos, público e divulgação de IA por idioma. PT pertence ao GatoDrama e EN ao KittyDrama. Aprovação local não envia vídeos. Medir minutos do operador, tempo da máquina, memória máxima e retrabalho no i7-3770. Não extrapolar medições de outro PC.

## Marcos seguintes e dependências

| Marco | Critério de saída |
|---|---|
| Homologação de Shorts | Três histórias inéditas verificadas nos dois idiomas, seis MP4 revistos, teste de sete dias de fila, sem duplicatas. Migrar os quatro episódios v1 e comparar com os originais. Validar fonte livre no Windows e voz A/Rafael com os perfis corretos. |
| P39–41 | Confirmar permissões da conta para MCP e termos de login antes de qualquer ponte remota. Só considerar HTTPS autenticado após teste de isolamento. Manter importação manual disponível. |
| V1–6 e P6 | Seguir [paridade](paridade-vidiq.md). Conferir cotas e retenção P44, importar catálogo dos dois canais, medir estoque, visualizações e retenção por tema em janelas iguais. Separar métricas privadas de dados públicos. |
| U | Seguir [publicação](publicacao-automatica.md). Verificar contas e IDs por OAuth, permissões e restrições atuais, testar upload privado retomável, agendamento em America/Bahia, reconciliação após falha e bloqueio de canal errado ou hash alterado. Exigir autorização para envio. |
| A5 e extensões | Quatro histórias recompostas em 16:9, abertura, capítulos e miniaturas PT/EN. Repetir piloto de três histórias nos dois formatos. Medir fundos opcionais via ComfyUI na RX 580 contra CPU antes de adotá-los. |

O custo previsto de inferência por API no piloto é zero. Prazos e capacidade diária dependem das medições locais. A disponibilidade de vozes, direitos, acesso remoto e APIs permanece uma condição de homologação, sem presunção de aprovação.

## Registro do primeiro ciclo de implementação

Em 20/12/2026 a branch develop/estudio-mvp recebeu o contrato v2, o motor por classes, a fila de episódios completos, o painel local e quatro ferramentas MCP por stdio. A geração de roteiros depende do assistente que usa o esquema. O cadastro de ideias sem roteiro e o estoque editorial ainda dependem do marco P6.

| Verificação | Resultado observado |
|---|---|
| Python 3.12 Linux, ambiente virtual novo com requirements.txt | 32 testes passaram. Um aviso de depreciação do cliente de testes Starlette. |
| R1–R3 | Render de uma e três cenas em resolução reduzida nos testes. Lua com cinco cenas em 1080 × 1920, 30 fps, 378 quadros PT e 357 EN. A saída técnica com tons mediu −14,04 e −14,02 LUFS. |
| R4–R5 | Casos de teste com SQLite temporário, recuperação, duplicata, alteração de arquivo e aprovação simulada. Painel aberto com dois vídeos e importação do exemplo. |
| R6 | Cliente MCP local iniciou o servidor, consultou o catálogo, validou, cadastrou e listou o rascunho. |
| R7 | Seleção independente de perfil e recusa de perfil ausente. Pocket 24L executado com os pesos e adotado como padrão em 22/12/2026. |

A primeira instalação isolada expôs uma dependência de PYTHONPATH na mixagem, corrigida e retestada. Nenhum resultado acima comprova desempenho no PC do estúdio, qualidade de voz natural, leitura pela conta ChatGPT ou acesso ao YouTube. O próximo marco é a homologação com perfis reais e material checado.
