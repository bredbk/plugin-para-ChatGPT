# Estúdio IA · Homologação por computador

[Plano de homologação](PLANO.md) · [Resultados da RTX 3060](RTX3060/RESULTADOS.md) · [Ambiente e reprodução](RTX3060/AMBIENTE.md) · [Histórico da RX 580](RX580/REFERENCIA.md)

## Onde retomar

A rodada de 25/12/2026 usou [develop/estudio-mvp em 45ba27b](https://github.com/bredbk/plugin-para-ChatGPT/tree/45ba27b2528f8f7b3b81a64ce50c167fedc1e8383aa5b1d57d667bc18a87c382). A referência para repetir os testes é esse commit. Esta branch acrescenta somente documentação.

| Computador | Evidência | Próxima verificação |
|---|---|---|
| RTX 3060 | 176 testes aprovados. Lua PT + EN em Full HD a 60 fps em 159,793 s sem cache de falas e 138,504 s com cache. | Ouvir a cena “pista”, conferir o ritmo em celular e medir três histórias mais longas. |
| RX 580 | Histórico do Projeto 4. Supertonic M1 levou 20,4 s para cerca de 29 s de narração. | Repetir o protocolo comum com Lua antes de calcular diferenças de desempenho. |

O nome da GPU identifica a máquina. Pocket e o renderizador do MVP trabalharam na CPU. O ensaio NVENC foi independente. As medições Linux têm origem distinta e estão identificadas no plano.

## Como continuar em outro PC

1. Em uma pasta nova, obter esta branch com `git clone --branch planejamento/homologacao-rtx3060 --single-branch https://github.com/bredbk/plugin-para-ChatGPT.git`. Consultar este índice em `docs/homologacao`.
2. Criar uma pasta de trabalho privada fora do clone. Usar Python 3.12 x64 em ambiente virtual próprio. Consultar o [README do projeto](../../README.md) para instalação e o [inventário final](RTX3060/evidencias/ambiente.txt) para comparar versões. Os caminhos no guia da RTX refletem a instalação original. Ajustar os diretórios antes de executar qualquer comando.
3. Baixar as vozes na preparação inicial com internet. Ativar o modo offline só após conferir os arquivos. Os pesos, ambientes virtuais, mídia, banco de dados e credenciais ficam em cada computador.
4. Seguir o protocolo do plano. Guardar cada nova rodada em uma subpasta da máquina com data, hora e SHA. Registrar falhas e resultados pendentes separadamente. Preservar os dados de 25/12.
5. Antes de compartilhar uma nova rodada, conferir se os documentos contêm apenas informações técnicas. Fazer a transferência de dados privados conforme o procedimento de backup do plano.

## Leitura das evidências

A pasta [evidências da RTX](RTX3060/evidencias) contém os registros de instalação, testes, tempos, configurações e validação. O [inventário parcial](RTX3060/evidencias/versoes.txt) foi capturado durante a instalação. Usar **ambiente.txt** como referência final. O [registro do cache](RTX3060/evidencias/cache-inicial.csv) contém metadados de arquivos locais, sem o conteúdo das falas. Os caminhos Windows nos logs pertencem à máquina de origem.

Os arquivos do pacote documental foram incluídos individualmente para facilitar leitura e comparação no GitHub. A aprovação técnica cobre o exemplo Lua. A revisão editorial e a confirmação das condições de uso das vozes continuam pendentes.
