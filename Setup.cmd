@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
if exist "%PY%" goto launch
set "PY=%ProgramFiles%\Python312\python.exe"
if exist "%PY%" goto launch
py.exe -3.12 -I -B -c "import tomllib" >nul 2>&1
if not errorlevel 1 goto launcher
for /f "delims=" %%P in ('where.exe python.exe 2^>nul ^| findstr.exe /i /v WindowsApps') do (
    "%%P" -I -B -c "import sys;sys.exit(sys.version_info[:2]!=(3,12))" >nul 2>&1
    if not errorlevel 1 (
        set "PY=%%P"
        goto launch
    )
)
if not "%~1"=="" goto missing
echo Installing Python 3.12 for this Windows user...
winget.exe install --id Python.Python.3.12 --source winget --exact --scope user --silent --accept-source-agreements --accept-package-agreements
set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
if exist "%PY%" goto launch
:missing
echo Python 3.12 is required. Check Windows App Installer and Python, then retry.
set "result=1"
goto finish
:launch
"%PY%" -I -B -X utf8 "%~dp0install.py" %*
set "result=%errorlevel%"
goto finish
:launcher
py.exe -3.12 -I -B -X utf8 "%~dp0install.py" %*
set "result=%errorlevel%"
:finish
if not "%result%"=="0" echo Setup incomplete. See details above. Exit code %result%.
if "%~1"=="" pause
exit /b %result%
