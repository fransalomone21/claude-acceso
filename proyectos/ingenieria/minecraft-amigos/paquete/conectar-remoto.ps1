# Habilita que la note de Fran entre por SSH a una maquina invitada (la de Agustin, 2026-12-15; L0-16). Lo corre el dueno
# de la maquina, en una Terminal de administrador. Solo con la llave de Fran (sin contrasenas) y solo desde las IP de la
# note: el firewall no deja entrar a nadie mas. Las marcas @LLAVE@ y @IPS@ las pone servir-remoto.ps1 (no van al repo).
# Se saca todo con:  & ([scriptblock]::Create((irm <misma direccion>))) -Sacar
param([switch]$Sacar)
$regla = 'Claude-Fran-SSH'
$dir = Join-Path $env:ProgramData 'ssh'
$llaves = Join-Path $dir 'administrators_authorized_keys'
$conf = Join-Path $dir 'sshd_config'
$llave = '@LLAVE@'
$ips = '@IPS@' -split ','

$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Write-Host 'ROJO: abri la Terminal como administrador y pega la linea de nuevo.' -ForegroundColor Red; return }

if ($Sacar) {
    Stop-Service sshd -ErrorAction SilentlyContinue
    Set-Service sshd -StartupType Disabled -ErrorAction SilentlyContinue
    Remove-NetFirewallRule -Name $regla -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $llaves) {
        $quedan = @(Get-Content -LiteralPath $llaves | Where-Object { $_.Trim() -and $_.Trim() -ne $llave })
        if ($quedan.Count) { [IO.File]::WriteAllLines($llaves, [string[]]$quedan) } else { Remove-Item -LiteralPath $llaves -Force }
    }
    Write-Host 'LISTO: Fran ya no puede entrar a esta maquina.' -ForegroundColor Green; return
}

if (-not (Get-Service sshd -ErrorAction SilentlyContinue)) {
    Write-Host 'Instalando el servidor SSH de Windows (puede tardar unos minutos)...'
    Add-WindowsCapability -Online -Name 'OpenSSH.Server~~~~0.0.1.0' | Out-Null
}
if (-not (Get-Service sshd -ErrorAction SilentlyContinue)) { Write-Host 'ROJO: no se instalo el servidor SSH.' -ForegroundColor Red; return }
Start-Service sshd   # la primera vez crea sshd_config y las llaves de la maquina

$ya = if (Test-Path -LiteralPath $llaves) { @(Get-Content -LiteralPath $llaves) } else { @() }
if ($ya -notcontains $llave) { [IO.File]::WriteAllLines($llaves, [string[]](@($ya) + $llave)) }
icacls $llaves /inheritance:r /grant '*S-1-5-32-544:F' /grant '*S-1-5-18:F' | Out-Null

# sin contrasenas: solo llave. La linea va arriba de todo, porque manda la primera que aparece
$t = [IO.File]::ReadAllText($conf)
if ($t -notmatch '(?m)^PasswordAuthentication no') { [IO.File]::WriteAllText($conf, "PasswordAuthentication no`r`n" + $t) }

# la regla que trae Windows abre el puerto a cualquiera: se apaga y queda una que solo acepta la note de Fran
Get-NetFirewallRule -Name 'OpenSSH-Server-In-TCP*' -ErrorAction SilentlyContinue | Disable-NetFirewallRule
Remove-NetFirewallRule -Name $regla -ErrorAction SilentlyContinue
New-NetFirewallRule -Name $regla -DisplayName $regla -Direction Inbound -Protocol TCP -LocalPort 22 -RemoteAddress $ips -Action Allow -Profile Any | Out-Null
Restart-Service sshd

$mias = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^(127|169)\.' } | ForEach-Object IPAddress) -join ', '
Write-Host "LISTO. Pasale esto a Fran ->  usuario: $env:USERNAME   direccion: $mias" -ForegroundColor Green
