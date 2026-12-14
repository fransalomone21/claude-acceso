# ventilador-inteligente.ps1 -- el ventilador de la 3090 decidido solo, por temperatura y por juego (2026-12-14)
#
# Por que asi (medido el 2026-12-14): el Afterburner 4.6.5 no logra mover este ventilador (Zotac 3090); por NvAPI
# (la libreria NvAPIWrapper, la misma de FanControl) SI obedece, pero escribir pide administrador
# (NVAPI_INVALID_USER_PRIVILEGE sin admin). En automatico de fabrica la placa PARA el ventilador en reposo (0 RPM),
# y un pedido manual de 40 % no lo arranca desde parado; 100 % = ~3065 RPM.
#
# Que hace, cada 3 s:
#   - con un juego pesado abierto (lista $juegos) o el archivo forzar-100.txt: 100 %
#   - si no, por temperatura: >= 56 C 100 %, >= 50 C 80 %, >= 42 C 60 %, menos de 42 C automatico de fabrica
#   - sube al instante; baja recien despues de 30 s seguidos pidiendo menos (no oscila)
#   - si algo falla, intenta dejar 100 % (de lo que falla, mejor que quede fria y ruidosa)
# Anota cada cambio en C:\Games\_registros\ventilador-AAAA-MM-DD.log. Lo corre la tarea Ventilador-inteligente
# (SYSTEM, al prender la PC). Para forzar 100 % a mano: crear C:\Games\_herramientas\ventilador\forzar-100.txt.
#
#   ventilador-inteligente.ps1            el bucle
#   ventilador-inteligente.ps1 -UnaVuelta  decide y aplica una vez, y sale (prueba)

param([switch]$UnaVuelta)

$ErrorActionPreference = 'Stop'
# el script y la dll viven en una carpeta que solo administradores y SYSTEM pueden escribir (los corre SYSTEM);
# el forzado vive aparte, donde cualquier usuario lo puede crear
$dll = 'C:\Games\_herramientas\sistema\NvAPIWrapper.dll'
$forzar = 'C:\Games\_herramientas\ventilador\forzar-100.txt'
$carpetaLog = 'C:\Games\_registros'
$juegos = @('larp', 'vodka', 'game_scarlett_master', 'darner', 'rpcs3', 'pcsx2-qt', 'pcsx2',
            'SparkingZERO-Win64-Shipping', 'GTA5', 'GTA5_Enhanced', 'tlou-i', 'tlou-ii')

New-Item -ItemType Directory -Force $carpetaLog | Out-Null
function Log($t) {
    Add-Content -LiteralPath (Join-Path $carpetaLog ('ventilador-{0:yyyy-MM-dd}.log' -f (Get-Date))) -Encoding ASCII -Value ('{0:HH:mm:ss} {1}' -f (Get-Date), $t)
}

Add-Type -Path $dll
[NvAPIWrapper.NVIDIA]::Initialize()
$gpu = [NvAPIWrapper.GPU.PhysicalGPU]::GetPhysicalGPUs()[0]
$h = $gpu.Handle
$api = [NvAPIWrapper.Native.GPUApi]
$tipo = [NvAPIWrapper.Native.GPU.Structures.PrivateFanCoolersControlV1+FanCoolersControlEntry]

function Poner([string]$modo, [int]$nivel) {
    $act = $api::GetClientFanCoolersControl($h)
    $lista = [Array]::CreateInstance($tipo, $act.FanCoolersControlEntries.Count)
    for ($i = 0; $i -lt $lista.Count; $i++) {
        $id = $act.FanCoolersControlEntries[$i].CoolerId
        $m = [NvAPIWrapper.Native.GPU.FanCoolersControlMode]$modo
        $lista[$i] = if ($modo -eq 'Manual') { $tipo::new($id, $m, $nivel) } else { $tipo::new($id, $m) }
    }
    $api::SetClientFanCoolersControl($h, [NvAPIWrapper.Native.GPU.Structures.PrivateFanCoolersControlV1]::new($lista, $act.UnknownUInt))
}
function Temp { [int](($gpu.ThermalInformation.ThermalSensors | Select-Object -First 1).CurrentTemperature) }
function Rpm { $s = $api::GetClientFanCoolersStatus($h).FanCoolersStatusEntries; '{0}/{1}' -f $s[0].CurrentRPM, $s[1].CurrentRPM }
function Objetivo([int]$t, [string]$juego) {
    if (Test-Path -LiteralPath $forzar) { return @(100, 'forzado (forzar-100.txt)') }
    if ($juego) { return @(100, "juego abierto: $juego") }
    if ($t -ge 56) { return @(100, "temp $t >= 56") }
    if ($t -ge 50) { return @(80, "temp $t >= 50") }
    if ($t -ge 42) { return @(60, "temp $t >= 42") }
    return @('Auto', "temp $t < 42")
}

$actual = $null
$bajarDesde = $null
Log ("=== arranca (usuario {0}, sesion {1})" -f $env:USERNAME, (Get-Process -Id $PID).SessionId)
try {
    while ($true) {
        $t = Temp
        # un juego cuenta si esta JUGANDO: vodka/larp preparando sombreadores (prepare-shaders) no calienta la placa
        $j = $null
        foreach ($pj in @(Get-Process -Name $juegos -ErrorAction SilentlyContinue)) {
            $cl = (Get-CimInstance Win32_Process -Filter "ProcessId=$($pj.Id)" -ErrorAction SilentlyContinue).CommandLine
            if ("$cl" -notmatch 'prepare-shaders') { $j = $pj.ProcessName; break }
        }
        $o, $por = Objetivo $t $j
        if ("$o" -ne "$actual") {
            $sube = ($null -eq $actual) -or ("$o" -eq '100') -or ("$actual" -eq 'Auto') -or (("$o" -ne 'Auto') -and ([int]$o -gt [int]$actual))
            if ($sube) { $cambiar = $true }
            else {
                if (-not $bajarDesde) { $bajarDesde = Get-Date }
                $cambiar = ((Get-Date) - $bajarDesde).TotalSeconds -ge 30
            }
            if ($cambiar -or $UnaVuelta) {
                if ("$o" -eq 'Auto') { Poner 'Auto' 0 } else { Poner 'Manual' ([int]$o) }
                Start-Sleep -Milliseconds 300
                Log ("{0} -> {1} ({2}); rpm {3}" -f $(if ($null -eq $actual) { 'inicio' } else { "$actual" }), "$o", $por, (Rpm))
                $actual = $o
                $bajarDesde = $null
            }
        } else { $bajarDesde = $null }
        if ($UnaVuelta) { break }
        Start-Sleep -Seconds 3
    }
} catch {
    Log "ERROR: $($_.Exception.Message)"
    try { Poner 'Manual' 100; Log 'por el error queda en 100 %' } catch { Log "tampoco pudo poner 100 %: $($_.Exception.Message)" }
    exit 1
}
