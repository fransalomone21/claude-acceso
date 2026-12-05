"""Abre Minecraft (instancia Tienda 1.21.1, cuenta APRETIN1) en la PC por SSH, en segundo plano: tarea interactiva de una
vez, Prism minimizado, entra solo a Apretundo en la note. No abre otro si ya hay un javaw.
Antes: la instancia al dia (Minecraft.exe --al-dia apretundo <.minecraft>) y el server prendido.
Uso: python tienda/abrir_en_pc.py [--cuenta <perfil de Prism>]   (por defecto APRETIN1, la de Joaqui)"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import banco_noche as B

CUENTA = sys.argv[sys.argv.index("--cuenta") + 1] if "--cuenta" in sys.argv else "APRETIN1"
if not re.fullmatch(r"[A-Za-z0-9_]{3,16}", CUENTA):
    sys.exit(f"cuenta invalida para el server: {CUENTA!r} (letras, numeros y _, de 3 a 16)")

cmd = r'''
$ErrorActionPreference = 'Continue'
if (Get-Process javaw -ErrorAction SilentlyContinue) { "YA HAY javaw: no se abre otro"; return }
$prism = Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher\prismlauncher.exe'
"prism existe=" + (Test-Path $prism)
$s = 'C:\Games\_scripts\abrir-apretundo-joaqui.ps1'
$args_ = '--launch "Tienda 1.21.1" --server 10.147.20.2:25568 --profile "CUENTA_AQUI"'
[IO.File]::WriteAllText($s, "Start-Process -FilePath '$prism' -ArgumentList '$($args_.Replace("'", "''"))' -WindowStyle Minimized")
$tn = 'abrir-apretundo-joaqui'
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File ""$s"""
$p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $tn -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName $tn
Start-Sleep 4
Unregister-ScheduledTask -TaskName $tn -Confirm:$false
"lanzado"
'''.replace("CUENTA_AQUI", CUENTA)
r = B._ssh(cmd, 60)
print("\n".join(l for l in r.stdout.splitlines() if not l.startswith("<") and "CLIXML" not in l and not l.startswith("#<"))[:1200])
