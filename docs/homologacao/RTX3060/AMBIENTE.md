# Ambiente local e reprodução das medições

**RTX3060 · Windows · 25/12/2026**  
Clone local de auditoria.git com origin apontando para a cópia local. Reservar para consulta e testes.

Python 3.12.13 x64 gerenciado pelo uv em python, ambiente .venv e pacotes de requirements.txt, requirements-pocket.txt e requirements-voz.txt. Perfis de voz em modelos, pesos Pocket em hf. [Inventário final](evidencias/ambiente.txt) e [pip check](evidencias/pip-check.txt). O arquivo versoes.txt foi coletado durante a instalação e é parcial.

FFmpeg 9.0.2 vem de imageio-ffmpeg. PyAV lê os metadados. Não foi necessário instalar FFmpeg global, FFprobe, gh ou CUDA Toolkit. Python 3.14 preservado. O .bat do projeto procura py -3.12 e uma .venv dentro do clone. Nesta máquina usar uma sessão dedicada do PowerShell com o ambiente externo abaixo.

```powershell
$r="C:\workspace\EstudioIA\homologacao\RTX3060"
$env:UV_PYTHON_INSTALL_DIR="$r\python"
$env:UV_PYTHON_BIN_DIR="$r\bin"
$env:UV_CACHE_DIR="$r\cache"
$env:TEMP=$env:TMP="$r\tmp"
$env:HF_HOME="$r\hf"
$env:ESTUDIO_DADOS="$r\dados"
$env:ESTUDIO_MODELOS="$r\modelos"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:HF_HUB_DISABLE_XET='1'
$env:HF_HUB_DISABLE_SYMLINKS_WARNING='1'
$env:TORCH_HOME="$r\torch"
$p="$r\.venv\Scripts\python.exe"
$l="$r\evidencias"
$src="$r\referencia"

Set-Location $src
$env:HF_HUB_OFFLINE='1'
& $p -m pip check
& $p -m estudio verificar
```

Para repetir a suíte, usar pastas novas em ESTUDIO_DADOS e ESTUDIO_MODELOS durante o teste e executar `& $p -m pytest -q -p no:cacheprovider`. Restaurar as variáveis acima antes de testar vozes reais.

## Reprodução do ensaio curto

Trechos executados em memória fora dos fontes. Cada chamada usa um processo novo. O primeiro registro (run 0) é aquecimento. O pico é PeakWorkingSetSize do processo em Windows x64 até a leitura, incluindo bibliotecas e excluindo subprocessos. O hash considera o vetor de áudio bruto.

```powershell
$env:ESTUDIO_VOZ_PT='M1'
$env:ESTUDIO_VOZ_EN='af_heart'
$bench=@'
import time,json,sys,os,hashlib,ctypes
from pathlib import Path
from estudio.narracao import narrador
from time import perf_counter as clock
def peak():
 a=(ctypes.c_uint64*10)()
 assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(a),80)
 return round(a[1]/1048576,1)
motor,lang=sys.argv[1:]
text=json.loads(Path("estudio/exemplos/lua.json").read_text(encoding="utf8"))["cenas"][0]["texto"][lang]
t=clock(); m=narrador(motor,lang);load=clock()-t
for i in range(4):
 t=clock();y,sr=m.sintetizar(text,1.0,75);dt=clock()-t
 print(json.dumps(dict(motor=motor,lang=lang,run=i,text=text,load_s=round(load,4),s=round(dt,4),hz=sr,audio_s=round(len(y)/sr,4),rtf=round(dt*sr/len(y),4),peak_MiB=peak(),sha256=hashlib.sha256(y.tobytes()).hexdigest())),flush=True)
'@
$bench | & $p - supertonic pt
$bench | & $p - kokoro en
$bench | & $p - pocket pt
$bench | & $p - pocket en
```

## Reprodução de vídeo

Usar sempre pasta nova. O segundo processamento Pocket reutiliza as falas do primeiro. A medição começa após a importação e validação do roteiro, abrangendo a chamada completa nos dois idiomas. A chamada não publica vídeos.

```powershell
$env:ESTUDIO_DADOS=Join-Path $r ('rodada-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
$video=@'
import json,time,os,sys
from pathlib import Path
from estudio.producao import produzir
from estudio.episodio import Episodio
ep=Episodio.model_validate_json(Path("estudio/exemplos/lua.json").read_bytes())
mode,run=sys.argv[1:]
base=Path(os.environ["ESTUDIO_DADOS"])
start=time.perf_counter()
out=produzir(ep,base/run,modo=mode,cache=base/("cache-"+mode))
print(json.dumps(dict(run=run,s=round(time.perf_counter()-start,3),qc={k:{n:v for n,v in f['qc'].items() if n!='voz'} for k,f in out.items()})),flush=True)
'@
$video | & $p - teste previa30
$video | & $p - pocket completo60
$video | & $p - pocket cache60
```

## Integridade da referência

O Git marcou producao/instalar.bat e producao/produzir.bat desde a primeira leitura após o clone. Ambos estão armazenados com CRLF no índice e no disco, enquanto a regra de texto normaliza a comparação. Os hashes brutos coincidiram com HEAD. Nenhuma correção foi aplicada. Conferir [arquivos](evidencias/hashes.csv) e [pesos Pocket](evidencias/pesos-pocket.csv). O inventário deste Windows não garante que os mesmos binários rodem na outra CPU.
