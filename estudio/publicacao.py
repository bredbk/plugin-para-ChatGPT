"""Título, descrição e tags de cada canal, prontos para colar no Studio ou para o envio pela API."""

import re

LIMITE_TITULO, LIMITE_DESCRICAO, LIMITE_TAGS = 100, 5000, 500
BASE = {
    "pt": dict(tags=["gatos", "gato", "história real", "histórias de gatos", "curiosidades de gatos", "animação"],
               hashtags=["#GatoDrama", "#Gatos", "#Shorts"], fontes="Fontes", voz="Voz",
               aviso={"real": "História real contada em animação. Algumas cenas são dramatizações.",
                      "ficcao": "História de ficção em animação."}),
    "en": dict(tags=["cats", "cat", "true story", "cat stories", "cat facts", "animation"],
               hashtags=["#KittyDrama", "#Cats", "#Shorts"], fontes="Sources", voz="Voice",
               aviso={"real": "A true story told in animation. Some scenes are dramatized.",
                      "ficcao": "An animated work of fiction."}),
}


def tamanho_das_tags(tags):
    """Como o YouTube conta: vírgulas entre as tags e aspas nas que têm espaço."""
    return sum(len(t) + 2 * (" " in t) for t in tags) + max(0, len(tags) - 1)


def metadados(ep, idioma, credito=""):
    b, proprio = BASE[idioma], getattr(ep.publicacao, idioma)
    falas = [getattr(c.texto, idioma).replace("|", " ") for c in ep.cenas]
    abertura = proprio.descricao or " ".join(falas[:2])  # o gancho, sem contar o final
    partes = [re.sub(r"[ \t]+", " ", abertura).strip(), b["aviso"][ep.genero]]
    if ep.fontes:
        partes.append(b["fontes"] + ":\n" + "\n".join(map(str, ep.fontes)))
    if credito:
        partes.append(f"{b['voz']}: {credito}")
    faltam = [h for h in b["hashtags"] if h.lower() not in abertura.lower()]
    partes.append(" ".join(faltam))
    descricao = "\n\n".join(p for p in partes if p)
    if len(descricao.encode()) > LIMITE_DESCRICAO:
        raise ValueError(f"publicacao.{idioma}: a descrição com as fontes passa de {LIMITE_DESCRICAO} bytes")
    tags = []
    genericas = [t for t in b["tags"] if ep.genero == "real" or t not in ("história real", "true story")]
    for t in [*proprio.tags, *genericas]:
        if t.lower() not in {x.lower() for x in tags} and tamanho_das_tags([*tags, t]) <= LIMITE_TAGS:
            tags.append(t)
    return dict(
        titulo=proprio.titulo or getattr(ep.titulo, idioma),
        descricao=descricao,
        tags=tags,
        idioma={"pt": "pt-BR", "en": "en-US"}[idioma],
        categoria="15",  # Animais
        infantil=ep.publicacao.infantil,
        sintetico=ep.publicacao.sintetico,
    )


def texto_para_colar(m):
    return f"TÍTULO\n{m['titulo']}\n\nDESCRIÇÃO\n{m['descricao']}\n\nTAGS\n{', '.join(m['tags'])}\n"
