# Zebby

O gato que avisava a tutora surda quando o telefone tocava. História real, com fontes no roteiro. O episódio tem cenas próprias em `zebby_arte.py`, por isso `python -m estudio previa` e `4k` não o desenham por inteiro.

| Versão | Roteiro | Voz | Duração |
|---|---|---|---|
| Português V4.1 | `zebby-v4.json` | Rafael 24L | 60 s |
| Inglês V2 | `zebby-en-v2.json` | Alba 24L | 60 s |

Execute na raiz do repositório, no PowerShell. Os modelos ficam em `modelos` ou na pasta de `ESTUDIO_MODELOS`.

```powershell
$env:PYTHONPATH = ".;episodios/zebby"
python episodios/zebby/zebby_v4.py voz saidas/Zebby/V4.1/pt
python episodios/zebby/zebby_v4.py video saidas/Zebby/V4.1/pt
python episodios/zebby/zebby_4k.py saidas/Zebby/V4.1/pt saidas/Zebby/V4.1-4K/pt
python episodios/zebby/zebby_en.py voz saidas/KittyDrama/zebby/V2/en
python episodios/zebby/zebby_en.py video saidas/KittyDrama/zebby/V2/en
```

- **Tomadas:** a leitura de cada fala está fixada em `zebby-tomadas-v4.json` e `zebby-tomadas-en-v2.json`. Para trocar, use `leituras` e `escolha`.
- **Tom:** compare o tom de cada fala com a mediana do vídeo. Na V4, uma frase de 119 Hz destoava das outras, em torno de 145 Hz.
- **Pausas:** `voz` reparte o silêncio para fechar em 60 s, sem esticar a fala.
- **Licença:** confirme a licença da voz do Rafael antes de publicar. Os pesos, perfis e vídeos ficam fora do Git.
- **Base:** `zebby_v3.py` e `zebby-v3.json` são a versão anterior, da qual a V4 parte.
