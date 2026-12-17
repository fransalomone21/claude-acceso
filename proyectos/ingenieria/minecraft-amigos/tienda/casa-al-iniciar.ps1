# La Casa (tienda.py, :8765) arranca sola al iniciar sesion en la note (rojo 3 de V1; L1-36, L0-10).
#   -Instalar     registra la tarea 'mc-casa': al iniciar sesion de este usuario, sin ventana (casa_sola.pyw), tambien
#                 con bateria, sin tope de tiempo, reintenta 3 veces
#   -Desinstalar  la saca (lo que se instala solo se desinstala solo)
#   -Probar       con la Casa apagada, corre la tarea por el Programador de tareas y mide que :8765 conteste (<= 60 s);
#                 muestra el disparador y lo de la bateria
#   -Sabotaje     instala una tarea aparte ('mc-casa-sabotaje') con el lanzador roto, la prueba (tiene que dar ROJO
#                 por 'no contesto') y la saca; la tarea real no se toca
# El efecto al iniciar sesion de verdad lo mide el banco de la noche (la Casa prendida al empezar).
param([switch]$Instalar, [switch]$Desinstalar, [switch]$Probar, [switch]$Sabotaje,
      [string]$Tarea = 'mc-casa', [string]$Lanzador = (Join-Path $PSScriptRoot 'casa_sola.pyw'))

$usuario = "$env:USERDOMAIN\$env:USERNAME"

function Contesta {
    try { $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 'http://127.0.0.1:8765/api/programa'; return ($r.StatusCode -eq 200) } catch { return $false }
}

function Instalar-Tarea([string]$nombre, [string]$lanzador) {
    $py = (Get-Command python -ErrorAction SilentlyContinue).Source
    $pyw = if ($py) { Join-Path (Split-Path $py) 'pythonw.exe' } else { '' }
    if (-not $pyw -or -not (Test-Path -LiteralPath $pyw)) { Write-Output "ROJO: no encuentro pythonw.exe al lado de python ($py)"; exit 1 }
    $acc = New-ScheduledTaskAction -Execute $pyw -Argument ('"' + $lanzador + '"') -WorkingDirectory $PSScriptRoot
    $trg = New-ScheduledTaskTrigger -AtLogOn -User $usuario
    $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
        -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew `
        -Priority 4   # 4 = normal. La de fabrica (7) es baja en CPU y en disco, y los servers que prende la Casa la heredan:
                      # 10 s trabados al entrar el primer jugador, 75 s para prender contra 33 (medido 2026-12-17)
    $pri = New-ScheduledTaskPrincipal -UserId $usuario -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName $nombre -Action $acc -Trigger $trg -Settings $set -Principal $pri -Force `
        -Description 'minecraft-amigos: la Casa (tienda.py, :8765) al iniciar sesion. Se saca con casa-al-iniciar.ps1 -Desinstalar' | Out-Null
    Write-Output "tarea '$nombre' instalada: al iniciar sesion de $usuario corre $pyw `"$lanzador`""
}

function Sacar-Tarea([string]$nombre) {
    if (Get-ScheduledTask -TaskName $nombre -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $nombre -Confirm:$false
        Write-Output "tarea '$nombre' sacada"
    } else { Write-Output "tarea '$nombre': no estaba" }
}

# 0 verde, 1 rojo, 3 sin medir
function Probar-Tarea([string]$nombre) {
    $t = Get-ScheduledTask -TaskName $nombre -ErrorAction SilentlyContinue
    if (-not $t) { Write-Output "ROJO: la tarea '$nombre' no esta instalada"; return 1 }
    $trg = @($t.Triggers | ForEach-Object { $_.CimClass.CimClassName }) -join ','
    Write-Output ("tarea '{0}': {1}; disparador {2}; con bateria arranca={3}, no se corta={4}" -f $nombre, $t.State, $trg,
        (-not $t.Settings.DisallowStartIfOnBatteries), (-not $t.Settings.StopIfGoingOnBatteries))
    if ($t.Settings.Priority -gt 6) { Write-Output "ROJO: la tarea '$nombre' corre con prioridad baja ($($t.Settings.Priority)): los servers la heredan y se traban. Correr -Instalar"; return 1 }
    if (Contesta) { Write-Output "SIN MEDIR: la Casa ya contesta en :8765; apagarla para probar que la tarea la prende"; return 3 }
    $t0 = Get-Date
    Start-ScheduledTask -TaskName $nombre
    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep -Seconds 1
        if (Contesta) { Write-Output ("VERDE: la tarea prendio la Casa: :8765 contesta a los {0:N0} s" -f ((Get-Date) - $t0).TotalSeconds); return 0 }
    }
    $info = Get-ScheduledTaskInfo -TaskName $nombre
    Write-Output ("ROJO: la Casa no contesto en 60 s despues de correr la tarea (ultimo resultado 0x{0:X})" -f $info.LastTaskResult)
    return 1
}

if ($Desinstalar) { Sacar-Tarea $Tarea; exit 0 }
if ($Instalar) { Instalar-Tarea $Tarea $Lanzador }
if ($Probar) { $out = @(Probar-Tarea $Tarea); $out[0..($out.Count - 2)] | ForEach-Object { Write-Output $_ }; exit $out[-1] }
if ($Sabotaje) {
    $s = 'mc-casa-sabotaje'
    Instalar-Tarea $s (Join-Path $PSScriptRoot 'no-existe-casa.pyw')
    $out = @(Probar-Tarea $s)
    $codigo = $out[-1]; $out[0..($out.Count - 2)] | ForEach-Object { Write-Output "  $_" }
    Sacar-Tarea $s
    $motivo = ($out -join ' ') -match 'no contesto en 60 s'
    if ($codigo -eq 1 -and $motivo) { Write-Output "[BIEN] sabotaje (lanzador roto): ROJO por 'no contesto'"; exit 0 }
    Write-Output "[MAL] sabotaje (lanzador roto): codigo $codigo, motivo esperado $motivo"; exit 1
}
exit 0
