@echo off
rem One-click start for the Bosch Assembly Assistant.
rem Finds a Python that has the required packages - also inside conda
rem environments, without "conda activate" - remembers it, starts the
rem program and opens the browser. Rules, materials and chats are kept.
rem Checks that Px (RB Local Proxy Manager, 127.0.0.1:3128) is running,
rem because the Bosch proxy refuses Python without it (HTTP 407).
rem Messages in German, English or Chinese: launcher_messages.txt (UTF-8),
rem language = the program's GUI language, else the Windows language.
rem
rem Optional overrides:
rem   set WORKBENCH_PYTHON=C:\path\to\python.exe   (use exactly this Python)
rem   WORKBENCH_PROXY=... in .env                   (no Px check)
rem   Bosch_Assembly_Assistant.bat --port 8877
setlocal
cd /d "%~dp0"
chcp 65001 >nul
title Bosch Assembly Assistant
set "CHECK=import fastapi, uvicorn, fitz"
set "STATE=%~dp0AI_Bot_State"
if defined WORKBENCH_STATE_DIR set "STATE=%WORKBENCH_STATE_DIR%"
set "SAVED=%STATE%\python_path.txt"
set "MSGS=%~dp0launcher_messages.txt"
set "PX=http://127.0.0.1:3128"
set "PY="

rem ---- language: GUI setting of the program, else Windows -----------------
set "UILANG="
if exist "%STATE%\workbench_settings.json" findstr /r /c:"language.: *.zh." "%STATE%\workbench_settings.json" >nul 2>nul && set "UILANG=zh"
if not defined UILANG if exist "%STATE%\workbench_settings.json" findstr /r /c:"language.: *.en." "%STATE%\workbench_settings.json" >nul 2>nul && set "UILANG=en"
if not defined UILANG if exist "%STATE%\workbench_settings.json" findstr /r /c:"language.: *.de." "%STATE%\workbench_settings.json" >nul 2>nul && set "UILANG=de"
if defined UILANG goto proxycheck
set "SYSLANG="
for /f "delims=" %%L in ('powershell -NoProfile -Command "[cultureinfo]::CurrentUICulture.TwoLetterISOLanguageName" 2^>nul') do set "SYSLANG=%%L"
set "UILANG=en"
if /i "%SYSLANG%"=="de" set "UILANG=de"
if /i "%SYSLANG%"=="zh" set "UILANG=zh"

:proxycheck
rem ---- Px: needed for Bosch Farm and for installing packages ---------------
set "PXUP="
if exist "%~dp0.env" findstr /b /c:"WORKBENCH_PROXY=" "%~dp0.env" >nul 2>nul && goto ownproxy
:pxagain
powershell -NoProfile -Command "try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('127.0.0.1', 3128); $c.Close(); exit 0 } catch { exit 1 }" >nul 2>nul && set "PXUP=1"
if defined PXUP goto pxfound
echo.
call :say px_missing_1
call :say px_missing_2
call :say px_missing_3
call :say px_choice
choice /c RCQ /n
if errorlevel 3 exit /b 1
if errorlevel 2 goto proxyok
goto pxagain
:ownproxy
rem A proxy set in .env is used by the program; let pip use it too.
for /f "usebackq tokens=1,* delims==" %%A in (`findstr /b /c:"WORKBENCH_PROXY=" "%~dp0.env"`) do set "PIP_PROXY=%%~B"
set "PXUP=1"
goto proxyok
:pxfound
call :say px_ok
rem pip and other tools in this window use Px as well
set "PIP_PROXY=%PX%"
:proxyok

call :say searching

rem 1) Explicit choice
if defined WORKBENCH_PYTHON call :try "%WORKBENCH_PYTHON%"
if defined PY goto run

rem 2) The Python found last time
if not exist "%SAVED%" goto venv
set /p REMEMBERED=<"%SAVED%"
call :try "%REMEMBERED%"
if defined PY goto run

:venv
rem 3) A virtual environment next to or above this folder
call :try "%~dp0.venv\Scripts\python.exe"
if defined PY goto run
call :try "%~dp0..\.venv\Scripts\python.exe"
if defined PY goto run

rem 4) Python on PATH (also an already activated conda environment)
for /f "delims=" %%P in ('where python 2^>nul') do if not defined PY call :try "%%~P"
if defined PY goto run

rem 5) Every conda environment that conda has registered for this user
if not exist "%USERPROFILE%\.conda\environments.txt" goto condaroots
for /f "usebackq delims=" %%E in ("%USERPROFILE%\.conda\environments.txt") do if not defined PY call :try "%%~E\python.exe"
if defined PY goto run

:condaroots
rem 6) Usual conda / Anaconda / Miniforge install folders
for %%R in ("%USERPROFILE%\anaconda3" "%USERPROFILE%\miniconda3" "%USERPROFILE%\miniforge3" "%USERPROFILE%\mambaforge" "%LOCALAPPDATA%\anaconda3" "%LOCALAPPDATA%\miniconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3") do if not defined PY call :tryroot "%%~R"
if defined PY goto run

rem 7) py launcher
for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do if not defined PY call :try "%%~P"
if defined PY goto run

goto nopython

:run
for %%D in ("%PY%") do set "PYDIR=%%~dpD"
set "PYDIR=%PYDIR:~0,-1%"
rem A conda environment (or a .venv made from conda) works without "conda activate"
rem once the conda DLL folders are on PATH.
call :condapath "%PYDIR%"
if not exist "%STATE%" mkdir "%STATE%" >nul 2>nul
> "%SAVED%" echo %PY%
call :say using
echo   %PY%
call :say keep_open
echo.
"%PY%" "%~dp0chat_workbench.py" %*
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
call :say start_failed
pause
exit /b 1

:nopython
echo.
call :say none_found
echo.
call :say option_a
echo        conda activate NAME
echo        "%~f0"
call :say option_a_2
call :say option_b
call :say option_b_2
echo.
call :get create_question QUESTION
choice /c YN /m "%QUESTION%"
if errorlevel 2 goto failed
set "BASEPY="
for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do if not defined BASEPY call :anypython "%%~P"
if not defined BASEPY for /f "delims=" %%P in ('where python 2^>nul') do if not defined BASEPY call :anypython "%%~P"
if not defined BASEPY for %%R in ("%USERPROFILE%\anaconda3" "%USERPROFILE%\miniconda3" "%USERPROFILE%\miniforge3" "%USERPROFILE%\mambaforge" "%LOCALAPPDATA%\anaconda3" "%LOCALAPPDATA%\miniconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3") do if not defined BASEPY call :anypython "%%~R\python.exe"
if defined BASEPY goto makevenv
call :say no_python3
goto failed
:makevenv
call :say installing
if not defined PXUP call :say install_without_px
for %%D in ("%BASEPY%") do set "BASEDIR=%%~dpD"
set "BASEDIR=%BASEDIR:~0,-1%"
call :condapath "%BASEDIR%"
"%BASEPY%" -m venv "%~dp0.venv" || goto failed
"%~dp0.venv\Scripts\python.exe" -m pip install -r "%~dp0requirements.txt" || goto failed
call :try "%~dp0.venv\Scripts\python.exe"
if defined PY goto run
goto failed

rem ---- helpers ------------------------------------------------------------
:say
rem Print the message KEY in the chosen language (English if missing).
set "SAID="
if exist "%MSGS%" for /f "usebackq tokens=1,* delims==" %%A in (`findstr /b /c:"%UILANG%.%~1=" "%MSGS%"`) do (
  echo(%%B
  set "SAID=1"
)
if not defined SAID if exist "%MSGS%" for /f "usebackq tokens=1,* delims==" %%A in (`findstr /b /c:"en.%~1=" "%MSGS%"`) do (
  echo(%%B
  set "SAID=1"
)
if not defined SAID echo %~1
exit /b 0

:get
rem Put the message KEY into the variable NAME.
set "%~2=%~1"
if exist "%MSGS%" for /f "usebackq tokens=1,* delims==" %%A in (`findstr /b /c:"en.%~1=" "%MSGS%"`) do set "%~2=%%B"
if exist "%MSGS%" for /f "usebackq tokens=1,* delims==" %%A in (`findstr /b /c:"%UILANG%.%~1=" "%MSGS%"`) do set "%~2=%%B"
exit /b 0

:condapath
rem Put the conda DLL folders of a conda Python - or of the conda Python a .venv was made from - on PATH.
set "CONDAHOME="
if exist "%~1\conda-meta" set "CONDAHOME=%~1"
if not defined CONDAHOME if exist "%~1\..\pyvenv.cfg" for /f "usebackq tokens=1,* delims== " %%A in ("%~1\..\pyvenv.cfg") do if /i "%%A"=="home" set "VHOME=%%B"
if not defined CONDAHOME if defined VHOME if exist "%VHOME%\conda-meta" set "CONDAHOME=%VHOME%"
set "VHOME="
if defined CONDAHOME set "PATH=%CONDAHOME%;%CONDAHOME%\Library\mingw-w64\bin;%CONDAHOME%\Library\usr\bin;%CONDAHOME%\Library\bin;%CONDAHOME%\Scripts;%PATH%"
exit /b 0

:try
rem Accept a python.exe only if it exists and imports the required packages.
if "%~1"=="" exit /b 1
if not exist "%~1" exit /b 1
setlocal
set "CAND=%~1"
for %%D in ("%CAND%") do set "CDIR=%%~dpD"
set "CDIR=%CDIR:~0,-1%"
if exist "%CDIR%\conda-meta" set "PATH=%CDIR%;%CDIR%\Library\mingw-w64\bin;%CDIR%\Library\usr\bin;%CDIR%\Library\bin;%CDIR%\Scripts;%PATH%"
if not exist "%CDIR%\conda-meta" call :condapath "%CDIR%"
"%CAND%" -c "%CHECK%" >nul 2>nul
if errorlevel 1 (
  endlocal
  exit /b 1
)
endlocal & set "PY=%~1"
exit /b 0

:tryroot
if not exist "%~1" exit /b 1
if exist "%~1\envs" for /d %%E in ("%~1\envs\*") do if not defined PY call :try "%%~E\python.exe"
if not defined PY call :try "%~1\python.exe"
exit /b 0

:anypython
if not exist "%~1" exit /b 1
setlocal
call :condapath "%~dp1."
"%~1" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 (
  endlocal
  exit /b 1
)
endlocal & set "BASEPY=%~1"
exit /b 0
