@echo off
title MediControl - Servidor de Red
color 0A

echo.
echo ============================================================
echo 🏥 MediControl - Sistema de Gestion de Pacientes
echo ============================================================
echo.
echo Iniciando servidor para acceso en red...
echo.

cd /d "%~dp0"
python app.py

echo.
echo Servidor detenido. Presiona cualquier tecla para salir...
pause >nul
