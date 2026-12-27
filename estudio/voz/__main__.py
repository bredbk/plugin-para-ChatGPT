"""Uso: python -m estudio.voz episodio.json --idioma pt [--saida saida/masha/pt] [--modelos modelos]

Só valida o texto (sem gerar áudio): --validar
Motor de teste sem modelos: --motor sintetico
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .motores import criar_motor
from .timeline import ErroEpisodio, gerar_voz, validar_episodio


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m estudio.voz")
    p.add_argument("episodio")
    p.add_argument("--idioma", default="pt")
    p.add_argument("--saida")
    p.add_argument("--modelos", help="pasta dos pesos (padrão: variável ESTUDIO_MODELOS ou ./modelos)")
    p.add_argument("--cache", help="pasta do cache de falas (padrão: <saida>/../cache-voz)")
    p.add_argument("--motor", help="troca o motor do episódio (ex.: sintetico)")
    p.add_argument("--tentativas", type=int, default=3)
    p.add_argument("--validar", action="store_true")
    a = p.parse_args(argv)

    ep = json.loads(Path(a.episodio).read_text(encoding="utf-8"))
    if a.validar:
        erros = validar_episodio(ep, a.idioma)
        print("\n".join(erros) if erros else f"{ep.get('id')}/{a.idioma}: texto OK")
        return 1 if erros else 0
    cfg = dict(ep["idiomas"][a.idioma])
    if a.motor:
        cfg["motor"] = a.motor
    saida = Path(a.saida or Path("saida") / str(ep.get("id", "episodio")) / a.idioma)
    try:
        motor = criar_motor(cfg, a.idioma, a.modelos)
        gerar_voz(ep, a.idioma, motor, saida, a.cache or saida.parent / "cache-voz", a.tentativas)
    except ErroEpisodio as e:
        print(e, file=sys.stderr)
        return 1
    print(f"Arquivos em {saida}: voz.wav, timeline.json, legendas.srt, qc.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
