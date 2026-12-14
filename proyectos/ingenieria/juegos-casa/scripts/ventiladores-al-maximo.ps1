# ventiladores-al-maximo.ps1 -- la 3090 al maximo de ventilador tambien en el usuario Juegos (2026-12-14)
#
# Lo que encontro el diagnostico:
#  1) El Afterburner controla el ventilador por software (SwAutoFanControl=1) con una curva suave:
#     29 C -> 50 %, 52 -> 66, 54 -> 70, 64 -> 82, 72 -> 93, 80 -> 100. A 55 C da 72 % (medido).
#  2) Solo arranca al entrar Fran (tarea MSIAfterburner, disparo: inicio de sesion de Fran). En el usuario
#     Juegos solo, no corre nadie y la placa vuelve a la curva de fabrica.
#
# Lo que hace (con admin: Fran acepta la ventana):
#  - respalda MSIAfterburner.cfg (MD5) en C:\Games\_respaldos\afterburner-2026-12-14\
#  - curva nueva, automatica por temperatura: 30 C -> 50 %, 45 -> 75, 52 -> 100, 100 -> 100
#    (escritorio tranquilo; jugando la 3090 pasa los 52 C en segundos y queda al 100 %)
#  - tarea MSIAfterburner-Juegos (permanente): al prender la PC y al entrar CUALQUIER usuario, si no hay ningun
#    Afterburner corriendo, lo arranca como SYSTEM (sin ventana, sin pedir admin al usuario estandar)
#  - PRUEBA EL EFECTO: arranca esa tarea, mide el ventilador con nvidia-smi, y deja el de Fran como estaba
#  - informe en C:\Games\_respaldos\afterburner-2026-12-14\informe.txt
#
# Deshacer: ventiladores-al-maximo.ps1 -Deshacer  (cfg original de vuelta, tarea borrada)

param([switch]$Deshacer)

$ErrorActionPreference = 'Continue'
$ab   = 'C:\Program Files (x86)\MSI Afterburner\MSIAfterburner.exe'
$cfg  = 'C:\Program Files (x86)\MSI Afterburner\Profiles\MSIAfterburner.cfg'
$dir  = 'C:\Games\_respaldos\afterburner-2026-12-14'
$bak  = Join-Path $dir 'MSIAfterburner.cfg.antes'
$inf  = Join-Path $dir 'informe.txt'
$tarea = 'MSIAfterburner-Juegos'
$enc  = [Text.Encoding]::GetEncoding(1252)

New-Item -ItemType Directory -Force $dir | Out-Null
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l }

$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $adm) { Log 'ROJO: hace falta admin'; exit 2 }

function Parar-AB {
    Get-Process MSIAfterburner -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.Id -Force }
    for ($i = 0; $i -lt 20 -and (Get-Process MSIAfterburner -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 500 }
}
function Medir($que) {
    $s = & nvidia-smi --query-gpu=fan.speed,temperature.gpu --format=csv,noheader,nounits
    $p = Get-Process MSIAfterburner -ErrorAction SilentlyContinue | ForEach-Object { "pid $($_.Id) sesion $($_.SessionId)" }
    Log ("{0}: ventilador %, temp C = {1} | Afterburner: {2}" -f $que, $s, ($p -join '; '))
    return [int](($s -split ',')[0].Trim())
}

if ($Deshacer) {
    Log '=== DESHACER'
    Unregister-ScheduledTask -TaskName $tarea -Confirm:$false -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $bak) { Parar-AB; Copy-Item -LiteralPath $bak -Destination $cfg -Force; Log 'cfg original restaurado' }
    $bakp = Join-Path $dir 'perfil-3090.cfg.antes'
    $perfil = Get-ChildItem -LiteralPath (Split-Path $cfg) -Filter 'VEN_10DE&DEV_2204*.cfg' | Select-Object -First 1
    if ((Test-Path -LiteralPath $bakp) -and $perfil) { Copy-Item -LiteralPath $bakp -Destination $perfil.FullName -Force; Log 'perfil de la 3090 restaurado' }
    & (Join-Path $PSScriptRoot 'registro-rendimiento.ps1') -Desinstalar
    Start-ScheduledTask -TaskName 'MSIAfterburner' -ErrorAction SilentlyContinue
    Start-Sleep 12; [void](Medir 'despues de deshacer')
    exit 0
}

Log '=== VENTILADORES AL MAXIMO'
[void](Medir 'antes')

# 1) respaldo con MD5 (una sola vez: el primer respaldo es el original)
if (-not (Test-Path -LiteralPath $bak)) { Copy-Item -LiteralPath $cfg -Destination $bak }
$m1 = (Get-FileHash -LiteralPath $cfg -Algorithm MD5).Hash; $m2 = (Get-FileHash -LiteralPath $bak -Algorithm MD5).Hash
Log "respaldo: cfg $m1 / copia $m2"

# 2) Afterburner cerrado (reescribe el cfg al salir: se edita con el cerrado)
Parar-AB

# 3) la curva nueva, con la misma forma que la vieja: 4 bytes de version, 4 de cantidad, 4 sin usar, pares (temp, %) en float32
$lineas = $enc.GetString([IO.File]::ReadAllBytes($cfg)) -split "`r`n"
$i = [Array]::FindIndex($lineas, [Predicate[string]]{ param($l) $l -like 'SwAutoFanControlCurve=*' })
$hex = $lineas[$i].Substring('SwAutoFanControlCurve='.Length)
$b = [byte[]]::new($hex.Length / 2)
for ($k = 0; $k -lt $b.Length; $k++) { $b[$k] = [Convert]::ToByte($hex.Substring($k * 2, 2), 16) }
$puntos = @(@(30, 50), @(45, 75), @(52, 100), @(100, 100))
for ($k = 12; $k -lt $b.Length; $k++) { $b[$k] = 0 }
[BitConverter]::GetBytes([uint32]$puntos.Count).CopyTo($b, 4)
for ($k = 0; $k -lt $puntos.Count; $k++) {
    [BitConverter]::GetBytes([single]$puntos[$k][0]).CopyTo($b, 12 + $k * 8)
    [BitConverter]::GetBytes([single]$puntos[$k][1]).CopyTo($b, 16 + $k * 8)
}
$lineas[$i] = 'SwAutoFanControlCurve=' + (($b | ForEach-Object { $_.ToString('X2') }) -join '')
$j = [Array]::FindIndex($lineas, [Predicate[string]]{ param($l) $l -like 'SwAutoFanControl=*' })
if ($j -ge 0) { $lineas[$j] = 'SwAutoFanControl=1' }
[IO.File]::WriteAllBytes($cfg, $enc.GetBytes(($lineas -join "`r`n")))
# releer y decodificar lo escrito
$h2 = ((Select-String -LiteralPath $cfg -Pattern '^SwAutoFanControlCurve=').Line -split '=')[1]
$c2 = [byte[]]::new($h2.Length / 2); for ($k = 0; $k -lt $c2.Length; $k++) { $c2[$k] = [Convert]::ToByte($h2.Substring($k * 2, 2), 16) }
$n2 = [BitConverter]::ToUInt32($c2, 4)
$txt = (0..($n2 - 1) | ForEach-Object { '{0}C->{1}%' -f [BitConverter]::ToSingle($c2, 12 + $_ * 8), [BitConverter]::ToSingle($c2, 16 + $_ * 8) }) -join ' '
Log "curva escrita (releida): $txt"

# 3b) que el Afterburner TOME el ventilador al arrancar. Medido 12:04: con [Startup] vacio adopta el estado que
#     encuentra; si un Afterburner anterior se corto dejando el ventilador fijo (78 %), lo deja fijo y la curva no
#     corre. FanMode=1 (automatico) en [Startup] lo pone en automatico al arrancar, y el automatico es la curva.
$perfil = Get-ChildItem -LiteralPath (Split-Path $cfg) -Filter 'VEN_10DE&DEV_2204*.cfg' | Select-Object -First 1
$bakp = Join-Path $dir 'perfil-3090.cfg.antes'
if (-not (Test-Path -LiteralPath $bakp)) { Copy-Item -LiteralPath $perfil.FullName -Destination $bakp }
$pl = $enc.GetString([IO.File]::ReadAllBytes($perfil.FullName)) -split "`r`n"
$sec = ''
for ($k = 0; $k -lt $pl.Count; $k++) {
    if ($pl[$k] -match '^\[(.+)\]$') { $sec = $Matches[1]; continue }
    if ($sec -eq 'Startup' -and $pl[$k] -like 'FanMode=*') { $pl[$k] = 'FanMode=1' }
    if ($sec -eq 'Startup' -and $pl[$k] -like 'FanSpeed=*') { $pl[$k] = 'FanSpeed=30' }
}
[IO.File]::WriteAllBytes($perfil.FullName, $enc.GetBytes(($pl -join "`r`n")))
$st = (Select-String -LiteralPath $perfil.FullName -Pattern '^FanMode=|^FanSpeed=' | Select-Object -First 2 | ForEach-Object Line) -join ' '
Log "perfil de la 3090, [Startup]: $st (respaldo $bakp)"

# 4) la tarea para el usuario Juegos
$cmd = "if (-not (Get-Process MSIAfterburner -ErrorAction SilentlyContinue)) { Start-Process -FilePath '$ab' -ArgumentList '/s' }"
$acc = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -Command `"$cmd`""
$dis = @((New-ScheduledTaskTrigger -AtStartup), (New-ScheduledTaskTrigger -AtLogOn))
$pri = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 2)
Register-ScheduledTask -TaskName $tarea -Action $acc -Trigger $dis -Principal $pri -Settings $set -Force | Out-Null
Log "tarea $tarea registrada (al entrar Juegos, como SYSTEM)"

# 5) PRUEBA DEL EFECTO: el Afterburner que va a correr en Juegos (sesion 0, sin nadie) mueve el ventilador?
Start-ScheduledTask -TaskName $tarea
Start-Sleep 15
$f1 = Medir 'prueba con el Afterburner de la tarea de Juegos'
if ($f1 -ge 95) { Log 'VERDE: con la tarea de Juegos el ventilador va al maximo' } else { Log "ROJO: con la tarea de Juegos el ventilador quedo en $f1 %" }

# 6) devolver a Fran su Afterburner normal (con ventana en su sesion), ya con la curva nueva
Parar-AB
Start-ScheduledTask -TaskName 'MSIAfterburner'
Start-Sleep 15
$f2 = Medir 'Afterburner de Fran con la curva nueva'
if ($f2 -ge 95) { Log 'VERDE: en la sesion de Fran tambien' } else { Log "ROJO: en la sesion de Fran quedo en $f2 %" }

# 7) el registro de rendimiento (corre siempre como SYSTEM; graba solo con un juego pesado abierto)
$r = & (Join-Path $PSScriptRoot 'registro-rendimiento.ps1') -Instalar 6>&1 | Out-String
Log ($r.Trim())
Start-Sleep 12
$csv = Get-ChildItem 'C:\Games\_registros' -Filter 'rendimiento-*.csv' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
if ($csv) { Log ("registro: {0} lineas en {1}; ultima: {2}" -f (Get-Content -LiteralPath $csv.FullName).Count, $csv.Name, (Get-Content -LiteralPath $csv.FullName -Tail 1)) } else { Log 'ROJO: el registro no escribio nada en 12 s' }
Log '=== FIN'
