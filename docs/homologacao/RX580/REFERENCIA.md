# RX580 · Histórico do outro computador

Fonte de 16/12/2026 — [inventário Projeto 4](https://github.com/bredbk/plugin-para-ChatGPT/blob/45ba27b2528f8f7b3b81a64ce50c167fedc1e8383aa5b1d57d667bc18a87c382/docs/relatorios/projeto4-rx580/README_Arquitetura_Projeto4.md). Nenhuma execução remota nesta auditoria.

| Item | Evidência e limite |
|---|---|
| Plataforma | Intel i7-3770, Radeon RX 580 2048SP. Referência histórica Windows 10. Revalidar RAM, espaço, drivers e sistema antes da próxima sessão. |
| Supertonic 3 M1 | ONNX Runtime CPU a 44,1 kHz. Cerca de 29 s de narração contínua em 20,4 s. RTF aproximado de 0,70. Sem três repetições documentadas. |
| Wan 2.1 T2V 1.3B | Cinco quadros de 192 × 256. Difusão e VAE via Vulkan no fluxo V2, UMT5 na CPU. Sem duração comparável para o MVP. |
| Masha | Vídeo-base reaproveitado de 60 s, 720 × 1280, 30 fps. Dezoito intervalos fixos, cerca de 20,96 s de pausas. O teste mediu uma montagem sobre animação existente. |
| Pocket PT e EN, Lua Full HD | Sem resultado atribuível a esta máquina. Não importar os números de Linux ou da RTX. |

## Próxima visita

1. Criar um diretório datado dentro de RX580. Registrar o SHA da referência e o ambiente. Preservar ComfyUI, sd-cli e os pesos existentes.
2. Seguir o [protocolo comum](../PLANO.md). Validar primeiro se os pacotes CPU importam no i7-3770. Em caso de instrução incompatível, registrar a falha e a versão. Evitar substituir silenciosamente o motor.
3. Rodar primeiro M1 PT com a primeira fala de Lua, depois Pocket PT/EN e os três fluxos completos. Documentar falhas como indisponíveis, sem preencher com zeros.
4. Comparar apenas linhas com mesmo roteiro, motor, voz, velocidade, versão, cache e método. A narração histórica de 29 s é apenas contextual.
