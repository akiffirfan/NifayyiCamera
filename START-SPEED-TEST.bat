@echo off
title Camera box speed test (about 30 minutes)
cd /d "%~dp0"
echo Starting. The first time this can take two minutes. Please wait.
python\python.exe app\speed_test.py %*
echo.
pause
