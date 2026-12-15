# liberar-memoria.ps1 -- lo que Fran aprobo el 2026-12-15 para que el GTA tenga mas RAM (pide admin: Fran acepta la ventana).
#   .\liberar-memoria.ps1             aplica: Edge sin precarga de fondo (politica de maquina), grabacion de fondo de Xbox apagada
#                                     en Fran y Juegos, seis programas fuera del arranque de Fran, tres servicios a Manual
#   .\liberar-memoria.ps1 -Deshacer   vuelve todo a como estaba, segun el estado guardado la primera vez
# Los usuarios se tocan por HKU\<SID>: desde la app de Claude, HKCU es una copia privada.
param([switch]$Deshacer)
$ErrorActionPreference = 'Stop'
$dir = 'C:\Games\_respaldos\liberar-memoria'
New-Item -ItemType Directory -Force $dir | Out-Null
$inf = Join-Path $dir 'informe.txt'
$est = Join-Path $dir 'estado-anterior.json'
function Log($t) { $l = '{0:yyyy-MM-dd HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l -Encoding ASCII }
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Log 'sin admin: no se hizo nada'; exit 2 }

$sid = @{}
foreach ($u in 'Fran', 'Juegos') { $sid[$u] = (New-Object Security.Principal.NTAccount($u)).Translate([Security.Principal.SecurityIdentifier]).Value }
$edge = 'Registry::HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Edge'
$runF = "Registry::HKEY_USERS\$($sid.Fran)\Software\Microsoft\Windows\CurrentVersion\Run"
$aprF = "Registry::HKEY_USERS\$($sid.Fran)\Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"
$arranque = 'ut', 'utweb', 'RobloxPlayerBeta', 'electron.app.CurseForge', 'Teams', 'EpicGamesLauncher'
$servicios = 'GooglePlayGamesServices-*', 'LmsaWindowsService', 'AUEPLauncher'

function Valor($k, $n) { if (Test-Path -LiteralPath $k) { $i = Get-Item -LiteralPath $k; if ($i.GetValueNames() -contains $n) { return , $i.GetValue($n) } }; return $null }
function Poner($k, $n, $v, $tipo) {
    if ($null -eq $v) { if ((Test-Path -LiteralPath $k) -and ((Get-Item -LiteralPath $k).GetValueNames() -contains $n)) { Remove-ItemProperty -LiteralPath $k -Name $n }; return }
    if (-not (Test-Path -LiteralPath $k)) { New-Item -Path $k -Force | Out-Null }
    New-ItemProperty -LiteralPath $k -Name $n -Value $v -PropertyType $tipo -Force | Out-Null
}

# lo que se cambia en el registro: clave, nombre, valor nuevo, tipo
$off = [byte[]](3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)   # lo mismo que escribe el Administrador de tareas al deshabilitar
$cambios = @(
    @{ k = $edge; n = 'StartupBoostEnabled'; v = 0; t = 'DWord' },
    @{ k = $edge; n = 'BackgroundModeEnabled'; v = 0; t = 'DWord' }
)
foreach ($u in 'Fran', 'Juegos') {
    if (Test-Path "Registry::HKEY_USERS\$($sid[$u])") { $cambios += @{ k = "Registry::HKEY_USERS\$($sid[$u])\Software\Microsoft\Windows\CurrentVersion\GameDVR"; n = 'HistoricalCaptureEnabled'; v = 0; t = 'DWord' } }
    else { Log "AMARILLO: el usuario $u no tiene la sesion abierta; su grabacion de fondo no se toco" }
}
foreach ($a in $arranque) { if ($null -ne (Valor $runF $a)) { $cambios += @{ k = $aprF; n = $a; v = $off; t = 'Binary' } } else { Log "AMARILLO: $a no esta en el arranque por registro de Fran" } }

if ($Deshacer) {
    Log '=== DESHACER'
    if (-not (Test-Path $est)) { Log 'ROJO: no hay estado anterior guardado'; exit 1 }
    $j = Get-Content -LiteralPath $est -Raw | ConvertFrom-Json
    foreach ($r in $j.registro) { $v = $r.v; if ($null -ne $v -and $r.t -eq 'Binary') { $v = [byte[]]$v }; Poner $r.k $r.n $v $r.t; Log "vuelto: $($r.n)" }
    foreach ($s in $j.servicios) { Set-Service -Name $s.n -StartupType $s.modo; Start-Service -Name $s.n -ErrorAction SilentlyContinue; Log "vuelto: servicio $($s.n) -> $($s.modo)" }
    Log '=== FIN'; exit 0
}

Log '=== APLICAR'
$svc = @(Get-Service -Name $servicios -ErrorAction SilentlyContinue)
if (-not (Test-Path $est)) {
    @{ registro = @($cambios | ForEach-Object { @{ k = $_.k; n = $_.n; v = (Valor $_.k $_.n); t = $_.t } }); servicios = @($svc | ForEach-Object { @{ n = $_.Name; modo = "$($_.StartType)" } }) } |
        ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $est -Encoding UTF8
    Log 'estado anterior guardado'
}
foreach ($c in $cambios) {
    Poner $c.k $c.n $c.v $c.t
    $q = Valor $c.k $c.n
    Log ('{0} {1} = {2}' -f $(if ((@($q) -join ',') -eq (@($c.v) -join ',')) { 'VERDE' } else { 'ROJO' }), $c.n, (@($q) -join ','))
}
foreach ($s in $svc) {
    try { Set-Service -Name $s.Name -StartupType Manual; Stop-Service -Name $s.Name -Force -ErrorAction Stop } catch { Log "AMARILLO: $($s.Name): $($_.Exception.Message)" }
    $n = Get-Service -Name $s.Name; Log ('{0} servicio {1}: {2}, {3}' -f $(if ("$($n.StartType)" -eq 'Manual') { 'VERDE' } else { 'ROJO' }), $n.Name, $n.StartType, $n.Status)
}
Log '=== FIN'
