import hashlib
import os
from importlib.metadata import version
from pathlib import Path

import numpy as np

from .voz.motores import KokoroTTS, criar_motor


class Pocket24:
    def __init__(self, idioma, perfil):
        if version("pocket-tts") != "4.0.1":
            raise ValueError("Use pocket-tts 4.0.1 para o perfil 24L")
        os.environ["HF_HUB_OFFLINE"] = "1"
        from pocket_tts import TTSModel

        variante = {"pt": "portuguese_24l", "en": "english_2026-09_24l"}[idioma]
        self.modelo = TTSModel.load_model(language=variante)
        self.estado = self.modelo.get_state_for_audio_prompt(perfil)
        self.id_modelo = (
            f"pocket-4.0.1-{variante}-"
            + hashlib.sha256(perfil.read_bytes()).hexdigest()
        )

    def sintetizar(self, texto, velocidade, semente):
        import torch

        with torch.random.fork_rng(devices=[]), torch.inference_mode():
            torch.manual_seed(semente)
            y = (
                self.modelo.generate_audio(self.estado, texto, copy_state=True)
                .cpu()
                .numpy()
                .reshape(-1)
            )
        if velocidade != 1:
            y = np.interp(np.arange(0, len(y), velocidade), np.arange(len(y)), y)
        return y.astype(np.float32), self.modelo.sample_rate


def motor_local(lang):
    modo = os.getenv(
        "ESTUDIO_MOTOR_" + lang.upper(), "supertonic" if lang == "pt" else "kokoro"
    )
    if modo not in ("pocket", "supertonic", "kokoro"):
        raise ValueError("Motor de produção inválido")
    return modo


def aviso_tomada(lang):
    """O Kokoro ignora a semente: regravar pode devolver a mesma entonação."""
    if motor_local(lang) == KokoroTTS.nome and not KokoroTTS.usa_semente:
        return (
            f"{lang.upper()}: em Perfis locais este canal usa o Kokoro, que ignora a semente. "
            "A nova tomada pode sair igual; ajuste o texto, a pronúncia ou a velocidade."
        )
    return None


def narrador(modo, lang):
    base = Path(os.getenv("ESTUDIO_MODELOS", "modelos"))
    # Só o ambiente local seleciona o perfil. O roteiro não controla caminhos ou motores.
    if modo == "local":
        modo = motor_local(lang)
    if modo == "pocket":
        perfil = base / f"{lang}.safetensors"
        if not perfil.is_file():
            raise ValueError(f"Perfil Pocket autorizado ausente: {perfil}")
        return Pocket24(lang, perfil)
    if modo in ("supertonic", "kokoro"):
        cfg = {"motor": modo}
        if modo == "kokoro":
            cfg["lang"] = "pt-br" if lang == "pt" else "en-us"
        voz = os.getenv("ESTUDIO_VOZ_" + lang.upper())
        if voz:
            cfg["voz"] = voz
        return criar_motor(cfg, lang, base)
    if modo == "teste":
        return criar_motor({"motor": "sintetico"}, lang)
    raise ValueError("Modo de voz inválido")
