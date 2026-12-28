@echo off
title Smart camera (keep this window open, it is counting)
cd /d "%~dp0"
echo Starting. The first time this can take two minutes. Please wait.
python\python.exe app\smart_camera.py %*
echo.
pause
