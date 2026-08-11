@echo off
setlocal
cd /d "%~dp0\..\.."

echo School Report System - unauthorised teacher API request
echo Request: GET http://127.0.0.1:8000/api/reports
echo Teacher key: deliberately omitted
echo Expected result: HTTP 403 and Teacher access required.
echo.

curl.exe --silent --show-error -i --max-time 5 http://127.0.0.1:8000/api/reports
set "CURL_RESULT=%errorlevel%"

echo.
if not "%CURL_RESULT%"=="0" (
  echo The server could not be reached. Start START.bat first.
)

if not defined EVIDENCE_NO_PAUSE pause
exit /b %CURL_RESULT%
