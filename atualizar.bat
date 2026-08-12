@echo off
chcp 65001 >nul
title RAP - Atualizar Painel da Receita (COGES/RO)
cd /d "%~dp0"
echo ============================================================
echo   RAP - Receita Analytics Preditiva  -  Atualizacao
echo   Contabilidade Geral do Estado de Rondonia
echo ============================================================
echo.
REM Usa o ambiente virtual se existir; senao, o Python do sistema.
if exist "venv\Scripts\python.exe" (
    set "PY=venv\Scripts\python.exe"
) else (
    set "PY=python"
)
"%PY%" atualizar.py
echo.
echo ------------------------------------------------------------
echo  Se apareceu CONCLUIDO COM SUCESSO, abra:  html\index.html
echo ------------------------------------------------------------
echo.
pause
