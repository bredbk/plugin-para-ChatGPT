"""Pausas na voz tratada, em amostras. Não depende dos modelos ou do painel."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

import numpy as np

from .audio import LIMIAR_SILENCIO_DB

PADRAO = {
    "continuacao": 0.10,
    "virgula": 0.15,
    "acao": 0.18,
    "ponto": 0.25,
    "exclamacao": 0.30,
    "interrogacao": 0.35,
    "suspense": 0.50,
    "emocao": 0.65,
    "encerramento": 0.80,
}
PPM = 175
VELOCIDADE = 1.06
ATRASO = 0.05


def limites_ativos(y: np.ndarray) -> tuple[int, int]:
    """Início inclusivo e fim exclusivo. As margens continuam no áudio."""
    pico = np.max(np.abs(y), initial=0)
    ativos = np.flatnonzero(np.abs(y) > pico * 10 ** (LIMIAR_SILENCIO_DB / 20))
    if not len(ativos):
        return 0, len(y)  # o controle de qualidade sinaliza fala vazia
    return int(ativos[0]), int(ativos[-1]) + 1


@dataclass(frozen=True)
class Trecho:
    posicao: int
    inicio_voz: int
    fim_voz: int
    quadro_fim: int
    tipo: str
    alvo: float
    intervalo: float


class RitmoNarrativo:
    """Mede do último som de uma fala até o primeiro som da próxima."""

    def __init__(self, idioma: str, cfg: dict):
        self.idioma = idioma
        self.pausas = {**PADRAO, **cfg.get("pausas", {})}
        self.atraso = cfg.get("atraso_inicial", ATRASO)
        self.meta = cfg.get("palavras_por_minuto", PPM)
        self.ajustar = cfg.get("ajustar_ppm", False)

    def pausa(self, cena: dict, ultima: bool) -> tuple[str, float]:
        if ultima:
            return "encerramento", self.pausas["encerramento"]
        escolha = cena.get("pausa_apos", {}).get(self.idioma)
        if isinstance(escolha, (int, float)):
            return "manual", escolha
        if escolha:
            return escolha, self.pausas[escolha]
        texto = cena["texto"][self.idioma].rstrip(" ”’\"'»)]")
        atores = cena.get("elenco", [])
        if texto.endswith(("...", "…")):
            tipo = "suspense"
        elif texto.endswith(("?", "!")):
            tipo = "interrogacao" if texto.endswith("?") else "exclamacao"
        elif texto.endswith((",", ";", ":")):
            tipo = "virgula"
        elif any(a["acao"] in ("correr", "pular") for a in atores):
            tipo = "acao"
        elif cena.get("musica") == "calma" or any(
            a["acao"] == "abraçar" or a["emocao"] == "triste" for a in atores
        ):
            tipo = "emocao"
        else:
            tipo = "ponto" if texto.endswith(".") else "continuacao"
        return tipo, self.pausas[tipo]

    def planejar(
        self, cenas: list[dict], audio: list[np.ndarray], sr: int, fps: int
    ) -> list[Trecho]:
        bordas = [limites_ativos(y) for y in audio]
        cursor = 0
        inicio_alvo = round(self.atraso * sr)
        trechos = []
        for i, (cena, y) in enumerate(zip(cenas, audio, strict=True)):
            antes, fim = bordas[i]
            pos = max(cursor * sr // fps, inicio_alvo - antes)
            ultima = i == len(cenas) - 1
            tipo, alvo = self.pausa(cena, ultima)
            inicio_alvo = pos + fim + round(alvo * sr)
            # O corte visual precede a próxima onda, nunca corta uma cauda.
            minimo = max(cursor + 1, math.ceil((pos + len(y)) * fps / sr))
            if ultima:
                corte = max(minimo, round(inicio_alvo * fps / sr))
                proximo = corte * sr // fps
            else:
                cabeca = bordas[i + 1][0]
                corte = max(minimo, (inicio_alvo - cabeca) * fps // sr)
                proximo = max(inicio_alvo, corte * sr // fps + cabeca)
            trechos.append(
                Trecho(
                    pos,
                    pos + antes,
                    pos + fim,
                    corte,
                    tipo,
                    alvo,
                    (proximo - pos - fim) / sr,
                )
            )
            cursor = corte
        return trechos

    def medir(self, textos: list[str], duracao: float) -> dict:
        palavras = sum(len(re.findall(r"\w+(?:[’'-]\w+)*", t)) for t in textos)
        return dict(
            palavras=palavras,
            ppm_alvo=self.meta,
            ppm_medido=round(palavras * 60 / duracao, 1),
        )

    def sugerir_velocidade(
        self,
        medida: dict,
        trechos: list[Trecho],
        sr: int,
        velocidade: float,
        maxima: float,
    ) -> float:
        """Uma tentativa opcional. Só a parte falada varia com a velocidade."""
        if (
            not self.ajustar
            or abs(medida["ppm_medido"] - self.meta) <= 0.05 * self.meta
        ):
            return velocidade
        tempo_fala = sum(t.fim_voz - t.inicio_voz for t in trechos) / sr
        fixo = trechos[0].inicio_voz / sr + sum(t.intervalo for t in trechos)
        desejado = medida["palavras"] * 60 / self.meta - fixo
        estimativa = velocidade * tempo_fala / desejado if desejado > 0 else maxima
        return round(max(0.9, min(maxima, estimativa)), 3)
