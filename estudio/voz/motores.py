"""Motores de voz locais com a mesma interface.

``sintetizar(texto, velocidade, semente) -> (amostras float32, taxa)``

- ``SupertonicTTS``: porte do voz.py do kit GatoDrama, sem o corte em 3,085 s,
  com semente própria por frase (a frase 7 soa igual mesmo se a 3 mudar) e
  número de passos configurável.
- ``KokoroTTS``: kokoro-onnx, com mistura de vozes (ex.: af_heart 0.75 + af_sarah 0.25).
- ``SinteticoTTS``: voz falsa feita de tons, só para testar o fluxo sem modelos.
"""
from __future__ import annotations

import hashlib
import json
import os
import unicodedata
from pathlib import Path

import numpy as np


def _hash_arquivos(*caminhos: str | Path) -> str:
    """Impressão digital rápida dos pesos (tamanho + início + fim), para o cache."""
    h = hashlib.sha256()
    for c in caminhos:
        c = Path(c)
        if not c.exists():
            h.update(str(c).encode())
            continue
        h.update(str(c.stat().st_size).encode())
        with open(c, "rb") as f:
            h.update(f.read(1 << 16))
            if c.stat().st_size > 1 << 17:
                f.seek(-(1 << 16), os.SEEK_END)
                h.update(f.read())
    return h.hexdigest()[:16]


def _sessao(caminho: str | Path, threads: int):
    import onnxruntime as ort  # importado só quando o motor é usado

    op = ort.SessionOptions()
    op.intra_op_num_threads = threads
    op.inter_op_num_threads = 1
    op.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(str(caminho), sess_options=op, providers=["CPUExecutionProvider"])


class SupertonicTTS:
    """Supertonic (ONNX, CPU). ``pasta`` é a pasta ``s3`` do kit (onnx/ e voice_styles/)."""

    nome = "supertonic"

    def __init__(self, pasta: str | Path, voz: str = "M1", idioma: str = "pt",
                 passos: int = 8, threads: int = 4):
        self.pasta = Path(pasta)
        self.voz, self.idioma, self.passos = voz, idioma, passos
        ler = lambda n: json.loads((self.pasta / f"{n}.json").read_text(encoding="utf-8"))
        cfg = ler("onnx/tts")
        self.indice = ler("onnx/unicode_indexer")
        self.sr = cfg["ae"]["sample_rate"]
        self.k = cfg["ttl"]["chunk_compress_factor"]
        self.chunk = self.k * cfg["ae"]["base_chunk_size"]
        self.latente = cfg["ttl"]["latent_dim"]
        nomes = ["duration_predictor", "text_encoder", "vector_estimator", "vocoder"]
        arquivos = [self.pasta / "onnx" / f"{n}.onnx" for n in nomes]
        self.dp, self.enc, self.vec, self.voc = (_sessao(a, threads) for a in arquivos)
        estilo = ler(f"voice_styles/{voz}")
        self.estilo = {n: np.array(estilo[n]["data"], np.float32).reshape(estilo[n]["dims"])
                       for n in ("style_dp", "style_ttl")}
        self.id_modelo = f"supertonic:{voz}:{passos}:{_hash_arquivos(*arquivos)}"

    def _ids(self, texto: str) -> np.ndarray:
        t = f"<{self.idioma}>" + unicodedata.normalize("NFKD", texto) + f"</{self.idioma}>"
        faltando = sorted({c for c in t if ord(c) >= len(self.indice) or self.indice[ord(c)] < 0})
        if faltando:
            raise ValueError(f"caracteres que a voz não conhece: {faltando!r} em {texto!r}")
        return np.array([[self.indice[ord(c)] for c in t]], np.int64)

    def duracao_prevista(self, texto: str, velocidade: float) -> float:
        ids = self._ids(texto)
        mask = np.ones((1, 1, ids.shape[1]), np.float32)
        d = self.dp.run(None, dict(text_ids=ids, text_mask=mask, style_dp=self.estilo["style_dp"]))[0]
        return float(np.asarray(d).item()) / velocidade

    def sintetizar(self, texto: str, velocidade: float, semente: int) -> tuple[np.ndarray, int]:
        ids = self._ids(texto)
        mask = np.ones((1, 1, ids.shape[1]), np.float32)
        args = dict(text_ids=ids, text_mask=mask)
        d = float(np.asarray(self.dp.run(None, dict(**args, style_dp=self.estilo["style_dp"]))[0]).item())
        d /= velocidade  # sem corte: a duração real da fala manda na cena
        emb = self.enc.run(None, dict(**args, style_ttl=self.estilo["style_ttl"]))[0]
        n = int(np.ceil(self.sr * d / self.chunk))
        rng = np.random.default_rng(semente)
        x = rng.standard_normal((1, self.k * self.latente, n)).astype(np.float32)
        lmask = np.ones((1, 1, n), np.float32)
        total = np.array([self.passos], np.float32)
        for i in range(self.passos):
            x = self.vec.run(None, dict(noisy_latent=x, latent_mask=lmask, text_emb=emb,
                                        style_ttl=self.estilo["style_ttl"], text_mask=mask,
                                        current_step=np.array([i], np.float32), total_step=total))[0]
        y = self.voc.run(None, {"latent": x})[0].flatten()[: int(self.sr * d)]
        return y.astype(np.float32), self.sr


class KokoroTTS:
    """kokoro-onnx. ``voz`` aceita um nome ou uma mistura ``{"af_heart": 0.75, "af_sarah": 0.25}``."""

    nome = "kokoro"
    usa_semente = False  # outra tomada tende a sair com a mesma entonação
    varia_ritmo = False

    def __init__(self, modelo: str | Path, vozes: str | Path, voz="af_heart", lang="en-us"):
        from kokoro_onnx import Kokoro  # type: ignore

        self.k = Kokoro(str(modelo), str(vozes))
        self.lang = lang
        if isinstance(voz, dict):
            soma = sum(voz.values())
            self.voz = sum(self.k.get_voice_style(n) * (p / soma) for n, p in voz.items())
            rotulo = "+".join(f"{n}{p}" for n, p in sorted(voz.items()))
        else:
            self.voz, rotulo = voz, voz
        self.sr = 24000
        self.id_modelo = f"kokoro:{rotulo}:{lang}:{_hash_arquivos(modelo, vozes)}"

    def sintetizar(self, texto: str, velocidade: float, semente: int) -> tuple[np.ndarray, int]:
        # Kokoro é determinístico; a semente só entra na chave do cache (ver usa_semente).
        y, sr = self.k.create(texto, voice=self.voz, speed=velocidade, lang=self.lang)
        self.sr = sr
        return np.asarray(y, np.float32), sr


class SinteticoTTS:
    """Voz de teste: sílabas feitas de tons harmônicos. Não usa modelo nenhum.

    ``defeitos`` permite injetar falhas para testar o controle de qualidade:
    {"estalo": [textos], "buraco": [...], "acelerado": [...]}
    O estalo aparece só na primeira síntese de cada texto (a 1ª tentativa).
    """

    nome = "sintetico"
    varia_ritmo = False

    def __init__(self, sr: int = 24000, letras_por_s: float = 14.0, defeitos: dict | None = None):
        self.sr, self.lps = sr, letras_por_s
        self.defeitos = defeitos or {}
        self.id_modelo = f"sintetico:{sr}:{letras_por_s}"
        self.chamadas: list[tuple[str, int]] = []

    def sintetizar(self, texto: str, velocidade: float, semente: int) -> tuple[np.ndarray, int]:
        self.chamadas.append((texto, semente))
        rng = np.random.default_rng(semente)
        letras = sum(c.isalnum() for c in texto)
        lps = self.lps * (2.2 if texto in self.defeitos.get("acelerado", []) else 1.0)
        dur = max(0.3, letras / lps / velocidade)
        n = int(self.sr * dur)
        t = np.arange(n) / self.sr
        f0 = 140 + 30 * np.sin(2 * np.pi * 0.7 * t) + rng.uniform(-5, 5)
        fase = 2 * np.pi * np.cumsum(f0) / self.sr
        y = sum(np.sin(h * fase) / h for h in range(1, 6))
        silabas = 0.5 - 0.5 * np.cos(2 * np.pi * 4.5 * t)  # ~4,5 sílabas por segundo
        y = 0.3 * y * (0.25 + 0.75 * silabas)
        # silêncio e corte seco nas pontas, como um TTS real costuma entregar
        y = np.concatenate([np.zeros(int(0.12 * self.sr)), y, np.zeros(int(0.2 * self.sr))])
        if texto in self.defeitos.get("buraco", []):
            meio = len(y) // 2
            y[meio: meio + int(0.9 * self.sr)] = 0
        if texto in self.defeitos.get("estalo", []) and sum(t == texto for t, _ in self.chamadas) == 1:
            y[len(y) // 3] += 0.9
        return y.astype(np.float32), self.sr


def criar_motor(cfg: dict, idioma: str, pasta_modelos: str | Path | None = None):
    """Cria o motor a partir do bloco ``idiomas.<id>`` do episodio.json."""
    nome = cfg.get("motor", "sintetico")
    base = Path(pasta_modelos or os.environ.get("ESTUDIO_MODELOS", "modelos"))
    if nome == "supertonic":
        return SupertonicTTS(base / cfg.get("pasta", "s3"), voz=cfg.get("voz", "M1"),
                             idioma=idioma, passos=int(cfg.get("passos", 8)),
                             threads=int(cfg.get("threads", 4)))
    if nome == "kokoro":
        return KokoroTTS(base / cfg.get("modelo", "kokoro/kokoro-v1.0.onnx"),
                         base / cfg.get("vozes", "kokoro/voices-v1.0.bin"),
                         voz=cfg.get("voz", "af_heart"), lang=cfg.get("lang", "en-us"))
    if nome == "sintetico":
        return SinteticoTTS()
    raise ValueError(f"motor desconhecido: {nome}")
