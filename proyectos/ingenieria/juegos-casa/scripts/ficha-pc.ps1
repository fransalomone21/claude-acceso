# ficha-pc.ps1 -- mide la PC de casa (PCFRAN) y deja una ficha fechada, para decidir que conviene comprar (2026-12-22)
#
#   powershell -NoProfile -File ficha-pc.ps1          mide e imprime; guarda en C:\Games\_registros\pc-ficha\ficha-AAAA-MM-DD-HHMM.txt
#
# Sin numeros de serie (la salida resumida va al repo publico, docs/pc-ficha.md). No pide admin: lo que pide admin (temperatura del
# procesador, voltajes) sale de los registros de medir-procesador.ps1, que esta ficha lista. El estado se mide, no se lee.
$salidaDir = 'C:\Games\_registros\pc-ficha'
New-Item -ItemType Directory -Force $salidaDir | Out-Null
$archivo = Join-Path $salidaDir ('ficha-{0:yyyy-MM-dd-HHmm}.txt' -f (Get-Date))
$lineas = New-Object System.Collections.Generic.List[string]
function Poner([string]$texto) { $lineas.Add($texto); Write-Host $texto }

Poner "FICHA DE LA PC -- medida el $(Get-Date -Format 'yyyy-MM-dd HH:mm') en $env:COMPUTERNAME"
$so = Get-CimInstance Win32_OperatingSystem
Poner "Windows: $($so.Caption) $($so.Version) (build $($so.BuildNumber)); prendida desde $($so.LastBootUpTime)"

Poner ''
Poner '== Procesador y placa madre'
$cpu = Get-CimInstance Win32_Processor
Poner "Procesador: $($cpu.Name.Trim()) -- $($cpu.NumberOfCores) nucleos, $($cpu.NumberOfLogicalProcessors) hilos, base $($cpu.MaxClockSpeed) MHz"
$placa = Get-CimInstance Win32_BaseBoard
$bios = Get-CimInstance Win32_BIOS
Poner "Placa: $($placa.Manufacturer) $($placa.Product); BIOS $($bios.SMBIOSBIOSVersion) del $($bios.ReleaseDate.ToString('yyyy-MM-dd'))"

Poner ''
Poner '== Memoria'
$modulos = @(Get-CimInstance Win32_PhysicalMemory)
$total = ($modulos | Measure-Object Capacity -Sum).Sum / 1GB
Poner ("Total: {0:N0} GB en {1} modulo(s); la placa tiene 4 ranuras (A1, A2, B1, B2)" -f $total, $modulos.Count)
foreach ($m in $modulos) {
    # Speed y ConfiguredClockSpeed dan los dos la velocidad a la que va HOY (con un perfil de la BIOS), no la de la etiqueta.
    # El voltaje no se pone: Windows dice 1,2 V con 1,40 V puestos en la BIOS (esta placa no lo informa; medido el 22/12).
    Poner ("  {0}: {1:N0} GB, {2}, {3}, va a {4} MT/s" -f $m.DeviceLocator, ($m.Capacity / 1GB), $m.Manufacturer, $m.PartNumber.Trim(), $m.ConfiguredClockSpeed)
}
Poner ("Libre ahora: {0:N1} GB de {1:N1}" -f ($so.FreePhysicalMemory / 1MB), ($so.TotalVisibleMemorySize / 1MB))
$pagina = @(Get-CimInstance Win32_PageFileUsage)
foreach ($p in $pagina) { Poner ("Memoria virtual: {0}, {1} MB asignados" -f $p.Name, $p.AllocatedBaseSize) }

Poner ''
Poner '== Placa de video'
$nv = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if ($nv) {
    $q = & nvidia-smi --query-gpu=name,memory.total,driver_version,vbios_version,pcie.link.gen.max,pcie.link.width.max,power.limit,power.max_limit,clocks.max.graphics,temperature.gpu,utilization.gpu --format=csv,noheader
    Poner "nvidia-smi: $q"
    $bar = (& nvidia-smi -q -d MEMORY | Select-String -Pattern 'BAR1' -Context 0, 1 | ForEach-Object { $_.Context.PostContext } | Select-Object -First 1)
    Poner "Resizable BAR (BAR1): $($bar.Trim())"
}
else { Poner 'nvidia-smi no esta: sin datos de la placa' }
foreach ($v in Get-CimInstance Win32_VideoController) { Poner "Adaptador de Windows: $($v.Name), driver $($v.DriverVersion)" }

Poner ''
Poner '== Discos'
foreach ($d in Get-PhysicalDisk) { Poner ("  {0}: {1}, {2}, {3:N0} GB, salud {4}" -f $d.FriendlyName, $d.MediaType, $d.BusType, ($d.Size / 1GB), $d.HealthStatus) }
foreach ($u in Get-PSDrive -PSProvider FileSystem | Where-Object Used) { Poner ("  {0}: {1:N0} GB libres de {2:N0}" -f $u.Name, ($u.Free / 1GB), (($u.Used + $u.Free) / 1GB)) }

Poner ''
Poner '== Monitor'
foreach ($mo in Get-CimInstance -Namespace root\wmi WmiMonitorID -ErrorAction SilentlyContinue) {
    $nombre = -join ($mo.UserFriendlyName | Where-Object { $_ } | ForEach-Object { [char]$_ })
    Poner "  $nombre"
}
foreach ($vc in Get-CimInstance Win32_VideoController | Where-Object CurrentHorizontalResolution) {
    Poner ("  {0}x{1} a {2} Hz" -f $vc.CurrentHorizontalResolution, $vc.CurrentVerticalResolution, $vc.CurrentRefreshRate)
}

Poner ''
Poner '== Windows, lo que toca el rendimiento'
$hags = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers' -ErrorAction SilentlyContinue).HwSchMode
Poner "Programacion de GPU por hardware: $(if ($hags -eq 2) { 'prendida' } else { "valor $hags" })"
$plan = (powercfg /getactivescheme) -replace '^.*\(', '' -replace '\).*$', ''
Poner "Plan de energia: $plan"
$dg = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard Win32_DeviceGuard -ErrorAction SilentlyContinue
Poner "Aislamiento del nucleo (VBS): $(if ($dg.VirtualizationBasedSecurityStatus -eq 0) { 'apagado' } else { 'prendido' })"
$whea = @(Get-WinEvent -FilterHashtable @{ LogName = 'System'; ProviderName = 'Microsoft-Windows-WHEA-Logger'; StartTime = (Get-Date).AddDays(-30) } -ErrorAction SilentlyContinue)
Poner "Errores de hardware (WHEA) en 30 dias: $($whea.Count)"

Poner ''
Poner '== Registros de esta PC (donde estan las mediciones)'
$lugares = [ordered]@{
    'C:\Games\_registros\procesador'      = 'medir-procesador.ps1: reloj, temperatura, consumo, topes y 7-Zip, por fecha'
    'C:\Games\_registros'                 = 'rendimiento-*.csv (cada 5 s mientras se juega), ventilador-*.log, informes de CPU-Z y GPU-Z'
    'C:\Games\GTA VI - VODKA\logs'        = 'launcher.log de VODKA: FPS y dibujos cada 5 s, tirones, versiones'
    'C:\Games\_pruebas\gta6-comparacion'  = 'corridas de VIrage (benchmark automatico)'
    'C:\Games\_registros\vodka-ajustes'   = 'lecturas de leer-vodka.py (que eligio Fran en el lanzador)'
    'C:\Games\_respaldos'                 = 'respaldos fechados (partidas, configuraciones, vBIOS)'
}
foreach ($l in $lugares.Keys) {
    $n = @(Get-ChildItem $l -Recurse -File -ErrorAction SilentlyContinue)
    $ult = ($n | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime
    Poner ("  {0}  ({1} archivos, el ultimo {2:yyyy-MM-dd HH:mm}): {3}" -f $l, $n.Count, $ult, $lugares[$l])
}

$lineas | Set-Content -LiteralPath $archivo -Encoding UTF8
Write-Host ''
Write-Host "guardada en $archivo"
