# actualizar-ventilador.ps1 -- instala la version del repo del ventilador inteligente en la carpeta de SYSTEM
# (con admin: Fran acepta la ventana) y la prueba por efecto. La carpeta C:\Games\_herramientas\sistema es solo de
# administradores a proposito: por eso cambiar el control pide esta ventana.
# Antes de instalar, la logica nueva se prueba sin admin: ventilador-inteligente.ps1 -Simular <temperaturas>.
# Informe: C:\Games\_respaldos\admin-2026-12-14\informe.txt

$ErrorActionPreference = 'Continue'
$inf = 'C:\Games\_respaldos\admin-2026-12-14\informe.txt'
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l -Encoding ASCII }
$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $adm) { Log 'sin admin: no se hizo nada'; exit 2 }
$sis = 'C:\Games\_herramientas\sistema'
$forzar = 'C:\Games\_herramientas\ventilador\forzar-100.txt'
Log '=== ACTUALIZAR VENTILADOR'
Stop-ScheduledTask -TaskName 'Ventilador-inteligente' -ErrorAction SilentlyContinue
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'ventilador-inteligente.ps1') -Destination $sis -Force
& icacls (Join-Path $sis 'ventilador-inteligente.ps1') /reset | Out-Null
Log ('instalado: ' + (Get-FileHash -LiteralPath (Join-Path $sis 'ventilador-inteligente.ps1') -Algorithm MD5).Hash + ' / repo ' + (Get-FileHash -LiteralPath (Join-Path $PSScriptRoot 'ventilador-inteligente.ps1') -Algorithm MD5).Hash)
Start-ScheduledTask -TaskName 'Ventilador-inteligente'

Add-Type -Path (Join-Path $sis 'NvAPIWrapper.dll')
[NvAPIWrapper.NVIDIA]::Initialize()
$gpu = [NvAPIWrapper.GPU.PhysicalGPU]::GetPhysicalGPUs()[0]
$api = [NvAPIWrapper.Native.GPUApi]
function Estado {
    $c = $api::GetClientFanCoolersControl($gpu.Handle).FanCoolersControlEntries[0]
    $s = $api::GetClientFanCoolersStatus($gpu.Handle).FanCoolersStatusEntries
    '{0} {1} %, {2} rpm, {3} C' -f $c.ControlMode, $c.Level, $s[0].CurrentRPM, ($gpu.ThermalInformation.ThermalSensors | Select-Object -First 1).CurrentTemperature
}
Start-Sleep 10; Log "reposo: $(Estado)"
New-Item -ItemType File -Path $forzar -Force | Out-Null; Start-Sleep 12; $f = Estado; Log "forzado: $f"
Remove-Item -LiteralPath $forzar -Force; Start-Sleep 70; Log "sin forzar 70 s: $(Estado)"
Log $(if ($f -match '^Manual 100 %, (\d+) rpm' -and [int]$Matches[1] -gt 2500) { 'VERDE: el control nuevo mueve el ventilador' } else { 'ROJO: el forzado no llego a 100 %' })
Log ('log: ' + ((Get-Content -LiteralPath ('C:\Games\_registros\ventilador-{0:yyyy-MM-dd}.log' -f (Get-Date)) -Tail 4) -join ' | '))
Log '=== FIN'
