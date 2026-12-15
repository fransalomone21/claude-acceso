# EN LA NOTEBOOK: trae el GTA VI y VODKA de la PC, los deja listos y prepara los sombreadores (2026-12-15).
# Lo sirve gta-a-la-note.ps1 desde la PC; Fran lo corre con una linea. Se puede cortar y volver a correr: retoma.
# Mide ANTES de bajar: que no sea la PC, el disco, y que la conexion sea por cable. No borra nada.
#   -PorWifi      copia igual aunque no haya cable (horas)
#   -SinPreparar  no prepara los sombreadores al final
#   -SoloMedir    mide y sale
#   -Raiz X       para probar: pone todo adentro de X y no toca el Escritorio ni el registro
param([string]$Servidor = '__SERVIDOR__', [switch]$PorWifi, [switch]$SinPreparar, [switch]$SoloMedir, [string]$Raiz)
$Juego = 'C:\Games\Grand Theft Auto VI'
$Vodka = 'C:\Games\GTA VI - VODKA'
$Margen = 20GB      # lo que tiene que sobrar: sombreadores (unos 5 GB), memoria virtual y aire para Windows
function Aca($d) { if ($Raiz) { Join-Path $Raiz ($d -replace '^([A-Za-z]):\\', '$1\') } else { $d } }
function Linea($t) { ''; "== $t" }

Linea 'Midiendo'
if (-not $Raiz -and $env:COMPUTERNAME -eq 'PCFRAN') { 'Esta es la PC. Esta linea se corre en la NOTEBOOK.'; exit 1 }
$dir = ([uri]$Servidor).Host
try { $m = Invoke-RestMethod -UseBasicParsing "$Servidor/manifiesto.json" -TimeoutSec 20 }
catch { "No llego a la PC ($Servidor): $($_.Exception.Message)"; 'Fijate que la PC este prendida, con la ventana del servidor abierta, y que las dos esten en el mismo router.'; exit 1 }
$arch = @($m.archivos)
if (Get-Process vodka, vodka-launcher -ErrorAction SilentlyContinue | Where-Object { -not $Raiz }) { 'VODKA esta abierto en esta compu: cerralo y volve a correr la linea.'; exit 1 }

# el disco: lo que falta bajar (lo que ya esta con su tamano, o a medias, no se cuenta) contra lo que hay
$falta = 0L
foreach ($a in $arch) {
    $d = Aca $a.destino; $hay = 0L
    foreach ($f in $d, "$d.parte") { if (Test-Path -LiteralPath $f) { $hay = [math]::Max($hay, (Get-Item -LiteralPath $f -Force).Length) } }
    $falta += [math]::Max(0L, [long]$a.tam - $hay)
}
$unidad = (Aca $Juego).Substring(0, 1)
$libre = (Get-PSDrive $unidad).Free
'Disco {0}: {1:N0} GB libres. Faltan bajar {2:N0} GB, y tienen que sobrar {3:N0}.' -f $unidad, ($libre/1GB), ($falta/1GB), ($Margen/1GB)
$entra = $libre -ge ($falta + $Margen)

# la conexion que va a usar de verdad para llegar a la PC
$ruta = Find-NetRoute -RemoteIPAddress $dir -ErrorAction SilentlyContinue | Select-Object -First 1
$placa = if ($ruta) { Get-NetAdapter -InterfaceIndex $ruta.InterfaceIndex -ErrorAction SilentlyContinue }
$cable = $placa -and $placa.MediaType -eq '802.3' -and $placa.InterfaceDescription -notmatch 'Wi-?Fi|Wireless|802\.11|ZeroTier'
if ($placa) {
    $mb = [math]::Max(1, $placa.ReceiveLinkSpeed / 8MB * $(if ($cable) { 0.9 } else { 0.4 }))
    'Conexion: {0} ({1}), enlace {2}: unos {3:N0} minutos.' -f $placa.Name, $(if ($cable) { 'cable' } else { 'SIN cable' }), $placa.LinkSpeed, ($falta/1MB/$mb/60)
    if ($cable -and $placa.ReceiveLinkSpeed -lt 900MB) { 'OJO: el cable enlaza a menos de 1 Gbps. Proba otro cable u otra boca del router: asi tarda diez veces mas.' }
}
& nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader 2>$null | ForEach-Object { "Placa: $_" }

if (-not $entra) {
    ''; 'NO ENTRA: hay que liberar {0:N0} GB mas. No se bajo ni se borro nada. Lo que mas ocupa:' -f (($falta + $Margen - $libre)/1GB)
    $mirar = 'C:\Games', "$env:USERPROFILE\Desktop\Juegos", "$env:USERPROFILE\Downloads", 'C:\Program Files (x86)\Steam\steamapps\common', 'C:\Program Files\Epic Games'
    $mirar | Where-Object { Test-Path -LiteralPath $_ } | ForEach-Object { Get-ChildItem -LiteralPath $_ -Force -ErrorAction SilentlyContinue } | ForEach-Object {
        $n = if ($_.PSIsContainer) { (Get-ChildItem -LiteralPath $_.FullName -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum } else { $_.Length }
        [pscustomobject]@{ GB = [math]::Round($n/1GB, 1); Donde = $_.FullName }
    } | Sort-Object GB -Descending | Select-Object -First 15 | Format-Table -AutoSize | Out-String -Width 160
    'Mandale esta pantalla a Claude y, cuando haya lugar, volve a correr la misma linea.'
    exit 2
}
if (-not $cable -and -not $PorWifi -and -not $Raiz) {
    ''; 'SIN CABLE: enchufa la notebook al router y volve a correr la misma linea. (Para copiar igual por Wi-Fi: agregale -PorWifi al final.)'
    exit 3
}
if ($SoloMedir) { 'Entra y la conexion sirve.'; exit 0 }

Linea 'Copiando (deja la notebook enchufada; si se corta, la misma linea retoma)'
if (-not $Raiz) {      # que no se suspenda mientras copia y prepara
    Add-Type -Namespace Win -Name Energia -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
    [void][Win.Energia]::SetThreadExecutionState(2147483649)
}
$traer = Join-Path $env:TEMP 'traer-gta.ps1'
Invoke-WebRequest -UseBasicParsing "$Servidor/traer.ps1" -OutFile $traer
$mas = @(); if ($Raiz) { $mas = '-Raiz', $Raiz }
& powershell -NoProfile -ExecutionPolicy Bypass -File $traer -Servidor $Servidor @mas
if ($LASTEXITCODE -ne 0) { 'La copia no termino. Volve a correr la misma linea: sigue desde donde quedo.'; exit 1 }

Linea 'Dejandolo listo'
$V = Aca $Vodka
$alla = Join-Path $V '_desde-la-pc'
foreach ($par in @('data\7952987A\saves', 'la partida'), @('data\7952987A\settings.ini', 'los ajustes del juego'), @('launcher-config.json', 'los ajustes del lanzador')) {
    $d = Join-Path $V $par[0]
    if (Test-Path -LiteralPath $d) { "  $($par[1]): ya habia en esta compu, no se toca"; continue }
    New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null
    Copy-Item -LiteralPath (Join-Path $alla $par[0]) -Destination $d -Recurse
    "  $($par[1]): puesta la copia de la PC"
}
New-Item -ItemType Directory -Force (Join-Path $V 'cache'), (Aca 'C:\Games\_registros') | Out-Null
$version = "$(& (Join-Path $V 'vodka.exe') --version 2>&1)"
"  VODKA contesta: $version"
if ($version -notmatch '\d+\.\d+\.\d+') {
    if (-not (Test-Path "$env:WINDIR\System32\vcruntime140_1.dll")) { 'Le falta a Windows el paquete de Microsoft Visual C++ x64: https://aka.ms/vs/17/release/vc_redist.x64.exe . Instalalo y volve a correr la linea.'; exit 1 }
    'FALLO: vodka.exe no arranca en esta compu. Mandale esta pantalla a Claude.'; exit 1
}
if ($Raiz) { 'PRUEBA: hasta aca.'; exit 0 }

$lnk = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'GTA VI (VODKA).lnk'))
$lnk.TargetPath = 'C:\Games\_herramientas\vodka-jugar.cmd'; $lnk.WorkingDirectory = $Vodka; $lnk.WindowStyle = 7
$lnk.IconLocation = "$Juego\gta6-2.ico,0"; $lnk.Save()
'  acceso "GTA VI (VODKA)" en el Escritorio'
# en una notebook con dos placas de video, que use la NVIDIA (es el ajuste de Windows, por usuario)
$gpu = 'HKCU:\Software\Microsoft\DirectX\UserGpuPreferences'
if (-not (Test-Path $gpu)) { New-Item -Path $gpu -Force | Out-Null }
Set-ItemProperty -Path $gpu -Name "$Vodka\vodka.exe" -Value 'GpuPreference=2;'
'  Windows va a usar la placa NVIDIA para el juego'

if (-not $SinPreparar) {
    Linea 'Preparando los sombreadores para la placa de esta notebook (puede tardar de 10 minutos a una hora; no abras el juego)'
    $antes = Get-Date
    Set-Content -LiteralPath 'C:\Games\_herramientas\vodka-preparar.pedido' -Value 'full' -Encoding ASCII
    & powershell -NoProfile -ExecutionPolicy Bypass -File 'C:\Games\_herramientas\vodka-preparar.ps1'
    $log = Get-ChildItem 'C:\Games\_registros' -Filter 'vodka-sombreadores-*.log' | Where-Object LastWriteTime -ge $antes | Sort-Object LastWriteTime | Select-Object -Last 1
    $fin = if ($log) { Get-Content -LiteralPath $log.FullName -Tail 1 }
    "  $fin"
    if ("$fin" -notmatch 'fin: codigo 0') { 'Los sombreadores no terminaron bien. El juego igual abre y los prepara el solo, con tirones la primera vez. Avisale a Claude.' }
}
Linea 'LISTO'
'Abri "GTA VI (VODKA)" del Escritorio, con la notebook enchufada. En la PC ya podes cerrar la ventana del servidor.'
exit 0
