# despues-de-instalar.ps1 -- deja el Sims 3 listo despues del instalador (juegos-casa, 2026-12-12).
#
# Hace, en orden: encuentra el juego y su carpeta de Documentos; arregla Resource.cfg; le ensena al juego
# la placa de video (GraphicsCards.sgr y GraphicsRules.sgr, con respaldo); le dice a Windows que lo corra en
# la NVIDIA; mira que version es (para el ErrorTrap justo); trae los NRaas que hayas bajado; prende
# Motor y Esenciales; y te pregunta si prende los conejos.
#
#   -Seco   no toca nada: dice que haria (sirve sin el juego instalado)

param([switch]$Seco)

. (Join-Path $PSScriptRoot 'comun.ps1')

if ($Seco) { Write-Paso 'MODO SECO: no se toca nada, solo se dice que se haria.' 'DarkYellow' }
Write-Host ''
Write-Host '== Los Sims 3: despues de instalar ==' -ForegroundColor Magenta

# 1) El juego y Documentos
$bin = Find-Sims3Bin
if ($bin) { Write-Paso "1) Juego encontrado: $bin" 'Green' }
elseif ($Seco) { Write-Paso "1) [seco] el juego NO esta instalado; lo buscaria en $RaizJuegoSugerida\The Sims 3\Game\Bin (TS3W.exe), en el registro y en C:\Games" 'DarkYellow' }
else { Write-Paso "1) No encontre el juego (TS3W.exe). Instalalo primero con 'Instalar Sims 3' y volve a correr esto." 'Red'; Read-Host 'Enter para cerrar'; return }
if (Get-Process -Name 'TS3W', 'TS3' -ErrorAction SilentlyContinue) { Write-Paso '   El juego esta abierto: cerralo y volve a correr esto.' 'Red'; if (-not $Seco) { Read-Host 'Enter para cerrar'; return } }
$docs = Find-Sims3Docs -Crear -Seco:$Seco
Write-Paso "   Documentos del juego: $docs"

# 2) Resource.cfg
Write-Paso '2) Carpeta Mods y Resource.cfg'
Set-ResourceCfg $docs -Seco:$Seco

# 3) La placa de video
Write-Paso '3) La placa de video (el juego es de 2009 y no conoce las placas nuevas: sin esto pone todo en minimo)'
$placas = Get-PlacasNvidia
if (-not $placas) { Write-Paso '   No veo una NVIDIA en esta maquina: no toco los .sgr.' 'Yellow' }
foreach ($p in $placas) { Write-Paso ('   Placa: ' + $p.Nombre + ' (' + $p.Id + ')') }
$raiz = Get-Sims3RaizInstalacion $bin
if ($raiz -and $placas) {
    [void](Update-PlacaSgr $raiz $placas -Seco:$Seco)
} elseif ($Seco) {
    Write-Paso '   [seco] agregaria la(s) placa(s) de arriba al bloque NVIDIA de cada GraphicsCards.sgr y pondria 1024 MB en cada GraphicsRules.sgr (con copia .antes-casa)' 'DarkYellow'
}

# 4) Que Windows lo corra en la NVIDIA y no en la Intel
Write-Paso '4) Que Windows corra el juego en la placa NVIDIA (la notebook tiene dos)'
$exe = if ($bin) { Join-Path $bin 'TS3W.exe' } else { "$RaizJuegoSugerida\The Sims 3\Game\Bin\TS3W.exe" }
$clave = 'HKCU:\Software\Microsoft\DirectX\UserGpuPreferences'
if ($Seco) { Write-Paso "   [seco] pondria '$exe' = 'GpuPreference=2;' en $clave" 'DarkYellow' }
else {
    if (-not (Test-Path $clave)) { New-Item -Path $clave -Force | Out-Null }
    New-ItemProperty -Path $clave -Name $exe -Value 'GpuPreference=2;' -PropertyType String -Force | Out-Null
    Write-Paso '   listo (Configuracion > Pantalla > Graficos lo muestra en "Alto rendimiento")' 'Green'
}

# 5) Que version es: el ErrorTrap tiene que ser el de esa version
Write-Paso '5) Version del juego'
$sku = if ($bin) { Join-Path $bin 'skuversion.txt' } else { $null }
$errorTrap = 'NRaas_ErrorTrap_P167_*.zip (el boton de la version 1.67)'
$esSteam = $false
if ($sku -and (Test-Path -LiteralPath $sku)) {
    $t = Get-Content -LiteralPath $sku -Raw
    Write-Paso ('   skuversion.txt: ' + (($t -split "`r?`n") -join ' | '))
    if ($t -match 'Steam') { $esSteam = $true; $errorTrap = 'NRaas_ErrorTrap_P167_*_Steam.zip (el boton Steam de la 1.67)' }
    if ($t -match '1\.69') { $errorTrap = 'NRaas_ErrorTrap_P169_*.zip (el boton de la 1.69)' }
} else { Write-Paso '   (sin skuversion.txt todavia: se asume la 1.67 que no es de Steam)' 'Gray' }
Write-Paso "   ErrorTrap que corresponde: $errorTrap" 'Cyan'

# 6) Los NRaas: el sitio tiene un control anti-robots, asi que los bajas vos (un clic cada uno) y este script los acomoda
Write-Paso '6) Los NRaas'
$buscar = @((Join-Path $env:USERPROFILE 'Downloads'), (Join-Path $Biblioteca '_para-bajar'))
$zips = @($buscar | Where-Object { Test-Path -LiteralPath $_ } | ForEach-Object { Get-ChildItem -LiteralPath $_ -Filter 'NRaas_*.zip' -File -ErrorAction SilentlyContinue })
$quiero = @(
    [pscustomobject]@{ Mod = 'ErrorTrap';        Cat = '2 Esenciales'; Url = 'https://www.nraas.net/community/ErrorTrap' }
    [pscustomobject]@{ Mod = 'Overwatch';        Cat = '2 Esenciales'; Url = 'https://www.nraas.net/community/Overwatch' }
    [pscustomobject]@{ Mod = 'Saver';            Cat = '2 Esenciales'; Url = 'https://www.nraas.net/community/Saver' }
    [pscustomobject]@{ Mod = 'MasterController'; Cat = '6 Comodidad';  Url = 'https://www.nraas.net/community/MasterController' }
    [pscustomobject]@{ Mod = 'StoryProgression'; Cat = '6 Comodidad';  Url = 'https://www.nraas.net/community/StoryProgression' }
)
$faltan = @()
foreach ($q in $quiero) {
    $cands = @($zips | Where-Object { $_.Name -match ('^NRaas_' + $q.Mod + '_(P1\d\d_)?V\d+(_Steam)?\.zip$') })
    if ($q.Mod -eq 'ErrorTrap') {
        $cands = @($cands | Where-Object { if ($errorTrap -match 'P169') { $_.Name -match 'P169' } elseif ($esSteam) { $_.Name -match 'P167.*_Steam' } else { $_.Name -match 'P167' -and $_.Name -notmatch '_Steam' } })
    }
    $z = $cands | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $destino = Join-Path $CarpetaCategorias ($q.Cat + '\Packages\NRaas')
    $ya = @(Get-ChildItem -LiteralPath $destino -Filter ('NRaas_' + $q.Mod + '*.package') -ErrorAction SilentlyContinue)
    if (-not $z) {
        if ($ya) { Write-Paso ('   ' + $q.Mod + ': ya estaba en la biblioteca') 'Green' } else { $faltan += $q; Write-Paso ('   ' + $q.Mod + ': FALTA bajarlo') 'Yellow' }
        continue
    }
    if ($Seco) { Write-Paso ('   [seco] sacaria el .package de ' + $z.FullName + ' a ' + $destino) 'DarkYellow'; continue }
    $tmp = Join-Path $env:TEMP ('nraas-' + [guid]::NewGuid())
    Expand-Archive -LiteralPath $z.FullName -DestinationPath $tmp -Force
    New-Item -ItemType Directory -Force -Path $destino | Out-Null
    $ya | Remove-Item -Force
    Get-ChildItem -LiteralPath $tmp -Filter '*.package' -Recurse | Copy-Item -Destination $destino -Force
    Remove-Item -LiteralPath $tmp -Recurse -Force
    Write-Paso ('   ' + $q.Mod + ': listo desde ' + $z.Name) 'Green'
}
if ($faltan) {
    Write-Paso ''
    Write-Paso '   Para bajarlos: se abre cada pagina en tu navegador; si aparece "verificando que sos humano", esperas o tildas,' 'Cyan'
    Write-Paso '   y apretas el boton Download (en ErrorTrap, el que dice lo de arriba). Quedan en Descargas; despues volve a correr esto.' 'Cyan'
    if ($Seco) { $faltan | ForEach-Object { Write-Paso ('   [seco] abriria ' + $_.Url) 'DarkYellow' } }
    else {
        $r = Read-Host '   Abro las paginas ahora? (S/n)'
        if ($r -notmatch '^\s*[nN]') { $faltan | ForEach-Object { Start-Process $_.Url } }
    }
}

# 7) Prender lo que va por defecto, y preguntar por los conejos
Write-Paso '7) Mods'
foreach ($c in $Categorias | Where-Object Defecto) {
    if (Test-Prendida $docs $c) { Disable-Categoria $c $bin $docs -Seco:$Seco }   # se re-copia por si cambio algo (los NRaas nuevos)
    [void](Enable-Categoria $c $bin $docs -Seco:$Seco)
}
$conejos = $Categorias | Where-Object Id -eq 3
if ($Seco) { Write-Paso '   [seco] preguntaria si prende los conejos (categoria 3)' 'DarkYellow' }
elseif (-not (Test-Prendida $docs $conejos)) {
    $r = Read-Host '   Prendo los conejos para Male? (S/n)'
    if ($r -notmatch '^\s*[nN]') { [void](Enable-Categoria $conejos $bin $docs) }
}

Write-Host ''
Write-Paso 'LISTO. Lo que queda, adentro del juego (una sola vez):' 'Magenta'
Write-Paso '  - En el menu principal, tecla Insert: se abre el panel S3SS. Pestana Patches > "Smooth Patch (Precise Flavour)"'
Write-Paso '    tildado, 480, y FPS 60. Despues File > Save Settings. (El arreglo para la Intel 12 ya viene prendido.)'
Write-Paso '  - Opciones del juego > Graficos: ahora deberia dejar poner todo en Alto.'
Write-Paso '  - Para prender o apagar mods: "Prender y apagar mods" en C:\Games\Sims 3 - Mods.'
if (-not $Seco) { Read-Host 'Enter para cerrar' | Out-Null }
