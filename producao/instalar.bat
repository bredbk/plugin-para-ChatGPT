@echo off
rem Instala o ambiente na pasta do pacote (Python 3.12 x64).
cd /d "%~dp0"
if not exist .venv py -3.12 -m venv .venv || goto erro
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto erro
.venv\Scripts\python.exe verificar.py || goto erro
.venv\Scripts\python.exe -m pytest -q tests || goto erro
echo.
echo Instalacao OK.
exit /b 0
:erro
echo.
echo Falhou. Veja a mensagem acima.
exit /b 1
