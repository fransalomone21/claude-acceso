# Abre la NOTEBOOK a la PC por SSH (la vuelta del acceso que ya existe de la note a la PC), UNA sola vez.
# Pedido de Fran, 2026-12-13: «quiero que sea full duplex esa conexion por ssh».
# Corre EN LA NOTEBOOK, como administrador (si no lo es, se relanza y Windows pregunta: Si).
# Deja: OpenSSH Server de Windows (capacidad opcional de Microsoft), arranca solo con Windows; entrada SOLO con la
# llave de la PC (sin contrasena) y SOLO desde la IP de ZeroTier de la PC (no desde el resto de la red: ahi estan los
# amigos). La shell de la sesion es PowerShell. Se deshace con quitar-ssh-note.ps1.
param(
    [string]$Llave = 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOa7wFh8D2IUBSQj6GaIxteQWTKNscyvLy/fV2KkgvFD pc-a-notebook-por-zerotier',
    [string]$Desde = '10.147.20.3',
    [string]$Usuario = $env:USERNAME
)
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) {
    Start-Process powershell -Verb RunAs -ArgumentList "-ExecutionPolicy Bypass -NoExit -File `"$PSCommandPath`" -Usuario `"$Usuario`""
    exit
}
function Fallar($m) { Write-Host "NO QUEDO: $m" -ForegroundColor Red; exit 1 }
if ($Llave -notmatch '^ssh-ed25519 \S+ pc-a-notebook-por-zerotier$') { Fallar "la llave no tiene la forma esperada" }

$cap = Get-WindowsCapability -Online -Name 'OpenSSH.Server*' | Select-Object -First 1
if ($cap.State -ne 'Installed') {
    Write-Host "Instalando OpenSSH Server de Windows (necesita internet)..." -ForegroundColor Yellow
    Add-WindowsCapability -Online -Name $cap.Name | Out-Null
}
if (-not (Get-Service sshd -ErrorAction SilentlyContinue)) { Fallar "no aparecio el servicio sshd" }
Start-Service sshd; Start-Sleep 2; Stop-Service sshd            # el primer arranque crea C:\ProgramData\ssh
$cfg = "$env:ProgramData\ssh\sshd_config"; if (-not (Test-Path $cfg)) { Fallar "no aparecio $cfg" }

function Escribir-Llave($ruta, $dueno) {
    New-Item -ItemType Directory -Force (Split-Path $ruta) | Out-Null
    $previo = if (Test-Path $ruta) { (Get-Content $ruta) | Where-Object { $_ -and $_ -notmatch 'pc-a-notebook-por-zerotier' } } else { @() }
    [IO.File]::WriteAllText($ruta, ((@($previo) + $Llave) -join "`n") + "`n", (New-Object Text.UTF8Encoding($false)))
    icacls $ruta /inheritance:r /grant "SYSTEM:F" /grant "*S-1-5-32-544:F" /grant "${dueno}:F" | Out-Null
}
Escribir-Llave "$env:ProgramData\ssh\administrators_authorized_keys" 'SYSTEM'
$perfil = (Get-CimInstance Win32_UserProfile | Where-Object { $_.LocalPath -match "\\$([regex]::Escape($Usuario))$" } | Select-Object -First 1).LocalPath
if ($perfil) { Escribir-Llave "$perfil\.ssh\authorized_keys" $Usuario }

# solo llave (va arriba: en sshd gana la primera aparicion)
$lineas = Get-Content $cfg | Where-Object { $_ -notmatch '^\s*#?\s*(PasswordAuthentication|PubkeyAuthentication|KbdInteractiveAuthentication)\b' }
[IO.File]::WriteAllText($cfg, ((@('PasswordAuthentication no', 'KbdInteractiveAuthentication no', 'PubkeyAuthentication yes') + $lineas) -join "`r`n") + "`r`n", (New-Object Text.UTF8Encoding($false)))
New-Item -Path 'HKLM:\SOFTWARE\OpenSSH' -Force | Out-Null
New-ItemProperty -Path 'HKLM:\SOFTWARE\OpenSSH' -Name DefaultShell -PropertyType String -Force -Value "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" | Out-Null

# firewall: se saca la regla abierta que pone la instalacion (deja entrar a cualquiera al 22) y queda solo la PC
Get-NetFirewallRule -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'OpenSSH|sshd' -or $_.DisplayName -match 'OpenSSH|sshd' } | Remove-NetFirewallRule -ErrorAction SilentlyContinue
Remove-NetFirewallRule -Name 'SSH-desde-la-PC' -ErrorAction SilentlyContinue
New-NetFirewallRule -Name 'SSH-desde-la-PC' -DisplayName 'SSH desde la PC de casa (solo su IP de ZeroTier)' -Direction Inbound -Protocol TCP `
    -LocalPort 22 -RemoteAddress $Desde -Action Allow -Profile Any | Out-Null

Set-Service sshd -StartupType Automatic; Start-Service sshd
if ((Get-Service sshd).Status -ne 'Running') { Fallar "sshd no quedo andando" }
Write-Host "LISTO. La PC ($Desde) ya puede entrar a esta notebook con su llave. Podes cerrar esta ventana." -ForegroundColor Green
