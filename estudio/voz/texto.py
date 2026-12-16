"""Texto falado x texto mostrado: uma única fonte por cena.

Cada cena tem um ``texto`` por idioma, que serve de legenda e de fala ao mesmo
tempo. O caractere ``|`` marca a quebra de linha da legenda e é removido da
fala. Quando a pronúncia precisa ser diferente da escrita (números por
extenso, nomes estrangeiros), usa-se ``pronuncia``. A validação garante que a
pronúncia diz a mesma coisa que a legenda, para que voz e vídeo nunca contem
frases diferentes.
"""
from __future__ import annotations

import re
import unicodedata

_UNIDADES_PT = {
    0: "zero", 1: "um", 2: "dois", 3: "três", 4: "quatro", 5: "cinco", 6: "seis",
    7: "sete", 8: "oito", 9: "nove", 10: "dez", 11: "onze", 12: "doze",
    13: "treze", 14: "quatorze", 15: "quinze", 16: "dezesseis", 17: "dezessete",
    18: "dezoito", 19: "dezenove",
}
_DEZENAS_PT = {20: "vinte", 30: "trinta", 40: "quarenta", 50: "cinquenta",
               60: "sessenta", 70: "setenta", 80: "oitenta", 90: "noventa"}
_UNIDADES_EN = {
    0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
    7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
    13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
    17: "seventeen", 18: "eighteen", 19: "nineteen",
}
_DEZENAS_EN = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty",
               60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}


def numero_por_extenso(n: int, idioma: str) -> str | None:
    """Converte 0–99 por extenso. Acima disso, devolve None (usar ``pronuncia``)."""
    unidades, dezenas, junta = (
        (_UNIDADES_PT, _DEZENAS_PT, " e ") if idioma == "pt" else (_UNIDADES_EN, _DEZENAS_EN, "-")
    )
    if n in unidades:
        return unidades[n]
    if 20 <= n < 100:
        d, u = divmod(n, 10)
        return dezenas[d * 10] + ("" if u == 0 else junta + unidades[u])
    return None


def texto_para_fala(texto: str) -> str:
    """Remove as marcas de legenda e normaliza espaços."""
    return re.sub(r"\s+", " ", texto.replace("|", " ")).strip()


def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def palavras_normalizadas(texto: str, idioma: str) -> list[str]:
    """Palavras em minúsculas, sem acento nem pontuação, com números por extenso."""
    t = _sem_acento(texto_para_fala(texto).lower())

    def troca(m: re.Match) -> str:
        ext = numero_por_extenso(int(m.group()), idioma)
        return _sem_acento(ext) if ext else m.group()

    t = re.sub(r"\d+", troca, t)
    t = t.replace("-", " ")
    return re.findall(r"[a-z0-9]+", t)


def aplicar_dicionario(texto: str, dicionario: dict[str, str] | None) -> str:
    """Troca palavras inteiras pela grafia de pronúncia (ex.: Talkeetna → Talquítna)."""
    for escrita, falada in (dicionario or {}).items():
        texto = re.sub(rf"\b{re.escape(escrita)}\b", falada, texto)
    return texto


def validar_cena(cena_id: str, texto: str, pronuncia: str | None, idioma: str,
                 dicionario: dict[str, str] | None = None) -> list[str]:
    """Erros que impedem a síntese. Lista vazia significa cena válida."""
    erros = []
    if not texto or not texto_para_fala(texto):
        return [f"{cena_id}/{idioma}: texto vazio"]
    if texto.count("|") > 1:
        erros.append(f"{cena_id}/{idioma}: legenda com mais de duas linhas")
    for linha in texto.split("|"):
        if len(linha.strip()) > 42:
            erros.append(f"{cena_id}/{idioma}: linha de legenda com mais de 42 caracteres: {linha.strip()!r}")
    if pronuncia is not None:
        a = palavras_normalizadas(aplicar_dicionario(texto, dicionario), idioma)
        b = palavras_normalizadas(pronuncia, idioma)
        if a != b:
            erros.append(
                f"{cena_id}/{idioma}: a pronúncia não diz o mesmo que a legenda "
                f"(legenda={' '.join(a)!r}, pronúncia={' '.join(b)!r}). "
                "A pronúncia só pode mudar acentos e números por extenso; para nomes, use o dicionário de pronúncia do episódio."
            )
    return erros


def pausa_apos(texto: str, ultima: bool) -> float:
    """Pausa natural depois da fala, em segundos, conforme a pontuação final."""
    if ultima:
        return 1.0
    fim = texto_para_fala(texto)[-1:]
    return {"?": 0.45, "!": 0.40, ".": 0.35, "…": 0.50, ":": 0.30, ",": 0.20}.get(fim, 0.30)
