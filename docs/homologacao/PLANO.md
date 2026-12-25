# Estúdio IA | Plano de homologação em dois computadores

**Revisão de 25/12/2026** · [Referência congelada](https://github.com/bredbk/plugin-para-ChatGPT/tree/45ba27b2528f8f7b3b81a64ce50c167fedc1e8383aa5b1d57d667bc18a87c382) · develop/estudio-mvp

[Resultados RTX3060](RTX3060/RESULTADOS.md) · [Histórico RX580](RX580/REFERENCIA.md) · [Ambiente e repetição](RTX3060/AMBIENTE.md)

## Decisão de base

A auditoria encontrou seis branches e três PRs integradas. A develop estava 51 commits à frente de main. Pocket, ritmo, animação e a branch das PRs já constam de seu histórico. Manter as seis branches. Antes de eventual promoção, conferir novamente referências remotas e PRs. Havendo novo SHA, abrir uma nova rodada de homologação e conservar esta.

O [MVP](https://github.com/bredbk/plugin-para-ChatGPT/blob/45ba27b/docs/mvp.md) orienta o aceite. O [README](https://github.com/bredbk/plugin-para-ChatGPT/blob/45ba27b/README.md) registra produção a 60 fps e prévias a 30 fps. A [ficha de voz](https://github.com/bredbk/plugin-para-ChatGPT/blob/45ba27b/docs/ficha-piloto-voz.md) orienta medições. A regra antiga de 1.800 quadros para 60 s vale a 30 fps. A 60 fps são 3.600 quadros. A planilha v2 serve para o piloto editorial e não substitui os registros técnicos por máquina.

## Sequência de aceite

| Etapa | Procedimento e evidência | Condição para avançar |
|---|---|---|
| 1 · Identidade | Operador registra máquina, data, SHA, versão do Windows, GPU, driver, RAM livre, energia e espaço. Guardar versões e hashes do roteiro e dos modelos. | Origem conhecida. Pasta nova e dados privados separados. |
| 2 · Dependências | Conferir Python 3.12 x64, pip check, importações, fonte, FFmpeg, escrita e leitura de perfis. Executar o verificador offline e testes com dados temporários. | Nenhuma dependência quebrada, ambos os idiomas reconhecidos, suíte verde. Anexar logs. |
| 3 · Voz | Repetir o ensaio curto descrito abaixo. Em seguida medir também um roteiro com nomes, números, pergunta, emoção, pausas e frase longa. | Três execuções válidas por idioma. Documentar tempo, memória e eventuais falhas de inteligibilidade. RTF acima de 1 indica espera maior que o áudio, sem reprovação automática. |
| 4 · Vídeo | Usar Lua em 1080 × 1920. Prévia sintética 30 fps, Pocket 60 fps com cache de falas vazio e nova saída com cache preenchido. Cronometrar os dois idiomas juntos. | Fichas PT e EN aprovadas, decodificação completa, duração de até 60 s, taxa e contagem corretas. |
| 5 · Inspeção humana | Editor ouve em fones e celular, confere texto, acentos, nomes, pausas, volume e trilha. Verifica legenda, boca, saltos, convites e áreas cobertas pela interface. | Zero palavra cortada ou inventada, leitura confortável e sincronia aceitável. Registrar cena, minuto e decisão por idioma. |
| 6 · Continuidade | Em banco descartável, interromper uma fila, retomar, regravar uma cena e validar invalidação do cache. Restaurar cópia privada com o serviço parado. | Sem duplicata ou perda de versão. Mudanças exigem nova revisão. Conferir resultado nas duas máquinas separadamente. |
| 7 · Piloto editorial | Três histórias distintas, cada uma em PT e EN. Conferir fontes, duplicatas, adaptação e direitos. Medir tempo humano, tempo de máquina, tamanho, custo e retrabalho por episódio. | Seis fichas completas e revisão do proprietário. Separar a comparação editorial habitual/assistida da comparação de hardware. |
| 8 · Serviços externos | Após autorização específica, conferir conta e ID de cada canal, acesso mínimo, rotina diária, métricas e envio privado sem agendamento. | Evidência de canal correto, ausência de envio duplicado e revisão de permissões. Nenhuma ação externa faz parte desta rodada. |
| 9 · Decisão | Comparar resultados em condições equivalentes, listar bloqueios e obter decisão do proprietário por máquina. | Registrar aprovado, aprovado com restrições ou reprovado. Somente depois considerar a promoção da develop. |

## Critérios técnicos e editoriais

- O controle implementado em estudio/producao.py requer aprovação da voz, pausa máxima de 0,8 s, −14 LUFS com tolerância de 1 LU e pico de até −1 dBTP. Conferir diferença entre áudio, vídeo e linha do tempo de no máximo um quadro (33,3 ms a 30 fps ou 16,7 ms a 60 fps). Validar visualmente a legenda, que não é avaliada por esse cálculo.
- Conferir as sílabas iniciais de Rafael, inclusive artigos extras. Os registros anteriores apontam risco de erro que o controle automático não detecta. Revisar licença individual de Rafael e atribuição de Alba antes de distribuição. Não publicar Lua, que é uma ficção de teste.
- Para trocar o narrador de referência, o plano original sugere 80/100 e vantagem de 5 pontos, sujeitos à aprovação do proprietário. Rafael e Alba já foram escolhidos. Não trocar motor automaticamente por causa de velocidade.
- O orçamento de tempo e memória por episódio deve ser acordado depois das medições longas. Para testar estabilidade, repetir três lotes sucessivos e registrar pico, espaço livre e erros. Se houver falha, interromper o lote, guardar log e repetir em diretório novo com o mesmo SHA.

## Protocolo comum e troca de máquina

1. Usar o mesmo roteiro Lua, cinco cenas. Fixar as versões de dependências, os hashes dos modelos e o estado de cache. Anotar outros aplicativos em carga e manter um único trabalho de produção por vez.
2. No ensaio de voz, usar a primeira fala de Lua na língua de destino, velocidade 1,0 e semente solicitada 75. Um processo por combinação. Cronometrar a criação do narrador separadamente. Fazer uma chamada de aquecimento e três chamadas diretas a sintetizar, sem cache de frases. Guardar segundos, amostras/taxa, hash do áudio e pico do processo. Kokoro pode ignorar a semente.
3. RTF = segundos de síntese divididos pelos segundos gerados. Usar a mediana das três razões, excluindo aquecimento, carga e montagem. Na comparação entre máquinas calcular tempo RX dividido por tempo RTX apenas se o ensaio for idêntico. Diferenças de hash entre máquinas exigem inspeção, sem reprovação automática.
4. Para vídeo usar produzir do projeto. Cronometrar a chamada incluindo vozes, animação, codificação, mix e controle. Distinguir cache de frases vazio de sistema operacional frio. Para uma comparação definitiva, repetir cada condição três vezes alternando a ordem dos blocos, com diretório novo para cada par vazio/preenchido.
5. Nomear futuras rodadas como MAQUINA/AAAA-MM-DD_HHMM_SHA. Compartilhar somente o pacote documental, aprovando separadamente a transferência de roteiros, banco e mídia. Não sincronizar ambientes virtuais, tokens, cache ou bancos em uso. Recriar dependências em cada PC. Guardar um único mestre do catálogo e registrar qual máquina fez a última alteração.
6. Para transferência do catálogo, parar o serviço nas duas pontas, fazer backup datado, comparar hashes, restaurar em pasta nova e conferir IDs, versões e fila antes de retomar. Não substituir a última cópia válida até concluir a conferência. Se falhar, voltar ao diretório anterior.

## Referência Linux separada

O [ensaio de 22/12](https://github.com/bredbk/plugin-para-ChatGPT/blob/45ba27b/docs/falhas-graves-mvp.md) usou Linux com quatro núcleos, 37 falas PT e 19 EN. RTF registrado de 1,76 para Rafael, 1,75 para Alba e 0,58 para M1. Memória reportada de 2,7 GB, 3,3 GB e 0,5 GB respectivamente. A amostra e o instrumento diferem das medições locais. Esses valores não pertencem a nenhum dos dois PCs Windows.
