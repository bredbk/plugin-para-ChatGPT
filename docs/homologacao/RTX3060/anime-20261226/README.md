# Estúdio IA • Anime na RTX 3060 de 12 GiB

25 e 26/12/2026 · Homologação local · referência editorial develop/estudio-mvp em 45ba27b. Estação Windows 11, 32 GiB de RAM, driver 610.88, ComfyUI 0.50.0, Python 3.12 e PyTorch 2.9.1+cu128. A RX 580 tem registros independentes.

**Para esta cena, escolheria o AniSora 3.2 para o piloto.** A gata levanta a pata, acompanha a bola com os olhos e o movimento segue à direita. O 3.1 é útil se o deslocamento tiver de ser mínimo. O 5B permite explorar ideias rapidamente, com revisão da continuidade. [Comparativo em velocidade normal e depois a 1/3](Comparativo.mp4) · [Tabela CSV](resultados.csv).

## Um desenho, quatro animações

A referência [AX6](AX6.png) mostra a pata já sobre a bola. O pedido foi levantar a pata, tocar a bola, deslocá-la um pouco para a direita e segui-la com os olhos. Câmera fixa. Mesma entrada, textos e semente 25122026, 384 × 672, 49 quadros, reprodução a 24 fps (2,04 s). A mesma semente em modelos diferentes não garante ruído idêntico.

| Configuração | Tempo até PNG | VRAM total MiB | RAM total GiB | Máx. °C | Bola detectada | Deslocamento horizontal |
|---|---:|---:|---:|---:|---:|---|
| [AniSora 3.2 Q4_0](A32.mp4) | 245,18 s | 11013 | 31,75 | 74 | 49/49 | 153 → 339 px |
| [AniSora 3.1 FP8](A31.mp4) | 856,75 s | 11175 | 31,65 | 76 | 49/49 | 153,5 → 173 px |
| [Wan 2.2 A14B Q4_K_S](W14.mp4) | 880,85 s | 10949 | 31,74 | 75 | 30/49 | Sai pela direita |
| [Wan 2.2 TI2V 5B FP16](W5.mp4) | 103,82 s | 11410 | 16,29 | 74 | 32/49 | Sai pela esquerda e reaparece à direita |

As tiras mostram os quadros 1, 11, 20, 30, 39 e 49.

### AniSora 3.2
![AniSora 3.2](A32.jpg)

A bola alcança a borda e fica parcialmente cortada no fim. O deslocamento excede o pequeno toque pedido. Foi 3,59 vezes mais rápido que o Wan 14B nas configurações testadas. Foram oito passos, quatro por estágio, CFG 1. [Conversão GGUF da comunidade](https://huggingface.co/youcef079/Index-Anisora-V3.2-GGUF).

### AniSora 3.1
![AniSora 3.1](A31.jpg)

O centro da bola permanece quase imóvel até o quadro 45. Um detalhe marrom junto à pata se desprende e atravessa a parte inferior. A cena preserva o enquadramento. Foram 20 passos, CFG 3,5 e CLIP Vision. Usamos [FP8 escalado da comunidade](https://huggingface.co/shinnpuru/Anisora_comfy_fp8_scaled). A distribuição oficial específica de 12 GB continua sem medição.

### Wan 2.2 A14B
![Wan 14B](W14.jpg)

A bola vai à direita a partir do início. A gata mantém a expressão e acompanha a saída. A partir do quadro 31 a área visível da bola fica abaixo do limiar. Foram 20 passos, dez por estágio, CFG 3,5.

### Wan 2.2 5B
![Wan 5B](W5.jpg)

A trajetória muda de lado após uma ausência nos quadros 22 a 38. O rosto se comprime e o detalhe marrom acompanha a bola. Foram 22 passos e CFG 3,5.

## ToonCrafter • interpolação com dois quadros

![ToonCrafter](ToonOriginal.jpg)

[Clipe](ToonOriginal.mp4) de 16 quadros, 320 × 512, reproduzido a 8 fps (2 s). Entradas [21](AnimeA32Start.png) e [41](AnimeA32End.png) do AniSora 3.2, redimensionadas com corte central. A bola aparece nos 16 quadros e acelera à direita (127,5 → 232,5 px). Os olhos ficam menos definidos no meio. Este teste depende de duas imagens prontas e o tempo exclui sua criação.

Com o encoder original foram **102,33 s**, pico de 11333 MiB, 12,64 GiB de RAM do sistema e 69 °C. DDIM 20 passos, CFG 7, VAE padrão externo sd-vae-ft-mse, [pesos pruned FP16](https://huggingface.co/Kijai/DynamiCrafter_pruned) e [wrapper d312c62](https://github.com/kijai/ComfyUI-DynamiCrafterWrapper/tree/d312c62982f1582b7955444d3a22ac948fb9c603).

A gestão dinâmica deu erro de dimensões no SD2 CLIP em GPU e CPU. Uma cópia experimental com camada final zerada, projeção identidade e saída penúltima passou pelo texto, mas falhou na inicialização da rede. Com --disable-dynamic-vram a cópia funcionou em 114,69 s e o [encoder original](https://huggingface.co/sd2-community/stable-diffusion-2-1) também funcionou, ainda com aviso sobre a última camada e projeção ausentes. Os dois MP4 deram SHA-256 idêntico (29934ab73e9119e5574f308bb707f167d3c8312d84130eded02576ced655f561). Usar o original. Cache e ordem de execução podem explicar a diferença de tempo.

## Animagine XL 3.1 • imagem

[Checkpoint](https://huggingface.co/cagliostrolab/animagine-xl-3.1) em 768 × 1344, DPM++ 2M Karras, 26 passos, CFG 6. Sete imagens em 137,02 s somados. A primeira levou 25,58 s. As seis seguintes levaram 18,24 a 19,15 s, mediana 18,33 s arredondada. Pico observado de 10432 MiB e 74 °C. Foram testadas três variantes de texto com sementes de 550108 a 550114. AX0 cortou a gata, AX1 e AX2 repetiram bolas, AX3 acrescentou outro gato, AX4 deformou patas e AX5 separou a bola da gata. AX6 foi a melhor base, com pequeno artefato marrom visível junto à bola.

## Leitura e reprodução

- Um ensaio por fluxo de vídeo. Desempenho de configurações completas com quantizações e passos distintos. A ordem foi AX0–6, W5, pausa, A32, W14, A31 e ToonCrafter. Parte dos downloads coincidiu com a primeira sessão. O módulo FramePack falhou ao importar, sem participação nesses fluxos.
- Cronômetro do envio à API local até confirmação de gravação dos PNGs. Inclui carregamento conforme cache e consulta periódica. Exclui instalação, abertura do serviço, MP4 e pós-produção. Não houve upscale, RIFE nem áudio. Os MP4 foram decodificados integralmente pelo FFmpeg sem erro.
- Amostragem de aproximadamente um segundo com nvidia-smi e psutil. VRAM e RAM são totais do computador, incluindo outros processos e memória retida. Picos breves podem escapar. Fechar aplicativos pesados e executar um gerador por vez. O ComfyUI alertou sobre desempenho do CUDA anterior à versão 13.
- Os JSON de cada execução contêm o fluxo da API, parâmetros e nomes dos arquivos. Copiar AX6.png e AnimeA32Start.png e AnimeA32End.png para input. Os JSON de métricas contêm séries temporais. Os CSV de trajetória usam o centro da caixa do maior componente vermelho na metade inferior, área acima de 0,2% da imagem, R>100, R>1,9G, R>1,4B e B>1,1G. Coordenadas vazias indicam ausência de detecção. O método pode perder uma bola parcialmente fora do quadro. A última coluna mede a diferença RGB absoluta média para o quadro anterior. Inspeção visual por amostragem, sem avaliação cega.
- Antes de padronizar, repetir com outras sementes e cenas de diálogo, oclusão e câmera em movimento. Medir a taxa de tomadas aproveitáveis e o custo por segundo aprovado.
