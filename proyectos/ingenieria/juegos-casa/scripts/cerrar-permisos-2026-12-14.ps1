# cerrar-permisos-2026-12-14.ps1 -- lo que corre como SYSTEM no puede ser editable por los usuarios (2026-12-14)
#
# Defecto hallado 13:03: ventilador-inteligente.ps1, NvAPIWrapper.dll y registro-rendimiento.ps1 los corre SYSTEM y
# vivian en C:\Games\_herramientas, que hereda "Usuarios autenticados: Modificar". Cualquier usuario (Juegos incluido,
# que existe justamente para aislar el runner) podia cambiarlos y ganar SYSTEM. Arreglo: carpeta propia sin herencia
# (Administradores y SYSTEM: control total; Usuarios: leer y ejecutar). Se prueba por efecto: un usuario comun no
# puede escribir ahi. Con admin (Fran acepta la ventana). Informe: C:\Games\_respaldos\admin-2026-12-14\informe.txt

$ErrorActionPreference = 'Continue'
$inf = 'C:\Games\_respaldos\admin-2026-12-14\informe.txt'
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l -Encoding ASCII }
$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $adm) { Log 'sin admin: no se hizo nada'; exit 2 }
$repo = $PSScriptRoot
$sis = 'C:\Games\_herramientas\sistema'
Log '=== CERRAR PERMISOS DE LO QUE CORRE COMO SYSTEM'

New-Item -ItemType Directory -Force $sis | Out-Null
& icacls $sis /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-545:(OI)(CI)RX' | Out-Null
Copy-Item -LiteralPath 'C:\Games\_herramientas\ventilador\NvAPIWrapper.dll' -Destination $sis -Force
Copy-Item -LiteralPath (Join-Path $repo 'ventilador-inteligente.ps1') -Destination $sis -Force
Copy-Item -LiteralPath (Join-Path $repo 'registro-rendimiento.ps1') -Destination $sis -Force
# los archivos heredan de la carpeta cerrada
Get-ChildItem -LiteralPath $sis -File | ForEach-Object { & icacls $_.FullName /reset | Out-Null }
Log ('acl de la carpeta: ' + ((& icacls $sis) -join ' ').Trim())

# las tareas apuntan a la carpeta cerrada
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
$pri = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
Stop-ScheduledTask -TaskName 'Ventilador-inteligente' -ErrorAction SilentlyContinue
Register-ScheduledTask -TaskName 'Ventilador-inteligente' -Action (New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$sis\ventilador-inteligente.ps1`"") -Trigger (New-ScheduledTaskTrigger -AtStartup) -Principal $pri -Settings $set -Force | Out-Null
Start-ScheduledTask -TaskName 'Ventilador-inteligente'
Stop-ScheduledTask -TaskName 'Registro-rendimiento-juegos' -ErrorAction SilentlyContinue
$setR = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -Priority 7
Register-ScheduledTask -TaskName 'Registro-rendimiento-juegos' -Action (New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$sis\registro-rendimiento.ps1`"") -Trigger (New-ScheduledTaskTrigger -AtStartup) -Principal $pri -Settings $setR -Force | Out-Null
Start-ScheduledTask -TaskName 'Registro-rendimiento-juegos'
Log ('tareas: ' + ((Get-ScheduledTask -TaskName 'Ventilador-inteligente', 'Registro-rendimiento-juegos' | ForEach-Object { "$($_.TaskName)=$($_.State) -> $($_.Actions[0].Arguments -replace '.*-File ', '')" }) -join ' | '))

# lo viejo, abierto, se borra (ya no lo usa nadie)
Remove-Item -LiteralPath 'C:\Games\_herramientas\ventilador\NvAPIWrapper.dll', 'C:\Games\_herramientas\ventilador\ventilador-inteligente.ps1', 'C:\Games\_herramientas\registro-rendimiento.ps1' -Force -ErrorAction SilentlyContinue
Start-Sleep 8
Log ('log del ventilador: ' + ((Get-Content -LiteralPath ('C:\Games\_registros\ventilador-{0:yyyy-MM-dd}.log' -f (Get-Date)) -Tail 3) -join ' | '))
Log '=== FIN (la prueba de que un usuario comun no puede escribir la hace la sesion, sin admin)'
