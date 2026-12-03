# Descomprime los juegos gratis de a dos (2026-12-03) en C:\Games de la maquina donde corre, desde los zips oficiales
# de C:\Games\_descargas\pc-de-a-dos-2026-12-03 (bajados de GitHub y de supersmashflash.com; SHA256.txt al lado).
# Comprueba el sha256 de cada zip contra SHA256.txt antes de abrirlo. No ejecuta ningun juego.
# Uso:  & C:\Games\_scripts\pc-de-a-dos.ps1
$D = 'C:\Games\_descargas\pc-de-a-dos-2026-12-03'
$z7 = 'C:\Program Files\7-Zip\7z.exe'
$T = 'C:\Games\_descargas\extraer'
$esperado = @{}
foreach ($l in Get-Content "$D\SHA256.txt") { $h, $n = $l -split '\s+\*?', 2; $esperado[$n.Trim()] = $h }
$juegos = [ordered]@{
    'liero-1.36-bundle-windows.zip'                = @('liero-1.36-bundle', 'Liero')
    'SSF2BetaWindows.v.1.4.0.1.portable.zip'       = @('SSF2BetaWindows.v.1.4.0.1.portable', 'Super Smash Flash 2')
    'SuperTuxKart-1.5-win.zip'                     = @('SuperTuxKart-1.5-win', 'SuperTuxKart')
    'teeworlds-0.7.5-win64.zip'                    = @('teeworlds-0.7.5-win64', 'Teeworlds')
    'OpenRA-release-20250330-x64-winportable.zip'  = @('', 'OpenRA')
}
foreach ($z in $juegos.Keys) {
    $dest = "C:\Games\$($juegos[$z][1])"
    if (Test-Path $dest) { "ya estaba: $dest"; continue }
    $h = (Get-FileHash "$D\$z" -Algorithm SHA256).Hash.ToLower()
    if ($h -ne $esperado[$z]) { "SHA DISTINTO, no se abre: $z"; continue }
    if ($juegos[$z][0] -eq '') { & $z7 x "$D\$z" -o"$dest" -y | Out-Null }
    else { & $z7 x "$D\$z" -o"$T" -y | Out-Null; Move-Item "$T\$($juegos[$z][0])" $dest }
    "ok: $dest"
}
"libre: {0:N1} GB" -f ((Get-PSDrive C).Free / 1GB)
