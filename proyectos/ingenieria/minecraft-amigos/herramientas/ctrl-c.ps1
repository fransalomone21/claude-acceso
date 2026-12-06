param([Parameter(Mandatory = $true)][int]$Proceso)
# Ctrl+C a la consola de un proceso: el apagado de respaldo de un server de Minecraft cuyo 'stop' no llega (lo prendio
# otra Casa y su entrada quedo atada a un proceso que ya no existe). La JVM corre el gancho de apagado de Minecraft,
# que guarda el mundo: medido el 2026-12-05 21:45 en Apretundo (level.dat y regiones escritos al cierre). Lo llama
# tienda/mundos.py apagar() si a los 15 s del stop el puerto sigue abierto.
#   powershell -NoProfile -ExecutionPolicy Bypass -File ctrl-c.ps1 -Proceso <pid del java>
Add-Type -Namespace Casa -Name Consola -MemberDefinition @'
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool FreeConsole();
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool AttachConsole(uint pid);
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool SetConsoleCtrlHandler(IntPtr manejador, bool agregar);
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool GenerateConsoleCtrlEvent(uint evento, uint grupo);
'@
if (-not (Get-Process -Id $Proceso -ErrorAction SilentlyContinue)) { Write-Output "no existe el proceso $Proceso"; exit 1 }
[Casa.Consola]::FreeConsole() | Out-Null
if (-not [Casa.Consola]::AttachConsole([uint32]$Proceso)) { Write-Output "no me pude pegar a la consola de $Proceso"; exit 1 }
[Casa.Consola]::SetConsoleCtrlHandler([IntPtr]::Zero, $true) | Out-Null   # este proceso ignora su propio Ctrl+C
$ok = [Casa.Consola]::GenerateConsoleCtrlEvent(0, 0)
[Casa.Consola]::FreeConsole() | Out-Null
if (-not $ok) { Write-Output "no pude mandar el Ctrl+C a $Proceso"; exit 1 }
Write-Output "Ctrl+C mandado a $Proceso (el gancho de apagado guarda el mundo)"
exit 0
