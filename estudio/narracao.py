import hashlib
import os
import re
from importlib.util import find_spec
from importlib.metadata import version
from pathlib import Path

from .voz.audio import mudar_ritmo
from .voz.motores import KokoroTTS, criar_motor


RAIZ = Path(__file__).resolve().parents[1]
VARIANTE_POCKET = {"pt": "portuguese_24l", "en": "english_2026-09_24l"}
# Palavras comuns que o Pocket lê errado, com o som aprovado de ouvido. A legenda não muda.
LEITURAS = {"pt": {"bueiro": "bu-êro"}}


def leitura(texto, idioma):
    for palavra, som in LEITURAS.get(idioma, {}).items():
        texto = re.sub(rf"\b{palavra}(s?)\b",
                       lambda m: (som.capitalize() if m[0][0].isupper() else som) + m[1], texto, flags=re.I)
    return texto


class Pocket24:
    def __init__(self, idioma, perfil):
        if version("pocket-tts") != "4.0.1":
            raise ValueError("Use pocket-tts 4.0.1 para o perfil 24L")
        os.environ["HF_HUB_OFFLINE"] = "1"
        import torch
        from pocket_tts import TTSModel

        variante = VARIANTE_POCKET[idioma]
        # pt.yaml ou en.yaml ao lado do perfil: pesos já baixados, sem o cache do Hugging Face.
        local = perfil.with_suffix(".yaml")
        self.idioma = idioma
        self.modelo = TTSModel.load_model(config=local) if local.is_file() else TTSModel.load_model(language=variante)
        # A biblioteca fixa um núcleo; dois reduzem o tempo em um terço e mais que isso não ajuda.
        # O número precisa ser fixo: ele muda o áudio gerado para a mesma semente.
        torch.set_num_threads(2)
        self.estado = self.modelo.get_state_for_audio_prompt(perfil)
        self.id_modelo = self._id = (
            f"pocket-4.0.1-{variante}-2n-"
            + hashlib.sha256(perfil.read_bytes()).hexdigest()
        )
        self._padrao = self.modelo.temp, self.modelo.sampler_decode_steps

    def configurar(self, temperatura=None, passos=None):
        """Controles do próprio modelo. Entram no cache, para uma mudança gerar fala nova."""
        t, p = self._padrao
        self.modelo.temp = t if temperatura is None else temperatura
        self.modelo.sampler_decode_steps = p if passos is None else passos
        self.variacao = "" if temperatura is None and passos is None else f"t{self.modelo.temp}-p{self.modelo.sampler_decode_steps}"

    def leitura(self, texto):
        return leitura(texto, self.idioma)

    def sintetizar(self, texto, velocidade, semente):
        import torch

        texto = self.leitura(texto)
        # Sem inference_mode aqui: a biblioteca decodifica o áudio em outra thread.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(semente)
            y = (
                self.modelo.generate_audio(self.estado, texto, copy_state=True)
                .cpu()
                .numpy()
                .reshape(-1)
            )
        sr = self.modelo.sample_rate
        return mudar_ritmo(y, sr, velocidade), sr


def motor_local(lang):
    # Escolha do dono em 22/12/2026, ouvindo as amostras: rafael (PT) e alba (EN).
    modo = os.getenv("ESTUDIO_MOTOR_" + lang.upper(), "pocket")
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


def pasta_modelos():
    return Path(os.getenv("ESTUDIO_MODELOS") or RAIZ / "modelos").resolve()


def pesos_pocket(variante):
    """Origens dos pesos e do tokenizador, lidas da configuração da própria biblioteca."""
    pasta = Path(find_spec("pocket_tts").origin).parent
    cfg = (pasta / f"config/{variante}.yaml").read_text(encoding="utf8")
    return re.findall(r"(?:weights_path_without_voice_cloning|tokenizer_path): (hf://\S+)", cfg)


def _no_cache(origem):
    os.environ["HF_HUB_OFFLINE"] = "1"
    from huggingface_hub import try_to_load_from_cache

    caminho, revisao = origem.removeprefix("hf://").split("@")
    dono, repo, arquivo = caminho.split("/", 2)
    return isinstance(try_to_load_from_cache(f"{dono}/{repo}", arquivo, revision=revisao), str)


def conferir_voz(modo, lang):
    """Diz o que falta para este idioma antes de gastar tempo produzindo."""
    if modo == "teste":
        return
    motor = motor_local(lang) if modo == "local" else modo
    base = pasta_modelos()
    voz = os.getenv("ESTUDIO_VOZ_" + lang.upper())
    pacotes, arquivos = {
        "supertonic": (["onnxruntime"], ["s3/onnx/tts.json", f"s3/voice_styles/{voz or 'M1'}.json"]),
        "kokoro": (["kokoro_onnx"], ["kokoro/kokoro-v1.0.onnx", "kokoro/voices-v1.0.bin"]),
        "pocket": (["pocket_tts"], [f"{lang}.safetensors"]),
    }[motor]
    faltam = [str(base / a) for a in arquivos if not (base / a).is_file()]
    if faltam:
        raise ValueError(
            f"Voz {lang.upper()} ({motor}): "
            + ("Perfil Pocket autorizado ausente" if motor == "pocket" else "faltam arquivos")
            + ": " + ", ".join(faltam) + f". Baixe com python -m estudio baixar-vozes {motor}"
        )
    if any(find_spec(p) is None for p in pacotes):
        raise ValueError(
            f"Voz {lang.upper()} ({motor}): instale com "
            + ("pip install -r requirements-pocket.txt" if motor == "pocket" else "pip install -r requirements-voz.txt")
        )
    if motor == "pocket" and not (base / f"{lang}.yaml").is_file() and not all(map(_no_cache, pesos_pocket(VARIANTE_POCKET[lang]))):
        raise ValueError(f"Voz {lang.upper()} (pocket): faltam os pesos. "
                         "Baixe com python -m estudio baixar-vozes pocket")


def narrador(modo, lang):
    base = pasta_modelos()
    conferir_voz(modo, lang)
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
