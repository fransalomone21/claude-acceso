# La PC de casa hostea un mundo: que no se suspenda ni se reinicie sola (Fran, 2026-12-24; L1-16, L1-58).
#   pc-siempre-prendida.ps1              mide (no cambia nada, no pide admin); exit 1 si algo la puede apagar sola
#   pc-siempre-prendida.ps1 -Aplicar     lo pone (pide admin)
#   pc-siempre-prendida.ps1 -Deshacer    lo deja como estaba el 2026-12-24 (pide admin)
# Cubre: suspender e hibernar por inactividad en TODOS los planes, y el reinicio de Windows Update con alguien
# con la sesion abierta (los parches se siguen instalando; el reinicio lo hace Fran cuando quiere).
# NO cubre: un corte de luz, la fuente, ni que alguien apriete Apagar.
param([switch]$Aplicar, [switch]$Deshacer)

$claveAU = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'
# NoAutoRebootWithLoggedOnUsers solo vale con AUOptions = 4 (bajar e instalar solo)
$politica = [ordered]@{ NoAutoRebootWithLoggedOnUsers = 1; AUOptions = 4; ScheduledInstallDay = 0; ScheduledInstallTime = 3 }
$altoRend = '8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c'   # ya estaba en 'nunca' antes de este script

function Get-Planes { powercfg /list | ForEach-Object { if ($_ -match '([0-9a-f]{8}-[0-9a-f-]{27})') { $Matches[1] } } }
function Get-Indice($plan, $ajuste) {   # los dos ultimos numeros: enchufada, bateria
    $n = [regex]::Matches((powercfg /query $plan SUB_SLEEP $ajuste | Out-String), '0x([0-9a-fA-F]{8})')
    if ($n.Count -lt 2) { return $null }
    [Convert]::ToInt64($n[$n.Count - 2].Groups[1].Value, 16)
}

if ($Aplicar -or $Deshacer) {
    $yo = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
    if (-not $yo.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Write-Output 'ROJO: falta correrlo como administrador'; exit 2 }
    foreach ($p in Get-Planes) {
        $seg = 0
        if ($Deshacer -and $p -ne $altoRend) { $seg = 900 }
        powercfg /setacvalueindex $p SUB_SLEEP STANDBYIDLE $seg
        powercfg /setacvalueindex $p SUB_SLEEP HIBERNATEIDLE 0
    }
    if ($Aplicar) {
        if (-not (Test-Path $claveAU)) { New-Item -Path $claveAU -Force | Out-Null }
        foreach ($k in $politica.Keys) { New-ItemProperty -Path $claveAU -Name $k -Value $politica[$k] -PropertyType DWord -Force | Out-Null }
    } elseif (Test-Path $claveAU) {
        foreach ($k in $politica.Keys) { Remove-ItemProperty -Path $claveAU -Name $k -ErrorAction SilentlyContinue }
    }
}

$mal = 0
foreach ($p in Get-Planes) {
    foreach ($a in 'STANDBYIDLE', 'HIBERNATEIDLE') {
        $v = Get-Indice $p $a
        if ($v -eq 0) { Write-Output "OK    $p $a nunca" } else { $mal++; Write-Output "ROJO  $p $a a los $v s" }
    }
}
$au = Get-ItemProperty $claveAU -ErrorAction SilentlyContinue
foreach ($k in $politica.Keys) {
    if ($null -ne $au -and $au.$k -eq $politica[$k]) { Write-Output "OK    Windows Update $k = $($au.$k)" }
    else { $mal++; Write-Output "ROJO  Windows Update $k = '$($au.$k)' (va $($politica[$k]))" }
}
if ($mal) { Write-Output "ROJO: $mal cosa(s) la pueden apagar sola"; exit 1 }
Write-Output 'VERDE: no se suspende ni se reinicia sola'
exit 0
