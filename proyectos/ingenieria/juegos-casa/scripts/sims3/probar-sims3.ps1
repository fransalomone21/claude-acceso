# probar-sims3.ps1 -- prueba prender/apagar y el arreglo de la placa en una caja aislada (juegos-casa, 2026-12-12).
# Arma un juego falso y unos Documentos falsos en %TEMP%, usa la biblioteca real (C:\Games\Sims 3 - Mods\categorias)
# y no toca ni el juego de verdad ni Documentos. Dos mitades: casos que tienen que dar VERDE y sabotajes que tienen
# que dar ROJO (si un sabotaje da verde, el chequeo es ciego). Sale con 0 solo si todo dio lo esperado.

. (Join-Path $PSScriptRoot 'comun.ps1')
$caja = Join-Path $env:TEMP ('sims3-caja-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$raiz = Join-Path $caja 'juego'
$bin = Join-Path $raiz 'The Sims 3\Game\Bin'
$binEp = Join-Path $raiz 'The Sims 3 Pets\Game\Bin'
$docs = Join-Path $caja 'docs\The Sims 3'
New-Item -ItemType Directory -Force $bin, $binEp, $docs | Out-Null
$ok = 0; $mal = 0
function Assert-Caso([string]$nombre, [bool]$cumple, [bool]$esperado = $true) {
    if ($cumple -eq $esperado) { $script:ok++; Write-Host ('  BIEN  ' + $nombre) -ForegroundColor Green }
    else { $script:mal++; Write-Host ('  MAL   ' + $nombre + '  (dio ' + $cumple + ', se esperaba ' + $esperado + ')') -ForegroundColor Red }
}
function Set-Juego {
    [IO.File]::WriteAllText((Join-Path $bin 'd3d9.dll'), 'original del juego')
    # La forma de los .sgr reales: bloques vendor ... end con una linea card por placa, y la regla de la memoria.
    $cards = "vendor `"ATI`" 0x1002`r`n   card 0x9400 `"Radeon HD 2900`"`r`nend`r`n`r`nvendor `"NVIDIA`" 0x10de`r`n   card 0x0640 `"GeForce 9500 GT`"`r`nend`r`n"
    $rules = "   if (`$textureMemory == 0)`r`n      seti textureMemory 32`r`n      setb textureMemorySizeOK false`r`n   endif`r`n"
    foreach ($b in $bin, $binEp) {
        [IO.File]::WriteAllText((Join-Path $b 'GraphicsCards.sgr'), $cards)
        [IO.File]::WriteAllText((Join-Path $b 'GraphicsRules.sgr'), $rules)
    }
}
Set-Juego
$original = Get-Md5 (Join-Path $bin 'd3d9.dll')
$c1 = $Categorias | Where-Object Id -eq 1
$c3 = $Categorias | Where-Object Id -eq 3
$dxvk = Get-Md5 (Join-Path $CarpetaCategorias '1 Motor\Bin\d3d9.dll')
$nPk = @(Get-ChildItem (Join-Path $CarpetaCategorias '3 Conejos\Packages') -Recurse -Filter *.package).Count   # derivado, no copiado

Write-Host 'Motor (Bin), dos ciclos de prender y apagar' -ForegroundColor Cyan
foreach ($ciclo in 1, 2) {
    [void](Enable-Categoria $c1 $bin $docs 6>$null)
    Assert-Caso "ciclo $ciclo prender: d3d9.dll es el de DXVK" ((Get-Md5 (Join-Path $bin 'd3d9.dll')) -eq $dxvk)
    Assert-Caso "ciclo $ciclo prender: el original quedo respaldado" (Test-Path (Join-Path $bin '_casa-respaldo\d3d9.dll'))
    Assert-Caso "ciclo $ciclo prender: wininet.dll y el .asi estan" ((Test-Path (Join-Path $bin 'wininet.dll')) -and (Test-Path (Join-Path $bin 'Sims3SettingsSetter.asi')))
    Assert-Caso "ciclo $ciclo prender: figura prendida" (Test-Prendida $docs $c1)
    Disable-Categoria $c1 $bin $docs 6>$null
    Assert-Caso "ciclo $ciclo apagar: volvio el d3d9.dll original" ((Get-Md5 (Join-Path $bin 'd3d9.dll')) -eq $original)
    Assert-Caso "ciclo $ciclo apagar: no queda wininet.dll ni el .asi" ((-not (Test-Path (Join-Path $bin 'wininet.dll'))) -and (-not (Test-Path (Join-Path $bin 'Sims3SettingsSetter.asi'))))
    Assert-Caso "ciclo $ciclo apagar: figura apagada" (-not (Test-Prendida $docs $c1))
}

Write-Host 'Conejos (Packages, SavedSims, Downloads)' -ForegroundColor Cyan
[void](Enable-Categoria $c3 $bin $docs 6>$null)
$pk = Join-Path $docs 'Mods\Packages\_casa\3 Conejos'
Assert-Caso "los $nPk .package estan en Packages\_casa\3 Conejos" (@(Get-ChildItem $pk -Recurse -Filter *.package).Count -eq $nPk)
Assert-Caso 'los perritos-conejo estan en SavedSims' (@(Get-ChildItem (Join-Path $docs 'SavedSims') -Filter *.sim).Count -eq 3)
Assert-Caso 'las orejitas estan en Downloads' (@(Get-ChildItem (Join-Path $docs 'Downloads') -Filter *.sims3pack).Count -eq 3)
# Un archivo que alguien cambio despues de copiarlo no se borra al apagar
$tocado = Join-Path $pk 'Rosa_JellybeanBunny.package'
Add-Content -LiteralPath $tocado -Value 'cambio'
Disable-Categoria $c3 $bin $docs 6>$null
Assert-Caso 'apagar: el archivo cambiado a mano se respeta' (Test-Path $tocado)
Assert-Caso 'apagar: el resto de los .package se fue' (@(Get-ChildItem $pk -Recurse -Filter *.package).Count -eq 1)
Assert-Caso 'apagar: SavedSims y Downloads quedaron vacios' ((@(Get-ChildItem (Join-Path $docs 'SavedSims') -File).Count + @(Get-ChildItem (Join-Path $docs 'Downloads') -File).Count) -eq 0)

Write-Host 'La placa de video (.sgr)' -ForegroundColor Cyan
$placa = @([pscustomobject]@{ Id = '0x28a0'; Nombre = 'NVIDIA GeForce RTX 4060 Laptop GPU' })
$n1 = Update-PlacaSgr $raiz $placa 6>$null
$cards = [IO.File]::ReadAllText((Join-Path $bin 'GraphicsCards.sgr'))
Assert-Caso 'la placa entro DENTRO del bloque NVIDIA (no en el de ATI)' ($cards -match 'vendor "NVIDIA" 0x10de\r\n   card 0x28a0 "NVIDIA GeForce RTX 4060 Laptop GPU"\r\n   card 0x0640')
Assert-Caso 'la memoria de video paso a 1024' ([IO.File]::ReadAllText((Join-Path $bin 'GraphicsRules.sgr')) -match 'seti textureMemory 1024')
Assert-Caso 'tambien en la carpeta de la expansion' ([IO.File]::ReadAllText((Join-Path $binEp 'GraphicsCards.sgr')) -match 'card 0x28a0')
Assert-Caso 'cada archivo tocado tiene su .antes-casa' (@(Get-ChildItem $raiz -Recurse -Filter *.sgr.antes-casa).Count -eq 4)
Assert-Caso 'cambio 4 archivos' ($n1 -eq 4)
$n2 = Update-PlacaSgr $raiz $placa 6>$null
Assert-Caso 'la segunda corrida no cambia nada (no duplica la placa)' (($n2 -eq 0) -and ([regex]::Matches([IO.File]::ReadAllText((Join-Path $bin 'GraphicsCards.sgr')), 'card 0x28a0').Count -eq 1))

Write-Host 'Resource.cfg' -ForegroundColor Cyan
$cfg = Join-Path $docs 'Mods\Resource.cfg'
[IO.File]::WriteAllText($cfg, "Priority 500`r`nPackedFile Packages/*.package`r`n")
Set-ResourceCfg $docs 6>$null
Assert-Caso 'uno chato se respalda y se reescribe con 5 niveles' ((Test-Path ($cfg + '.antes-casa')) -and ((Get-Content $cfg -Raw) -match 'Packages/\*/\*/\*/\*/\*\.package'))
$antes = Get-Md5 $cfg
Set-ResourceCfg $docs 6>$null
Assert-Caso 'uno que ya lee subcarpetas no se toca' ((Get-Md5 $cfg) -eq $antes)

Write-Host 'SABOTAJES (cada chequeo tiene que dar ROJO con el defecto puesto)' -ForegroundColor Cyan
# S1: sin respaldo del original, apagar no puede devolverlo -> "volvio el original" tiene que fallar, y por falta del archivo
Set-Juego
[void](Enable-Categoria $c1 $bin $docs 6>$null)
Remove-Item (Join-Path $bin '_casa-respaldo\d3d9.dll')
Disable-Categoria $c1 $bin $docs 6>$null
$d = Join-Path $bin 'd3d9.dll'
Assert-Caso 'S1 sin respaldo: "volvio el d3d9.dll original" da rojo' ((Test-Path $d) -and ((Get-Md5 $d) -eq $original)) $false
Assert-Caso 'S1 llego: el rojo es porque el d3d9.dll falta (no por otra cosa)' (-not (Test-Path $d))
# S2: un GraphicsCards.sgr sin bloque NVIDIA: no se toca
[IO.File]::WriteAllText((Join-Path $bin 'GraphicsCards.sgr'), "vendor `"ATI`" 0x1002`r`nend`r`n")
[void](Update-PlacaSgr $raiz $placa 6>$null)
Assert-Caso 'S2 sin bloque NVIDIA: "la placa entro" da rojo' ([IO.File]::ReadAllText((Join-Path $bin 'GraphicsCards.sgr')) -match 'card 0x28a0') $false
Assert-Caso 'S2 llego: el archivo quedo igual que lo deje' ([IO.File]::ReadAllText((Join-Path $bin 'GraphicsCards.sgr')) -eq "vendor `"ATI`" 0x1002`r`nend`r`n")
# S3: una categoria vacia no se prende ni deja marca
$c6 = [pscustomobject]@{ Id = 99; Carpeta = '__vacia-de-prueba-' + [guid]::NewGuid().ToString('N').Substring(0, 6); Defecto = $false; Nombre = 'vacia' }
Assert-Caso 'S3 categoria vacia: "se prendio" da rojo' ([bool](Enable-Categoria $c6 $bin $docs 6>$null)) $false
Assert-Caso 'S3 llego: no quedo la marca de prendida' (-not (Test-Prendida $docs $c6))

Remove-Item $caja -Recurse -Force
Write-Host ''
if ($mal -eq 0) { Write-Host "VERDE: $ok de $ok dieron lo esperado (incluidos 3 sabotajes en rojo)" -ForegroundColor Green; exit 0 }
else { Write-Host "ROJO: $mal de $($ok + $mal) no dieron lo esperado" -ForegroundColor Red; exit 1 }
