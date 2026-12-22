# Estúdio • GatoDrama e KittyDrama

MVP local para converter um roteiro bilíngue em dois Shorts animados. O motor vetorial roda em CPU e usa o tempo da narração de cada idioma. O painel só escuta em 127.0.0.1. Nenhum comando envia vídeos para o YouTube.

[Plano e critérios](docs/mvp.md) · [Roteiro de exemplo](estudio/exemplos/lua.json) · [Contrato JSON](estudio/episodio.schema.json) · [Instruções para a IA](estudio/pedido.md) · [Avaliação de voz](docs/plano-voz-pocket-tts-24l.md)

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

1. Coloque os modelos na pasta `modelos` da raiz (ou aponte `ESTUDIO_MODELOS`):
   - Português, Supertonic: copie `s3/onnx/` e `s3/voice_styles/M1.json` do PC de origem.
   - Inglês, Kokoro: baixe [kokoro-v1.0.onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx) e [voices-v1.0.bin](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin) para `kokoro/`.
2. Execute `python -m estudio verificar`. Ele mostra o que falta, gera uma fala de teste por idioma e mede o tempo.
3. No painel, clique em **Copiar pedido para o ChatGPT**, cole na conversa e escreva o tema. Cole a resposta inteira em **Importar roteiro** e clique em **Validar e cadastrar**. Escolha **Perfis locais** para produzir.

Sem o Supertonic, dá para testar o português com o Kokoro: `ESTUDIO_MOTOR_PT=kokoro` e `ESTUDIO_VOZ_PT=pm_alex`.

## Criar um episódio

1. Consulte `python -m estudio pedido` e `python -m estudio schema`. Na ausência de MCP, forneça o pedido, o esquema e as fontes ao assistente e cole o JSON no painel. O esquema documenta campos e valores. Execute também o validador Python para referências de atores, duração estimada pela síntese e limites de texto.
2. Use outro ID e outro roteiro para uma história inédita. É possível definir entre uma e 45 cenas, com até cinco atores em cada uma. As posições horizontais de e ate são frações da largura, de 0,15 a 0,85. O primeiro ator guia a câmera seguir. Use | para a segunda linha de legenda. As ações e objetos são animações predefinidas. A interação entre personagens depende do posicionamento no roteiro.
3. Confira o cadastro em `python -m estudio status`. Use `python -m estudio importar arquivo.json` para registrar sem produzir. O bloqueio de duplicatas cobre o ID e o texto PT normalizado. Títulos parecidos ou recontagens ainda exigem conferência. Cada rascunho já contém um roteiro completo.
   - Para corrigir um episódio ainda não aprovado (incluir fontes, por exemplo), use `python -m estudio revisar arquivo.json` com o mesmo ID, ou **Revisar roteiro** no painel. A versão anterior fica em `python -m estudio historico ID`. Use `python -m estudio roteiro ID` para obter o JSON salvo. Se uma atualização recusar um roteiro antigo, o item aparece na fila com o motivo e volta a ser produzido depois da revisão.
   - Para refazer uma fala, use `python -m estudio regravar ID CENA pt` (ou `en`) e depois `python -m estudio produzir ID --modo local`. Pelo ID, a produção usa a versão salva. O Kokoro ignora a semente, então a nova tomada pode sair igual.
4. Verifique nos dois vídeos as reações, falas, fontes, pausas e sobreposições. A aprovação local exige QC técnico, duas fontes de domínios distintos, voz de produção, história real e confirmação humana. Domínios distintos não comprovam independência. O painel revalida o hash do MP4, SRT, ficha e QC ao consultar o estado. Uma nova produção arquiva o lote anterior e reinicia a revisão.
5. Após interrupção use **Retomar fila** ou `python -m estudio retomar`. Se houver erro, corrija o ambiente e clique novamente em produzir. O banco, perfis e cache são privados. Faça backup com o servidor desligado. Para usar outra pasta defina ESTUDIO_DADOS com caminho absoluto.

## Vozes de produção

O modo teste funciona sem modelos. O modo local requer modelos já disponíveis e `python -m pip install -r requirements-voz.txt` para as opções padrão. Use ESTUDIO_MODELOS para apontar para o diretório que contém s3/onnx, s3/voice_styles, kokoro/kokoro-v1.0.onnx e kokoro/voices-v1.0.bin. As referências iniciais são M1 e af_heart. Defina ESTUDIO_VOZ_PT e ESTUDIO_VOZ_EN com nomes válidos para seus respectivos motores. Os perfis Rafael e feminina A precisam ser identificados no PC do proprietário.

Para o adaptador experimental Pocket, use `python -m pip install pocket-tts==4.0.1` em um ambiente compatível. Pré-carregue no cache local os modelos portuguese_24l e/ou english_2026-09_24l e coloque os estados autorizados exportados pelo Pocket em pt.safetensors e/ou en.safetensors dentro de ESTUDIO_MODELOS. O adaptador ativa HF_HUB_OFFLINE e exige um estado por idioma. O ajuste de velocidade usa reamostragem e pode mudar o tom. Confira o resultado pelo protocolo A6 antes de adotar. Para testar só o português com Pocket, defina ESTUDIO_MOTOR_PT=pocket e selecione **Perfis locais**. O seletor **Pocket 24L** usa Pocket nos dois idiomas. Não há fallback automático.

A fonte DejaVu Sans Bold vem no repositório. Para usar outra, configure GATOS_FONTE com o caminho absoluto de uma TTF licenciada. A validação do pacote no Windows, das vozes reais e do desempenho no i7-3770 continua pendente.

## MCP e API

Execute `python -m estudio config-mcp` para obter a configuração pronta, com caminhos absolutos. Em cliente compatível com stdio, use o Python do ambiente virtual com argumentos `-m estudio mcp`, diretório de trabalho na raiz do repositório e o mesmo ESTUDIO_DADOS do painel. O servidor fornece catalogo, validar, rascunho e pauta. Não exponha o painel à internet. A instalação em uma conta ChatGPT e uma ponte remota autenticada estão fora deste piloto.

A documentação da API local fica em [docs](http://127.0.0.1:8765/docs). Para chamadas POST locais use o cabeçalho X-Estudio com valor local. O cabeçalho serve como proteção contra formulários externos, sem autenticação de usuários. Ambiente de uso individual.

## Verificação e compatibilidade

Execute `python -m pytest -q`. Os testes incluem cliente MCP via stdio, arquivos alterados, duplicatas, reinício, API e renderização reduzida em dois idiomas. Use o roteiro da Lua para o teste Full HD. Execute `python -m estudio schema` para regenerar o contrato após mudanças.

O [pacote v1](producao/LEIAME.md) mantém os quatro roteiros anteriores, inclusive Masha. O ZIP antigo não contém o novo painel. Use a raiz desta branch para o MVP. A migração dos roteiros v1, a pesquisa automática, análises do canal, publicação e integração com ComfyUI seguem no [planejamento](docs/mvp.md).
