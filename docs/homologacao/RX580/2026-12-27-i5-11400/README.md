# Estação local com Radeon RX 580 2048SP

Inventário conferido no próprio computador em 27/12/2026. Código do Estúdio em [79f6388](https://github.com/bredbk/plugin-para-ChatGPT/commit/79f63883d975d7865a7a557da5de0b5553c2c329219b58986fd64b5439cc02af), sobre a base `develop/estudio-mvp` em `45ba27b`. O [guia de produção](../../../producao-scarlett.md) é comum às máquinas.

## Equipamento verificado

| Componente | Leitura local |
|---|---|
| Sistema | Windows 11 Pro x64, versão 10.0.26300 |
| Processador | Intel Core i5-11400 a 2,60 GHz, 6 núcleos e 12 processadores lógicos |
| Memória principal | 16 GiB, dois módulos DDR4 de 8 GiB, velocidade configurada de 2400 MT/s |
| Vídeo | AMD Radeon RX 580 2048SP com 8 GiB dedicados |
| Driver de vídeo | 31.0.21927.6001 |
| Armazenamento | SSD NVMe de 500 GB para o sistema e o projeto, SSD SATA de 128 GB |

A memória de vídeo foi conferida pelo campo de 64 bits `HardwareInformation.qwMemorySize` do adaptador, que informou 8.589.934.592 bytes. O campo `AdapterRAM` devolveu um valor próximo de 4 GiB nesta instalação.

O [inventário anterior](../../../relatorios/projeto4-rx580/README_Arquitetura_Projeto4.md) descreve um i7-3770 e Windows 10. Mantemos esse registro histórico separado. As medições da RTX 3060 e os ensaios antigos com Vulkan e Wan também pertencem aos seus ambientes de origem.

## Ambiente que gerou os episódios

| Item | Configuração observada |
|---|---|
| Python | 3.12.16 x64 |
| Narração PT | Pocket TTS 4.0.1, `portuguese_24l`, perfil Rafael local |
| Inferência | PyTorch 2.16.0+cpu, dois threads no adaptador Pocket |
| Desenho | skia-python 144.1 em CPU, até quatro processos por padrão nesta máquina |
| Vídeo e áudio | PyAV 19.1.0, libx264, imageio-ffmpeg 0.8.2, AAC |
| Bibliotecas | NumPy 2.5.5, SciPy 1.18.1, Pydantic 2.14.4 |

A RX 580 está instalada. Este fluxo usa CPU para voz, desenho e codificação. A presença da placa não implica aceleração do Pocket nem uso de um codificador AMD. As versões acima identificam a instalação observada. Para instalar em outro computador, use os arquivos de requisitos do repositório.

## O que foi verificado nesta estação

- A instalação de produção usa `Estudio.cmd`, com o projeto de trabalho em `motor/`, o ambiente virtual em `tts/` e o acervo em `saidas/`. No checkout do GitHub, o pacote `estudio/` fica na raiz e os comandos começam por `python -m estudio`.
- A prévia original da Winnie V1.1 tem 16 cenas, 2.350 quadros, 1080 × 1920 a 60 fps e 39,17 s. A maior pausa medida foi de 0,692 s. A mixagem ficou em −21,56 LUFS com pico de −1,70 dBTP. São dados desse episódio.
- O ensaio de integração usou os modelos e o cache locais, um processo de desenho e resolução reduzida de 216 × 384. A decodificação percorreu os 2.350 quadros. A voz WAV, as legendas SRT e a capa vetorial de 2160 × 3840 foram comparadas byte a byte com os respectivos arquivos locais e coincidiram.
- O ensaio verifica a reprodução com cache. Não mede o tempo de inferência sem cache, o desempenho da GPU ou a renderização 4K. A instalação Python passou em `python -m pip check`.

Os arquivos de configuração da máquina, perfis e pesos do modelo, tokens, registros privados, cache, vídeos, áudios e dados do painel permanecem locais. Para repetir a verificação em outra estação, registre a CPU, a RAM, o adaptador, o driver, a versão do código, o roteiro, a resolução e o estado do cache em uma pasta própria.
