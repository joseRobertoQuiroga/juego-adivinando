@echo off
title Adivina_UdiNova_2026
cd /d "%~dp0"

echo ========================================
echo   Adivina_UdiNova_2026
echo   Iniciando servidor...
echo ========================================
echo.

echo [INFO] Sembrando datos iniciales...
python seed.py
echo.

echo [INFO] Levantando servidor...
start http://localhost:5000
python app.py

pause
