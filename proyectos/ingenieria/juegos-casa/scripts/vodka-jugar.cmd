@echo off
rem Abre el lanzador de VODKA con los interruptores de vodka-variables.txt (2026-12-15). Lo usa el acceso "GTA VI (VODKA)".
rem Sin este paso el juego abre igual, pero vuelven las estelas en los reflejos.
for /f "usebackq eol=# tokens=1,2 delims==" %%a in ("%~dp0vodka-variables.txt") do set "%%a=%%b"
if /i "%~1"=="ver" (set LARP_ & exit /b 0)
start "" /D "C:\Games\GTA VI - VODKA" "C:\Games\GTA VI - VODKA\vodka-launcher.exe"
