@echo off
setlocal
cd /d "%~dp0\..\.."

echo School Report System - saved evidence checks
echo.

set "PYTHON_CMD="
set "PYTHON_PATH="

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
  echo FAIL - Python was not found.
  goto failed
)

where node >nul 2>nul
if errorlevel 1 (
  echo FAIL - Node.js was not found.
  goto failed
)

echo [1/2] Running 19 Python regression tests...
if defined PYTHON_PATH (
  "%PYTHON_PATH%" -m unittest discover -s tests -p "test_*.py" -v 2>&1
) else (
  %PYTHON_CMD% -m unittest discover -s tests -p "test_*.py" -v 2>&1
)
if errorlevel 1 goto failed

echo.
echo [2/2] Running 2 JavaScript syntax checks...
node tests\check_javascript.mjs
if errorlevel 1 goto failed

echo.
echo ============================================================
echo 21/21 PASS
echo 19 Python regression tests + 2 JavaScript syntax checks
echo Temporary databases and upload folders were used.
echo ============================================================
echo.
git show -s --format="Commit %%h - %%s" 00100b5 2>nul
goto finished

:failed
echo.
echo ============================================================
echo CHECKS DID NOT PASS - do not use this as passing evidence.
echo ============================================================
if not defined EVIDENCE_NO_PAUSE pause
exit /b 1

:finished
if not defined EVIDENCE_NO_PAUSE pause
exit /b 0
