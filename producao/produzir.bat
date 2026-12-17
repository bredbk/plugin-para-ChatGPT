@echo off
rem Uso: produzir.bat episodios\masha.json pt [--amostra] [--forcar]
cd /d "%~dp0"
.venv\Scripts\python.exe produzir.py %*
