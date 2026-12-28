@echo off
title Connection check (cable, recorder, pictures)
cd /d "%~dp0"
echo Starting. The first time this can take two minutes. Please wait.
python\python.exe app\check_connection.py %*
echo.
pause
