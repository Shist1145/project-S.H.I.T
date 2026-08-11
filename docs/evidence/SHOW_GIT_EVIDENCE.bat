@echo off
setlocal
cd /d "%~dp0\..\.."

echo School Report System - local Git preservation evidence
echo.
git status -sb
echo.
git show -s --format="Full commit: %%H%%nShort commit: %%h%%nDate: %%ad%%nMessage: %%s" 00100b5
if errorlevel 1 goto failed
echo.
echo Remote-tracking branches containing 00100b5:
git branch -r --contains 00100b5
echo.
echo This proves the saved local origin/main state from the last successful push/fetch.
echo The GitHub webpage is still the preferred screenshot for live online evidence.

if not defined EVIDENCE_NO_PAUSE pause
exit /b 0

:failed
echo.
echo Git evidence command failed. Do not use this as proof of commit 00100b5.
if not defined EVIDENCE_NO_PAUSE pause
exit /b 1
