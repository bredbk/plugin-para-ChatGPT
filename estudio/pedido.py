"""Pedido completo para colar no ChatGPT: instruções, regras, exemplo e o que já existe."""

import json
from pathlib import Path

from .episodio import Episodio

_PASTA = Path(__file__).parent


def instrucoes():
    return (_PASTA / "pedido.md").read_text(encoding="utf8").strip()


def pedido_completo(existentes=()):
    """``existentes``: pares (id, título) já cadastrados, para a IA não repetir."""
    def compacto(d):
        return json.dumps(d, ensure_ascii=False, separators=(",", ":"))

    exemplo = json.loads((_PASTA / "exemplos" / "lua.json").read_text(encoding="utf8"))
    partes = [instrucoes()]
    if existentes:
        partes.append("Já cadastrados (não repita o ID nem a história):\n"
                      + "\n".join(f"- {i}: {t}" for i, t in existentes))
    partes += [
        "Exemplo de formato (não copie a história):\n" + compacto(exemplo),
        "Esquema JSON:\n" + compacto(Episodio.model_json_schema()),
        "Responda só com o JSON do episódio. Tema de hoje: ",
    ]
    return "\n\n".join(partes)
