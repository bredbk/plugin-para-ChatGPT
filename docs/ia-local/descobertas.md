# Modelos abertos e Nano Banana 3: descobertas

Pesquisa de 26/12/2026, corrigida em 28/12/2026. Planos por computador: [RX 580 8 GB](plano-rx580.md) e [RTX 3060 12 GB](plano-rtx3060.md).

**Como ler:** a pesquisa listou cerca de 5 mil modelos do Hugging Face e leu as fichas dos principais. Só os marcados como **medido** foram testados nos PCs do estúdio. Tamanhos vêm dos arquivos publicados; desempenho vem dos autores. Conferir a licença de novo antes de publicar.

## Conclusões
1. Os achados mais úteis são modelos pequenos que apoiam a animação em camadas, e não os de vídeo.
2. Para vídeo 2D, o AniSora 3.2 foi o preferido nos testes do dono na RTX 3060. O AnimeGen é a alternativa a comparar.
3. O Nano Banana 3 pode entrar já pelo Flow, sem custo extra e sem depender da placa.
4. Nos dois casos falta uma função no plugin: usar uma imagem pronta como cenário. Hoje ele desenha tudo.

## Onde cada modelo serve

| Modelo | Função | Licença | RX 580 | RTX 3060 |
|---|---|---|---|---|
| [Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG) ([compacta](https://huggingface.co/Xylolabs/Unlimited-SVG-GGUF)) | Imagem para vetor editável | MIT | Testar | Sim |
| [Z-Anime](https://huggingface.co/SeeSee21/Z-Anime) | Imagem em estilo anime | Apache 2.0 | Testar (Q4) | Sim |
| [Z-Image Turbo](https://huggingface.co/leejet/Z-Image-Turbo-GGUF) | Imagem geral | Apache 2.0 | Testar (Q4) | Sim |
| [FLUX.3 Klein](https://huggingface.co/black-forest-labs/flux-3-image-klein) | Imagem e edição | Própria: comercial até US$ 5 mi de receita por ano, com revisão do conteúdo | Não recomendado | Sim (fp8) |
| [Qwen-Image-Layered](https://huggingface.co/unsloth/Qwen-Image-Layered-GGUF) | Separar imagem em camadas | Apache 2.0 | Não | Lento |
| [FireRed Image Edit 1.1](https://huggingface.co/FireRedTeam/FireRed-Image-Edit-1.1) | Editar imagem | Apache 2.0 | Não | Só compactado (não procurado) |
| [Kromoss](https://huggingface.co/lodestones/Kromoss) | Imagem | Apache 2.0 | Não | Lento: leitor de texto grande |
| [Kandinsky ImageSR 2.0](https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0-Flash-GGUF) | Ampliar imagem | MIT | Não avaliado | Testar |
| [AniSora 3.2](https://huggingface.co/IndexTeam/Index-anisora) ([compacta](https://huggingface.co/youcef079/Index-Anisora-V3.2-GGUF)) | Vídeo 2D a partir de imagem | Apache 2.0 | Não | **Medido: 245 s para 2 s** ([teste](https://github.com/bredbk/plugin-para-ChatGPT/blob/195a20a8bab38c806f264819976ae15a58e41c14cbde615b548d071e316f4d49/docs/homologacao/RTX3060/anime-20261226/README.md)) |
| [AnimeGen I2V](https://huggingface.co/aidealab/AnimeGen-I2V) ([compacta](https://huggingface.co/NullpoLab/AnimeGen-I2V-GGUF)) | Vídeo 2D a partir de imagem | Apache 2.0 | Não | Comparar com o AniSora |
| [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) ([compacta](https://huggingface.co/unsloth/LTX-2.5-GGUF)) | Vídeo com som | Própria: comercial até US$ 10 mi de receita por ano | Não | Testar |
| [Kandinsky 6.0 Lite](https://huggingface.co/kandinskylab/Kandinsky-6.0-Lite-distill-5s-Diffusers) | Vídeo de 5 s com som | MIT | Não | Testar |
| [NAVA](https://huggingface.co/baidu/NAVA) | Vídeo com som | Apache 2.0 | Não | Talvez (6,9 GB, mais 11 GB do leitor de texto) |
| [ToonComposer](https://huggingface.co/TencentARC/ToonComposer) | Quadros intermediários e cor em desenho | MIT | Não | Memória não informada |
| [RIFE e FILM](https://huggingface.co/Comfy-Org/Frame-Interpolation) | Interpolar quadros | Conferir | Sem necessidade | Só para clipes de IA |
| [ZONOS3-Mini](https://huggingface.co/Zyphra/ZONOS3-Mini) | Voz PT e EN, 27 vozes | Apache 2.0 | Testar | Sim |
| [Libra-TTS](https://huggingface.co/Ekam/Libra-TTS) | Voz PT e EN, 8 vozes | Apache 2.0 | Testar | Sim |
| [Audio8 Realistic Air](https://huggingface.co/Edge0/Audio8-TTS-Realistic-Air) | Voz PT e EN, com clonagem | Apache 2.0 | Não avaliado | Testar |
| [ACE-Step 1.5](https://huggingface.co/ACE-Music/Ace-Step1.5) | Música | MIT | Não avaliado | Sim |
| [ACE Music V1 Flash](https://huggingface.co/ACE-Music/ACE-Music-V1-Flash) | Música | Própria: comercial até US$ 500 mil de receita por ano | Rota Vulkan não medida | Testar |
| [MOSS-SoundEffect 2.0](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) | Efeitos sonoros | Apache 2.0 | Provavelmente lento | Testar |

As fichas das vozes não dizem se o português é do Brasil. Clonagem só com autorização de quem é dono da voz.

O [`stable-diffusion.cpp`](https://github.com/leejet/stable-diffusion.cpp) (`sd-cli`), usado no PC antigo da RX 580, declara suporte a Z-Image, FLUX.3 Klein, Wan 2.2, LTX-2.5 e Kandinsky ImageSR, com Vulkan e CUDA. Suporte do programa não significa velocidade aceitável.

**Relatos da comunidade na RTX 3060, não conferidos por nós:** Z-Image em cerca de 36 s por imagem; FLUX.3 Klein em cerca de 52 s; LTX-2.5 em cerca de 3 min para 10 s de vídeo em baixa resolução.

## Não usar nos canais

| Modelo | Motivo |
|---|---|
| MiniMax H3, H3 Image e Vidu S3 | As licenças excluem União Europeia, Reino Unido, Coreia do Sul e EUA, inclusive para exibir os resultados. O KittyDrama mira os EUA. Modelos derivados do H3 pedem o mesmo cuidado |
| Qwen-Image-2.1, Ideogram 4.6, Fibo 2.0, YuE2 e F5-TTS pt-br | Licença não comercial |

## Nano Banana 3

O armazenamento de 5 TB não influencia. O que conta é a assinatura Google AI Pro.

| | Flow ou app Gemini | API oficial |
|---|---|---|
| Custo | Incluído na assinatura, com limite de uso | US$ 0,034 por imagem 1K; US$ 0,05 em 2K |
| Trabalho | O dono gera e baixa | O plugin geraria sozinho |
| Cobrança | Nenhuma extra | Exige cartão e depósito inicial, normalmente de US$ 5 |
| Situação | **Recomendado para começar** | Só se o caminho manual incomodar |

- O AI Pro dá **US$ 10 por mês em créditos de API**, perto de 290 imagens 1K. Vale só para o assinante principal, com conta pessoal @gmail.com. Cada crédito dura 12 meses.
- Os créditos são gastos antes do depósito, mas param de valer se o saldo pago chegar a zero. Quando acabam, a API consome o depósito.
- O modelo gera PNG transparente, separa a imagem em 3 a 6 camadas e aceita até 14 imagens de referência. As imagens levam a marca invisível SynthID.
- O plugin não deve automatizar o Flow nem o app: só APIs oficiais.

**Se a API for aprovada um dia:** teto mensal no Google e no plugin, recarga automática desligada, chave fora do repositório, geração só a pedido do dono e revisão antes do uso.

Fontes: [preços](https://ai.google.dev/gemini-api/docs/pricing), [planos e créditos](https://aistudio.google.com/docs/google-ai-plans) e [geração de imagens](https://ai.google.dev/gemini-api/docs/image-generation).

## Regras para os testes
- Arquivos de modelos não entram no Git.
- Baixar da página oficial ou da versão compactada citada aqui.
- Registrar o resultado no plano do computador usado, inclusive quando falhar.
