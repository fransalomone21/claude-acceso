# Mide el procesador igual antes y despues de un cambio. No cambia ningun ajuste.
# Reposo, 6 y 16 hilos, en unos 3 minutos: puntaje de 7-Zip, reloj (contador de Windows) y sensores (informe de CPU-Z).
# CPU-Z pide administrador: se lanza elevado.  Uso: medir-procesador.ps1 -Etiqueta antes
param([Parameter(Mandatory)][string]$Etiqueta, [string]$Salida = 'C:\Games\_registros\procesador')

$sz = 'C:\Program Files\7-Zip\7z.exe'
$cpuz = 'C:\Program Files\CPUID\CPU-Z\cpuz.exe'
$dir = Join-Path $Salida ("{0}-{1}" -f (Get-Date -f 'yyyy-MM-dd-HHmm'), $Etiqueta)
New-Item -ItemType Directory -Force $dir | Out-Null
$res = Join-Path $dir 'resumen.txt'
function Anotar($t) { Add-Content -LiteralPath $res -Value $t -Encoding utf8 }

function Reloj($seg) {
    $fin = (Get-Date).AddSeconds($seg); $max = @(); $prom = @()
    while ((Get-Date) -lt $fin) {
        $f = Get-CimInstance Win32_PerfFormattedData_Counters_ProcessorInformation | Where-Object { $_.Name -match '^0,\d+$' }
        $max += ($f | Measure-Object PercentProcessorPerformance -Maximum).Maximum
        $prom += ($f | Measure-Object PercentProcessorPerformance -Average).Average
        Start-Sleep -Milliseconds 800
    }
    $b = 3801 / 100
    "reloj: promedio {0:N0} MHz, nucleo mas rapido {1:N0} MHz ({2} muestras)" -f (($prom | Measure-Object -Average).Average * $b), (($max | Measure-Object -Average).Average * $b), $max.Count
}

# La ruta de -txt va SIN comillas: con comillas CPU-Z 2.16 no deja informe ni avisa (medido 2026-12-15).
function Sensores($nombre) {
    $base = Join-Path $dir $nombre
    $p = Start-Process -FilePath $cpuz -ArgumentList "-txt=$base" -WorkingDirectory $dir -PassThru
    if (-not $p.WaitForExit(90000)) { Anotar "  CPU-Z no termino en 90 s ($nombre)"; $p.Kill(); return }
    $t = Get-ChildItem $dir -Filter "$nombre*" | Select-Object -First 1
    if (-not $t) { Anotar "  CPU-Z no dejo informe ($nombre)"; return }
    Get-Content $t.FullName | Where-Object { $_ -match '^\s+(Temperature [01]\s|Voltage [01]\s|Power 0[01]\s|Clock Speed [0-7]\s)' } | Select-Object -First 16 | ForEach-Object { Anotar "  $($_.Trim())" }
}

$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
Anotar "== $Etiqueta  $(Get-Date -f 'yyyy-MM-dd HH:mm:ss')  admin=$adm"
Start-Sleep 8
Anotar '-- REPOSO'; Anotar "  $(Reloj 5)"; Sensores 'reposo'

# Version de 3 minutos (pedido de Fran, 2026-12-15): 6 hilos parecido a un juego, 16 hilos a fondo.
foreach ($h in 6, 16) {
    Anotar "-- $h HILOS  $(Get-Date -f HH:mm:ss)"
    if ($h -eq 16) { & $sz b 1 "-mmt$h" | Where-Object { $_ -match '^Tot:' } | ForEach-Object { Anotar "  7-Zip $_" } }
    $carga = Start-Process -FilePath $sz -ArgumentList 'b', '99', "-mmt$h" -WindowStyle Hidden -PassThru
    Start-Sleep 38
    Anotar "  $(Reloj 6)"
    Sensores "hilos$h"
    if (-not $carga.HasExited) { $carga.Kill() } else { Anotar '  OJO: la carga termino antes que la medicion' }
}
$w = @(Get-WinEvent -FilterHashtable @{LogName = 'System'; ProviderName = 'Microsoft-Windows-WHEA-Logger'; StartTime = (Get-Date).AddHours(-24) } -ErrorAction SilentlyContinue)
Anotar "-- Errores de hardware (WHEA) en 24 h: $($w.Count)"
Anotar "FIN $(Get-Date -f HH:mm:ss)"
