@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv || goto error
)
if not exist .venv\installed (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
  echo ready > .venv\installed
)
.venv\Scripts\python.exe app.py %* || goto error
exit /b 0
:error
echo Check that Python 3.12 x64 and its py launcher are installed.
pause
exit /b 1
