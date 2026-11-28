@echo off
chcp 65001 >nul
title Agent marches publics AFI
cd /d "%~dp0app"
echo Demarrage de l'application (laisser cette fenetre ouverte)...
set "PORT=8000"
echo %* | find "--env" >nul && set "PORT=8001"
start "" "http://localhost:%PORT%"
"%LOCALAPPDATA%\afi-agent\venv\Scripts\python.exe" -X utf8 lancer.py %*
pause
