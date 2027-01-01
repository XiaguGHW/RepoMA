@echo off
rem Starts the Bosch Assembly Assistant.
rem All program files are in the folder "program" next to this file.
if exist "%~dp0program\Bosch_Assembly_Assistant.bat" goto start
echo.
echo   Der Ordner "program" fehlt. Bitte die ZIP-Datei zuerst vollstaendig entpacken.
echo   The folder "program" is missing. Please extract the ZIP file completely first.
echo.
pause
exit /b 1
:start
call "%~dp0program\Bosch_Assembly_Assistant.bat" %*
exit /b %errorlevel%
