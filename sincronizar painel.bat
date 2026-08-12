@echo off
chcp 65001 >nul
title RAP - Sincronizar Painel (copiar dashboard + atualizar dados)
cd /d "%~dp0"
echo ============================================================
echo   RAP - Sincronizar Painel
echo   (copia o dashboard mais recente e regenera os dados)
echo ============================================================
echo.
if exist "venv\Scripts\python.exe" ( set "PY=venv\Scripts\python.exe" ) else ( set "PY=python" )
"%PY%" scripts\sincronizar_painel.py %*
echo.
pause
