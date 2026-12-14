# Deshace preparar-ssh-note.ps1 EN LA NOTEBOOK (como administrador): saca la regla del firewall, la llave de la PC, el
# DefaultShell y la capacidad OpenSSH Server. Despues de esto la PC ya no puede entrar a la notebook.
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Start-Process powershell -Verb RunAs -ArgumentList "-ExecutionPolicy Bypass -NoExit -File `"$PSCommandPath`""; exit }
Stop-Service sshd -ErrorAction SilentlyContinue
Remove-NetFirewallRule -Name 'SSH-desde-la-PC' -ErrorAction SilentlyContinue
Remove-ItemProperty -Path 'HKLM:\SOFTWARE\OpenSSH' -Name DefaultShell -ErrorAction SilentlyContinue
foreach ($f in @("$env:ProgramData\ssh\administrators_authorized_keys") + @(Get-ChildItem 'C:\Users\*\.ssh\authorized_keys' -ErrorAction SilentlyContinue | ForEach-Object FullName)) {
    if (Test-Path $f) {
        $resto = (Get-Content $f) | Where-Object { $_ -and $_ -notmatch 'pc-a-notebook-por-zerotier' }
        if ($resto) { Set-Content -LiteralPath $f -Value $resto -Encoding ascii } else { Remove-Item -LiteralPath $f -Force }
    }
}
Get-WindowsCapability -Online -Name 'OpenSSH.Server*' | Where-Object State -eq 'Installed' | ForEach-Object { Remove-WindowsCapability -Online -Name $_.Name | Out-Null }
if (Get-Service sshd -ErrorAction SilentlyContinue) { Write-Host "QUEDO sshd: puede pedir reiniciar para terminar de sacarlo" -ForegroundColor Yellow; exit 1 }
Write-Host "LISTO: la notebook ya no acepta entradas por SSH." -ForegroundColor Green
