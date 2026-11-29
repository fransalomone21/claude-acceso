# Relanza Isaac EN LA PANTALLA de la PC para que cargue los mods. Se corre con en-pantalla-pc.ps1 y SOLO cuando
# Fran lo pide (Joaqui juega ahi). Cierra el juego como la X de la ventana (Isaac guarda la partida en curso al
# cerrarse asi); si no se cierra en 30 s, NO lo mata: avisa y sale 1. Despues lo abre y espera su ventana.
# Con -EsperarCierre <s>: no pide cerrar; espera a que lo cierre el que juega (menu o Alt+F4) y recien ahi lo abre.
# (2026-11-29: Isaac ignoro CloseMainWindow 30 s con Joaqui jugando.)
param([int]$EsperarCierre = 0)
$exe = 'C:\Games\The Binding of Isaac Rebirth\isaac-ng.exe'
$p = Get-Process isaac-ng -ErrorAction SilentlyContinue
if ($p -and $EsperarCierre -gt 0) {
    for ($i = 0; $i -lt $EsperarCierre; $i++) { Start-Sleep -Seconds 1; if (-not (Get-Process isaac-ng -ErrorAction SilentlyContinue)) { break } }
    if (Get-Process isaac-ng -ErrorAction SilentlyContinue) { "sigue abierto despues de $EsperarCierre s: no se abre otro"; exit 1 }
    'lo cerro el que jugaba'
    Start-Sleep -Seconds 2
} elseif ($p) {
    foreach ($x in $p) { [void]$x.CloseMainWindow() }
    $ok = $false
    for ($i = 0; $i -lt 60; $i++) { Start-Sleep -Milliseconds 500; if (-not (Get-Process isaac-ng -ErrorAction SilentlyContinue)) { $ok = $true; break } }
    if (-not $ok) { 'ROJO: Isaac no se cerro en 30 s; no se mata (perderia la partida). Cerralo a mano y repeti.'; exit 1 }
    'cerrado'
    Start-Sleep -Seconds 2
}
$j = Start-Process -FilePath $exe -WorkingDirectory (Split-Path $exe) -PassThru
for ($i = 0; $i -lt 60; $i++) { Start-Sleep -Milliseconds 500; $j.Refresh(); if ($j.HasExited) { break }; if ($j.MainWindowHandle -ne 0) { break } }
if ($j.HasExited) { "ROJO: Isaac se cerro solo al abrir (codigo $($j.ExitCode))"; exit 1 }
"ABRIO: '$($j.MainWindowTitle)' (pid $($j.Id))"
exit 0
