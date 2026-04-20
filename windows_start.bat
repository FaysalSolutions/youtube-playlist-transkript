@echo off
setlocal
cd /d "%~dp0"

echo ================================
echo YouTube-Playlist zu Text
echo ================================
echo.

set "PYTHON_CMD="
where py >nul 2>&1 && set "PYTHON_CMD=py"
if not defined PYTHON_CMD (
    where python >nul 2>&1 && set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    echo Python wurde nicht gefunden.
    echo Bitte Python installieren und dabei "Add Python to PATH" aktivieren.
    pause
    exit /b 1
)

set "PLAYLIST_URL=%~1"
if "%PLAYLIST_URL%"=="" (
    set /p PLAYLIST_URL=Bitte YouTube-Playlist-URL einfuegen: 
)

if "%PLAYLIST_URL%"=="" (
    echo Keine URL eingegeben.
    pause
    exit /b 1
)

echo.
echo Installiere benoetigte Pakete ...
%PYTHON_CMD% -m pip install --upgrade pip
if errorlevel 1 goto :error
%PYTHON_CMD% -m pip install yt-dlp youtube-transcript-api
if errorlevel 1 goto :error

echo.
echo Starte Transkription ...
%PYTHON_CMD% playlist_transkript.py "%PLAYLIST_URL%"
if errorlevel 1 goto :error

echo.
echo Fertig. Die Dateien liegen im Ordner "output".
pause
exit /b 0

:error
echo.
echo Es ist ein Fehler aufgetreten.
pause
exit /b 1
