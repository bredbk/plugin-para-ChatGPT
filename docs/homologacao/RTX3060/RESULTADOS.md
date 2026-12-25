# RTX3060 | Diagnóstico e resultados de homologação

**25/12/2026 · develop/estudio-mvp · 45ba27b**  
[Plano comum](../PLANO.md) · [Reprodução em PowerShell](AMBIENTE.md) · [Referência RX580](../RX580/REFERENCIA.md)

## Capacidade e escopo

Esta máquina concluiu o ensaio bilíngue de cinco cenas do episódio Lua. O aceite vale para o exemplo, nas condições descritas. Revisão editorial, piloto de seis vídeos distintos, retomada entre computadores, publicação e estabilidade sustentada continuam em aberto.

- Intel identificado como CPU 0000 a 3,30 GHz, 10 núcleos e 20 processadores lógicos, AVX2. Gigabyte B460M AORUS ELITE, BIOS F8a, 4 × 8 GiB DDR4. O modelo comercial do processador é incerto.
- RTX 3060 com 12 GiB, driver 610.88. Windows 11 Pro Insider Preview build 26320. NVMe XPG SPECTRIX S20G de 1 TB, aproximadamente 355 GB livres na coleta. [Inventário](evidencias/maquina.json).
- Python 3.12.13, PyTorch 2.16.0+cpu, Pocket TTS 4.0.1, tokenizers 0.23.3, PyAV 19.1.0, Skia 144.1, FFmpeg 9.0.2. Pocket usa dois threads após a carga e o renderizador usa libx264 com quatro threads. RTX3060 identifica o computador. Só o teste isolado NVENC mede codificação por GPU.
- [Suíte](evidencias/pytest.log) com 176 testes aprovados em 95,46 s. [Dependências](evidencias/pip-check.txt) consistentes. [Verificador local](evidencias/verificacao.log). Acesso de rede usado na instalação e obtenção de modelos. Ensaios Pocket com HF_HUB_OFFLINE ativo.

## Voz em CPU

Primeira frase de Lua, velocidade 1,0 e semente solicitada 75. Cada linha inclui uma carga e um aquecimento excluídos da mediana. Pico do processo em MiB. As quatro chamadas de cada combinação produziram o mesmo hash de áudio dentro do respectivo processo.

| Motor e voz | Carga (s) | Áudio (s) | Três sínteses (s) | Mediana (s) | RTF mediano | Pico (MiB) |
|---|---:|---:|---|---:|---:|---:|
| [Pocket PT Rafael](evidencias/voz-pocket-pt.jsonl) | 12,921 | 2,560 | 2,350 / 2,380 / 2,452 | 2,380 | 0,930 | 2.295,1 |
| [Pocket EN Alba](evidencias/voz-pocket-en.jsonl) | 13,200 | 2,480 | 2,055 / 2,064 / 2,023 | 2,055 | 0,829 | 2.898,2 |
| [Supertonic PT M1](evidencias/voz-supertonic-pt.jsonl) | 0,865 | 2,685 | 0,588 / 0,614 / 0,573 | 0,588 | 0,219 | 485,4 |
| [Kokoro EN af_heart](evidencias/voz-kokoro-en.jsonl) | 1,176 | 1,643 | 0,477 / 0,530 / 0,507 | 0,507 | 0,308 | 491,2 |

RTF menor que 1 significa que a síntese, com modelo carregado, levou menos tempo do que a fala gerada. A carga inicial do Pocket foi mais longa que qualquer frase medida. Amostras curtas não demonstram desempenho sustentado nem superioridade editorial. Houve downloads auxiliares durante parte da sessão e leitura de arquivos para conferência dos pesos. A carga do sistema não foi controlada em laboratório.

## Produção local com o fluxo original

Tempos de parede para o par PT + EN, um processo por condição, sem publicação. Cada lote inclui voz, animação, codificação, mixagem e controle. São medições únicas. A prévia usa tons e outra duração, por isso sua diferença para 60 fps não isola o custo da taxa de quadros.

| Lote | Tempo do par | PT | EN | Controle |
|---|---:|---:|---:|---|
| [Prévia 30 fps](evidencias/previa30.log) | 69,137 s | 13,20 s · 396 quadros | 12,53 s · 376 quadros | aprovado |
| [Pocket 60 fps sem falas em cache](evidencias/completo60.log) | 159,793 s | 11,67 s · 700 quadros | 12,57 s · 754 quadros | aprovado |
| [Pocket 60 fps com cache](evidencias/cache60.log) | 138,504 s | 11,67 s · 700 quadros | 12,57 s · 754 quadros | aprovado |

Diferença observada de 21,289 s ou 13,3%. O cache conserva 6 entradas PT e 5 EN, sem mudança de tamanho ou data durante a repetição. Os WAV e MP4 coincidem bit a bit entre as duas rodadas Pocket em cada idioma. Os seis vídeos foram decodificados integralmente com PyAV, em 1080 × 1920, H.264 e AAC. [Metadados, hashes e controle](evidencias/validacao.json).

| Pocket | LUFS | Pico dBTP | Pausa máxima | Palavras/min | Observação |
|---|---:|---:|---:|---:|---|
| Rafael | −14,08 | −1,86 | 0,65 s | 226,6 | Cena pista, entre 3,906 e 5,450 s, aceita na segunda tentativa |
| Alba | −14,11 | −1,88 | 0,65 s | 188,9 | Sem nova tentativa |

O ritmo ultrapassou a meta de 175 nos dois idiomas. A velocidade foi 1,06 e a recalibração automática estava desligada. A meta é informativa nessa configuração. Ouvir sobretudo a terceira cena PT e verificar clareza dos finais de frase. A capa PT mostra legenda e selo de ficção legíveis. A conferência visual em celular e a escuta humana integral permanecem pendentes.

O verificador do projeto, em frases diferentes, registrou 2,3 s para 2,0 s de fala PT e 3,5 s para 3,3 s EN. A diferença reforça que o RTF varia por frase e estado do processo. Não prometer síntese em tempo real.

## Codificação isolada da GPU

[Resultados brutos](evidencias/encoder.jsonl) · Três processos FFmpeg por codificador. Fonte sintética testsrc2 a 1080 × 1920, 60 fps, 600 quadros, yuv420p, sem áudio, saída nula. Medição de parede inclui criação de quadros e inicialização. Valores de qualidade não são equivalentes entre implementações.

| Codificador | Configuração | Tempos em segundos | FPS mediano |
|---|---|---|---:|
| RTX 3060 NVENC H.264 | p4, CQ 18, bitrate 0 | 2,2141 / 1,7454 / 1,7495 | 342,96 |
| CPU libx264 | veryfast, CRF 18, 4 threads | 4,3377 / 4,3338 / 4,3205 | 138,45 |

O NVENC processou aproximadamente 2,48 vezes a taxa do libx264 neste teste. O resultado não prevê o ganho do episódio inteiro, que também exige desenho, síntese e mixagem. Manter a referência atual. Numa avaliação futura, comparar tamanho, qualidade e tempo total em material idêntico antes de propor uma mudança.

## Conclusão

Apto para piloto local supervisionado. Priorizar escuta, revisão das condições de uso das vozes e medições de episódios mais longos. O [inventário dos 93 arquivos](evidencias/integridade.json) encontrou apenas arquivos iguais ou com diferenças de fim de linha do checkout Windows. A [nota do ambiente](AMBIENTE.md) explica os dois BAT relatados pelo Git. Sem alterações no produto, merge, envio ou publicação.

