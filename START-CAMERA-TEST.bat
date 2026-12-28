@echo off
title Camera test (keep this window open)
cd /d "%~dp0"
echo Starting. The first time this can take two minutes. Please wait.
python\python.exe app\camera_test.py %*
echo.
pause
