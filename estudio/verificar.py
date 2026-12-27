"""Confere se este computador está pronto para produzir. Não altera nada."""

import json
import os
import platform
import shutil
import sys
import time
from pathlib import Path

from .fila import Fila
from .narracao import RAIZ, motor_local, narrador, pasta_modelos

FRASE = {"pt": "A gata esperou na estação até o trem chegar.", "en": "The cat waited at the station until the train came."}


def _programas():
    import av

    from .voz.audio import ffmpeg_exe

    ffmpeg_exe()
    if "libx264" not in av.codecs_available:
        raise ValueError("PyAV sem o codificador libx264")
    return "ffmpeg e libx264"


def _fonte():
    import skia as sk

    from .arte import Tela

    Tela(sk.Surface(8, 8).getCanvas())
    return os.getenv("GATOS_FONTE") or "DejaVu Sans Bold (incluída)"


def _voz(lang):
    from .voz.audio import avaliar_fala, tratar_fala

    inicio = time.time()
    motor = narrador("local", lang)
    carga, inicio = time.time() - inicio, time.time()
    y, sr = motor.sintetizar(FRASE[lang], 1.0, 75)
    gasto = time.time() - inicio
    av = avaliar_fala(tratar_fala(y, sr), sr, FRASE[lang], lang)
    if not av.ok:
        raise ValueError("a fala de teste foi reprovada: " + "; ".join(av.problemas))
    return f"{motor_local(lang)}: {av.duracao_s:.1f} s de fala em {gasto:.1f} s (carregar: {carga:.1f} s)"


def _pastas():
    base = Fila().base
    livre = shutil.disk_usage(base).free / 1e9
    if livre < 5:
        raise ValueError(f"só {livre:.1f} GB livres em {base}")
    return f"{base} ({livre:.0f} GB livres)"


def _python():
    if sys.version_info < (3, 12) or sys.maxsize < 2**32:
        raise ValueError(f"use Python 3.12 de 64 bits (este é {platform.python_version()})")
    return platform.python_version()


def verificar(escrever=print):
    """Mostra cada item e devolve True se o modo Perfis locais pode ser usado."""
    ok = True
    for nome, teste in [
        ("Python", _python), ("Vídeo e áudio", _programas), ("Fonte", _fonte), ("Dados", _pastas),
        ("Voz PT", lambda: _voz("pt")), ("Voz EN", lambda: _voz("en")),
    ]:
        try:
            escrever(f"[ok]    {nome}: {teste()}")
        except Exception as e:
            ok = False
            escrever(f"[FALTA] {nome}: {e}")
    escrever(f"Modelos em {pasta_modelos()}")
    escrever("Pronto para produzir com Perfis locais." if ok else "Resolva os itens marcados com FALTA.")
    return ok


def config_mcp():
    """Bloco pronto para um cliente MCP local (stdio), com caminhos absolutos."""
    return json.dumps(
        {"mcpServers": {"estudio": {
            "command": sys.executable,
            "args": ["-m", "estudio", "mcp"],
            "env": {"PYTHONPATH": str(RAIZ), "PYTHONUTF8": "1", "ESTUDIO_DADOS": str(Path(Fila().base))},
        }}},
        ensure_ascii=False, indent=2,
    )
