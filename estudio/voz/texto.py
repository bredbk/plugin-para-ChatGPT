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
from difflib import SequenceMatcher

_UNIDADES_PT = {
    0: "zero", 1: "um", 2: "dois", 3: "três", 4: "quatro", 5: "cinco", 6: "seis",
    7: "sete", 8: "oito", 9: "nove", 10: "dez", 11: "onze", 12: "doze",
    13: "treze", 14: "quatorze", 15: "quinze", 16: "dezesseis", 17: "dezessete",
    18: "dezoito", 19: "dezenove",
}
_DEZENAS_PT = {20: "vinte", 30: "trinta", 40: "quarenta", 50: "cinquenta",
               60: "sessenta", 70: "setenta", 80: "oitenta", 90: "noventa"}
_CENTENAS_PT = {1: "cento", 2: "duzentos", 3: "trezentos", 4: "quatrocentos", 5: "quinhentos",
                6: "seiscentos", 7: "setecentos", 8: "oitocentos", 9: "novecentos"}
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


def _por_extenso(n: int, idioma: str) -> set[str]:
    """Leituras aceitas de 0 a 9999, já normalizadas (sem acento nem hífen)."""
    if n < 100:
        base = _sem_acento(numero_por_extenso(n, idioma)).replace("-", " ")
        if idioma == "en":
            return {base}
        fem = re.sub(r"\bdois$", "duas", re.sub(r"\bum$", "uma", base))
        return {base, fem} | ({"catorze"} if n == 14 else set())
    if n > 9999:
        return set()
    if idioma == "en":
        if n < 1000:
            c, r = divmod(n, 100)
            base = f"{_UNIDADES_EN[c]} hundred"
            return {base} if not r else {
                f"{base}{j}{x}" for j in (" ", " and ") for x in _por_extenso(r, "en")}
        m, r = divmod(n, 1000)
        base = f"{_UNIDADES_EN[m]} thousand"
        formas = {base} if not r else {
            f"{base}{j}{x}" for j in ((" ", " and ") if r < 100 else (" ",)) for x in _por_extenso(r, "en")}
        s, r = divmod(n, 100)  # leitura de ano: nineteen fifty seven
        if s % 10:
            alto = _por_extenso(s, "en")
            formas |= {f"{a} hundred" for a in alto} if not r else {
                f"{a} {'oh ' if r < 10 else ''}{b}" for a in alto for b in _por_extenso(r, "en")}
        elif r >= 10:
            formas |= {f"{a} {b}" for a in _por_extenso(s, "en") for b in _por_extenso(r, "en")}
        return formas
    if n < 1000:
        c, r = divmod(n, 100)
        if n == 100:
            return {"cem"}
        base = _CENTENAS_PT[c]
        cs = {base} | ({base[:-2] + "as"} if c > 1 else set())
        return cs if not r else {f"{x} e {y}" for x in cs for y in _por_extenso(r, "pt")}
    m, r = divmod(n, 1000)
    mil = {"mil"} if m == 1 else {f"{x} mil" for x in _por_extenso(m, "pt")}
    if not r:
        return mil
    junta = " e " if r < 100 or r % 100 == 0 else " "
    return {f"{x}{junta}{y}" for x in mil for y in _por_extenso(r, "pt")}


def mesma_fala(escrita: str, falada: str, idioma: str) -> bool:
    """A fala só muda acentos, pontuação e números por extenso?"""
    a, b = (re.findall(r"[a-z0-9]+", _sem_acento(texto_para_fala(t).lower())) for t in (escrita, falada))
    if not a or not b:
        return False
    padrao = [
        "(?:" + "|".join(sorted({p} | (_por_extenso(int(p), idioma) if p.isdigit() else set()))) + ")"
        for p in a
    ]
    return re.fullmatch(" ".join(padrao), " ".join(b)) is not None


def _trocar(texto: str, trocas: dict[str, str] | None) -> str:
    """Troca palavras inteiras, numa única passada (uma troca não alimenta outra)."""
    if not trocas:
        return texto
    chaves = "|".join(re.escape(k) for k in sorted(trocas, key=len, reverse=True))
    return re.sub(rf"(?<!\w)(?:{chaves})(?!\w)", lambda m: trocas[m.group()], texto)


def aplicar_dicionario(texto: str, dicionario: dict[str, str] | None,
                       nomes: dict[str, str] | None = None) -> str:
    """Troca a escrita pela grafia de pronúncia (Obninsk → Óbninsk; nome Talkeetna → Talquítna)."""
    return _trocar(texto, {**(dicionario or {}), **(nomes or {})})


def _som(palavra: str) -> str:
    """Grafia aproximada do som, só para barrar um nome trocado por outro."""
    t = re.sub(r"[^a-z]", "", _sem_acento(palavra).lower())
    for de, para in (("ph", "f"), ("sh", "x"), ("ch", "x"), ("qu", "k"), ("ck", "k"), ("ee", "i"),
                     ("oo", "u"), ("th", "t"), ("c", "k"), ("q", "k"), ("w", "u"), ("y", "i"), ("z", "s")):
        t = t.replace(de, para)
    return re.sub(r"(.)\1", r"\1", t)


_NEGACOES = {"nao", "nem", "nunca", "jamais", "sem", "not", "no", "never", "nor", "none", "without"}


def _erro_no_nome(escrito: str, falado: str, palavras: set[str], idioma: str) -> str | None:
    """Compara parte por parte (espaço e hífen separam; o apóstrofo fica dentro da parte)."""
    a, b = (re.split(r"[\s-]+", t.strip().replace("’", "'")) for t in (escrito, falado))
    if len(a) != len(b):
        return f"o nome tem {len(a)} parte(s) e a pronúncia tem {len(b)}; não é permitido incluir nem tirar palavras"
    if not any(x[:1].isupper() for x in a):
        return "os dois lados precisam ser nomes próprios, com inicial maiúscula"
    normais = {_sem_acento(p).lower() for p in palavras}
    for x, y in zip(a, b):
        if mesma_fala(x, y, idioma) and x.count("'") == y.count("'"):
            continue  # só acento, número por extenso ou partícula igual (da, of)
        if not re.fullmatch(r"[^\W\d_]+(?:'[^\W\d_]+)*", y) or y.count("'") > x.count("'"):
            return f"{y!r} só pode ter letras, sem pontuação nem apóstrofo a mais"
        if not x[:1].isupper() or not y[:1].isupper():
            return "os dois lados precisam ser nomes próprios, com inicial maiúscula"
        if x.lower() in palavras:
            return f"{x!r} aparece em minúscula na legenda, logo não é nome próprio"
        som_x, som_y, simples = _som(x), _som(y), _sem_acento(y).lower()
        if simples in normais or simples in _NEGACOES:
            return f"{y!r} é outra palavra, e não o som do nome"
        if len(som_y) - len(som_x) >= 2 and (som_y.startswith(som_x) or som_y.endswith(som_x)):
            return f"{y!r} acrescenta uma palavra ao nome {x!r}"
        if SequenceMatcher(None, som_x, som_y).ratio() < 0.5:
            return f"o som de {y!r} é diferente demais do nome escrito {x!r}"
    return None


def validar_dicionario(textos: list[str], dicionario: dict[str, str] | None,
                       nomes: dict[str, str] | None, idioma: str) -> list[str]:
    """Impede que a pronúncia conte outra história (ex.: bola → bicicleta)."""
    erros = [
        f"dicionario_pronuncia/{idioma}: {a!r} → {b!r} muda as palavras da legenda. Só acentos e números "
        "por extenso são aceitos; para o som de um nome próprio, use nomes_foneticos"
        for a, b in (dicionario or {}).items() if not mesma_fala(a, b, idioma)
    ]
    palavras = set(re.findall(r"[^\W\d_]+", " ".join(textos)))
    for a, b in (nomes or {}).items():
        motivo = _erro_no_nome(a, b, palavras, idioma)
        if motivo:
            erros.append(f"nomes_foneticos/{idioma}: {a!r} → {b!r}: {motivo}")
    return erros


def validar_cena(cena_id: str, texto: str, pronuncia: str | None, idioma: str,
                 nomes: dict[str, str] | None = None) -> list[str]:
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
        if not (mesma_fala(texto, pronuncia, idioma)
                or mesma_fala(aplicar_dicionario(texto, None, nomes), pronuncia, idioma)):
            a = palavras_normalizadas(texto, idioma)
            b = palavras_normalizadas(pronuncia, idioma)
            erros.append(
                f"{cena_id}/{idioma}: a pronúncia não diz o mesmo que a legenda "
                f"(legenda={' '.join(a)!r}, pronúncia={' '.join(b)!r}). "
                "A pronúncia só pode mudar acentos e números por extenso; para o som de nomes próprios, use nomes_foneticos."
            )
    return erros


def pausa_apos(texto: str, ultima: bool) -> float:
    """Pausa natural depois da fala, em segundos, conforme a pontuação final."""
    if ultima:
        return 1.0
    fim = texto_para_fala(texto)[-1:]
    return {"?": 0.45, "!": 0.40, ".": 0.35, "…": 0.50, ":": 0.30, ",": 0.20}.get(fim, 0.30)
