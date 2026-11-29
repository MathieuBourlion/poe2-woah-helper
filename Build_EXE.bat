@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (set "PY=python") else (set "PY=py")
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto fail
%PY% -m PyInstaller --noconfirm --clean --onefile --noupx --windowed --name PoE2_Leveling_Assistant --icon assistant.ico --add-data "guide.json;." --add-data "logo.png;." --add-data "assistant.ico;." assistant.py
if errorlevel 1 goto fail
 echo EXE ready: dist\PoE2_Leveling_Assistant.exe
explorer "%~dp0dist"
pause
exit /b 0
:fail
echo Build failed. Copy the error above.
pause
exit /b 1
