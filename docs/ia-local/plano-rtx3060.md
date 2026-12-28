# Plano do outro PC: RTX 3060 12 GB

Registrado em 26/12/2026. Lista completa, licenças e fontes: [descobertas](descobertas.md). Para o PC atual: [plano da RX 580](plano-rx580.md).

**Hardware conferido:** Windows 11 Pro, 32 GB de RAM DDR4, RTX 3060 12 GB, placa-mãe Gigabyte B460M AORUS ELITE e processador Intel de 10 núcleos com AVX2. O dono informou ser um i9-10900 ES (QTB1); o Windows mostra só "CPU 0000".

**Resumo:** este PC já produz o episódio nos dois idiomas e já gerou clipes em anime. A animação programática continua sendo a base; a IA entra onde melhorar o resultado.

## O que já foi medido
Testes do dono em 25 e 26/12/2026. Um ensaio por modelo, então os números são uma referência inicial.

**Produção** ([relatório](https://github.com/bredbk/plugin-para-ChatGPT/blob/195a20a8bab38c806f264819976ae15a58e41c14cbde615b548d071e316f4d49/docs/homologacao/RTX3060/RESULTADOS.md)): o exemplo da Lua, em PT e EN a 60 fps, levou 160 s e passou no controle de qualidade.

**Vídeo em anime** ([relatório](https://github.com/bredbk/plugin-para-ChatGPT/blob/195a20a8bab38c806f264819976ae15a58e41c14cbde615b548d071e316f4d49/docs/homologacao/RTX3060/anime-20261226/README.md)): mesma imagem e mesmo pedido, clipe de 2 s em 384 × 672, sem som.

| Modelo | Tempo | Pico de vídeo | Pico de RAM | Resultado |
|---|---|---|---|---|
| **AniSora 3.2 Q4** | 245 s | 11,0 GB | 31,8 GB | **Preferido no teste.** A bola andou mais que o pedido |
| Wan 2.2 5B | 104 s | 11,4 GB | 16,3 GB | Rápido para rascunho; a bola troca de lado e o rosto se comprime |
| AniSora 3.1 FP8 | 857 s | 11,2 GB | 31,7 GB | Movimento mínimo; um detalhe se solta |
| Wan 2.2 14B Q4 | 881 s | 10,9 GB | 31,7 GB | A bola sai do quadro |
| ToonCrafter | 102 s | 11,3 GB | 12,6 GB | Liga dois desenhos prontos; olhos menos definidos no meio |

**Imagem:** o Animagine XL 3.1 levou cerca de 18 s por imagem em 768 × 1344. Uma de sete ficou boa como base.

**O que isso ensina:**
- Os modelos de 14B usam quase toda a RAM. Fechar tudo e rodar um gerador por vez.
- Um clipe de 2 s custa cerca de 4 min no melhor caso. Vale para cenas de destaque, não para o episódio inteiro.
- Falta medir quantas tomadas saem aproveitáveis.

## O que usar

| Etapa | Escolha | Tamanho | Observação |
|---|---|---|---|
| Vídeo principal | Animação programática do plugin | – | Continua como base |
| **Vídeo 2D por IA** | **AniSora 3.2** Q4 | Pico de 11,0 GB de vídeo | Medido e preferido. Anima uma imagem, sem som |
| Alternativa de vídeo 2D | AnimeGen I2V Q4 | 2 arquivos de 9,7 GB, usados um por vez | A comparar com o AniSora. O autor recomenda RTX 4090 |
| Vídeo com som | LTX-2.5 Q4 | 13,6 GB | Usa também a RAM. Há relatos de falhas em 2D |
| Vídeo leve com som | Kandinsky 6.0 Lite | 6,4 GB, mais 16,7 GB do leitor de texto | Clipes de 5 s |
| Imagem em estilo anime | Animagine XL 3.1 ou Z-Anime | Z-Anime: 10,5 GB (tudo em um) ou 6 GB (fp8) | O Animagine já funciona; comparar com o Z-Anime |
| Imagem geral e edição | FLUX.3 Klein fp8 | 6,3 GB, mais 8,9 GB do leitor de texto | Uso comercial com condições |
| Separar em camadas | Qwen-Image-Layered Q4 | 12,8 GB | Usa também a RAM; será lento |
| Quadros intermediários | ToonComposer | Memória não informada | Verificar antes de instalar |
| Mais fluidez | RIFE ou FILM | Menos de 0,1 GB | Só para clipes de IA; a animação já sai em 60 fps |
| Ampliar imagem | Kandinsky ImageSR 2.0 Flash Q8 | 2,2 GB | Capas e cenários |
| Música | ACE-Step 1.5 | Menos de 4 GB de vídeo | A ficha permite uso comercial |
| Efeitos sonoros | MOSS-SoundEffect 2.0 | 11,2 GB no total | Animais, ambiente e ações, até 30 s |
| Voz | Pocket TTS 24L | – | Mantém a escolha do dono |

Para os modelos ainda não medidos, "cabe" é uma estimativa pelo tamanho dos arquivos.

## Ordem dos testes
1. **AniSora 3.2, de novo.** Outras sementes e uma cena com o gato do canal. *Aceite:* pelo menos metade das tomadas aproveitáveis, sem mudar a forma nem a cor do gato.
2. **AnimeGen.** A mesma imagem AX6, o mesmo pedido e a mesma resolução do teste anterior. *Aceite:* só substitui o AniSora se o movimento for melhor.
3. **Z-Anime.** Um cenário vertical, comparado com o Animagine. *Aceite:* sem erro de memória, com tempo anotado.
4. **ACE-Step e MOSS-SoundEffect.** Uma trilha e três sons de gato. *Aceite:* não encobrem a narração.
5. **LTX-2.5.** Só se fizer falta um clipe com som.
6. **Qwen-Image-Layered.** Só se o Unlimited-SVG não resolver a separação do cenário.

Anotar em cada teste: versão do arquivo, resolução, duração, tempo de geração e pico de memória.

## Grandes demais também para este PC
Lance (pede 40 GB de vídeo), Ming-Image 0.2 (validado com 80 GB), Fish Drama 3 (41 GB de arquivos) e SANA-Video 2.5 (34 GB, sem versão compacta encontrada).
