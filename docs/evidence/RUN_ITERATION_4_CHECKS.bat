@echo off
setlocal
cd /d "%~dp0\..\.."

echo School Report System - Iteration 4 working checks
echo.

set "PYTHON_CMD="
set "PYTHON_PATH="

if defined SCHOOL_REPORT_PYTHON if exist "%SCHOOL_REPORT_PYTHON%" (
  "%SCHOOL_REPORT_PYTHON%" -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PYTHON_PATH=%SCHOOL_REPORT_PYTHON%"
)

if not defined PYTHON_PATH (
  py -3 -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PYTHON_CMD=py -3"
)

if not defined PYTHON_CMD if not defined PYTHON_PATH (
  python -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD if not defined PYTHON_PATH (
  for /d %%D in ("%LocalAppData%\Programs\Python\Python*") do (
    if exist "%%~fD\python.exe" (
      "%%~fD\python.exe" -c "import sys" >nul 2>nul
      if not errorlevel 1 set "PYTHON_PATH=%%~fD\python.exe"
    )
  )
)

if not defined PYTHON_CMD if not defined PYTHON_PATH (
  echo FAIL - Python was not found.
  echo Set SCHOOL_REPORT_PYTHON to a valid python.exe and run this file again.
  goto failed
)

where node >nul 2>nul
if errorlevel 1 (
  echo FAIL - Node.js was not found.
  goto failed
)

echo [1/2] Running 25 Python tests...
if defined PYTHON_PATH (
  "%PYTHON_PATH%" -m unittest discover -s tests -p "test_*.py" -v 2>&1
) else (
  %PYTHON_CMD% -m unittest discover -s tests -p "test_*.py" -v 2>&1
)
if errorlevel 1 goto failed

echo.
echo [2/2] Running JavaScript syntax and Iteration 4 behaviour checks...
node tests\check_javascript.mjs
if errorlevel 1 goto failed

echo.
echo ============================================================
echo 29/29 PASS
echo 25 Python tests + 2 JavaScript syntax + 2 behaviour workflows
echo Temporary databases and upload folders were used.
echo ============================================================
goto finished

:failed
echo.
echo ============================================================
echo ITERATION 4 CHECKS DID NOT PASS - do not use as passing evidence.
echo ============================================================
if not defined EVIDENCE_NO_PAUSE pause
exit /b 1

:finished
if not defined EVIDENCE_NO_PAUSE pause
exit /b 0
