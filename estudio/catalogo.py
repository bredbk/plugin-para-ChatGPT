"""Histórias já publicadas em cada canal, para avisar antes de repetir."""

import json
import re
from functools import lru_cache
from pathlib import Path

from .voz.texto import palavras_normalizadas

ARQUIVO = Path(__file__).with_name("publicados.json")


@lru_cache(1)
def publicados():
    return json.loads(ARQUIVO.read_text(encoding="utf8"))


def repetidas(ep):
    avisos = []
    for idioma, historias in publicados()["canais"].items():
        textos = [getattr(ep.titulo, idioma), *(getattr(c.texto, idioma) for c in ep.cenas)]
        # Só palavras com inicial maiúscula no roteiro contam como nome.
        maiusculas = {w for t in textos for w in re.findall(r"\b[A-ZÀ-Ý][\wÀ-ÿ]+", t)}
        nomes = {p for w in maiusculas for p in palavras_normalizadas(w, idioma)}
        for h in historias:
            achou = nomes & set(h["nomes"])
            if achou:
                avisos.append(f"{idioma.upper()}: já existe um vídeo com {', '.join(sorted(achou)).title()} "
                              f"(\"{h['titulo']}\", {h['video']}). Confira se não é a mesma história.")
    return avisos
