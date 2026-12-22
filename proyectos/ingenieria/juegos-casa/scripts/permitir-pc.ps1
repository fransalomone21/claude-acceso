# Deja que la PC (10.147.20.3, ZeroTier) entre por SSH a ESTA maquina, solo con su llave.
# Se pega en un PowerShell de ADMINISTRADOR de la notebook vieja o de la note principal (2026-12-21, pedido de Fran).
# Deshacer: borrar la linea 'pc-a-notebook-por-zerotier' de los dos archivos de llaves y
#           Remove-NetFirewallRule -DisplayName 'SSH desde la PC (ZeroTier)'
$llave = 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOa7wFh8D2IUBSQj6GaIxteQWTKNscyvLy/fV2KkgvFD pc-a-notebook-por-zerotier'
if (-not (Get-Service sshd -ErrorAction SilentlyContinue)) { Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0 | Out-Null }
Set-Service sshd -StartupType Automatic; Start-Service sshd
$adm = Join-Path $env:ProgramData 'ssh\administrators_authorized_keys'
$usr = Join-Path $env:USERPROFILE '.ssh\authorized_keys'
New-Item -ItemType Directory -Force (Split-Path $usr) | Out-Null
foreach ($archivo in @($adm, $usr)) {
    $hay = (Test-Path $archivo) -and (Select-String -Path $archivo -SimpleMatch 'pc-a-notebook-por-zerotier' -Quiet)
    if (-not $hay) { Add-Content -Path $archivo -Value $llave -Encoding ASCII }
}
icacls $adm /inheritance:r /grant '*S-1-5-32-544:F' '*S-1-5-18:F' | Out-Null
if (-not (Get-NetFirewallRule -DisplayName 'SSH desde la PC (ZeroTier)' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'SSH desde la PC (ZeroTier)' -Direction Inbound -Protocol TCP -LocalPort 22 -RemoteAddress 10.147.20.3 -Action Allow | Out-Null
}
$ok = (Get-Service sshd).Status -eq 'Running' -and (Select-String -Path $adm -SimpleMatch 'pc-a-notebook-por-zerotier' -Quiet) -and [bool](Get-NetFirewallRule -DisplayName 'SSH desde la PC (ZeroTier)' -ErrorAction SilentlyContinue)
if ($ok) { "LISTO: la PC ya puede entrar a $env:COMPUTERNAME como $env:USERNAME" } else { "FALLO: mandale una foto de esto a Claude" }
