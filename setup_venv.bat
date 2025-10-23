@echo off
REM Script de configuração do ambiente virtual para Camera Viewer (Windows)

echo 🔧 Configurando ambiente virtual para Camera Viewer...

REM Verifica se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado. Por favor, instale Python 3.7 ou superior.
    pause
    exit /b 1
)

REM Remove venv existente se houver
if exist "venv\" (
    echo ⚠️  Ambiente virtual existente encontrado. Removendo...
    rmdir /s /q venv
)

REM Cria novo ambiente virtual
echo 📦 Criando ambiente virtual...
python -m venv venv

REM Ativa o ambiente virtual e instala dependências
echo 📥 Instalando dependências...
call venv\Scripts\activate.bat

REM Atualiza pip
python -m pip install --upgrade pip

REM Instala dependências do projeto
pip install -r requirements.txt

echo.
echo ✅ Ambiente virtual configurado com sucesso!
echo.
echo Para usar o ambiente virtual:
echo   venv\Scripts\activate
echo.
echo Para executar o programa:
echo   run.bat
echo.
echo Para desativar o ambiente virtual:
echo   deactivate
echo.
pause
