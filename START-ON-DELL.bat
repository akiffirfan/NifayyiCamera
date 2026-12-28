@echo off
title Dell laptop speed test (about 20 minutes)
cd /d "%~dp0"
echo Starting. The first time this can take two minutes. Please wait.
python\python.exe app\speed_test.py --live 3 4 5 6 8 %*
echo.
pause
