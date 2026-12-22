"""Baixa os modelos de voz das fontes oficiais, em revisões fixas, para a pasta de modelos."""

import os
import re
import shutil
import urllib.request
from pathlib import Path

from .narracao import VARIANTE_POCKET, pasta_modelos

HF = "https://huggingface.co"
S3 = f"{HF}/Supertone/supertonic-3/resolve/3cadd1ee6394adea1bd021217a0e650ede09a323"
KOKORO = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
POCKET = f"{HF}/kyutai/pocket-tts-without-voice-cloning/resolve/a7056f505a4a8ca72d8b5fb1440071d6f1a35739"
VOZ_POCKET = {"pt": "rafael", "en": "alba"}


def arquivos(motor, vozes=None):
    """Pares (origem, destino relativo à pasta de modelos)."""
    if motor == "supertonic":
        nomes = [f"onnx/{n}" for n in ("duration_predictor.onnx", "text_encoder.onnx", "vector_estimator.onnx",
                                       "vocoder.onnx", "tts.json", "unicode_indexer.json")]
        nomes += [f"voice_styles/{s}{i}.json" for s in "MF" for i in range(1, 6)]
        return [(f"{S3}/{n}", f"s3/{n}") for n in nomes]
    if motor == "kokoro":
        return [(f"{KOKORO}/{n}", f"kokoro/{n}") for n in ("kokoro-v1.0.onnx", "voices-v1.0.bin")]
    if motor == "pocket":
        vozes = {**VOZ_POCKET, **(vozes or {})}
        return [(f"{POCKET}/languages/{VARIANTE_POCKET[l]}/embeddings/{v}.safetensors", f"{l}.safetensors")
                for l, v in vozes.items()]
    raise ValueError("Use supertonic, kokoro ou pocket")


def baixar_arquivo(url, destino, escrever=print):
    if destino.is_file():
        escrever(f"já existe: {destino.name}")
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".parte")
    try:
        with urllib.request.urlopen(url, timeout=60) as r, parcial.open("wb") as f:
            esperado = int(r.headers.get("Content-Length") or 0)
            shutil.copyfileobj(r, f, 1 << 20)
        if esperado and parcial.stat().st_size != esperado:
            raise ValueError(f"download incompleto: {destino.name}; tente de novo")
        parcial.replace(destino)  # um download interrompido nunca vira modelo
    finally:
        parcial.unlink(missing_ok=True)
    escrever(f"baixado: {destino.name} ({destino.stat().st_size / 1e6:.0f} MB)")


def _pesos_pocket(escrever):
    """Pesos e tokenizador vão para o cache do Hugging Face, onde o pocket-tts os procura."""
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    try:
        import pocket_tts
        from pocket_tts.utils.utils import download_if_necessary
    except ImportError as e:
        raise ValueError("instale antes com pip install -r requirements-pocket.txt") from e
    for variante in VARIANTE_POCKET.values():
        cfg = (Path(pocket_tts.__file__).parent / f"config/{variante}.yaml").read_text(encoding="utf8")
        for origem in re.findall(r"(?:weights_path_without_voice_cloning|tokenizer_path): (hf://\S+)", cfg):
            download_if_necessary(origem)
        escrever(f"pronto: pesos {variante}")


def baixar(motores=("supertonic", "kokoro"), escrever=print):
    base = pasta_modelos()
    itens = [i for m in motores for i in arquivos(m)]  # valida os nomes antes de baixar
    if "pocket" in motores:
        _pesos_pocket(escrever)
    for url, destino in itens:
        baixar_arquivo(url, base / destino, escrever)
    if "pocket" in motores:
        escrever("Atenção: a licença da voz rafael (PT) não está documentada. Confirme antes de publicar.")
    escrever(f"Modelos em {base}")
