"""Abre Minecraft (instancia Tienda 1.21.1, cuenta APRETIN1) en la PC por SSH, en segundo plano: tarea interactiva de una
vez, Prism minimizado, entra solo a Apretundo en la note. No abre otro si ya hay un javaw.
Antes: la instancia al dia (Minecraft.exe --al-dia apretundo <.minecraft>) y el server prendido. Uso: python tienda/abrir_en_pc.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import banco_noche as B

cmd = r'''
$ErrorActionPreference = 'Continue'
if (Get-Process javaw -ErrorAction SilentlyContinue) { "YA HAY javaw: no se abre otro"; return }
$prism = Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher\prismlauncher.exe'
"prism existe=" + (Test-Path $prism)
$s = 'C:\Games\_scripts\abrir-apretundo-joaqui.ps1'
$args_ = '--launch "Tienda 1.21.1" --server 10.147.20.2:25568 --profile "APRETIN1"'
[IO.File]::WriteAllText($s, "Start-Process -FilePath '$prism' -ArgumentList '$($args_.Replace("'", "''"))' -WindowStyle Minimized")
$tn = 'abrir-apretundo-joaqui'
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File ""$s"""
$p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $tn -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName $tn
Start-Sleep 4
Unregister-ScheduledTask -TaskName $tn -Confirm:$false
"lanzado"
'''
r = B._ssh(cmd, 60)
print("\n".join(l for l in r.stdout.splitlines() if not l.startswith("<") and "CLIXML" not in l and not l.startswith("#<"))[:1200])
