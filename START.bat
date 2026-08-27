@echo off
setlocal
cd /d "%~dp0"

if defined SCHOOL_REPORT_CHECK_ONLY goto find_python

REM Open the pages if this server is already running.
powershell -NoProfile -Command "try { $page = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/student' -TimeoutSec 2; if ($page.Content -like '*Student Report Page*') { exit 0 }; exit 1 } catch { exit 1 }"
if %errorlevel%==0 goto open_pages

:find_python
REM Find a working Python command.
set "PYTHON_CMD="
set "PYTHON_PATH="

if defined SCHOOL_REPORT_PYTHON if exist "%SCHOOL_REPORT_PYTHON%" (
  "%SCHOOL_REPORT_PYTHON%" -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PYTHON_PATH=%SCHOOL_REPORT_PYTHON%"
)

if defined PYTHON_PATH goto python_found

py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYTHON_CMD=py -3"

if not defined PYTHON_CMD (
  python -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
  for /d %%D in ("%LocalAppData%\Programs\Python\Python*") do (
    if exist "%%~fD\python.exe" (
      "%%~fD\python.exe" -c "import sys" >nul 2>nul
      if not errorlevel 1 set "PYTHON_PATH=%%~fD\python.exe"
    )
  )
)

if not defined PYTHON_CMD if not defined PYTHON_PATH (
  for /d %%D in ("%ProgramFiles%\Python*") do (
    if exist "%%~fD\python.exe" (
      "%%~fD\python.exe" -c "import sys" >nul 2>nul
      if not errorlevel 1 set "PYTHON_PATH=%%~fD\python.exe"
    )
  )
)

if not defined PYTHON_CMD if not defined PYTHON_PATH if defined ProgramFiles(x86) (
  for /d %%D in ("%ProgramFiles(x86)%\Python*") do (
    if exist "%%~fD\python.exe" (
      "%%~fD\python.exe" -c "import sys" >nul 2>nul
      if not errorlevel 1 set "PYTHON_PATH=%%~fD\python.exe"
    )
  )
)

if not defined PYTHON_CMD if not defined PYTHON_PATH (
  echo Python was not found.
  echo Install Python or set SCHOOL_REPORT_PYTHON to a valid python.exe.
  echo Then double-click START.bat again.
  if defined SCHOOL_REPORT_CHECK_ONLY exit /b 1
  pause
  exit /b 1
)

:python_found
if defined SCHOOL_REPORT_CHECK_ONLY (
  if defined PYTHON_PATH (
    "%PYTHON_PATH%" --version
  ) else (
    %PYTHON_CMD% --version
  )
  if errorlevel 1 exit /b 1
  echo Python launcher check passed.
  exit /b 0
)

REM Start the server in a new window.
if defined PYTHON_PATH (
  start "School Report Server" cmd /k ""%PYTHON_PATH%" "app\server.py""
) else (
  start "School Report Server" cmd /k %PYTHON_CMD% "app\server.py"
)
timeout /t 2 /nobreak >nul

REM Check that the correct server is working.
powershell -NoProfile -Command "try { $page = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/student' -TimeoutSec 5; if ($page.Content -like '*Student Report Page*') { exit 0 }; exit 1 } catch { exit 1 }"
if not %errorlevel%==0 (
  echo Server did not start on http://127.0.0.1:8000.
  echo Check the server window for the error message.
  pause
  exit /b 1
)

REM Open student page and teacher page.
:open_pages
if defined SCHOOL_REPORT_NO_BROWSER exit /b 0
start "" "http://127.0.0.1:8000/student"
start "" "http://127.0.0.1:8000/teacher"
