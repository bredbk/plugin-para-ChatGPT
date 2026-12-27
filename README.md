# Estúdio • GatoDrama e KittyDrama

MVP local para converter um roteiro bilíngue em dois Shorts animados. O motor vetorial roda em CPU e usa o tempo da narração de cada idioma. O painel só escuta em 127.0.0.1. A geração de prévias não envia vídeos. Os comandos de publicação estão descritos na [integração com o YouTube](docs/integracao-youtube.md).

[Plano e critérios](docs/mvp.md) · [Roteiro de exemplo](estudio/exemplos/lua.json) · [Contrato JSON](estudio/episodio.schema.json) · [Instruções para a IA](estudio/pedido.md) · [Avaliação de voz](docs/plano-voz-pocket-tts-24l.md)

## Produção de episódios com Scarlett

O [guia de produção Scarlett](docs/producao-scarlett.md) mostra como preparar a voz do Rafael 24L, revisar as tomadas, gerar uma prévia em português e montar o painel local com capas e textos de postagem. O [roteiro da Winnie V1.1](estudio/exemplos/winnie-v1.1.json) demonstra a correção de repetições e a leitura de números.

As configurações por computador ficam em documentos próprios. Consulte o [inventário local da RX 580 com i5-11400](docs/homologacao/RX580/2026-12-27-i5-11400/README.md) para conferir o equipamento e os limites do ensaio desta estação.

## Movimento e identidade visual

O modo `teste` gera prévias a **30 fps**. Os modos `local` e `pocket` geram vídeos a **60 fps** nos dois idiomas. Os roteiros v2 existentes continuam válidos. A taxa não muda a voz selecionada.

O motor mantém os cortes na grade de 30 fps e calcula uma pose a cada 1/60 s na produção. Com a mesma fala, um trecho de 2 s tem 60 quadros na prévia e 120 na versão final. A narração e os tempos do SRT são os mesmos. A dissolvência do palco dura 0,2 s. A legenda muda no corte. Ela ocupa até três linhas, com letra grande, e o vídeo não tem barra de progresso. O controle de qualidade compara a taxa do MP4 com a de `timeline.json` e aceita até um quadro de diferença entre as durações.

Para revisar a animação, use o exemplo da Lua. Observe a preocupação na chuva, a alternância das patas na corrida e o preparo, o voo e a aterrissagem no salto. Confira se o rosto arredondado, as cores, a coleira, o selo do canal e a posição das legendas permanecem reconhecíveis. Ajuste os gestos em `estudio/poses.py` e o desenho em `estudio/arte.py`. Execute `python -m pytest -q tests/test_animacao.py` para conferir os dois modos de renderização sem carregar modelos de voz.

## Primeiro teste

No Windows com Python 3.12 x64 e o launcher py, execute `iniciar-estudio.bat` na raiz. O primeiro uso instala dependências em .venv e confere fonte, ffmpeg e vozes. Itens com FALTA nas vozes não impedem o teste sem fala. Abra [o painel](http://127.0.0.1:8765), escolha **Importar roteiro bilíngue → Carregar exemplo → Validar e cadastrar**. Em **Teste sem fala**, clique em **Produzir PT e EN**. Os tons são intencionais. A primeira produção pode levar alguns minutos. Mantenha a janela aberta e use Ctrl+C para encerrar. Para atualizar dependências execute novamente a instalação com pip.

No terminal, a partir da raiz e com um ambiente virtual ativado, use

```sh
python -m pip install -r requirements.txt
python -m estudio validar estudio/exemplos/lua.json
python -m estudio produzir estudio/exemplos/lua.json --modo teste
python -m estudio painel
```

Cada lote fica em `saida/estudio/<lote>/{pt,en}/` com final.mp4, capa.png, voz.wav, timeline.json, legendas.srt, qc.json (voz) e ficha.json (inclui QC final). Para ouvir apenas a trilha, execute no diretório da raiz com os caminhos do lote. Use 1 no lugar de 0 para inglês.

```sh
python producao/mix_sync.py 0 PASTA_PT/final.mp4 PASTA_PT PASTA_PT/instrumental.mp4 --livre --instrumental --trilha PASTA_PT/trilha.json
```

## Preparar a produção com voz

1. O `iniciar-estudio.bat` instala o Pocket TTS 24L e baixa as vozes na primeira vez (cerca de 2 GB, mais o PyTorch). Fora dele: `pip install -r requirements-pocket.txt` e `python -m estudio baixar-vozes`. O download não troca perfis que já existem. Para usar outra pasta, defina `ESTUDIO_MODELOS`.
2. Execute `python -m estudio verificar`. Ele mostra o que falta, gera uma fala de teste por idioma e mede o tempo.
3. No painel, clique em **Copiar pedido para o ChatGPT**, cole na conversa e escreva o tema. Cole a resposta inteira em **Importar roteiro** e clique em **Validar e cadastrar**. Escolha **Perfis locais** para produzir.

## Criar um episódio

1. Consulte `python -m estudio pedido` e `python -m estudio schema`. Na ausência de MCP, forneça o pedido, o esquema e as fontes ao assistente e cole o JSON no painel. O esquema documenta campos e valores. Execute também o validador Python para referências de atores, duração estimada pela síntese e limites de texto.
2. Use outro ID e outro roteiro para uma história inédita. É possível definir entre uma e 45 cenas, com até cinco atores em cada uma. As posições horizontais de e ate são frações da largura, de 0,15 a 0,85. O primeiro ator guia a câmera seguir. Use | para a segunda linha de legenda. As ações e objetos são animações predefinidas. A interação entre personagens depende do posicionamento no roteiro.
3. Confira o cadastro em `python -m estudio status`. Use `python -m estudio importar arquivo.json` para registrar sem produzir. O bloqueio de duplicatas cobre o ID e o texto PT normalizado. Títulos parecidos ou recontagens ainda exigem conferência. Cada rascunho já contém um roteiro completo.
   - Para corrigir um episódio ainda não aprovado (incluir fontes, por exemplo), use `python -m estudio revisar arquivo.json` com o mesmo ID, ou **Revisar roteiro** no painel. A versão anterior fica em `python -m estudio historico ID`. Use `python -m estudio roteiro ID` para obter o JSON salvo. Se uma atualização recusar um roteiro antigo, o item aparece na fila com o motivo e volta a ser produzido depois da revisão.
   - Para refazer uma fala, use `python -m estudio regravar ID CENA pt` (ou `en`) e depois `python -m estudio produzir ID --modo local`. Pelo ID, a produção usa a versão salva. Se usar o Kokoro, ele ignora a semente, então a nova tomada pode sair igual.
4. Verifique nos dois vídeos as reações, falas, fontes, pausas e sobreposições. A aprovação local exige QC técnico, duas fontes de domínios distintos, voz de produção, história real e confirmação humana. Domínios distintos não comprovam independência. O painel revalida o hash do MP4, SRT, ficha e QC ao consultar o estado. Uma nova produção arquiva o lote anterior e reinicia a revisão.
5. Após interrupção use **Retomar fila** ou `python -m estudio retomar`. Se houver erro, corrija o ambiente e clique novamente em produzir. O banco, perfis e cache são privados. Faça backup com o servidor desligado. Para usar outra pasta defina ESTUDIO_DADOS com caminho absoluto.

## Ritmo narrativo

O v2 usa uma abertura única de 0,05 s e pausas entre falas conforme a pontuação e a ação. A meta inicial é 175 palavras por minuto. O painel mostra a medição por idioma. Ative `ajustar_ppm` em cada canal para testar a recalibração. Consulte o [guia de ritmo](docs/ritmo-narrativo.md) e o [exemplo bilíngue](estudio/exemplos/lua-ritmo.json).

## Vozes de produção

O modo teste funciona sem modelos. O modo **Perfis locais** usa o Pocket TTS 24L com as vozes escolhidas pelo dono em 22/12/2026: `rafael` no GatoDrama e `alba` no KittyDrama. A geração é mais lenta que a dos outros motores, em troca de mais qualidade ([comparação](docs/falhas-graves-mvp.md)). Durante a produção ele trabalha sem internet. Para trocar de voz, substitua `pt.safetensors` ou `en.safetensors` em ESTUDIO_MODELOS por outro perfil da mesma variante.

**Antes de publicar:** a Kyutai não documenta a licença da voz `rafael`. Confirme os direitos. A voz `alba` é CC BY 4.0: credite “Alba MacKenna / Kyutai” na descrição.

Supertonic e Kokoro continuam disponíveis, mais rápidos. Use `pip install -r requirements-voz.txt`, `python -m estudio baixar-vozes supertonic kokoro` e defina ESTUDIO_MOTOR_PT e/ou ESTUDIO_MOTOR_EN como `supertonic` ou `kokoro`. ESTUDIO_VOZ_PT e ESTUDIO_VOZ_EN escolhem a voz desses dois motores (por exemplo, M1, F1, pm_alex, af_heart). O seletor **Pocket 24L** ignora essas variáveis e usa Pocket nos dois idiomas. Não há troca automática de motor.

A fonte DejaVu Sans Bold vem no repositório. Para usar outra, configure GATOS_FONTE com o caminho absoluto de uma TTF licenciada. A validação do pacote no Windows e do desempenho no i7-3770 continua pendente.

## Convites para curtir e se inscrever

Cada vídeo mostra uma patinha, na cor do gato da história, em dois momentos:

- **Like:** 2,2 s perto de 65% do episódio, na mesma cena em PT e EN. Aparece na lateral direita, abaixo dos pés dos personagens: um coração acende atrás do botão do Shorts e a patinha toca nele. A escolha automática evita cenas tristes ou com `"musica": "calma"`. Episódios com menos de três cenas não têm esse convite.
- **Inscrição:** 2,4 s depois da última fala, com “Inscreva-se no GatoDrama” ou “Subscribe to KittyDrama”. Esse tempo conta no limite de 60 s.

O padrão é ligado. No roteiro, `"convites": {"curtir": false, "inscrever": false}` desliga e `{"cena": "id"}` escolhe a cena do like. A `ficha.json` registra o que foi usado, para comparar vídeos com e sem convite no YouTube Studio. As posições vieram de um print do app para iPhone (12/2026) e mudam um pouco em outros aparelhos. Decisões, medidas e como avaliar: [documento dos convites](docs/convites-like-inscricao.md).

## Métricas e envio ao YouTube

`python -m estudio youtube conectar|coletar|relatorio pt|en` lê os resultados de cada canal pelas APIs oficiais e gera um relatório para planejar os próximos episódios. O botão **Enviar ao YouTube** do painel envia uma versão aprovada, sempre como privada, com agendamento opcional. O painel também mostra os **Resultados dos canais** e a lista **O que fazer**. Para atualizar tudo todo dia no Windows: `python -m estudio youtube automatizar`. Configuração, limites e próximas fases: [integração com o YouTube](docs/integracao-youtube.md).

## MCP e API

Execute `python -m estudio config-mcp` para obter a configuração pronta, com caminhos absolutos. Em cliente compatível com stdio, use o Python do ambiente virtual com argumentos `-m estudio mcp`, diretório de trabalho na raiz do repositório e o mesmo ESTUDIO_DADOS do painel. O servidor fornece catalogo, validar, rascunho e pauta. Não exponha o painel à internet. A instalação em uma conta ChatGPT e uma ponte remota autenticada estão fora deste piloto.

A documentação da API local fica em [docs](http://127.0.0.1:8765/docs). Para chamadas POST locais use o cabeçalho X-Estudio com valor local. O cabeçalho serve como proteção contra formulários externos, sem autenticação de usuários. Ambiente de uso individual.

## Verificação e compatibilidade

Execute `python -m pytest -q`. Os testes incluem cliente MCP via stdio, arquivos alterados, duplicatas, reinício, API e renderização reduzida em dois idiomas. Use o roteiro da Lua para o teste Full HD. Execute `python -m estudio schema` para regenerar o contrato após mudanças.

O [pacote v1](producao/LEIAME.md) mantém os quatro roteiros anteriores, inclusive Masha. O ZIP antigo não contém o novo painel. Use a raiz desta branch para o MVP. A migração dos roteiros v1, a pesquisa automática, análises do canal, publicação e integração com ComfyUI seguem no [planejamento](docs/mvp.md).
