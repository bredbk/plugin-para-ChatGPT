# Projeto 4 — arquitetura de vídeo e pacote de exportação RX 580

**Data do inventário:** 16/12/2026  
**Objetivo:** documentar o que está instalado e foi executado no PC RX 580 e exportar uma configuração reproduzível para outro computador.

## Resumo executivo

O Projeto 4 tem três partes técnicas que devem ser tratadas como etapas diferentes:

1. **Geração local experimental de imagem em movimento:** ComfyUI recebe um fluxo e chama um nó personalizado. O nó executa o programa C++ `sd-cli` do projeto stable-diffusion.cpp. Esse programa usa Wan 2.1 T2V 1.3B, com difusão Vulkan na RX 580, UMT5 quantizado na CPU e VAE Vulkan na variante V2. O resultado validado é somente cinco quadros em 192 × 256.
2. **Geração da voz:** Supertonic 3 é executado por ONNX Runtime na CPU, com a voz M1 e saída nativa de 44,1 kHz. Uma narração contínua de teste, com cerca de 29 segundos, levou 20,4 segundos para sintetizar no PC. O modelo pode gerar voz enquanto a RX 580 fica livre para vídeo.
3. **Montagem de teste da Masha:** o arquivo-base de 60 segundos, 720 × 1280 e 30 fps foi reutilizado. As falas foram posicionadas em 18 intervalos de 3,33 segundos e o áudio foi normalizado e muxado com FFmpeg. Essa montagem completa **não foi gerada pelo Wan local**. O Wan local ainda é um teste de cinco quadros, inadequado para substituir a animação narrativa de 60 segundos.

A distinção é importante para replicar o sistema sem esperar que o teste Wan de 5 quadros recrie um Short completo.

## Diagrama do fluxo observado

```mermaid
flowchart TD
    A[ComfyUI API e interface] --> B[Nó Kitsune RX580]
    B --> C[sd-cli e stable-diffusion.cpp]
    C --> D[Wan T2V 1.3B na RX 580 Vulkan]
    C --> E[UMT5 Q4 na CPU]
    C --> F[VAE Wan na RX 580 Vulkan]
    D --> G[WebM de 5 quadros]
    E --> G
    F --> G
    G --> H[ComfyUI decodifica os quadros]
    H --> I[SaveImage grava PNG]
    J[Roteiro PT-BR] --> K[Supertonic 3 M1 no ONNX CPU]
    K --> L[WAV contínuo]
    I --> M[Sincronização e edição do Short]
    L --> M
    N[Animação-base e legendas] --> M
    M --> O[FFmpeg: áudio, normalização e MP4]
```

## Stack local confirmada

| Camada | Instalação observada | Função e observações |
|---|---|---|
| Sistema | Windows 10 Pro | PC destinado ao fluxo local |
| CPU | Intel Core i7-3770, informação registrada para este PC | A biblioteca de vídeo registra o backend CPU Sandy Bridge; o caminho Vulkan é selecionado para difusão e VAE |
| GPU | AMD Radeon RX 580 2048SP, AMD proprietário, Vulkan | `sd-cli --list-devices` detectou Vulkan device 0 |
| ComfyUI | 0.48.0; Python 3.12.16; PyTorch 2.15.0+cpu | Inicialização configurada com `--cpu`; serve interface e nós. PyTorch não acelera na RX 580 nesta instalação |
| stable-diffusion.cpp | `sd-cli.exe`, backend Vulkan + CPU | Executável separado, chamado pelo nó ComfyUI. A aceleração da RX 580 ocorre aqui, via Vulkan |
| Vídeo Wan | Wan 2.1 T2V 1.3B FP16, 2,84 GB; UMT5 XXL Q4_K_M GGUF, 3,66 GB; VAE Wan, 254 MB | Modelos localizados em `C:\workspace\stable-diffusion\models` |
| Voz PT-BR | Supertonic 3 ONNX, ONNX Runtime CPU; M1 | Peso de voz carregado a partir de `voice_styles/M1.json`; síntese local |
| Voz EN-US | Kokoro ONNX FP32; opção A composta por `af_heart` 75% e `af_sarah` 25% | Mantida separada da voz PT-BR |
| Montagem | FFmpeg via imageio-ffmpeg | 48 kHz mono, AAC 160 kb/s, loudness alvo −16 LUFS e true peak −1,5 dBTP nos testes de Short |

### ComfyUI e nós

O iniciador atual `C:\workspace\ComfyUI-RX580\Iniciar.cmd` usa `--cpu`, `127.0.0.1:8188` e carrega ComfyUI. Os nós personalizados chamam o `sd-cli` com backend Vulkan fora do PyTorch do ComfyUI. Um log de diagnóstico anterior registrou também um servidor em `8189`, portanto confirme o endereço na máquina de destino antes de enviar o fluxo pela API.

Nós locais encontrados:

- `KitsuneRX580` — difusão Vulkan, UMT5 CPU e VAE CPU. Configuração de diagnóstico, 5 quadros, 192 × 256, 3 passos, CFG 1.
- `KitsuneVulkanV2` — difusão e VAE Vulkan, UMT5 CPU. Fluxo de teste com 5 quadros, 192 × 256, 20 passos, CFG 5, flow shift 5 e VAE tiled 128 × 128.

## Fórmula Wan Vulkan V2 exportada

```text
sd-cli.exe
  -M vid_gen
  --backend diffusion=vulkan0,te=cpu,vae=vulkan0
  --max-vram 5 --offload-to-cpu --mmap
  --diffusion-model models/diffusion_models/wan2.1_t2v_1.3B_fp16.safetensors
  --t5xxl models/text_encoders/umt5-xxl-encoder-Q4_K_M.gguf
  --vae models/vae/wan_2.1_vae.safetensors
  --vae-tiling --vae-tile-size 128x128
  --video-frames 5 -W 192 -H 256
  --steps 20 --cfg-scale 5 --flow-shift 5
  --sampling-method euler -t 4 -s 421
  -p "PROMPT DA CENA" -o "SAIDA.webm"
```

O arquivo `workflow_api_wan_v2.json` envia esse nó ao ComfyUI e salva os quadros retornados como PNG. A saída WebM do `sd-cli` também é guardada na pasta de saída do ComfyUI.

## Fórmula de narração e montagem observada

### PT-BR

- Modelo: Supertonic 3 ONNX.
- Voz selecionada: M1.
- Provedor: `CPUExecutionProvider`.
- Iterações de inferência usadas na amostra: 8.
- Saída nativa: 44,1 kHz mono.
- A amostra contínua da Masha durou 29,03 s e levou 20,4 s para sintetizar.

### EN-US

- Modelo: Kokoro ONNX FP32.
- Opção A: mistura de estilo `af_heart * 0,75 + af_sarah * 0,25`.
- Síntese local na CPU. O WAV é convertido para 48 kHz ao montar o Short.

### Edição dos Shorts de teste

- Vídeo-base: 60 s, 720 × 1280, 30 fps.
- 18 blocos posicionados na linha de tempo, com intervalos de 3,33 s.
- FFmpeg muxa a fala, normaliza o áudio e codifica AAC a 48 kHz / 160 kb/s.
- Inglês: as legendas foram traduzidas e renderizadas em quadros PNG sobre o vídeo.
- PT-BR: as legendas já estavam gravadas na imagem da base utilizada.
- A primeira versão com M1 deixou cerca de 20,96 s em pausas entre blocos. O próximo ajuste é gerar a fala de modo contínuo ou em blocos narrativos maiores e deixar os tempos das cenas acompanharem a narração.

## Limitações e status real

- O fluxo Wan V2 foi validado como teste técnico, não como gerador de Shorts completos.
- A configuração exportada produz apenas cinco quadros de baixa resolução. Ela não inclui atualmente um processo validado de geração de dezenas de cenas, consistência de personagens, interpolação, trilha ou edição narrativa automatizada.
- A RX 580 é usada pelo backend Vulkan do `sd-cli`; o ComfyUI e o PyTorch foram instalados para CPU. Isso não significa que todo modelo dentro do ComfyUI use a GPU AMD.
- A amostra de 60 s da Masha usa uma animação-base existente e é uma montagem de dublagem. Não representa um vídeo de 60 s gerado pelo Wan local.
- O teste M1 comprova a execução e o tempo de síntese, não que a voz tenha sido aprovada como natural. O usuário avaliou as saídas M1 anteriores como robóticas.
- Para reproduzir o pacote em outro PC, instale drivers Vulkan compatíveis, `sd-cli` compilado com Vulkan, ComfyUI e os três pesos Wan/UMT5/VAE. Edite `stack_portavel.json` para apontar ao diretório local de modelos. O nó exportado lê a variável `PROJETO4_STABLE_DIFFUSION_ROOT`.

## Conteúdo do pacote

- `stack_portavel.json` — modelos, caminhos substituíveis, parâmetros e vozes.
- `workflow_api_wan_v2.json` — fluxo API para o nó exportado.
- `custom_nodes/KitsuneVulkanPortable.py` — versão do nó que lê o diretório `sd-cli` da variável de ambiente, sem o caminho C: fixo do nó original.

Este pacote descreve e exporta o fluxo experimental existente. Ele não instala dependências nem altera o PC de origem.
