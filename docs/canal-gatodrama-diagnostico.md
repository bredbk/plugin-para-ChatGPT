# Diagnóstico do canal GatoDrama (BR)

**Data da leitura**: 18/12/2026, na página pública dos Shorts do canal (leitura única, para o planejamento).
**Canal**: [@gatodramatv](https://www.youtube.com/@gatodramatv) · ID `UCCFBCD2LdJPFt3J1SVF3GWg` · **11 inscritos, 16 vídeos** (todos Shorts).
**Canal EN (KittyDrama)**: ainda não informado.

## Catálogo publicado

Ordem da página (do mais novo para o mais antigo). As views são as mostradas na página, arredondadas ("mil" = entre 1.000 e 1.099).

| # | ID | Título | Views | Tema |
|---|---|---|---|---|
| 1 | `7_leq9P8Kbk` | A gata pulou a barra, mas e o skate? 🛹🐱 | 785 | gata (humor) |
| 2 | `RCAYqdpNG-0` | Quantas pessoas seguem uma gata numa caixa? 📦🐱 | 292 | gata (humor) |
| 3 | `apZC8n6r44U` | Por que Scarlett voltou ao incêndio depois de escapar? 🐾 | ~1.000 | Scarlett (herói) |
| 4 | `RGRV1dgZeto` | Oscar tinha 50% de chance de sobreviver. Olha esse salto! 🐈 | 734 | Oscar (emoção) |
| 5 | `qQIxZQEF6eI` | Por que Lilly não parava de cheirar a lareira? 🐾 | 38 | Lilly (herói) |
| 6 | `SotrPIaS1A8` | O que havia 21 metros abaixo desse gato? 🐈‍⬛ | 4 | Piran (herói) |
| 7 | `IcIKYEaT6DM` | Por que a gata Masha não saía daquela caixa? 🐾 | ~1.000 | Masha (emoção) |
| 8 | `bB6ngD-fDf0` | Aos 27 anos, ela adotou uma gata de 26 🐱💛 | 225 | gata (emoção) |
| 9 | `MWeju_6i-gY` | O telefone tocava e Zebby cutucava a tutora. Por quê? 🐾 | 187 | Zebby (herói) |
| 10 | `6bbfetrHpqQ` | O ladrão de meias levou 11 objetos numa noite 🐱🧦 | 115 | gato ladrão (humor) |
| 11 | `FTfKie10Am0` | Duas palavras de Willie ajudaram a salvar uma menina 🦜 | 4 | **papagaio** |
| 12 | `b7hwCBvkh60` | Essa gata virou chefe de estação e recebia em ração! 🐱🚂 | 16 | Tama (humor) |
| 13 | `AWLSThVwq4M` | Masha entrou numa caixa e aqueceu um bebê no inverno ❄️ | 453 | **Masha (2ª vez)** |
| 14 | `zTWzJhCuRGE` | Como uma gata ganhou o prêmio de cão herói? 🐱🏅 | 405 | Tara (herói) |
| 15 | `ch_f4Oed-xI` | O primeiro resgate de Jack nem saiu no jornal 🐶 | 32 | **cachorro** |
| 16 | `7n5dxaGrtV8` | Ela adotou um gato e, horas depois, ele salvou sua vida! 🐱 | 548 | Pudding (herói) |

Mediana: cerca de **260 views**. Os destaques ficaram acima de 700: Scarlett, Masha (#7), skate e Oscar.

## O que isso muda no plano

1. **O canal já tem histórico.** A auditoria (V-3) e os outliers do próprio canal (V-2) já podem trabalhar com dados reais, sem esperar o piloto. A primeira tarefa da fase V é importar estes 16 vídeos para o banco.
2. **Repetição de história.** A Masha foi publicada duas vezes (#7 e #13). A política do YouTube contra conteúdo repetitivo avalia o canal inteiro. O plugin precisa de um **registro do que já foi publicado** e deve **recusar uma pauta repetida**, a não ser que o dono marque como "nova versão" com um motivo (por exemplo, a compilação 16:9).
3. **Fora do tema.** Dois vídeos não têm gato como protagonista (Willie, papagaio; Jack, cachorro). Eles têm as views mais baixas (4 e 32). Isso é coerente com a decisão "só gatos heróis". Não é preciso apagar, mas a pauta deve seguir só com gatos.
4. **Títulos.** Os 4 destaques abrem com uma pergunta, um número ou uma situação concreta. Piran (4 views) e Lilly (38) também usam pergunta, então o formato do título sozinho não explica o resultado. Faltam as datas de publicação e a retenção para comparar com justiça. Isso vem da Analytics API (V-3) e entra na régua da `embalagem` (V-5).
5. **Pauta atualizada.** Scarlett, Pudding, Tama e o gato ladrão já foram publicados. A pauta foi marcada (`pauta-historias-gatos.md`).
