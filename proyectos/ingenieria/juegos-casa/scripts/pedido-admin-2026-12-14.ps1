# pedido-admin-2026-12-14.ps1 -- TODO lo que pide administrador, en una sola ventana (Fran la acepta y se va)
#
# 1) El Afterburner deja de tocar el ventilador: perfil de la 3090 original (respaldado) y SwAutoFanControl=0.
#    Sigue para mirar (RivaTuner, FPS en pantalla).
# 2) Ventilador inteligente: tarea Ventilador-inteligente (SYSTEM, al prender la PC) con ventilador-inteligente.ps1.
#    PROBADO POR EFECTO aca mismo: en reposo -> automatico; con forzar-100.txt -> ~100 % y RPM > 2500; sin el
#    archivo -> vuelve a automatico. Si como SYSTEM no puede, queda la variante en la sesion de Fran (y se dice).
# 3) Accesos en el Escritorio publico (los ve Juegos): GTA VI (VODKA) y GTA VI (LarpCity, respaldo).
# 4) Sombreadores de VODKA en modo Full COMO Juegos: tarea VODKA-sombreadores-Juegos (corre en la sesion de Juegos
#    si esta abierta, y en cada inicio de sesion de Juegos si hay pedido). Fran (sin admin) puede volver a arrancarla.
# Informe: C:\Games\_respaldos\admin-2026-12-14\informe.txt

$ErrorActionPreference = 'Continue'
$dir = 'C:\Games\_respaldos\admin-2026-12-14'
$inf = Join-Path $dir 'informe.txt'
New-Item -ItemType Directory -Force $dir | Out-Null
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l -Encoding ASCII }
$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $adm) { Log 'sin admin: no se hizo nada'; exit 2 }
$repo = $PSScriptRoot
$her = 'C:\Games\_herramientas'
$enc = [Text.Encoding]::GetEncoding(1252)
Log '=== PEDIDO ADMIN 2026-12-14'

# ---------- 1) Afterburner fuera del ventilador ----------
$ab = 'C:\Program Files (x86)\MSI Afterburner'
$cfg = Join-Path $ab 'Profiles\MSIAfterburner.cfg'
$perfil = (Get-ChildItem -LiteralPath (Join-Path $ab 'Profiles') -Filter 'VEN_10DE&DEV_2204*.cfg' | Select-Object -First 1).FullName
Get-Process MSIAfterburner -ErrorAction SilentlyContinue | Stop-Process -Force
for ($i = 0; $i -lt 20 -and (Get-Process MSIAfterburner -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 500 }
$bakp = 'C:\Games\_respaldos\afterburner-2026-12-14\perfil-3090.cfg.antes'
if (Test-Path -LiteralPath $bakp) { Copy-Item -LiteralPath $bakp -Destination $perfil -Force; Log '1) perfil de la 3090: el original de vuelta ([Startup] vacio)' }
$t = $enc.GetString([IO.File]::ReadAllBytes($cfg))
$t2 = [regex]::Replace($t, '(?m)^SwAutoFanControl=1', 'SwAutoFanControl=0')
if ($t2 -ne $t) { [IO.File]::WriteAllBytes($cfg, $enc.GetBytes($t2)) }
Log ('1) Afterburner: ' + ((Select-String -LiteralPath $cfg -Pattern '^SwAutoFanControl=').Line))
Start-ScheduledTask -TaskName 'MSIAfterburner' -ErrorAction SilentlyContinue

# ---------- 2) ventilador inteligente ----------
$vdir = Join-Path $her 'ventilador'
New-Item -ItemType Directory -Force $vdir | Out-Null
Copy-Item -LiteralPath (Join-Path $her 'FanControl\NvAPIWrapper.dll') -Destination $vdir -Force
Copy-Item -LiteralPath (Join-Path $repo 'ventilador-inteligente.ps1') -Destination $vdir -Force
$forzar = Join-Path $vdir 'forzar-100.txt'
Remove-Item -LiteralPath $forzar -Force -ErrorAction SilentlyContinue

Add-Type -Path (Join-Path $vdir 'NvAPIWrapper.dll')
[NvAPIWrapper.NVIDIA]::Initialize()
$gpu = [NvAPIWrapper.GPU.PhysicalGPU]::GetPhysicalGPUs()[0]
$api = [NvAPIWrapper.Native.GPUApi]
function Estado {
    $c = $api::GetClientFanCoolersControl($gpu.Handle).FanCoolersControlEntries[0]
    $s = $api::GetClientFanCoolersStatus($gpu.Handle).FanCoolersStatusEntries
    $temp = ($gpu.ThermalInformation.ThermalSensors | Select-Object -First 1).CurrentTemperature
    [pscustomobject]@{ modo = "$($c.ControlMode)"; nivel = [int]$c.Level; rpm = [int]$s[0].CurrentRPM; temp = [int]$temp }
}
function Probar-Controlador([string]$quien) {
    Start-Sleep 12
    $e1 = Estado; Log ("2) [$quien] reposo: modo {0} nivel {1} rpm {2} a {3} C (esperado: Auto si < 42 C)" -f $e1.modo, $e1.nivel, $e1.rpm, $e1.temp)
    New-Item -ItemType File -Path $forzar -Force | Out-Null; Start-Sleep 12
    $e2 = Estado; Log ("2) [$quien] forzado: modo {0} nivel {1} rpm {2} (esperado: Manual 100 y rpm > 2500)" -f $e2.modo, $e2.nivel, $e2.rpm)
    Remove-Item -LiteralPath $forzar -Force; Start-Sleep 40
    $e3 = Estado; Log ("2) [$quien] sin forzar 40 s: modo {0} nivel {1} rpm {2} a {3} C" -f $e3.modo, $e3.nivel, $e3.rpm, $e3.temp)
    return (($e2.modo -eq 'Manual') -and ($e2.nivel -ge 95) -and ($e2.rpm -gt 2500))
}

$acc = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$vdir\ventilador-inteligente.ps1`""
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
$pri = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName 'Ventilador-inteligente' -Action $acc -Trigger (New-ScheduledTaskTrigger -AtStartup) -Principal $pri -Settings $set -Force | Out-Null
Start-ScheduledTask -TaskName 'Ventilador-inteligente'
Log '2) tarea Ventilador-inteligente (SYSTEM, al prender la PC) registrada y arrancada'
$ok = Probar-Controlador 'SYSTEM'
if ($ok) { Log '2) VERDE: el ventilador obedece al control automatico como SYSTEM' }
else {
    Log '2) ROJO como SYSTEM: paso a la variante en la sesion de Fran (con privilegios)'
    Stop-ScheduledTask -TaskName 'Ventilador-inteligente' -ErrorAction SilentlyContinue
    Disable-ScheduledTask -TaskName 'Ventilador-inteligente' -ErrorAction SilentlyContinue | Out-Null
    $priF = New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\Fran" -LogonType Interactive -RunLevel Highest
    Register-ScheduledTask -TaskName 'Ventilador-inteligente-Fran' -Action $acc -Trigger (New-ScheduledTaskTrigger -AtLogOn -User "$env:COMPUTERNAME\Fran") -Principal $priF -Settings $set -Force | Out-Null
    Start-ScheduledTask -TaskName 'Ventilador-inteligente-Fran'
    $ok2 = Probar-Controlador 'Fran'
    Log $(if ($ok2) { '2) VERDE en la sesion de Fran (solo anda con Fran conectado; para Juegos falta otra via)' } else { '2) ROJO tambien en la sesion de Fran' })
}
Log ('2) log del controlador: ' + ((Get-Content -LiteralPath ('C:\Games\_registros\ventilador-{0:yyyy-MM-dd}.log' -f (Get-Date)) -Tail 6 -ErrorAction SilentlyContinue) -join ' | '))

# ---------- 3) accesos en el Escritorio publico ----------
$ws = New-Object -ComObject WScript.Shell
$pub = [Environment]::GetFolderPath('CommonDesktopDirectory')
$l1 = $ws.CreateShortcut((Join-Path $pub 'GTA VI (VODKA).lnk'))
$l1.TargetPath = 'C:\Games\GTA VI - VODKA\vodka-launcher.exe'; $l1.WorkingDirectory = 'C:\Games\GTA VI - VODKA'
$l1.IconLocation = 'C:\Games\Grand Theft Auto VI\gta6-2.ico'; $l1.Description = 'GTA VI con VODKA 0.7.2 (juegos-casa)'; $l1.Save()
$l2 = $ws.CreateShortcut((Join-Path $pub 'GTA VI (LarpCity, respaldo).lnk'))
$l2.TargetPath = 'C:\Games\GTA VI - LarpCity\Larp\series-s.cmd'; $l2.WorkingDirectory = 'C:\Games\GTA VI - LarpCity\Larp'
$l2.IconLocation = 'C:\Games\Grand Theft Auto VI\gta6-2.ico'; $l2.Description = 'GTA VI con LarpCity 1.3.1, Series S (respaldo)'; $l2.Save()
Log ('3) accesos: ' + ((Get-ChildItem -LiteralPath $pub -Filter 'GTA VI*.lnk' | ForEach-Object Name) -join ', '))

# ---------- 4) sombreadores Full como Juegos ----------
Copy-Item -LiteralPath (Join-Path $repo 'vodka-preparar.ps1') -Destination $her -Force
Set-Content -LiteralPath (Join-Path $her 'vodka-preparar.pedido') -Value 'full' -Encoding ASCII
$accJ = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$her\vodka-preparar.ps1`""
$priJ = New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\Juegos" -LogonType Interactive -RunLevel Limited
$setJ = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 4) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName 'VODKA-sombreadores-Juegos' -Action $accJ -Trigger (New-ScheduledTaskTrigger -AtLogOn -User "$env:COMPUTERNAME\Juegos") -Principal $priJ -Settings $setJ -Force | Out-Null
try {
    $svc = New-Object -ComObject 'Schedule.Service'; $svc.Connect()
    $svc.GetFolder('\').GetTask('VODKA-sombreadores-Juegos').SetSecurityDescriptor('D:(A;;FA;;;BA)(A;;FA;;;SY)(A;;GRGX;;;AU)', 0)
    Log '4) la tarea la puede arrancar cualquier usuario (para repetir sin admin)'
} catch { Log "4) no se pudo abrir la tarea a los usuarios: $($_.Exception.Message)" }
Start-ScheduledTask -TaskName 'VODKA-sombreadores-Juegos'
Start-Sleep 25
$vp = Get-Process vodka -ErrorAction SilentlyContinue | ForEach-Object { "pid $($_.Id) sesion $($_.SessionId)" }
$lj = Get-ChildItem 'C:\Games\_registros' -Filter 'vodka-sombreadores-Juegos-*.log' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
Log ("4) vodka corriendo: {0}; log: {1}" -f $(if ($vp) { $vp -join '; ' } else { 'NO' }), $(if ($lj) { "$($lj.Name) ($((Get-Content -LiteralPath $lj.FullName -Tail 1)))" } else { 'sin log' }))
Log '=== FIN'
