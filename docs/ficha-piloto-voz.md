# Ficha A6 · Comparação de vozes

**Modelo em branco.** Copiar por idioma e formato para uma pasta privada. Não registrar gravações, contratos, credenciais ou caminhos pessoais no repositório. [Protocolo e critérios](plano-voz-pocket-tts-24l.md)

## Antes de começar

| Decisão | Valor a preencher |
|---|---|
| Data, avaliador e canal | |
| Formato, idioma, episódio e revisão do roteiro | |
| Outro projeto, versão, modelo, perfil, referência da amostra e parâmetros aprovados | |
| Sistema, CPU, RAM, threads, modo de execução e arquitetura | |
| Limites por episódio para RAM, tempo de máquina, tempo do dono e tentativas | |
| Limiares de qualidade acordados antes do sorteio | |
| Saída privada para amostras e identificação da cópia de segurança | |

Para cada candidato, guardar uma chave separada com código sorteado, motor, versão, origem, hash dos pesos, voz, autorização, idioma, opções, semente e velocidade efetiva. Registrar se permite síntese, uso comercial e distribuição separadamente. Guardar a comprovação de direitos antes de gerar. Marcar uma opção indisponível como pendente, sem atribuir nota zero.

## Escuta com identidade oculta

Usar quatro códigos aleatórios por conjunto. Se incluir voz própria, acrescentar uma coluna. Marcar em cada célula “OK” ou o defeito e o instante. Ouvir primeiro c01, c04, c06 e c18. Repetir a escuta em ordem diferente e registrar divergências.

| Cena de Masha | Trecho de referência | V1 | V2 | V3 | V4 |
|---|---|---|---|---|---|
| c01 | Masha entrou numa caixa. Já tinha alguém lá dentro. | | | | |
| c02 | Um bebê de cerca de dois meses. | | | | |
| c03 | E fazia frio naquele inverno na Rússia. | | | | |
| c04 | Masha vivia num prédio na cidade de Obninsk. | | | | |
| c05 | Os moradores cuidavam dela e davam comida à gata. | | | | |
| c06 | Em 10 de janeiro, foi a vez de Masha cuidar de alguém. | | | | |
| c07 | Na entrada do prédio, havia uma caixa de papelão. | | | | |
| c08 | Tinham deixado ali um bebê de macacão. | | | | |
| c09 | Ao lado dele, fraldas e comida de bebê. | | | | |
| c10 | Masha entrou na caixa e se aconchegou junto dele. | | | | |
| c11 | O calor da gata ajudou a aquecer o pequeno. | | | | |
| c12 | Ela chegou a lamber o bebê. | | | | |
| c13 | E os miados de Masha chamaram a atenção. | | | | |
| c14 | Os moradores descobriram quem estava ali com ela. | | | | |
| c15 | Uma ambulância chegou para buscar o menino. | | | | |
| c16 | Masha seguiu os socorristas até lá fora. | | | | |
| c17 | No hospital, os médicos disseram que ele estava bem. | | | | |
| c18 | Naquele inverno, o primeiro abraço veio de uma gata. | | | | |

## Medição por candidato

Repetir este bloco para cada código. Usar segundos para tempo, MiB para memória e separar o trabalho humano do tempo de computador.

| Execução | Carga | Síntese | Áudio gerado | Pico de RAM | Regenerações | Minutos do dono |
|---|---|---|---|---|---|---|
| Início frio | | | | | | |
| Modelo carregado 1 | | | | | | |
| Modelo carregado 2 | | | | | | |
| Modelo carregado 3 | | | | | | |
| Cache completo | | | | | | |
| Uma fala corrigida | | | | | | |

Calcular o fator de tempo real dividindo segundos de síntese por segundos de áudio gerado, sem o tempo de montagem. Comparar a mediana das três rodadas sem cache e com o modelo carregado. Valor abaixo de 1 indica síntese mais rápida que a duração da fala. Se a implementação recarregar o modelo a cada frase, registrar esse custo e não presumir execução persistente.

## Pontuação final

Notas de 1 a 5. Usar 1 para inadequado, 3 para aceitável com revisão e 5 para pronto. Para tempo e memória, usar 5 até metade do limite combinado, 4 até 75%, 3 até 100%, 2 até 125% e 1 acima disso. Estouro do limite operacional exige decisão explícita antes de continuar. Para a escuta, usar a média das duas avaliações.

| Critério | Peso | V1 | V2 | V3 | V4 |
|---|---:|---|---|---|---|
| Naturalidade | 25 | | | | |
| Interpretação emocional | 20 | | | | |
| Pronúncia e sotaque | 15 | | | | |
| Consistência de timbre | 10 | | | | |
| Sincronia com a montagem | 10 | | | | |
| Ausência de falhas | 10 | | | | |
| Tempo de processamento | 5 | | | | |
| Pico de memória | 5 | | | | |
| Total em 100 | 100 | | | | |

Multiplicar cada nota pelo peso e dividir por 5. Somar os oito resultados. Exemplo de conferência — todas as notas iguais a 4 resultam em 80 pontos. Sem montagem, deixar sincronia e total em branco. A decisão inicial de integrar usa a escuta, os limites e os direitos. Para a decisão final, montar também a referência e pontuar apenas os candidatos com evidências completas.

## Casos a verificar na futura integração

| ID | Ensaio | Resultado exigido | Observação ou evidência |
|---|---|---|---|
| V01 | Episódio antigo sem Pocket instalado | M1 continua disponível e os testes originais passam | |
| V02 | Peso ausente, inválido ou voz incompatível | Parada clara, sem troca de narrador | |
| V03 | Reiniciar offline com arquivos válidos | Produzir sem baixar recursos, inclusive em perfil sem s3 | |
| V04 | Repetir episódio e depois mudar c06 | Reusar falas intactas se o ritmo global não mudar | |
| V05 | Trocar voz, idioma ou versão de pesos | Impedir reuso de material incompatível | |
| V06 | Exceder 60 s sem controle de velocidade | Indicar falas a ajustar, sem cortar ou repetir áudio idêntico | |
| V07 | Silêncio, estalo e pausa intencional | Detectar falhas e submeter a pausa à revisão | |
| V08 | Conferir 18 cenas no WAV, timeline, SRT e MP4 | Sem deriva, sílabas cortadas ou legenda divergente | |
| V09 | Verificar a mixagem e boca | Medir LUFS, pico e alinhamento visual. Atribuir pendências a A4 ou A7 | |
| V10 | Reverter o motor e usar nova pasta | Reproduzir o fluxo v1 sem destruir o resultado anterior | |

## Registro da decisão do proprietário

- **A6.2 — integração:** autorizar, repetir ou interromper. Registrar diferenças de naturalidade, desempenho e direitos.
- **A6.5 — voz:** manter a referência, aprovar para piloto ou rejeitar. Informar nota, diferença, versão e formato.
- **A6.7 — distribuição:** registrar instalação, recuperação, limites da licença e pendências.
- **Após três histórias:** confirmar ou recusar a adoção por canal e formato. Registrar data, responsável e motivo.

Qualquer teste sem evidência continua pendente. Uma nota alta não substitui permissão de uso nem aprovação do proprietário.
