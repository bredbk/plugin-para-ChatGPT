# Plano do PC atual: RX 580 8 GB

Registrado em 26/12/2026. Lista completa, licenças e fontes: [descobertas](descobertas.md). Para o outro PC: [plano da RTX 3060](plano-rtx3060.md).

**Hardware:** Windows 10, i7-3770, RX 580 8 GB e 24 GB de RAM.

**Resumo:** este PC continua produzindo os Shorts pela animação programática. A IA local entra como apoio: cenários parados, vetores, voz e efeitos. Vídeo por IA fica fora daqui.

## Limites deste PC
- **Placa:** a rota que funciona é o Vulkan. O PyTorch instalado roda só na CPU, e modelos que exigem CUDA não servem.
- **Processador:** o i7-3770 não tem AVX2. Todo programa novo precisa ser testado antes de entrar no fluxo.
- **Vídeo por IA:** o Wan 2.1 1.3B só fez um teste de 5 quadros em 192 × 256, com artefatos ([relatório](../relatorios/projeto4-rx580/README_Arquitetura_Projeto4.md)).

## O que usar

| Etapa | Escolha | Situação |
|---|---|---|
| Vídeo | Animação programática do plugin | Em uso |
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
AnimeGen, LTX-2.5, Wan 2.2 14B, Kandinsky 6.0, NAVA, Qwen-Image-Layered e FireRed Image Edit. São grandes demais para 8 GB, e a troca com a RAM neste processador tornaria cada clipe inviável.
