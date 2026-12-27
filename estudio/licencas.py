"""Direitos da voz. Um perfil sem licença registrada produz prévias, mas não é enviado ao YouTube."""

import json
import time

# Kokoro-82M é Apache 2.0, com as vozes incluídas.
CONHECIDAS = {"kokoro": ("Apache 2.0", "")}
RAFAEL = (
    "A Kyutai não documenta a origem nem a licença da voz rafael "
    "(https://github.com/kyutai-labs/pocket-tts/issues/470)."
)


def chave(motor):
    """Pocket: o hash do perfil. Outros motores: motor e voz."""
    return motor.rsplit("-", 1)[-1] if motor.startswith("pocket") else ":".join(motor.split(":")[:2])


def _arquivo(base=None):
    from .narracao import pasta_modelos

    return (base or pasta_modelos()) / "licencas.json"


def _registros(base=None):
    p = _arquivo(base)
    return json.loads(p.read_text(encoding="utf8")) if p.is_file() else {}


def licenca_da_voz(motor, base=None):
    """(licença, crédito) ou None quando ninguém confirmou os direitos."""
    r = _registros(base).get(chave(motor))
    if r:
        return r["licenca"], r["credito"]
    return CONHECIDAS.get(motor.split(":")[0])


def credito_da_voz(motor, base=None):
    return (licenca_da_voz(motor, base) or ("", ""))[1]


def registrar(motor, licenca, credito="", base=None):
    """Guarda a confirmação do editor: qual licença, onde foi vista e o crédito exigido."""
    if len(licenca.strip()) < 8:
        raise ValueError("Informe a licença e onde ela foi confirmada (nome e link)")
    p, dados = _arquivo(base), _registros(base)
    dados[chave(motor)] = dict(licenca=licenca.strip(), credito=credito.strip(), motor=motor, em=time.time())
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf8")
