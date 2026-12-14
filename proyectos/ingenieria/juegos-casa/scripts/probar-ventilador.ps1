# Prueba si el ventilador de la placa NVIDIA obedece un pedido (juegos-casa). Se corre como administrador,
# con el juego cerrado. Usa la libreria NvAPIWrapper que trae FanControl (la misma llamada que hace FanControl).
# Prediccion: en Auto el nivel deja de estar clavado en 78 %; con 40 % fijo las RPM bajan de 1500; con 100 %
# suben de 2500. El veredicto se lee de las RPM (el tacometro), no del pedido releido.
# Al terminar deja el modo y el nivel que habia antes, falle o no.
param(
    [string]$Lib = 'C:\Games\_herramientas\FanControl\NvAPIWrapper.dll',
    [string]$Informe = 'C:\Games\_respaldos\ventilador-2026-12-14\informe.txt'
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force (Split-Path $Informe) | Out-Null
function Write-Informe([string]$texto) { "$(Get-Date -Format HH:mm:ss) $texto" | Tee-Object -FilePath $Informe -Append }

Add-Type -Path $Lib
[NvAPIWrapper.NVIDIA]::Initialize()
$h = [NvAPIWrapper.GPU.PhysicalGPU]::GetPhysicalGPUs()[0].Handle
$api = [NvAPIWrapper.Native.GPUApi]

function Get-Estado {
    $c = $api::GetClientFanCoolersControl($h).FanCoolersControlEntries
    $s = $api::GetClientFanCoolersStatus($h).FanCoolersStatusEntries
    $t = (& nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader)
    "modo={0} pedido={1} actual={2} rpm={3}/{4} temp={5}C" -f $c[0].ControlMode, $c[0].Level, $s[0].CurrentLevel, $s[0].CurrentRPM, $s[1].CurrentRPM, $t
}

function Set-Ventilador([string]$modo, [int]$nivel) {
    $actual = $api::GetClientFanCoolersControl($h)
    $tipo = [NvAPIWrapper.Native.GPU.Structures.PrivateFanCoolersControlV1+FanCoolersControlEntry]
    $lista = [Array]::CreateInstance($tipo, $actual.FanCoolersControlEntries.Count)
    for ($i = 0; $i -lt $lista.Count; $i++) {
        $id = $actual.FanCoolersControlEntries[$i].CoolerId
        $m = [NvAPIWrapper.Native.GPU.FanCoolersControlMode]$modo
        $lista[$i] = if ($modo -eq 'Manual') { $tipo::new($id, $m, $nivel) } else { $tipo::new($id, $m) }
    }
    $api::SetClientFanCoolersControl($h, [NvAPIWrapper.Native.GPU.Structures.PrivateFanCoolersControlV1]::new($lista, $actual.UnknownUInt))
}

$antes = $api::GetClientFanCoolersControl($h).FanCoolersControlEntries[0]
$modoAntes = "$($antes.ControlMode)"; $nivelAntes = [int]$antes.Level
Write-Informe "=== PRUEBA DEL VENTILADOR"
Write-Informe "antes: $(Get-Estado)"
try {
    foreach ($paso in @(@('Auto', 0), @('Manual', 40), @('Manual', 100))) {
        try {
            Set-Ventilador $paso[0] $paso[1]
            Start-Sleep -Seconds 5
            Write-Informe "pedi $($paso[0]) $($paso[1]) -> a los 5 s:  $(Get-Estado)"
            Start-Sleep -Seconds 15
            Write-Informe "pedi $($paso[0]) $($paso[1]) -> a los 20 s: $(Get-Estado)"
        } catch { Write-Informe "ERROR en $($paso[0]) $($paso[1]): $($_.Exception.Message)" }
    }
} finally {
    Set-Ventilador $modoAntes $nivelAntes
    Start-Sleep -Seconds 5
    Write-Informe "repuesto ($modoAntes $nivelAntes): $(Get-Estado)"
    Write-Informe "=== FIN"
}
