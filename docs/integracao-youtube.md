# Integração com o YouTube: métricas, automação e planejamento

**Data:** 24/12/2026. As regras abaixo foram lidas nas páginas oficiais do Google nesta data.

O YouTube Studio não tem API própria. O plugin usa as três APIs oficiais e gratuitas: Data API (vídeos e envio), Analytics API (resultados) e Reporting API (relatórios em lote).

[Publicação automática](publicacao-automatica.md) · [Paridade com o vidIQ](paridade-vidiq.md) · [Diagnóstico dos canais](canal-gatodrama-diagnostico.md) · [Código](../estudio/youtube.py)

## O que dá para integrar

| Item do Studio | Pela API? | Situação no plugin |
|---|---|---|
| Visualizações, engajadas, likes, comentários, compartilhamentos, inscritos ganhos e perdidos | Sim, por vídeo e período | **Pronto** |
| Retenção em 100 pontos do vídeo e onde as pessoas saem | Sim, um vídeo por consulta | **Pronto**, com o valor no momento do like e do convite final |
| Origem das visualizações (feed dos Shorts, busca, canal) | Sim | **Pronto** |
| Impressões e CTR da miniatura | Sim, desde 15/01/2026, só pela Reporting API | Fase M2 |
| "Visualizaram ou deslizaram" dos Shorts | Não encontramos nas páginas de métricas e relatórios | Anotar do Studio |
| Envio privado e agendamento | Sim, 100 envios por dia por projeto | Fase U |
| Miniatura do Short | Sim, desde 03/11/2026, depois do processamento | Fase U |
| Legendas SRT | Sim, 400 unidades por envio, de 10.000 por dia | Fase U |
| Vídeo relacionado, telas finais, teste A/B de título | Não encontramos método público | Manual no Studio |
| Ler comentários | Sim | Fase M3 |

Os números levam de 48 a 72 horas para ficar completos. Desde 27/08/2026, "visualização" conta assim que o vídeo começa a tocar. "Engajada" conta quem passou do primeiro quadro. Compare vídeos novos e antigos pelas **engajadas**.

## O que está pronto

```
python -m estudio youtube conectar pt CAMINHO_DO_JSON
python -m estudio youtube coletar pt --dias 28
python -m estudio youtube relatorio pt
python -m estudio youtube vincular pt ID_DO_EPISODIO ID_DO_VIDEO
python -m estudio youtube apagar pt
```

Troque `pt` por `en` para o KittyDrama. O relatório sai em Markdown e termina com um pedido pronto para colar no ChatGPT. Ele liga o vídeo ao episódio pelo título idêntico; quando o título mudou, use `vincular`.

- **Só leitura.** O login pede apenas permissões `readonly`. A ferramenta não envia, altera nem apaga nada no YouTube.
- **Canal conferido.** Se o login não for do canal esperado, nada é guardado nem coletado.
- **Credenciais** em `~/.estudio-youtube`, fora do repositório e da pasta de dados. Trate essa pasta como senha: não envie, não copie para o Drive e não cole no chat. No Windows, a proteção é a da sua conta de usuário.
- **Coleta** em `saida/estudio/youtube`, apagada após 30 dias ou quando o acesso é retirado. Nada se perde: a Analytics API devolve períodos antigos.

Testado com respostas simuladas. **Falta o primeiro login real**, que só o dono pode fazer.

## Configuração (uma vez por conta Google)

O Google oferece agora o modo **Personal**: o app só aceita a conta que o criou, não precisa de verificação e o login **não vence em 7 dias**. Como os canais parecem estar em contas diferentes, crie um projeto em cada conta.

1. Entre no [Google Cloud](https://console.cloud.google.com) com a conta do canal e crie um projeto. Não ative cobrança.
2. Ative a **YouTube Data API v3** e a **YouTube Analytics API**.
3. Na configuração do OAuth, escolha o tipo de usuário **Personal**. A escolha não pode ser mudada depois.
4. Crie um cliente do tipo **Desktop app** e baixe o JSON.
5. Execute `conectar` com esse arquivo. Depois do primeiro login, apague a cópia da pasta Downloads.
6. Repita com a outra conta para o outro canal.

Se o canal for uma conta de marca, confira nesse login se o modo Personal deixa escolhê-lo. Isso não está claro na documentação. A alternativa é um app External em modo Testing, com novo login a cada 7 dias.

## Limites da política que mudam o plano

A [política para desenvolvedores](https://developers.google.com/youtube/terms/developer-policies) tem duas regras que afetam o que tínhamos planejado:

| Regra | Efeito |
|---|---|
| Não criar métricas derivadas dos dados da API (notas, índices, proporções) sem aceitar a [emenda de Analytics & Reporting](https://developers.google.com/youtube/terms/derived-metrics-policy) | `outliers` (visualizações ÷ mediana) e a nota de `embalagem` só depois do aceite. Até lá, o relatório mostra os números do YouTube, em ordem, sem cálculo nosso. |
| Não juntar dados de donos de conteúdo diferentes | Um relatório por canal, sem soma entre GatoDrama e KittyDrama. |
| Dados públicos de outros canais: no máximo 30 dias | O coletor de concorrentes não pode guardar histórico longo. |

A decisão de aceitar a emenda é do dono. Ela também permite guardar estatísticas por até 36 meses.

## Como usar as métricas para planejar

Uma vez por semana, em cada canal: `coletar`, `relatorio`, colar no ChatGPT, escolher a pauta e cadastrar os roteiros no painel.

| Pergunta | Onde olhar | O que testar |
|---|---|---|
| A abertura prende? | Retenção aos 3 s | Começar pela situação, não pela apresentação do gato |
| Onde perdemos gente? | Ponto com mais saídas | Encurtar ou trocar a cena daquele segundo |
| A patinha atrapalha? | Retenção no like, comparada a vídeos sem convite | `"convites": {"curtir": false}` em parte dos episódios |
| O convite final funciona? | Inscritos por vídeo e retenção no convite final | Com e sem `inscrever` |
| Que história atrai? | Engajadas e inscritos por vídeo | Mais histórias do tema que trouxe inscritos |
| O KittyDrama está sendo distribuído? | Origem "Feed dos Shorts" | Se for quase zero, abertura e título em inglês antes de volume |

Mude **uma coisa por vez** e espere pelo menos 3 dias depois da publicação. Com os números atuais (mediana perto de 260 visualizações no BR e a maioria abaixo de 12 no EN em 18/12), diferenças pequenas são acaso.

## Próximas fases

| Fase | Entrega | Depende de |
|---|---|---|
| **M1** | Primeiro login real e primeiro relatório dos dois canais | Configuração acima |
| **M2** | Impressões e CTR pela Reporting API, relatório no painel e coleta semanal agendada no Windows | M1 |
| **U1** | Envio **privado** de um vídeo aprovado, com canal conferido e sem duplicar | M1, público infantil (P34) e permissão de envio separada |
| **U2** | Agendamento, legendas, miniatura e fila da semana. Cada envio exige sua aprovação | U1 e horários de cada canal |
| **M3** | Comentários, para achar pedidos de história e dúvidas | M1 |
| **M4** | Outliers e nota de embalagem | Emenda aceita |

**Atenção na fase U:** desde 02/11/2026 os vídeos enviados por projetos não verificados deixaram de ser forçados ao privado, e o padrão da API é **público**. O envio precisa declarar `private` sempre e conferir depois.

## Fontes oficiais

[Métricas](https://developers.google.com/youtube/analytics/metrics) · [Relatórios por canal](https://developers.google.com/youtube/analytics/channel_reports) · [Histórico da Analytics e Reporting API](https://developers.google.com/youtube/reporting/revision_history) · [Histórico da Data API](https://developers.google.com/youtube/data/revision_history) · [Cotas](https://developers.google.com/youtube/v3/determine_quota_cost) · [Modo Personal](https://support.google.com/cloud/answer/15549945) · [Validade do login](https://developers.google.com/identity/protocols/oauth2)
