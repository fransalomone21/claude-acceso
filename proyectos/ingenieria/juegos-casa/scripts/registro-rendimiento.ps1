# registro-rendimiento.ps1 -- la PC graba sola como anda mientras se juega (2026-12-14)
#
# Por que: la medicion desde la sesion de Fran ve el juego con la sesion de Juegos DESCONECTADA (sin pantalla), que
# no es lo que pasa cuando se juega. Esto corre como SYSTEM, siempre, y SOLO cuando hay un juego pesado abierto
# (larp, vodka, el exe de Xbox) anota cada 5 s: quien esta en la pantalla, GPU (uso, reloj, consumo, temperatura,
# ventilador, VRAM), CPU (total y el nucleo mas cargado), RAM libre, paginas traidas del disco y el juego (CPU, RAM).
# Con eso se ve cual es el cuello: GPU al 95-100 % = placa; un nucleo al 90-100 % con GPU baja = CPU; RAM libre
# < 1 GB con paginas/s altas = memoria.
#
#   registro-rendimiento.ps1 -Instalar      (admin) copia a C:\Games\_herramientas y crea la tarea al prender la PC
#   registro-rendimiento.ps1 -Desinstalar   (admin) la saca
#   registro-rendimiento.ps1                el bucle (lo corre la tarea)
# Salida: C:\Games\_registros\rendimiento-AAAA-MM-DD.csv

param([switch]$Instalar, [switch]$Desinstalar)

$tarea   = 'Registro-rendimiento-juegos'
$destino = 'C:\Games\_herramientas\registro-rendimiento.ps1'
$carpeta = 'C:\Games\_registros'
$juegos  = 'larp', 'vodka', 'game_scarlett_master', 'darner', 'MiniXS'   # larp = LarpCity, Gimzzy y Dagorhir

if ($Instalar -or $Desinstalar) {
    $adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $adm) { Write-Host 'ROJO: hace falta admin'; exit 2 }
    Stop-ScheduledTask -TaskName $tarea -ErrorAction SilentlyContinue
    Unregister-ScheduledTask -TaskName $tarea -Confirm:$false -ErrorAction SilentlyContinue
    if ($Desinstalar) { Write-Host "tarea $tarea sacada (los CSV quedan en $carpeta)"; exit 0 }
    New-Item -ItemType Directory -Force (Split-Path $destino), $carpeta | Out-Null
    Copy-Item -LiteralPath $PSCommandPath -Destination $destino -Force
    $acc = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$destino`""
    $dis = New-ScheduledTaskTrigger -AtStartup
    $pri = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
    $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -Priority 7
    Register-ScheduledTask -TaskName $tarea -Action $acc -Trigger $dis -Principal $pri -Settings $set -Force | Out-Null
    Start-ScheduledTask -TaskName $tarea
    Start-Sleep 3
    $t = Get-ScheduledTask -TaskName $tarea
    Write-Host "tarea $tarea registrada y $($t.State) (al prender la PC, como SYSTEM); CSV en $carpeta"
    exit 0
}

# --- el bucle ---
New-Item -ItemType Directory -Force $carpeta | Out-Null
$enc = 'hora;en_pantalla;juego;gpu_uso;gpu_mhz;gpu_w;gpu_c;vent;vram_mb;cpu_total;cpu_nucleo_max;ram_libre_mb;pag_entrada_s;comprometido_gb;juego_cpu;juego_ram_mb'
while ($true) {
    $p = Get-Process -Name $juegos -ErrorAction SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 1
    if (-not $p) { Start-Sleep 15; continue }
    try {
        $archivo = Join-Path $carpeta ('rendimiento-{0:yyyy-MM-dd}.csv' -f (Get-Date))
        if (-not (Test-Path -LiteralPath $archivo)) { Set-Content -LiteralPath $archivo -Value $enc -Encoding ASCII }
        $g = (& nvidia-smi --query-gpu=utilization.gpu,clocks.gr,power.draw,temperature.gpu,fan.speed,memory.used --format=csv,noheader,nounits) -split ',\s*'
        $n = Get-CimInstance Win32_PerfFormattedData_Counters_ProcessorInformation
        $tot = ($n | Where-Object Name -eq '_Total').PercentProcessorTime
        $max = ($n | Where-Object { $_.Name -notmatch 'Total' } | Measure-Object PercentProcessorTime -Maximum).Maximum
        $m = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory
        $j = Get-CimInstance Win32_PerfFormattedData_PerfProc_Process -Filter "IDProcess=$($p.Id)"
        $quien = (Get-CimInstance Win32_ComputerSystem).UserName
        $fila = '{0:HH:mm:ss};{1};{2};{3};{4};{5};{6};{7};{8};{9};{10};{11};{12};{13:N1};{14};{15}' -f (Get-Date), $quien, $p.ProcessName,
            $g[0], $g[1], $g[2], $g[3], $g[4], $g[5], $tot, $max, $m.AvailableMBytes, $m.PagesInputPersec, ($m.CommittedBytes / 1GB),
            $j.PercentProcessorTime, [int]($j.WorkingSet / 1MB)
        Add-Content -LiteralPath $archivo -Value $fila -Encoding ASCII
    } catch { }
    Start-Sleep 5
}
