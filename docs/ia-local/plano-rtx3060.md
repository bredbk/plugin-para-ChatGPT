# Plano do outro PC: RTX 3060 12 GB

Registrado em 26/12/2026. Lista completa, licenças e fontes: [descobertas](descobertas.md). Para o PC atual: [plano da RX 580](plano-rx580.md).

**Hardware informado:** Core i9-10900 ES (QTB1), 32 GB de RAM DDR4 e RTX 3060 12 GB. O dono ainda não disse se já tem este PC.

**Resumo:** este PC abre a porta para vídeo por IA, edição de imagem e música local. A animação programática continua sendo a base; a IA entra onde melhorar o resultado.

## O que muda em relação à RX 580
- **CUDA:** a maioria dos modelos foi feita para placas NVIDIA.
- **12 GB de vídeo e 32 GB de RAM:** cabem modelos compactados (Q4 ou int8). Os que passam de 12 GB usam a RAM e ficam mais lentos.
- **Processador de engenharia (ES):** antes de comprar ou montar, confirmar que a placa-mãe e a BIOS aceitam o QTB1.

## O que usar

| Etapa | Escolha | Tamanho | Observação |
|---|---|---|---|
| Vídeo principal | Animação programática do plugin | – | Continua como base |
| **Vídeo 2D por IA** | **AnimeGen I2V** Q4 | 2 arquivos de 9,7 GB, usados um por vez | Anima uma imagem, sem som. O autor recomenda RTX 4090 |
| Vídeo com som | LTX-2.5 Q4 | 13,6 GB | Usa também a RAM. Há relatos de falhas em 2D |
| Vídeo leve com som | Kandinsky 6.0 Lite | 6,4 GB, mais 16,7 GB do leitor de texto | Clipes de 5 s |
| Imagem em estilo anime | Z-Anime | 10,5 GB (tudo em um) ou 6 GB (fp8) | Primeira opção de cenário |
| Imagem geral e edição | FLUX.3 Klein fp8 | 6,3 GB, mais 8,9 GB do leitor de texto | Uso comercial com condições |
| Separar em camadas | Qwen-Image-Layered Q4 | 12,8 GB | Usa também a RAM; será lento |
| Quadros intermediários | ToonComposer | Memória não informada | Verificar antes de instalar |
| Mais fluidez | RIFE ou FILM | Menos de 0,1 GB | Só para clipes de IA; a animação já sai em 60 fps |
| Ampliar imagem | Kandinsky ImageSR 2.0 Flash Q8 | 2,2 GB | Capas e cenários |
| Música | ACE-Step 1.5 | Menos de 4 GB de vídeo | A ficha permite uso comercial |
| Efeitos sonoros | MOSS-SoundEffect 2.0 | 11,2 GB no total | Animais, ambiente e ações, até 30 s |
| Voz | Pocket TTS 24L | – | Mantém a escolha do dono |

"Cabe" é uma estimativa pelo tamanho dos arquivos. Não achamos medições destes modelos novos na RTX 3060, exceto as anotadas nas [descobertas](descobertas.md).

## Ordem dos testes
1. **Base.** Instalar o plugin e produzir um episódio igual ao do PC atual. *Aceite:* aprovado no controle de qualidade nos dois idiomas.
2. **Z-Anime.** Um cenário vertical. *Aceite:* sem erro de memória, com tempo anotado.
3. **AnimeGen.** Um clipe curto a partir desse cenário com o gato. *Aceite:* o personagem não muda de forma nem de cor.
4. **LTX-2.5.** A mesma cena, para comparar com o AnimeGen.
5. **ACE-Step e MOSS-SoundEffect.** Uma trilha e três sons de gato. *Aceite:* não encobrem a narração.
6. **Qwen-Image-Layered.** Só se o Unlimited-SVG não resolver a separação do cenário.

Anotar em cada teste: versão do arquivo, resolução, duração, tempo de geração e pico de memória.

## Grandes demais também para este PC
Lance (pede 40 GB de vídeo), Ming-Image 0.2 (validado com 80 GB), Fish Drama 3 (41 GB de arquivos) e SANA-Video 2.5 (34 GB, sem versão compacta encontrada).
