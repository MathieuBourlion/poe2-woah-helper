@echo off
cd /d "%~dp0"
if exist "dist\PoE2_Leveling_Assistant.exe" (
 start "PoE2 Leveling Assistant" "dist\PoE2_Leveling_Assistant.exe"
 exit /b 0
)
echo The application EXE has not been built yet.
echo Run Build_EXE.bat first, then launch dist\PoE2_Leveling_Assistant.exe directly.
pause
