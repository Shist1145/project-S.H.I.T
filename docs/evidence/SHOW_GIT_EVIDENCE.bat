@echo off
setlocal
cd /d "%~dp0\..\.."

set "SPRINT3_COMMIT=00100b57f38d2b4a54421493be83573058049223"
set "SPRINT4_COMMIT=15103c68329000121418a38f279fa487db9c09d1"

echo School Report System - GitHub preservation evidence
echo.
git fetch --quiet origin
if errorlevel 1 goto failed

git status -sb
echo.
echo Sprint 3 and remediation code:
git show -s --format="Full commit: %%H%%nShort commit: %%h%%nDate: %%ad%%nMessage: %%s" %SPRINT3_COMMIT%
if errorlevel 1 goto failed
echo.
echo Final Sprint 4 technical code:
git show -s --format="Full commit: %%H%%nShort commit: %%h%%nDate: %%ad%%nMessage: %%s" %SPRINT4_COMMIT%
if errorlevel 1 goto failed
echo.

git merge-base --is-ancestor %SPRINT4_COMMIT% origin/main
if errorlevel 1 goto failed

set "SPRINT3_REMOTE="
for /f %%H in ('git rev-parse origin/sprint-3-remediation 2^>nul') do set "SPRINT3_REMOTE=%%H"
if not defined SPRINT3_REMOTE goto failed
if /I not "%SPRINT3_REMOTE%"=="%SPRINT3_COMMIT%" goto failed

echo Verified: origin/main contains %SPRINT4_COMMIT%.
echo Verified: origin/sprint-3-remediation points to %SPRINT3_COMMIT%.
echo The exact 31 July pre-remediation snapshot has evidence records but no separate Git commit.

if not defined EVIDENCE_NO_PAUSE pause
exit /b 0

:failed
echo.
echo Git evidence command failed. Do not use this as remote preservation proof.
if not defined EVIDENCE_NO_PAUSE pause
exit /b 1
