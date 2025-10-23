@echo off
REM Script para executar Camera Viewer com ambiente virtual (Windows)

REM Verifica se o ambiente virtual existe
if not exist "venv\" (
    echo ❌ Ambiente virtual não encontrado!
    echo Execute primeiro: setup_venv.bat
    pause
    exit /b 1
)

REM Ativa o ambiente virtual
call venv\Scripts\activate.bat

REM Executa o programa
echo 🎥 Iniciando Camera Viewer...
python camera_viewer.py

REM Desativa o ambiente virtual ao sair
deactivate
pause
