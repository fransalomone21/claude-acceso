# preparar-actualizacion-placa.ps1 -- deja la PC quieta antes de actualizar el vBIOS de la 3090 (pide admin). NO actualiza nada.
#   .\preparar-actualizacion-placa.ps1            para lo que consulta la placa (ventilador inteligente, registro, Afterburner,
#                                                 RTSS, GPU-Z, NVIDIA Overlay) y evita que la pantalla o la PC se duerman
#   .\preparar-actualizacion-placa.ps1 -Restaurar vuelve los tiempos de pantalla y arranca las dos tareas
# El leeme de Zotac pide: ninguna otra aplicacion activa, sin protector ni apagado de pantalla en 15 minutos.
# Las dos tareas de SYSTEM vuelven solas al reiniciar; los tiempos de pantalla, con -Restaurar.
#   .\preparar-actualizacion-placa.ps1 -Respaldos solo respalda: punto de restauracion de Windows y las partidas y ajustes de los
#                                                 cuatro runners (incluidas las de Gimzzy, que viven en el perfil de Juegos)
param([switch]$Restaurar, [switch]$Respaldos)
$ErrorActionPreference = 'Continue'
$dir = 'C:\Games\_respaldos\vbios-zotac-3090'
$inf = Join-Path $dir 'informe-preparacion.txt'
$est = Join-Path $dir 'energia-antes.json'
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l -Encoding ASCII }
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Log 'sin admin: no se hizo nada'; exit 2 }
$tareas = 'Ventilador-inteligente', 'Registro-rendimiento-juegos'
$ajustes = @{ pantalla = @('SUB_VIDEO', 'VIDEOIDLE'); suspender = @('SUB_SLEEP', 'STANDBYIDLE'); hibernar = @('SUB_SLEEP', 'HIBERNATEIDLE') }
function Leer($s) { $m = [regex]::Matches((powercfg /query SCHEME_CURRENT $s[0] $s[1] | Out-String), '0x([0-9a-fA-F]{8})'); if ($m.Count -ge 2) { [Convert]::ToInt64($m[$m.Count - 2].Groups[1].Value, 16) } else { $null } }

if ($Respaldos) {
    Log '=== RESPALDOS'
    $b = 'C:\Games\_respaldos\antes-del-vbios-{0:yyyy-MM-dd-HHmm}' -f (Get-Date)
    $origen = [ordered]@{ VODKA = 'C:\Games\GTA VI - VODKA\data\7952987A'; Dagorhir = 'C:\Games\GTA VI - Dagorhir\data\7952987A'
        MiniXS = 'C:\Games\GTA VI - MiniXS\data\7952987A'; LarpCity = 'C:\Games\GTA VI - LarpCity\Larp\data\7952987A'
        Gimzzy = 'C:\Users\Juegos\AppData\Roaming\GimzzyLarp\data\7952987A' }
    foreach ($k in $origen.Keys) {
        $o = $origen[$k]; if (-not (Test-Path -LiteralPath $o)) { Log "AMARILLO: ${k}: no hay partidas en $o"; continue }
        $d = Join-Path $b $k; New-Item -ItemType Directory -Force $d | Out-Null
        foreach ($p in 'saves', 'storage', 'settings.ini') { if (Test-Path -LiteralPath (Join-Path $o $p)) { Copy-Item -LiteralPath (Join-Path $o $p) $d -Recurse -Force } }
        $x = @(Get-ChildItem (Join-Path $o 'saves') -Recurse -File | Get-FileHash -Algorithm MD5 | ForEach-Object Hash)
        $y = @(Get-ChildItem (Join-Path $d 'saves') -Recurse -File | Get-FileHash -Algorithm MD5 | ForEach-Object Hash)
        $u = Get-ChildItem (Join-Path $o 'saves') -Recurse -File | Sort-Object LastWriteTime | Select-Object -Last 1
        Log ("{0} {1}: {2} de {3} archivos, ultimo guardado {4:dd/MM HH:mm}" -f $(if ($x.Count -and -not (Compare-Object $x $y)) { 'VERDE' } else { 'ROJO' }), $k, $y.Count, $x.Count, $u.LastWriteTime)
    }
    try {
        Enable-ComputerRestore -Drive 'C:\' -ErrorAction Stop
        $antes = @(Get-ComputerRestorePoint -ErrorAction SilentlyContinue).Count
        Checkpoint-Computer -Description 'Antes del vBIOS de la 3090' -RestorePointType MODIFY_SETTINGS -ErrorAction Stop -WarningAction SilentlyContinue
        $r = @(Get-ComputerRestorePoint) | Sort-Object SequenceNumber | Select-Object -Last 1
        Log ("{0} punto de restauracion: {1} ({2})" -f $(if ($r.Description -match 'vBIOS') { 'VERDE' } else { 'AMARILLO: Windows ya tenia uno de hoy;' }), $r.Description, $r.ConvertToDateTime($r.CreationTime))
    } catch { Log "AMARILLO: punto de restauracion: $($_.Exception.Message)" }
    Log "carpeta: $b"; Log '=== FIN'; exit 0
}

if ($Restaurar) {
    Log '=== RESTAURAR'
    if (Test-Path $est) { $j = Get-Content $est -Raw | ConvertFrom-Json; foreach ($k in $ajustes.Keys) { if ($null -ne $j.$k) { powercfg /setacvalueindex SCHEME_CURRENT $ajustes[$k][0] $ajustes[$k][1] $j.$k } }; powercfg /setactive SCHEME_CURRENT }
    foreach ($t in $tareas) { Start-ScheduledTask -TaskName $t; Start-Sleep 1; Log ("{0}: {1}" -f $t, (Get-ScheduledTask -TaskName $t).State) }
    foreach ($k in $ajustes.Keys) { Log ("{0}: {1} s" -f $k, (Leer $ajustes[$k])) }
    Log '=== FIN'; exit 0
}

Log '=== PREPARAR'
if (-not (Test-Path $est)) { $g = @{}; foreach ($k in $ajustes.Keys) { $g[$k] = Leer $ajustes[$k] }; $g | ConvertTo-Json | Set-Content $est -Encoding ASCII; Log ('tiempos guardados: ' + (($g.Keys | ForEach-Object { "$_=$($g[$_])" }) -join ', ')) }
foreach ($k in $ajustes.Keys) { powercfg /setacvalueindex SCHEME_CURRENT $ajustes[$k][0] $ajustes[$k][1] 0 }
powercfg /setactive SCHEME_CURRENT
foreach ($k in $ajustes.Keys) { $v = Leer $ajustes[$k]; Log ("{0} {1} = {2} (0 = nunca)" -f $(if ($v -eq 0) { 'VERDE' } else { 'ROJO' }), $k, $v) }
foreach ($t in $tareas) { Stop-ScheduledTask -TaskName $t; Start-Sleep 1; $s = (Get-ScheduledTask -TaskName $t).State; Log ("{0} {1}: {2}" -f $(if ("$s" -ne 'Running') { 'VERDE' } else { 'ROJO' }), $t, $s) }
# NvContainerLocalSystem relanza el NVIDIA Overlay apenas se lo cierra (visto el 2026-12-15); vuelve solo al reiniciar
Stop-Service -Name NvContainerLocalSystem -Force -ErrorAction SilentlyContinue
Log ('servicio NvContainerLocalSystem: ' + (Get-Service NvContainerLocalSystem -ErrorAction SilentlyContinue).Status)
$cerrar = 'MSIAfterburner', 'RTSS', 'RTSSHooksLoader64', 'EncoderServer64', 'EncoderServer', 'GPU-Z*', 'NVIDIA Overlay'
Get-Process -Name $cerrar -ErrorAction SilentlyContinue | ForEach-Object { $n = $_.Name; Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue; Log "cerrado: $n" }
Start-Sleep 2
$q = @(Get-Process -Name ($cerrar + @('larp', 'vodka', 'MiniXS', 'GimzzyLarp', 'vodka-launcher')) -ErrorAction SilentlyContinue)
Log $(if ($q.Count) { 'ROJO: siguen abiertos: ' + ($q.Name -join ', ') } else { 'VERDE: ningun juego ni monitor de la placa abierto' })
Log ('placa: ' + (nvidia-smi --query-gpu=temperature.gpu,fan.speed,utilization.gpu,vbios_version --format=csv,noheader))
$rom = Join-Path $dir 'zotac-3090-trinity-oc_94.02.42.80.9F_2021-01-06_ORIGINAL.rom'
Log $(if ((Get-FileHash $rom -Algorithm MD5).Hash -eq 'F7F54E00B98C9636B11BDD193DE6B8F5') { 'VERDE: respaldo del vBIOS sano' } else { 'ROJO: el respaldo no coincide, NO ACTUALIZAR' })
Log '=== FIN'
