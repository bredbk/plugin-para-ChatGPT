"""Monta entregas/GatoDrama-Producao-v1.zip a partir do repositório.

Uso: python producao/empacotar.py
"""
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROD = RAIZ / "producao"
KIT = RAIZ / "docs" / "relatorios" / "gatodrama-masha-m1"
DESTINO = RAIZ / "entregas" / "GatoDrama-Producao-v1.zip"
PASTA = "GatoDrama-Producao-v1/"

arquivos = {
    "LEIAME.md": PROD / "LEIAME.md",
    "requirements.txt": PROD / "requirements.txt",
    "instalar.bat": PROD / "instalar.bat",
    "produzir.bat": PROD / "produzir.bat",
    "produzir.py": PROD / "produzir.py",
    "gatos_sync.py": PROD / "gatos_sync.py",
    "mix_sync.py": PROD / "mix_sync.py",
    "verificar.py": KIT / "verificar.py",
    "pesos.sha256": KIT / "pesos.sha256",
    "episodios/masha.json": RAIZ / "estudio" / "exemplos" / "masha.json",
    "tests/test_voz.py": RAIZ / "tests" / "test_voz.py",
    "estudio/__init__.py": RAIZ / "estudio" / "__init__.py",
    "s3/COPIE_OS_PESOS_AQUI.txt": None,
}
for p in sorted((RAIZ / "estudio" / "voz").glob("*")):
    if p.suffix in (".py", ".md"):
        arquivos[f"estudio/voz/{p.name}"] = p

DESTINO.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(DESTINO, "w", zipfile.ZIP_DEFLATED) as z:
    for nome, origem in sorted(arquivos.items()):
        info = zipfile.ZipInfo(PASTA + nome, date_time=(2026, 12, 17, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        if origem is None:
            dados = ("Copie aqui a pasta onnx\\ inteira e voice_styles\\M1.json do kit "
                     "(C:\\workspace\\Vozes-RX580\\s3). Veja o LEIAME.md.\r\n").encode()
        else:
            dados = origem.read_bytes()
        z.writestr(info, dados)
print(DESTINO, f"{DESTINO.stat().st_size / 1024:.0f} KB", len(arquivos), "arquivos")
