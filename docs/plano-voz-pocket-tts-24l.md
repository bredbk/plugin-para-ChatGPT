# A6 · Escolha da voz do GatoDrama e do KittyDrama

**Decisão (22/12/2026):** o dono ouviu as amostras e escolheu o Pocket TTS 24L, com `rafael` no GatoDrama e `alba` no KittyDrama. Medições em [Teste do Supertonic e do Pocket](falhas-graves-mvp.md). Falta medir no PC do estúdio e confirmar a licença da voz `rafael`. O texto abaixo é o plano original.

**Situação — planejamento.** Base técnica `7b905c0`, pacote de produção v1. Nenhum motor foi instalado ou substituído nesta etapa. O Pocket TTS 24L é o primeiro candidato para português porque o dono aprovou as vozes em outro projeto. Ainda faltam a configuração exata e uma comparação no equipamento do estúdio.

[Plano consolidado](plano-consolidado.md) · [Ficha de avaliação](ficha-piloto-voz.md) · [Roteiro de Masha](../estudio/exemplos/masha.json)

## Duas decisões distintas

1. **Vale integrar?** Antes de desenvolver, comparar amostras externas e medir desempenho no PC. Se a vantagem não aparecer, encerrar o estudo sem alterar o pacote.
2. **Vale tornar padrão?** Só depois de integrar em outra etapa, repetir a avaliação no fluxo completo. O proprietário decide por idioma e formato. Manter o M1 para reproduzir episódios anteriores, Kokoro como referência em inglês e o motor sintético para os testes.

O piloto local não requer OAuth, publicação no YouTube nem contratação de serviço. Não inclui animação nova, mudança de GPU, tradução automatizada ou substituição do editor.

## 1. Evidências e dúvidas a resolver

| O que sabemos | O que ainda falta | Consequência |
|---|---|---|
| O proprietário gostou das vozes em outro projeto. | Identificar implementação, versão, modelo, voz, idioma, configuração e equipamento. | Se o teste usou uma adaptação de terceiros, avaliar essa distribuição separadamente da Kyutai. |
| O projeto oficial lista `portuguese` e `portuguese_24l`. As variantes maiores priorizam qualidade e podem ser mais lentas. | Verificar sotaque brasileiro, naturalidade e latência em fala real. | Não extrapolar os resultados para inglês ou assumir que a voz padrão é brasileira. |
| O PC de referência usa Windows 10 x64 e i7-3770, sem AVX2. A documentação descreve executáveis x86-64-v2 para CPUs antigas. | Conferir se a versão escolhida distribui binário Windows v2 com o modelo necessário. Medir memória, tempo e suporte offline. | Começar com v2 em precisão padrão. Se não funcionar, testar o ambiente reproduzível do outro projeto ou manter M1. |
| O módulo de voz tem 12 testes de referência aprovados em avaliação anterior com motor sintético. | Executar com fala real e ouvir resultados no PC. | Esses testes cobrem o fluxo, não a qualidade perceptiva nem a compatibilidade do 24L. |
| O kit v1 já sincroniza as cenas e converte a taxa de amostragem na mixagem. | Conferir o movimento da boca no render, limites de pausa, legendas e mixagem final. | Não condicionar o estudo de voz a uma reescrita do renderizador. |

### Direitos e biblioteca privada de vozes

Antes de reutilizar o teste, separar quatro permissões. Registrar a licença do programa, dos pesos, da voz ou gravação de referência e do uso comercial do áudio gerado. Verificar redistribuição antes de pensar em incluir arquivos no ZIP. Para voz de pessoa real, exigir autorização documentada que cubra síntese, idiomas, canais, duração e finalidade. Na dúvida, usar uma voz aprovada ou suspender a candidatura.

Manter um catálogo privado com identificador estável, versão, idioma, papel, referência autorizada, evidência, validade e restrições. Guardar gravações, perfis de voz e autorizações fora do Git. Em caso de revogação, bloquear novas gerações e revisar cache, cópias e episódios afetados. Registrar a decisão de divulgação de IA por episódio em P05. Conferir a regra vigente no Studio.

## 2. Protocolo de comparação antes da integração

| Opção PT-BR | Papel no piloto | Condição |
|---|---|---|
| Supertonic 3 M1 | Referência vigente | Preservar a configuração do JSON, inclusive velocidade 1,04, semente 75 e oito passos. |
| Kokoro PT-BR | Alternativa local | Validar pesos, voz brasileira e suporte ao idioma. Não usar a mistura inglesa como referência PT. |
| Pocket TTS português | Referência de custo dentro da família | Mesma voz do 24L se autorizada e compatível. |
| Pocket TTS português 24L | Candidato prioritário | Reproduzir primeiro a configuração aprovada pelo dono e registrar qualquer diferença. |
| Voz própria | Referência humana opcional | Gravação autorizada, sem presumir permissão para clonagem. |

Se as vozes diferirem, a conclusão vale para o conjunto de modelo e voz. Para isolar o efeito das 24 camadas, repetir com o mesmo perfil compatível nas duas variantes. Em inglês, comparar Kokoro e Pocket TTS inglês após A3 e P36. Usar outro formulário e outra linha do tempo.

### Sequência de escuta

1. Congelar a versão do roteiro. Usar as mesmas palavras e o mesmo dicionário. A barra vertical quebra a legenda e não deve ser falada. Manter a pronúncia de Obninsk e a expansão de números.
2. Ouvir primeiro **c01** para o gancho, **c04** para Obninsk, **c06** para a data e **c18** para o desfecho. Se houver omissões ou erros recorrentes, corrigir a configuração antes do teste completo.
3. Produzir as 18 falas de cada opção viável, sem trilha e sem corte. Igualar o volume de escuta. Sortear códigos cegos, guardar a chave à parte e avaliar duas vezes em ordem diferente. Registrar os defeitos por cena antes de revelar a identidade.
4. Medir uma execução fria, três com o modelo carregado e cache de falas vazio, depois uma com cache preenchido. Cronometrar carga, síntese e trabalho do operador separadamente. Usar a mediana das três execuções para a comparação. Registrar a memória de pico.
5. Selecionar os finalistas. Após integração futura, conferir o vídeo mixado e uma compilação de quatro histórias em A5. Uma voz pode ser aprovada para narração longa e recusada para Shorts.

### Critérios de decisão propostos

- Antes de ouvir, fixar na ficha o limite de tempo do dono, tempo de máquina e memória. Registrar quanto retrabalho é tolerável. Não ajustar os limites para favorecer uma voz depois do teste.
- Para investir no adaptador, exigir direitos adequados, execução local, nenhum trecho inteligível omitido e ganho mínimo sugerido de **0,5 ponto em naturalidade** sobre M1, na escala de 1 a 5. Se o teste ficar incompleto, registrar “inconclusivo”.
- Para virar padrão, exigir **80/100** e **5 pontos de vantagem** sobre a referência na ficha completa. Se padrão e 24L ficarem a menos de cinco pontos entre si, preferir o mais rápido entre os elegíveis. São limiares de planejamento sujeitos à aprovação prévia do dono.
- Para Shorts, manter o teto editorial de 60 s a 30 fps, até 1.800 quadros. Sem cortes, texto divergente, falas sobrepostas ou pausas internas acima de 0,8 s sem revisão. Atraso entre legenda e cena de no máximo um quadro. Rejeitar defeitos auditivos mesmo com boa nota.
- Confirmar o resultado nas três histórias do piloto A antes de generalizar para o canal. Sem vencedor, conservar a referência. Nenhuma seleção automática durante um episódio.

## 3. Especificação para uma etapa futura

| Componente atual | Mudança proposta | Verificação decisiva |
|---|---|---|
| [motores.py](../estudio/voz/motores.py) | Acrescentar opção explícita Pocket na fábrica. Preservar o contrato de texto, velocidade e semente com retorno mono float32 e taxa real de amostragem. | Erro claro em motor, versão, voz ou idioma incompatível. Não substituir silenciosamente por outro narrador. |
| [CLI](../estudio/voz/__main__.py) e [roteiro](../estudio/exemplos/masha.json) | Preservar episódios antigos. Definir por idioma o motor, perfil, revisão, execução e política de ritmo. Separar nomes internos de caminhos locais. | Selecionar só o motor pela CLI não pode reaproveitar por engano o perfil M1 nem os parâmetros exclusivos do Supertonic. |
| [timeline.py](../estudio/voz/timeline.py) | Identificar capacidades reais de velocidade e semente. Manter o carregamento do modelo entre frases se o ambiente permitir. | Se velocidade não for suportada, parar a escalada automática até 1,12×. Não gerar repetidamente o mesmo áudio. |
| [audio.py](../estudio/voz/audio.py) | Rever pausas expressivas e ritmo por idioma. Preservar detecção de silêncio, saturação e estalos. | Comparar alertas com escuta humana. Registrar falsos positivos, sem desligar o controle de qualidade. |
| [Render](../producao/gatos_sync.py) e [mixagem](../producao/mix_sync.py) | Usar duração real por cena, SRT e envelope de boca. Conservar a conversão final para 48 kHz e alvo de −14 LUFS. | Checar primeiro e último quadro, cortes de sílaba, deriva, volume e movimento labial. Separar defeito de A4 de problema do sintetizador. |
| [Instalador](../producao/instalar.bat) e [pacote](../producao/empacotar.py) | Separar a verificação de pesos por motor. Fixar versão, origem e SHA-256. Preparar arquivos autorizados para operação offline. | Instalação Pocket sem pasta s3 e instalação M1 sem Pocket. Testar reinício desconectado. Preservar o ZIP v1. |

### Ritmo, repetição e cache

A implementação atual deriva a semente da posição da cena. Inserir uma cena pode mudar as seguintes. Preservar o cálculo antigo em episódios existentes. Avaliar uma versão nova baseada em ID estável da cena, perfil e tentativa. Se a execução não aceitar semente, limitar novas tentativas idênticas e guardar a tomada aprovada. Não prometer igualdade entre Python e Rust.

Na chave do cache, preservar texto falado, velocidade efetiva e semente. Incluir idioma, versão do motor, variante de execução, assinatura dos pesos, perfil de voz e parâmetros que alterem a fala. Separar a fala bruta dos ajustes de montagem. Trocar apenas a pausa deve recalcular a montagem sem ressintetizar. Alterar o perfil deve invalidar as falas associadas. Nunca compartilhar o cache de teste com uma produção aprovada.

Quando o episódio ultrapassar o limite, identificar as frases mais longas e propor edição humana. Se o motor suportar velocidade, testar seu efeito real. Caso contrário, considerar ajuste moderado de tempo com preservação de tom somente após prova auditiva. Recalcular duração, legendas e envelope. Não cortar o fim das falas.

### Extensão posterior para personagens

Após aprovar um narrador, estudar um perfil por personagem e uma lista ordenada de falas por cena. Cada fala precisa de locutor, texto por idioma, pausa e alvo visual da boca. Manter compatibilidade com o texto único. Primeiro piloto com dois personagens, sem sobreposição. Revisar a transição de timbre, volume e identidade em cenas consecutivas antes de ampliar o elenco.

## 4. Roadmap condicionado à aprovação futura

| Etapa | Trabalho e responsável | Evidência de saída | Esforço |
|---|---|---|---|
| A6.1 | Dono recupera o teste e revisa direitos | Ficha de versões e perfis elegíveis | 1 dia |
| A6.2 | Técnico mede o PC e dono compara as vozes | Amostras cegas, 18 falas, custos e decisão de integrar | 1 dia |
| A6.3 | Técnico cria o adaptador e a configuração | Contrato, falhas explícitas, testes antigos e novos | 1–2 dias |
| A6.4 | Técnico valida ritmo, cache, tentativas e áudio | Evidências de reuso, duração e controle de qualidade | 1–2 dias |
| A6.5 | Dono avalia o Masha montado | Ficha final e decisão por formato | 1 dia |
| A6.6 | Dono e técnico registram perfis elegíveis | Catálogo privado e política de recuperação | 1 dia |
| A6.7 | Técnico prepara pacote candidato separado | Instalação offline e retorno ao v1 ensaiados | 1 dia |

**Estimativa inicial de 7–9 dias de esforço** para PT-BR se todas as etapas forem autorizadas. Reestimar após A6.2. Espera por licenças, versão inglesa, generalização visual, compilação e diálogos ficam fora dessa conta. Não somar automaticamente ao prazo do plano v2.

Para reverter, preservar as configurações e tomadas originais. Suspender o novo perfil, selecionar explicitamente o motor anterior, gerar em pasta separada e conferir voz, timeline, legendas e mixagem juntos. Não substituir só o WAV em um vídeo já montado.

## 5. Fontes e alcance

- [Pocket TTS oficial](https://github.com/kyutai-labs/pocket-tts) e [configuração portuguesa 24L](https://github.com/kyutai-labs/pocket-tts/blob/main/pocket_tts/config/portuguese_24l.yaml). Identificam variantes, sem garantir sotaque ou desempenho no PC.
- [Executável Rust](https://github.com/kyutai-labs/pocket-tts/blob/main/rust/README.md). Conferir arquitetura, semente, diferenças de execução e disponibilidade na versão escolhida.
- [Catálogo de vozes](https://huggingface.co/kyutai/tts-voices) e [divulgação no YouTube](https://support.google.com/youtube/answer/14328491). Verificação de licença individual e política vigente ainda pendente.
- [Módulo de voz](../estudio/voz/LEIAME.md), [produção v1](../producao/LEIAME.md) e [testes existentes](../tests/test_voz.py). O comportamento atual é a referência para regressões.
