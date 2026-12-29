# Sete gatos que salvaram bebês

Teste de vídeo longo, na horizontal: cerca de 10 minutos, 1920 × 1080, 60 fps, em português. São sete histórias reais, com fontes em `bebes_roteiro.py`.

| Arquivo | Função |
|---|---|
| `bebes_roteiro.py` | Falas, capítulos, pronúncia dos nomes e fontes |
| `longo_base.py` | Palco horizontal, cenários, bebês, objetos, legendas e capítulos. Serve para outros compilados |
| `bebes_arte.py` | Elenco e cenas deste episódio |
| `bebes.py` | Leituras, escolha, narração, música, vídeo, controle e ficha de publicação |
| `miados.py` | Toca os miados reais e abre a boca do gato junto. G1 é o miado padrão |
| `cortar_miados.py` | Baixa as gravações (domínio público) e refaz os cortes. Rode uma vez antes de montar o vídeo |
| `bebes-tomadas.json` | Leitura escolhida de cada fala |

Execute na raiz do repositório, no PowerShell.

```powershell
$env:PYTHONPATH = ".;episodios/sete-gatos;episodios/zebby"
python episodios/sete-gatos/bebes.py conferir
python episodios/sete-gatos/bebes.py folha - cenas.png gatubela
python episodios/sete-gatos/bebes.py completar 0 1 24 2
python episodios/sete-gatos/bebes.py escolha
python episodios/sete-gatos/bebes.py voz saidas/Sete-Gatos/V4/pt
python episodios/sete-gatos/bebes.py som saidas/Sete-Gatos/V4/pt
python episodios/sete-gatos/bebes.py video saidas/Sete-Gatos/V4/pt
python episodios/sete-gatos/bebes.py confere saidas/Sete-Gatos/V4/pt
python episodios/sete-gatos/bebes.py ficha saidas/Sete-Gatos/V4/pt
python episodios/sete-gatos/bebes.py quatro_k saidas/Sete-Gatos/V1/pt saidas/Sete-Gatos/V1-4K/pt 4
```

- **Memória:** cada gravação de voz usa 1,8 GB. Com 16 GB, use até quatro ao mesmo tempo (`completar 0 4`, `completar 1 4` e assim por diante).
- **Falas teimosas:** quando nenhuma leitura sai calma e inteira, reescreva a frase, em vez de insistir ou esticar a voz.
- **Pausas:** o silêncio fecha a duração. A fala não é esticada.
- **Licença:** confirme a licença da voz do Rafael antes de publicar. Vozes, perfis e vídeos ficam fora do Git.

## Versão em inglês

`LONGO=bebes_en` faz o mesmo vídeo para o Kitty Drama TV, com a voz Alba 24L. As cenas são as de `bebes_arte.py`.

- `bebes_en_roteiro.py`: uma fala em inglês para cada fala em português, na mesma ordem, e os letreiros traduzidos.
- `bebes_en_arte.py`: troca os letreiros na hora de desenhar.
- `bebes_en-tomadas.json`: leituras escolhidas.
