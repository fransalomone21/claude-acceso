# Arma el paquete de Friv para pasarlo en un pendrive (juegos-casa, 2026-12-15: para Agustin). Pocos archivos grandes en
# vez de ~25.000 chicos: en un pendrive USB 2.0 eso es lo que mas acelera la copia, y entra en FAT32 (partes de < 4 GB).
#   friv-juegos.7z.001..  los juegos (ya son .zip: van sin comprimir, solo juntos)
#   friv-programa.7z      Flashpoint, iconos, Ruffle, Finn and Bones (comprimido fuerte)
#   friv-accesos.7z       la carpeta de accesos, que va al Escritorio
# Despues se copia <Paquete> al pendrive; el que recibe abre INSTALAR-FRIV.cmd. -Copiar D: copia y verifica por SHA-256.
#   -Extra: carpeta con forma de C:\ (Games\Ruffle, ...) para lo que esta maquina no tiene; -ExtraAccesos: idem para el Escritorio.
param(
    [string]$Paquete = 'C:\Games\_descargas\friv-pendrive\Friv 2010',
    [string]$Accesos = "$env:USERPROFILE\Desktop\Juegos\06 - Friv 2010",
    [string]$Extra, [string]$ExtraAccesos, [string]$Copiar
)
$z = 'C:\Program Files\7-Zip\7z.exe'
function Zip($dir, $argumentos) {
    Push-Location -LiteralPath $dir
    & $z @argumentos -bso0 -bsp0 -sccUTF-8; $c = $LASTEXITCODE
    Pop-Location
    if ($c -ne 0) { "ROJO: 7-Zip salio con $c ($($argumentos[1]))"; exit 1 }
}
if (-not $Copiar) {
    if (Get-Process | Where-Object { $_.Path -like 'C:\Flashpoint*' }) { 'ROJO: Flashpoint esta abierto; cerralo.'; exit 1 }
    $d = Join-Path $Paquete 'datos'; New-Item -ItemType Directory -Force $d | Out-Null
    # un .7z que ya esta, esta entero (7-Zip escribe en .tmp): se conserva. Para rehacer todo, borrar $Paquete.
    if (-not (Test-Path "$d\friv-juegos.7z.001")) { Zip 'C:\' @('a', "$d\friv-juegos.7z", '-mx=0', '-v3900m', 'Flashpoint\Data\Games') }
    if (-not (Test-Path "$d\friv-programa.7z")) { Zip 'C:\' @('a', "$d\friv-programa.7z", '-mx=7', '-mmt=on', 'Flashpoint', 'Games\_indice\iconos\fp-*.ico',
        'Games\_herramientas\RunAsDate', 'Games\_herramientas\finn-and-bones.ps1',
        '-x!Flashpoint\Data\Games', '-x!Flashpoint\CLIFp.log', '-x!Flashpoint\Data\flashpoint.sqlite.antes-*',
        '-x!Flashpoint\Legacy\cgi-bin\susisu.ktkr.net', '-x!Flashpoint\Legacy\cgi-bin\www.avenidacartum.com.br') }   # Defender los marca: no viajan
    if ($Extra) { Zip $Extra @('a', "$d\friv-programa.7z", '-mx=7', '*') }
    Zip $Accesos @('a', "$d\friv-accesos.7z", '-mx=7', '*', '-x!.indice-generado')
    if ($ExtraAccesos) { Zip $ExtraAccesos @('a', "$d\friv-accesos.7z", '-mx=7', '*') }
    Copy-Item 'C:\Program Files\7-Zip\7z.exe', 'C:\Program Files\7-Zip\7z.dll', 'C:\Program Files\7-Zip\License.txt' $d
    Copy-Item (Join-Path $PSScriptRoot 'instalar-friv.ps1') $d
    Copy-Item (Join-Path $PSScriptRoot 'INSTALAR-FRIV.cmd') $Paquete
    Copy-Item (Join-Path $PSScriptRoot 'LEEME-friv-pendrive.txt') (Join-Path $Paquete 'LEEME.txt')
    Get-ChildItem -LiteralPath $d -Filter *.7z* | Where-Object { $_.Name -notmatch '\.00[2-9]$' } | ForEach-Object {
        & $z t $_.FullName -bso0 -bsp0; if ($LASTEXITCODE -ne 0) { "ROJO: $($_.Name) no pasa la prueba"; exit 1 } }
    "VERDE: paquete armado, {0:N2} GB" -f ((Get-ChildItem -LiteralPath $Paquete -Recurse -File | Measure-Object Length -Sum).Sum / 1GB)
    exit 0
}
# --- copiar al pendrive, de a un archivo y sin cache (robocopy /J), y verificar releyendo
$dest = Join-Path "$($Copiar.TrimEnd('\'))\" (Split-Path $Paquete -Leaf)
$t0 = Get-Date
robocopy $Paquete $dest /E /J /R:2 /W:2 /NP /NJH /NDL | Out-Null
if ($LASTEXITCODE -ge 8) { "ROJO: robocopy salio con $LASTEXITCODE"; exit 1 }
$seg = ((Get-Date) - $t0).TotalSeconds; $mal = 0; $tot = 0
"Copiado en {0:N1} min" -f ($seg / 60)
Get-ChildItem -LiteralPath $Paquete -Recurse -File | ForEach-Object {
    $o = Join-Path $dest $_.FullName.Substring($Paquete.Length + 1); $tot += $_.Length
    if ((Get-FileHash -LiteralPath $_.FullName).Hash -ne (Get-FileHash -LiteralPath $o -ErrorAction SilentlyContinue).Hash) { $mal++; "ROJO: distinto $o" }
}
if ($mal) { exit 1 }
"VERDE: {0:N2} GB en {1}, {2:N1} MB/s de escritura, SHA-256 igual en todos" -f ($tot / 1GB), $dest, ($tot / 1e6 / $seg)
