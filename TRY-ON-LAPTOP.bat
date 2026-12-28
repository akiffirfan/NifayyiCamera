@echo off
title Trial on the laptop (about 6 minutes)
cd /d "%~dp0"
echo Starting. The first time this can take two minutes. Please wait.
python\python.exe app\speed_test.py --pretend normal %*
python\python.exe app\speed_test.py --pretend slow %*
echo.
pause
