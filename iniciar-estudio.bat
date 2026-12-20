@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || goto erro
)
if not exist ".venv\estudio-v2.ok" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto erro
  echo OK>".venv\estudio-v2.ok"
)
echo Painel local em http://127.0.0.1:8765
".venv\Scripts\python.exe" -m estudio painel || goto erro
exit /b
:erro
echo Confira Python 3.12 x64 e as instrucoes do README.
pause
exit /b 1
