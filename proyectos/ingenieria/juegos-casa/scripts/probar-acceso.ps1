# Prueba un acceso como lo abre Fran (doble clic sobre el .lnk), mira que aparezca la ventana del programa, la dibuja
# aunque este tapada y la cierra como con la X (2026-12-26). Si el programa ya estaba abierto, no lo cierra.
#   en-pantalla-pc.ps1 -Script probar-acceso.ps1 -Copiar probar-acceso.ps1,foto-orden.ps1 -Argumentos "-Acceso 'C:\x\Minecraft.lnk' -Proceso Minecraft -Foto C:\Games\_pruebas\x.png"
# Sale 0 si la ventana aparecio, 1 si no.
param([Parameter(Mandatory)][string]$Acceso, [Parameter(Mandatory)][string]$Proceso, [Parameter(Mandatory)][string]$Foto, [int]$Espera = 40, [int]$Asentar = 8)
$antes = @(Get-Process -Name $Proceso -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
. (Join-Path $PSScriptRoot 'foto-orden.ps1') -Salida (Split-Path $Foto) -SoloFunciones
$t0 = Get-Date; Start-Process -FilePath $Acceso
$p = $null
while (-not $p -and ((Get-Date) - $t0).TotalSeconds -lt $Espera) {
    Start-Sleep -Milliseconds 500
    $p = Get-Process -Name $Proceso -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
}
if (-not $p) { "ROJO: en $Espera s no aparecio ninguna ventana de $Proceso"; exit 1 }
"ABRIO en {0:n1} s: '{1}' ({2})" -f ((Get-Date) - $t0).TotalSeconds, $p.MainWindowTitle, $p.Path
Start-Sleep -Seconds $Asentar; $p.Refresh()
Save-Ventana $p.MainWindowHandle $Foto
if ($antes -contains $p.Id) { 'ya estaba abierto: no se cierra' }
else { [void]$p.CloseMainWindow(); if ($p.WaitForExit(15000)) { "cerrado (codigo $($p.ExitCode))" } else { 'sigue abierto despues de la X: queda asi (no se mata)' } }
exit 0
