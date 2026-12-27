@echo off
rem Sauvegarde de BFTSim sur un PC Windows. Garde les 14 dernieres archives.
rem   windows-sauvegarde.bat                    sauvegarde maintenant, dans <projet>\sauvegardes
rem   windows-sauvegarde.bat D:\bftsim          sauvegarde maintenant, dans D:\bftsim
rem   windows-sauvegarde.bat installer          la meme chose chaque jour a 20:00
rem   windows-sauvegarde.bat installer D:\bftsim
rem   windows-sauvegarde.bat desinstaller       arrete la sauvegarde de chaque jour
setlocal
cd /d "%~dp0.."
set "PY=python"
if exist "venv\Scripts\python.exe" set "PY=%CD%\venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=%CD%\.venv\Scripts\python.exe"
if /i "%~1"=="installer" goto installer
if /i "%~1"=="desinstaller" goto desinstaller
set "DOSSIER=%~1"
if "%DOSSIER%"=="" set "DOSSIER=%CD%\sauvegardes"
"%PY%" -m bftsim3.admin sauvegarder "%DOSSIER%" --garder 14
if errorlevel 1 (
  echo ECHEC de la sauvegarde.
  exit /b 1
)
echo Sauvegarde faite dans "%DOSSIER%".
exit /b 0

:installer
set "DOSSIER=%~2"
if "%DOSSIER%"=="" set "DOSSIER=%CD%\sauvegardes"
schtasks /Create /F /SC DAILY /ST 20:00 /TN "BFTSim sauvegarde" /TR "\"%~f0\" \"%DOSSIER%\""
if errorlevel 1 exit /b 1
echo Sauvegarde chaque jour a 20:00 dans "%DOSSIER%", si le PC est allume et la session ouverte.
call "%~f0" "%DOSSIER%"
exit /b %errorlevel%

:desinstaller
schtasks /Delete /F /TN "BFTSim sauvegarde"
exit /b %errorlevel%
