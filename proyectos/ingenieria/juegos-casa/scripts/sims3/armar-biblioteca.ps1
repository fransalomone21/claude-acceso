# armar-biblioteca.ps1 -- arma C:\Games\Sims 3 - Mods\categorias\ desde lo bajado en _bajado\ (juegos-casa, 2026-12-12).
# Lo corre la sesion; se puede repetir (vuelve a armar las categorias igual). Tambien copia los scripts y crea los accesos.

$ErrorActionPreference = 'Continue'
$bib = 'C:\Games\Sims 3 - Mods'
$baj = Join-Path $bib '_bajado'
$cat = Join-Path $bib 'categorias'
$z7 = 'C:\Program Files\7-Zip\7z.exe'
$tmp = Join-Path $env:TEMP 'sims3-armar'
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
New-Item -ItemType Directory -Force $tmp | Out-Null

function Get-DelZip([string]$zip, [string]$patron, [string]$destino, [string]$renombre) {
    $d = Join-Path $tmp ([IO.Path]::GetFileNameWithoutExtension($zip))
    if (-not (Test-Path $d)) { & $z7 x -y "-o$d" $zip | Out-Null }
    New-Item -ItemType Directory -Force $destino | Out-Null
    $hall = @(Get-ChildItem -LiteralPath $d -Recurse -File | Where-Object Name -like $patron)
    if (-not $hall) { Write-Host "FALTA $patron en $zip" -ForegroundColor Red }
    foreach ($h in $hall) {
        $n = if ($renombre) { $renombre } else { $h.Name }
        Copy-Item -LiteralPath $h.FullName -Destination (Join-Path $destino $n) -Force
        Write-Host ("  " + (Join-Path $destino $n).Substring($cat.Length + 1))
    }
}

# 1 Motor (Bin)
$b1 = Join-Path $cat '1 Motor\Bin'
Get-DelZip (Join-Path $baj 'asi-loader\Ultimate-ASI-Loader-NoPDB.zip') 'dinput8.dll' $b1 'wininet.dll'   # el juego carga wininet.dll del Bin
New-Item -ItemType Directory -Force $b1 | Out-Null
Copy-Item (Join-Path $baj 's3ss\Sims3SettingsSetter.asi') $b1 -Force; Write-Host '  1 Motor\Bin\Sims3SettingsSetter.asi'
$dx = Join-Path $baj 'dxvk'
if (-not (Test-Path (Join-Path $dx 'dxvk-3.2.1.tar'))) { & $z7 x -y "-o$dx" (Join-Path $dx 'dxvk-3.2.1.tar.gz') | Out-Null }
& $z7 e -y "-o$b1" (Join-Path $dx 'dxvk-3.2.1.tar') 'dxvk-3.2.1\x32\d3d9.dll' | Out-Null; Write-Host '  1 Motor\Bin\d3d9.dll (DXVK 3.2.1, 32 bits)'
[IO.File]::WriteAllLines((Join-Path $b1 'dxvk.conf'), [string[]]@(
    '# DXVK para Los Sims 3 (juegos-casa, 2026-12-12). Todo lo demas queda como viene.',
    '# Sincronia vertical: saca el "corte" de la imagen al mover la camara.',
    'd3d9.presentInterval = 1'))
Write-Host '  1 Motor\Bin\dxvk.conf'

# 2 Esenciales
$p2 = Join-Path $cat '2 Esenciales\Packages'
Get-DelZip (Join-Path $baj 'smooth-patch-package\MTS_LazyDuchess_2245082_ld_TS3Patch.zip') 'ld_SmoothPatch.package' $p2
Get-DelZip (Join-Path $baj 'sin-intro\MTS_ellacharmed_1347721_nointromaxis.zip') 'nointromaxis.package' $p2
New-Item -ItemType Directory -Force (Join-Path $p2 'NRaas') | Out-Null

# 3 Conejos
$c3 = Join-Path $cat '3 Conejos'
Get-DelZip (Join-Path $baj 'conejos-mascota\MurfeeL_Rabbits as Rodents PETS EP.zip') '*.package' (Join-Path $c3 'Packages\Conejitos de mascota')
Get-DelZip (Join-Path $baj 'peluche-jellybean\jellybean.zip') '*.package' (Join-Path $c3 'Packages')
Get-DelZip (Join-Path $baj 'pantuflas-conejo\MTS_claudiasharon_1164277_hiddenmaleslippersall.zip') '*.package' (Join-Path $c3 'Packages')
Get-DelZip (Join-Path $baj 'bunnydogs\MTS_PharaohHound_1309203_PharaohHoundBunnydogs.zip') '*.sim' (Join-Path $c3 'SavedSims')
foreach ($z in Get-ChildItem (Join-Path $baj 'orejitas-mascotas') -Filter *.zip) { Get-DelZip $z.FullName '*.sims3pack' (Join-Path $c3 'Downloads') }

# 4 y 5 Mascotas
foreach ($z in Get-ChildItem (Join-Path $baj 'mascotas-menos-espacio') -Filter *.zip) { Get-DelZip $z.FullName '*.package' (Join-Path $cat '4 Mascotas que se mueven\Packages') }
foreach ($z in Get-ChildItem (Join-Path $baj 'happy-pets') -Filter *.zip) { Get-DelZip $z.FullName '*.package' (Join-Path $cat '5 Mascotas sin descuido\Packages') }

# 6 Comodidad (los NRaas los trae despues-de-instalar.ps1 cuando Fran los baja)
New-Item -ItemType Directory -Force (Join-Path $cat '6 Comodidad\Packages\NRaas') | Out-Null
New-Item -ItemType Directory -Force (Join-Path $bib '_para-bajar') | Out-Null

# Scripts (con BOM: PowerShell 5.1 lee los .ps1 sin BOM como ANSI) y accesos
$src = $PSScriptRoot
$dst = Join-Path $bib 'scripts'
New-Item -ItemType Directory -Force $dst | Out-Null
foreach ($s in 'comun.ps1', 'mods.ps1', 'instalar-sims3.ps1', 'despues-de-instalar.ps1') {
    $t = [IO.File]::ReadAllText((Join-Path $src $s), (New-Object Text.UTF8Encoding($false)))
    [IO.File]::WriteAllText((Join-Path $dst $s), $t, (New-Object Text.UTF8Encoding($true)))
}
$sh = New-Object -ComObject WScript.Shell
function New-Acceso([string]$lnk, [string]$ps1, [string]$desc) {
    $a = $sh.CreateShortcut($lnk)
    $a.TargetPath = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
    $a.Arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + (Join-Path $dst $ps1) + '"'
    $a.WorkingDirectory = $dst
    $a.Description = $desc
    $a.IconLocation = 'C:\Games\_instaladores\Sims 3 Ultimate Collection\Sims3.ico,0'
    $a.Save()
    Write-Host "  acceso: $lnk"
}
$ico = 'C:\Games\_instaladores\Sims 3 Ultimate Collection\Sims3.ico'
if (-not (Test-Path $ico)) {
    & $z7 e -y '-oC:\Games\_instaladores\Sims 3 Ultimate Collection' 'C:\Games\_instaladores\Sims 3 Ultimate Collection\The Sims 3 Ultimate Collection 1.67.2\The Sims 3 Ultimate Collection.iso' 'Sims3.ico' | Out-Null
}
New-Acceso (Join-Path $bib '1 - Instalar Sims 3.lnk') 'instalar-sims3.ps1' 'Instala Los Sims 3 desde el ISO y sigue solo con Despues de instalar'
New-Acceso (Join-Path $bib '2 - Despues de instalar.lnk') 'despues-de-instalar.ps1' 'Placa de video, NRaas, Motor y Esenciales'
New-Acceso (Join-Path $bib '3 - Prender y apagar mods.lnk') 'mods.ps1' 'Menu para prender o apagar cada categoria de mods'
New-Acceso 'C:\Games\_instaladores\Sims 3 Ultimate Collection\Instalar Sims 3.lnk' 'instalar-sims3.ps1' 'Instala Los Sims 3 desde el ISO'
Remove-Item $tmp -Recurse -Force
Write-Host 'Biblioteca armada.' -ForegroundColor Green
