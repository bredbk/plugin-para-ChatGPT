import os
import subprocess
import uuid
from pathlib import Path


def stable_diffusion_root():
    raw = os.environ.get("PROJETO4_STABLE_DIFFUSION_ROOT")
    if not raw:
        raise RuntimeError("Defina PROJETO4_STABLE_DIFFUSION_ROOT para a pasta que contém sd-cli.exe e models/.")
    root = Path(raw).expanduser().resolve(strict=True)
    required = [
        root / "sd-cli.exe",
        root / "models/diffusion_models/wan2.1_t2v_1.3B_fp16.safetensors",
        root / "models/text_encoders/umt5-xxl-encoder-Q4_K_M.gguf",
        root / "models/vae/wan_2.1_vae.safetensors",
    ]
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        raise FileNotFoundError("Arquivos Wan ausentes: " + ", ".join(missing))
    return root, required


class KitsuneVulkanPortable:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "prompt": ("STRING", {"multiline": True, "default": "anime scene, gentle movement, consistent character"}),
            "seed": ("INT", {"default": 421, "min": 0, "max": 2147483647}),
            "steps": ("INT", {"default": 20, "min": 1, "max": 30}),
        }}

    CATEGORY = "Projeto 4 / experimental"
    FUNCTION = "generate"
    RETURN_TYPES = ("IMAGE",)

    def generate(self, prompt, seed, steps):
        import av
        import numpy as np
        import torch
        import folder_paths

        root, files = stable_diffusion_root()
        if not 0 <= int(seed) <= 2147483647:
            raise ValueError("Seed fora do intervalo aceito.")
        if not 1 <= int(steps) <= 30:
            raise ValueError("Steps deve ficar entre 1 e 30.")
        out = Path(folder_paths.get_output_directory()) / ("projeto4_wan_" + uuid.uuid4().hex + ".webm")
        cmd = [
            str(files[0]), "-M", "vid_gen",
            "--backend", "diffusion=vulkan0,te=cpu,vae=vulkan0",
            "--max-vram", "5", "--offload-to-cpu", "--mmap",
            "--diffusion-model", str(files[1]), "--t5xxl", str(files[2]), "--vae", str(files[3]),
            "--vae-tiling", "--vae-tile-size", "128x128",
            "--video-frames", "5", "-W", "192", "-H", "256",
            "--steps", str(int(steps)), "--cfg-scale", "5", "--flow-shift", "5",
            "--sampling-method", "euler", "-t", "4", "-s", str(int(seed)),
            "-p", prompt, "-o", str(out),
        ]
        log_path = out.with_suffix(".log")
        with log_path.open("wb") as log:
            subprocess.run(cmd, cwd=root, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1800)
        with av.open(str(out)) as video:
            frames = [frame.to_ndarray(format="rgb24") for frame in video.decode(video=0)]
        if len(frames) != 5:
            raise RuntimeError(f"Esperados 5 quadros do diagnóstico Wan; recebidos {len(frames)}. Consulte {log_path}.")
        return (torch.from_numpy(np.stack(frames)).float() / 255.0,)


NODE_CLASS_MAPPINGS = {"KitsuneVulkanPortable": KitsuneVulkanPortable}
NODE_DISPLAY_NAME_MAPPINGS = {"KitsuneVulkanPortable": "Projeto 4 Wan Vulkan V2 (diagnóstico)"}
