# Blindar la PC antes de instalar algo de origen dudoso (juegos-casa, 2026-12-13).
# Se corre COMO ADMINISTRADOR (lo lanza la sesion con -Verb RunAs: Fran acepta la ventana de Windows).
# Hace: firmas de Defender al dia, nube/muestras/PUA prendidos, saca las exclusiones de carpetas que ya no existen
# y lista las que quedan (una exclusion viva = rojo, la decide Fran),
# prende la proteccion del sistema en C: y crea un punto de restauracion. NO apaga nada ni agrega exclusiones.
# Escribe el informe en -Informe para que la sesion lo lea (el efecto se mide ahi, no en lo que este script dice).
param([string]$Informe = "$PSScriptRoot\..\inventario\blindar-informe.txt")
$ErrorActionPreference = 'Continue'
$out = New-Object System.Collections.Generic.List[string]
function Anotar($t) { $out.Add("$t"); Write-Host $t }
Anotar "blindar-pc $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') en $env:COMPUTERNAME"
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
Anotar "admin: $admin"
if (-not $admin) { Anotar "ROJO: sin admin no se puede"; $out | Set-Content -Encoding utf8 $Informe; exit 1 }

Anotar "--- firmas"
try { Update-MpSignature -ErrorAction Stop; Anotar "Update-MpSignature OK" } catch { Anotar "Update-MpSignature fallo: $($_.Exception.Message)" }
$s = Get-MpComputerStatus
Anotar "firmas: $($s.AntivirusSignatureLastUpdated) | version $($s.AntivirusSignatureVersion)"
Anotar "tiempo real: $($s.RealTimeProtectionEnabled) | alteraciones: $($s.IsTamperProtected) | modo: $($s.AMRunningMode)"

Anotar "--- preferencias"
$p = Get-MpPreference
if ($p.MAPSReporting -ne 2) { Set-MpPreference -MAPSReporting 2 }
if ($p.SubmitSamplesConsent -notin 1,3) { Set-MpPreference -SubmitSamplesConsent 1 }
if ($p.PUAProtection -ne 1) { Set-MpPreference -PUAProtection 1 }
$p = Get-MpPreference
# Una exclusion de una carpeta que ya no existe no protege nada de Fran y deja un agujero con nombre: lo que se
# extraiga ahi no se revisa. Esas se sacan solas; las que apuntan a algo que existe se informan y las decide Fran.
foreach ($x in @($p.ExclusionPath)) {
    if ($x -and -not (Test-Path -LiteralPath $x)) { Remove-MpPreference -ExclusionPath $x; Anotar "exclusion muerta sacada: $x" }
    elseif ($x) { Anotar "ROJO exclusion VIVA (la decide Fran): $x" }
}
$p = Get-MpPreference
Anotar "MAPSReporting: $($p.MAPSReporting) | SubmitSamplesConsent: $($p.SubmitSamplesConsent) | PUAProtection: $($p.PUAProtection)"
Anotar "ExclusionPath: [$($p.ExclusionPath -join ' ; ')]"
Anotar "ExclusionExtension: [$($p.ExclusionExtension -join ' ; ')]"
Anotar "ExclusionProcess: [$($p.ExclusionProcess -join ' ; ')]"
Anotar "EnableControlledFolderAccess: $($p.EnableControlledFolderAccess)"

Anotar "--- proteccion del sistema y punto de restauracion"
try { Enable-ComputerRestore -Drive "C:\" -ErrorAction Stop; Anotar "Enable-ComputerRestore C: OK" } catch { Anotar "Enable-ComputerRestore fallo: $($_.Exception.Message)" }
try { Checkpoint-Computer -Description "Antes de GTA VI repack (juegos-casa)" -RestorePointType MODIFY_SETTINGS -ErrorAction Stop; Anotar "Checkpoint-Computer OK" } catch { Anotar "Checkpoint-Computer fallo: $($_.Exception.Message)" }
Get-ComputerRestorePoint | ForEach-Object { Anotar ("punto: {0} | {1} | n {2}" -f ([Management.ManagementDateTimeConverter]::ToDateTime($_.CreationTime)), $_.Description, $_.SequenceNumber) }
Anotar "--- espacio de las instantaneas (si el disco se llena, Windows borra los puntos)"
vssadmin list shadowstorage 2>&1 | ForEach-Object { if ("$_".Trim()) { Anotar "  $_" } }

$out | Set-Content -Encoding utf8 $Informe
Anotar "informe: $Informe"
Start-Sleep -Seconds 4
