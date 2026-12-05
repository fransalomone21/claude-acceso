# Kit de red del invitado (docs/18-red-v2.md 3.2; L0-16, L1-13, R-02): instala ZeroTier y une la maquina a la red de
# la casa. El id de la red NO esta en el repo: se lee de 'red-zerotier.txt' al lado de este script (lo pone Fran en la
# copia que le da al invitado). Despues Fran autoriza la maquina en my.zerotier.com y le da de baja cuando se va.
# Un invitado en la red de casa no necesita esto.
#   (sin nada)  instala si falta (winget), se une (pide permiso de administrador) y espera a que Fran lo autorice
#   -Medir      sin permisos: el archivo del id, ZeroTier instalado y si la Casa contesta por ZeroTier
param([switch]$Medir)

$casa = '10.147.20.2'
$archivo = Join-Path $PSScriptRoot 'red-zerotier.txt'
$cli = Join-Path ${env:ProgramFiles(x86)} 'ZeroTier\One\zerotier-cli.bat'

function Contesta {
    try { $c = New-Object Net.Sockets.TcpClient; $a = $c.BeginConnect($casa, 8765, $null, $null); $ok = $a.AsyncWaitHandle.WaitOne(3000) -and $c.Connected; $c.Close(); return $ok } catch { return $false }
}

$red = if (Test-Path -LiteralPath $archivo) { (Get-Content -LiteralPath $archivo -TotalCount 1).Trim() } else { '' }
$idOk = $red -match '^[0-9a-fA-F]{16}$'
$instalado = Test-Path -LiteralPath $cli

if ($Medir) {
    Write-Output ("{0}: id de la red en red-zerotier.txt" -f $(if ($idOk) { 'VERDE' } else { 'ROJO' }))
    Write-Output ("{0}: ZeroTier instalado" -f $(if ($instalado) { 'VERDE' } else { 'ROJO' }))
    $c = Contesta
    Write-Output ("{0}: la Casa contesta por ZeroTier ({1}:8765)" -f $(if ($c) { 'VERDE' } else { 'ROJO' }), $casa)
    if ($idOk -and $instalado -and $c) { exit 0 } else { exit 1 }
}

if (-not $idOk) { Write-Output "Falta el id de la red: pedile a Fran el archivo red-zerotier.txt y ponelo al lado de este script."; exit 1 }

$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) {
    Write-Output "Windows va a pedir permiso de administrador (instalar ZeroTier y unirse a la red): decile que si."
    $p = Start-Process powershell -Verb RunAs -Wait -PassThru -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"")
    exit $p.ExitCode
}

if (-not $instalado) {
    Write-Output "Instalando ZeroTier..."
    winget install --id ZeroTier.ZeroTierOne -e --silent --accept-package-agreements --accept-source-agreements
    for ($i = 0; $i -lt 30 -and -not (Test-Path -LiteralPath $cli); $i++) { Start-Sleep 2 }
    if (-not (Test-Path -LiteralPath $cli)) { Write-Output "ZeroTier no quedo instalado (winget). Instalalo de zerotier.com y volve a correr esto."; exit 1 }
}

& $cli join $red | Out-Null
$nodo = ((& $cli info) -split ' ')[2]
Write-Output "Unido a la red. Decile a Fran que autorice esta maquina en my.zerotier.com: dispositivo $nodo"
for ($i = 0; $i -lt 90; $i++) {
    if (Contesta) { Write-Output "LISTO: la Casa contesta por ZeroTier. Ya podes abrir Minecraft."; exit 0 }
    Start-Sleep 5
}
Write-Output "Todavia no llego a la Casa: Fran tiene que autorizar el dispositivo $nodo (o la note esta apagada). Volve a correr esto despues."
exit 1
