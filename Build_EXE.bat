@echo off
setlocal
cd /d "%~dp0"
set "PY="
where python >nul 2>&1 && python --version >nul 2>&1 && set "PY=python"
if not defined PY where py >nul 2>&1 && py --version >nul 2>&1 && set "PY=py"
if not defined PY (
 echo Python was not found. Install Python 3, enable "Add Python to PATH", then run this file again.
 goto fail
)
%PY% -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
 echo Installing PyInstaller...
 %PY% -m pip install pyinstaller
 if errorlevel 1 goto fail
)
echo Building the standalone Windows application...
%PY% -m PyInstaller --noconfirm --clean --onefile --noupx --windowed --name PoE2_Leveling_Assistant --icon assistant.ico --add-data "guide.json;." --add-data "logo.png;." --add-data "assistant.ico;." assistant.py
if errorlevel 1 goto fail
echo.
echo EXE ready: dist\PoE2_Leveling_Assistant.exe
echo Share this EXE with players. They do not need Python or this repository.
explorer "%~dp0dist"
pause
exit /b 0
:fail
echo Build failed. Copy the error above.
pause
exit /b 1
