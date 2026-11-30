@echo off
rem Server propio del Mundo conejito (puerto 25570, carpeta tienda\server-conejito). Se cierra escribiendo stop.
title Server conejito (25570)
powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
if errorlevel 1 (
    start "Tienda (pack)" /min python "%~dp0tienda.py"
)
python "%~dp0armar.py" --server --propio granja-bichos || (echo No se pudo poner al dia el server. & pause & exit /b 1)
cd /d C:\Users\frans\MinecraftServer\tienda\server-conejito
set "JAVA=%APPDATA%\PrismLauncher\java\java-runtime-delta\bin\java.exe"
"%JAVA%" @user_jvm_args.txt @libraries/net/neoforged/neoforge/21.1.267/win_args.txt nogui
pause
