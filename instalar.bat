@echo off
chcp 65001 >nul
title RAP - Instalacao (executar uma unica vez)
cd /d "%~dp0"
echo ============================================================
echo   RAP - Instalacao do ambiente (executar 1 vez)
echo ============================================================
echo.
REM 1) Verifica se o Python esta instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] O Python NAO foi encontrado neste computador.
    echo.
    echo  Faca o seguinte:
    echo   1. Acesse  https://www.python.org/downloads/
    echo   2. Baixe o Python 3.11 ou superior.
    echo   3. Na instalacao, MARQUE a opcao "Add Python to PATH".
    echo   4. Depois de instalar, rode este Instalar.bat de novo.
    echo.
    pause
    exit /b 1
)
echo [OK] Python encontrado:
python --version
echo.
echo [1/3] Criando ambiente virtual (venv)...
python -m venv venv
echo [2/3] Atualizando o instalador de pacotes (pip)...
venv\Scripts\python.exe -m pip install --upgrade pip
echo [3/3] Instalando as bibliotecas necessarias...
venv\Scripts\python.exe -m pip install -r requirements.txt
echo.
echo ============================================================
echo   INSTALACAO CONCLUIDA!
echo   Agora coloque a planilha em  dados\Receita.xlsx
echo   e use o  Atualizar.bat
echo ============================================================
echo.
pause
