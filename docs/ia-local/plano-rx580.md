# Plano do PC atual: RX 580 8 GB

Registrado em 26/12/2026 e corrigido em 28/12/2026 com o [inventário do PC](../homologacao/RX580/2026-12-27-i5-11400/README.md). Lista completa, licenças e fontes: [descobertas](descobertas.md). Para o outro PC: [plano da RTX 3060](plano-rtx3060.md).

**Hardware:** Windows 11 Pro, Core i5-11400, 16 GB de RAM DDR4 e RX 580 2048SP 8 GB. A primeira versão deste plano citava o PC antigo, um i7-3770 com 24 GB.

**Resumo:** este PC continua produzindo os Shorts pela animação programática. A IA local entra como apoio: cenários parados, vetores, voz e efeitos. Vídeo por IA fica fora daqui.

## Limites deste PC
- **Placa:** a rota que funcionou no PC antigo foi o Vulkan. Falta conferir se o `sd-cli` está instalado neste. O PyTorch roda só na CPU, e modelos que exigem CUDA não servem.
- **Memória:** 16 GB é o limite mais apertado. Fechar outros programas e rodar um modelo por vez.
- **Processador:** o i5-11400 tem AVX2, que faltava no PC antigo. Voz, desenho e codificação já rodam nele.
- **Vídeo por IA:** o único teste nesta família de placa foi no PC antigo: Wan 2.1 1.3B, 5 quadros em 192 × 256, com artefatos ([relatório](../relatorios/projeto4-rx580/README_Arquitetura_Projeto4.md)).

## O que usar

| Etapa | Escolha | Situação |
|---|---|---|
| Vídeo | Animação programática do plugin, com o visual Scarlett | Em uso |
| Voz | Pocket TTS 24L, `rafael` (PT) e `alba` (EN) | Escolha do dono. Falta confirmar a licença da voz `rafael` |
| Cenários com IA | Nano Banana 3 pelo Flow, manual | A testar. Não usa a placa |
| Cenários locais | Z-Anime Q4 (4,2 GB) ou Z-Image Turbo Q4 (3,9 GB), pelo `sd-cli` com Vulkan | A testar |
| Imagem para vetor | Unlimited-SVG Q4 (1,9 GB, mais 0,5 GB do leitor de imagem) | A testar |
| Voz alternativa | ZONOS3-Mini (tem versão para CPU e Vulkan) e Libra-TTS (CPU, por ONNX) | A comparar com `rafael` e `alba` |
| Efeitos sonoros | MOSS-SoundEffect 2.0 | Provavelmente lento na CPU. Melhor gerar no outro PC |
| Música | Trilha atual, feita por código | Em uso. O ACE Music tem uma rota Vulkan que o autor não mediu em placas como esta |
| Ampliar imagem | ESRGAN pelo `sd-cli` | A testar, só em imagens paradas |

O Z-Anime é a primeira opção de cenário: a ficha declara compatibilidade com 8 GB e indica a versão GGUF para placas AMD. A RX 580 não é citada. Um relato antigo da comunidade dava 72 s por imagem no SD 1.5 e 14 min no FLUX nesta placa, então a velocidade precisa ser medida.

## Ordem dos testes
1. **Vozes.** Mesmo roteiro em ZONOS3-Mini, Libra e Pocket. O dono escuta sem saber qual é qual. *Aceite:* só troca se soar melhor; velocidade não decide.
2. **Cenário pelo Flow.** Um episódio com fundos do Nano Banana 3. *Aceite:* o gato mantém contraste e legibilidade sobre o fundo.
3. **Unlimited-SVG.** Converter um desses fundos. *Aceite:* o desenho fica fiel e separável em partes que possam se mover.
4. **Z-Anime local.** Um cenário vertical. *Aceite:* termina sem erro de memória em até 10 min.

## Não tentar neste PC
AniSora, AnimeGen, LTX-2.5, Wan 2.2 14B, Kandinsky 6.0, NAVA, Qwen-Image-Layered e FireRed Image Edit. São grandes demais para 8 GB de vídeo, e os 16 GB de RAM não dão folga para dividir o modelo. O AniSora 3.2, por exemplo, usou 31,75 GB de RAM no outro PC.
