@echo off
setlocal
pushd "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Python environment missing. Create venv and install requirements first.
  pause
  popd
  exit /b 2
)
"venv\Scripts\python.exe" -m local_agent menu
set "agentExit=%errorlevel%"
popd
exit /b %agentExit%
