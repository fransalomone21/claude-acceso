# comun.ps1 -- lo que comparten los scripts del Sims 3 de Male (juegos-casa, 2026-12-12).
# No se corre solo: lo cargan instalar-sims3.ps1, despues-de-instalar.ps1 y mods.ps1 con ". $PSScriptRoot\comun.ps1".
#
# La biblioteca de mods vive en C:\Games\Sims 3 - Mods\categorias\<categoria>\ y cada categoria puede tener:
#   Packages\   -> Documentos\Electronic Arts\<carpeta del juego>\Mods\Packages\_casa\<categoria>\
#   Bin\        -> <juego>\The Sims 3\Game\Bin\            (con respaldo de lo que pise)
#   SavedSims\  -> Documentos\Electronic Arts\<carpeta del juego>\SavedSims\
#   Downloads\  -> Documentos\Electronic Arts\<carpeta del juego>\Downloads\   (los .sims3pack: se instalan desde el launcher)
# Prender = copiar y anotar que se copio (con MD5). Apagar = sacar solo lo anotado y devolver el respaldo. Nada mas.

$Biblioteca = 'C:\Games\Sims 3 - Mods'
$CarpetaCategorias = Join-Path $Biblioteca 'categorias'
$RaizJuegoSugerida = 'C:\Games\The Sims 3'

$Categorias = @(
    [pscustomobject]@{ Id = 1; Carpeta = '1 Motor';                  Defecto = $true;
        Nombre = 'Motor: que arranque en la Intel 12, que vaya fluido y use bien la placa (Bin)' }
    [pscustomobject]@{ Id = 2; Carpeta = '2 Esenciales';             Defecto = $true;
        Nombre = 'Esenciales: estabilidad (NRaas), autoguardado y sin videos de intro' }
    [pscustomobject]@{ Id = 3; Carpeta = '3 Conejos';                Defecto = $false;
        Nombre = 'Conejos: conejitos de mascota, perritos-conejo, peluche y orejitas' }
    [pscustomobject]@{ Id = 4; Carpeta = '4 Mascotas que se mueven'; Defecto = $false;
        Nombre = 'Mascotas que se mueven mejor (no se traban en la casa)' }
    [pscustomobject]@{ Id = 5; Carpeta = '5 Mascotas sin descuido';  Defecto = $false;
        Nombre = 'Mascotas sin descuido: no te las saca la asistente social (beta)' }
    [pscustomobject]@{ Id = 6; Carpeta = '6 Comodidad';              Defecto = $false;
        Nombre = 'Comodidad: MasterController y Story Progression (NRaas)' }
)

function Write-Paso([string]$texto, [string]$color = 'Gray') { Write-Host $texto -ForegroundColor $color }

function Find-Sims3Bin {
    # Devuelve la carpeta Game\Bin del juego BASE (la que tiene TS3W.exe), o $null.
    $candidatos = New-Object System.Collections.Generic.List[string]
    foreach ($clave in 'HKLM:\SOFTWARE\WOW6432Node\Sims\The Sims 3', 'HKLM:\SOFTWARE\Sims\The Sims 3') {
        try {
            $p = Get-ItemProperty -Path $clave -ErrorAction Stop
            if ($p.'Install Dir') { $candidatos.Add((Join-Path $p.'Install Dir' 'Game\Bin')) }
        } catch {}
    }
    foreach ($r in $RaizJuegoSugerida, 'C:\Games\Sims 3', 'C:\Games\Los Sims 3') {
        $candidatos.Add((Join-Path $r 'The Sims 3\Game\Bin'))
        $candidatos.Add((Join-Path $r 'Game\Bin'))
    }
    foreach ($c in $candidatos) { if (Test-Path -LiteralPath (Join-Path $c 'TS3W.exe')) { return $c } }
    if (Test-Path -LiteralPath 'C:\Games') {
        $hallado = Get-ChildItem -LiteralPath 'C:\Games' -Directory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -notmatch '^_' } |
            ForEach-Object { Get-ChildItem -LiteralPath $_.FullName -Filter 'TS3W.exe' -Recurse -Depth 4 -ErrorAction SilentlyContinue } |
            Select-Object -First 1
        if ($hallado) { return $hallado.DirectoryName }
    }
    return $null
}

function Get-Sims3RaizInstalacion([string]$bin) {
    # De <raiz>\The Sims 3\Game\Bin sube a <raiz>, donde estan tambien "The Sims 3 Pets", etc.
    if (-not $bin) { return $null }
    $base = Split-Path (Split-Path $bin -Parent) -Parent
    return (Split-Path $base -Parent)
}

function Find-Sims3Docs([switch]$Crear, [switch]$Seco) {
    # La carpeta de Documentos cambia con el idioma: "The Sims 3" (ingles, espanol de Mexico...) o "Los Sims 3" (espanol de Espana).
    $ea = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Electronic Arts'
    $existentes = @('The Sims 3', 'Los Sims 3' | ForEach-Object { Join-Path $ea $_ } | Where-Object { Test-Path -LiteralPath $_ })
    if ($existentes.Count -eq 1) { return $existentes[0] }
    if ($existentes.Count -gt 1) {
        # Las dos: manda la que el juego uso de verdad (tiene partidas, cache o el log de la placa).
        return ($existentes | Sort-Object {
            $n = 0
            foreach ($x in 'Saves', 'DCCache', 'DeviceConfig.log', 'Options.ini') { if (Test-Path -LiteralPath (Join-Path $_ $x)) { $n++ } }
            -$n } | Select-Object -First 1)
    }
    # Ninguna todavia: se deduce del idioma que eligio el instalador.
    $nombre = 'The Sims 3'
    foreach ($clave in 'HKLM:\SOFTWARE\WOW6432Node\Sims\The Sims 3', 'HKLM:\SOFTWARE\Sims\The Sims 3') {
        try { $loc = (Get-ItemProperty -Path $clave -ErrorAction Stop).Locale; if ($loc -match '^es-es$') { $nombre = 'Los Sims 3' } } catch {}
    }
    $ruta = Join-Path $ea $nombre
    if ($Crear) {
        if ($Seco) { Write-Paso "  [seco] crearia $ruta" 'DarkYellow' }
        else { New-Item -ItemType Directory -Force -Path $ruta | Out-Null }
    }
    return $ruta
}

function Get-Md5([string]$ruta) { (Get-FileHash -LiteralPath $ruta -Algorithm MD5).Hash }

function Get-Destinos([string]$bin, [string]$docs, $cat) {
    @{
        Packages  = if ($docs) { Join-Path $docs ('Mods\Packages\_casa\' + $cat.Carpeta) } else { $null }
        Bin       = $bin
        SavedSims = if ($docs) { Join-Path $docs 'SavedSims' } else { $null }
        Downloads = if ($docs) { Join-Path $docs 'Downloads' } else { $null }
    }
}

function Get-Marca([string]$docs, $cat) {
    # La marca de "prendida" vive en Documentos\<juego>\_casa\ (no ensucia el Bin) y lista cada archivo copiado con su MD5.
    if (-not $docs) { return $null }
    Join-Path $docs ('_casa\' + $cat.Carpeta + '.txt')
}

function Test-Prendida([string]$docs, $cat) {
    $m = Get-Marca $docs $cat
    return [bool]($m -and (Test-Path -LiteralPath $m))
}

function Get-ArchivosCategoria($cat) {
    $raiz = Join-Path $CarpetaCategorias $cat.Carpeta
    $lista = @()
    foreach ($sub in 'Packages', 'Bin', 'SavedSims', 'Downloads') {
        $d = Join-Path $raiz $sub
        if (-not (Test-Path -LiteralPath $d)) { continue }
        Get-ChildItem -LiteralPath $d -File -Recurse | ForEach-Object {
            $lista += [pscustomobject]@{ Sub = $sub; Rel = $_.FullName.Substring($d.Length + 1); Full = $_.FullName }
        }
    }
    return $lista
}

function Set-ResourceCfg([string]$docs, [switch]$Seco) {
    # El juego lee .package dentro de Mods\Packages solo hasta la profundidad que diga Resource.cfg.
    # Los nuestros van en Packages\_casa\<categoria>\[subcarpeta]\ : hacen falta al menos 4 niveles.
    $mods = Join-Path $docs 'Mods'
    $cfg = Join-Path $mods 'Resource.cfg'
    $bueno = @(
        'Priority 500',
        'PackedFile Packages/*.package',
        'PackedFile Packages/*/*.package',
        'PackedFile Packages/*/*/*.package',
        'PackedFile Packages/*/*/*/*.package',
        'PackedFile Packages/*/*/*/*/*.package',
        '',
        'Priority 501',
        'PackedFile Overrides/*.package',
        'PackedFile Overrides/*/*.package',
        'PackedFile Overrides/*/*/*.package'
    )
    if (Test-Path -LiteralPath $cfg) {
        $txt = Get-Content -LiteralPath $cfg -Raw -Encoding UTF8
        if ($txt -match 'Packages/\*/\*/\*/\*\.package') { Write-Paso "  Resource.cfg ya lee 4 niveles de subcarpetas: no se toca" 'Green'; return }
        if ($Seco) { Write-Paso "  [seco] respaldaria $cfg (como Resource.cfg.antes-casa) y escribiria uno que lea 5 niveles" 'DarkYellow'; return }
        Copy-Item -LiteralPath $cfg -Destination ($cfg + '.antes-casa') -Force
    } elseif ($Seco) { Write-Paso "  [seco] crearia $cfg (lee Packages con 5 niveles de subcarpetas)" 'DarkYellow'; return }
    New-Item -ItemType Directory -Force -Path (Join-Path $mods 'Packages'), (Join-Path $mods 'Overrides') | Out-Null
    [IO.File]::WriteAllLines($cfg, [string[]]$bueno)
    Write-Paso "  Resource.cfg escrito: $cfg" 'Green'
}

function Get-PlacasNvidia {
    @(Get-PnpDevice -Class Display -ErrorAction SilentlyContinue | Where-Object { $_.InstanceId -match 'VEN_10DE&DEV_([0-9A-F]{4})' } |
        ForEach-Object { [pscustomobject]@{ Id = ('0x' + ([regex]::Match($_.InstanceId, 'DEV_([0-9A-F]{4})').Groups[1].Value).ToLower()); Nombre = $_.FriendlyName } })
}

function Update-PlacaSgr([string]$raiz, $placas, [switch]$Seco) {
    # El juego (2009) busca la placa en GraphicsCards.sgr; si no esta, la trata como desconocida y pone todo en minimo.
    # Se agrega la placa al bloque NVIDIA de cada GraphicsCards.sgr y, en GraphicsRules.sgr, la memoria de video que
    # asume para una placa que no sabe medir pasa de 32 a 1024 MB. Cada archivo tocado deja su copia .antes-casa.
    $latin = [Text.Encoding]::GetEncoding(28591)   # lee y escribe byte por byte: no cambia nada que no tocamos
    $cambios = 0
    foreach ($f in Get-ChildItem -LiteralPath $raiz -Filter 'GraphicsCards.sgr' -Recurse -ErrorAction SilentlyContinue) {
        $txt = [IO.File]::ReadAllText($f.FullName, $latin)
        $nuevo = $txt
        foreach ($p in $placas) {
            if ($nuevo -match ('(?im)^\s*card\s+' + $p.Id + '\b')) { continue }
            $m = [regex]::Match($nuevo, '(?im)^[ \t]*vendor\s+"NVIDIA"[^\r\n]*\r?\n')
            if (-not $m.Success) { Write-Paso ('   [no encontre el bloque NVIDIA] ' + $f.FullName) 'Yellow'; continue }
            $nuevo = $nuevo.Insert($m.Index + $m.Length, ('   card ' + $p.Id + ' "' + $p.Nombre + '"' + "`r`n"))
        }
        if ($nuevo -eq $txt) { Write-Paso ('   ya conoce la placa: ' + $f.FullName) 'Green'; continue }
        if ($Seco) { Write-Paso ('   [seco] agregaria la placa a ' + $f.FullName) 'DarkYellow'; continue }
        if (-not (Test-Path -LiteralPath ($f.FullName + '.antes-casa'))) { Copy-Item -LiteralPath $f.FullName -Destination ($f.FullName + '.antes-casa') }
        [IO.File]::WriteAllText($f.FullName, $nuevo, $latin)
        $cambios++
        Write-Paso ('   placa agregada: ' + $f.FullName) 'Green'
    }
    $patron = '(?im)^([ \t]*seti[ \t]+textureMemory[ \t]+)32\b'
    foreach ($f in Get-ChildItem -LiteralPath $raiz -Filter 'GraphicsRules.sgr' -Recurse -ErrorAction SilentlyContinue) {
        $txt = [IO.File]::ReadAllText($f.FullName, $latin)
        if ($txt -notmatch $patron) { Write-Paso ('   memoria de video: ya estaba o el archivo es otro (' + $f.FullName + ')') 'Gray'; continue }
        if ($Seco) { Write-Paso ('   [seco] pondria 1024 MB de memoria de video en ' + $f.FullName) 'DarkYellow'; continue }
        if (-not (Test-Path -LiteralPath ($f.FullName + '.antes-casa'))) { Copy-Item -LiteralPath $f.FullName -Destination ($f.FullName + '.antes-casa') }
        [IO.File]::WriteAllText($f.FullName, ([regex]::Replace($txt, $patron, '${1}1024')), $latin)
        $cambios++
        Write-Paso ('   memoria de video en 1024 MB: ' + $f.FullName) 'Green'
    }
    return $cambios
}

function Enable-Categoria($cat, [string]$bin, [string]$docs, [switch]$Seco) {
    $archivos = @(Get-ArchivosCategoria $cat)
    if (-not $archivos) { Write-Paso ('  ' + $cat.Carpeta + ': la carpeta esta vacia (falta bajar algo: ver LEEME). No se prende.') 'Yellow'; return $false }
    if (-not $docs) { Write-Paso '  No se sabe la carpeta de Documentos del juego.' 'Red'; return $false }
    $dest = Get-Destinos $bin $docs $cat
    $anotado = @()
    foreach ($a in $archivos) {
        $d = $dest[$a.Sub]
        if (-not $d) { Write-Paso ('  [salteado] ' + $a.Rel + ' (va al Bin y el juego no esta instalado)') 'Yellow'; continue }
        $destino = Join-Path $d $a.Rel
        if ($Seco) { Write-Paso ('  [seco] copiaria ' + $a.Rel + '  ->  ' + $destino) 'DarkYellow'; continue }
        New-Item -ItemType Directory -Force -Path (Split-Path $destino -Parent) | Out-Null
        if ($a.Sub -eq 'Bin' -and (Test-Path -LiteralPath $destino) -and ((Get-Md5 $destino) -ne (Get-Md5 $a.Full))) {
            $resp = Join-Path $bin ('_casa-respaldo\' + $a.Rel)
            New-Item -ItemType Directory -Force -Path (Split-Path $resp -Parent) | Out-Null
            if (-not (Test-Path -LiteralPath $resp)) { Copy-Item -LiteralPath $destino -Destination $resp }
        }
        Copy-Item -LiteralPath $a.Full -Destination $destino -Force
        $anotado += ($a.Sub + '|' + $destino + '|' + (Get-Md5 $destino))
    }
    if ($Seco) { return $true }
    $m = Get-Marca $docs $cat
    New-Item -ItemType Directory -Force -Path (Split-Path $m -Parent) | Out-Null
    [IO.File]::WriteAllLines($m, [string[]]$anotado)
    Write-Paso ('  PRENDIDA: ' + $cat.Nombre + '  (' + $anotado.Count + ' archivos)') 'Green'
    if (@($archivos | Where-Object Sub -eq 'Downloads').Count) {
        Write-Paso '  Ojo: los .sims3pack quedaron en Descargas del juego; se instalan abriendo el launcher > Descargas > Instalar.' 'Cyan'
    }
    return $true
}

function Disable-Categoria($cat, [string]$bin, [string]$docs, [switch]$Seco) {
    $m = Get-Marca $docs $cat
    if (-not ($m -and (Test-Path -LiteralPath $m))) { Write-Paso ('  ' + $cat.Carpeta + ': ya estaba apagada') 'Gray'; return }
    foreach ($linea in Get-Content -LiteralPath $m) {
        if (-not $linea) { continue }
        $sub, $ruta, $md5 = $linea -split '\|'
        if (-not (Test-Path -LiteralPath $ruta)) { continue }
        if ((Get-Md5 $ruta) -ne $md5) { Write-Paso "  [no se toca] $ruta cambio desde que se copio" 'Yellow'; continue }
        if ($Seco) { Write-Paso "  [seco] sacaria $ruta" 'DarkYellow'; continue }
        Remove-Item -LiteralPath $ruta -Force
        if ($sub -eq 'Bin' -and $bin) {
            $resp = Join-Path $bin ('_casa-respaldo\' + (Split-Path $ruta -Leaf))
            if (Test-Path -LiteralPath $resp) { Move-Item -LiteralPath $resp -Destination $ruta -Force; Write-Paso "  devuelto el original: $ruta" 'Gray' }
        }
    }
    if ($Seco) { return }
    $pk = (Get-Destinos $bin $docs $cat).Packages
    if ($pk -and (Test-Path -LiteralPath $pk) -and -not (Get-ChildItem -LiteralPath $pk -File -Recurse)) { Remove-Item -LiteralPath $pk -Recurse -Force }
    Remove-Item -LiteralPath $m -Force
    Write-Paso ('  APAGADA: ' + $cat.Nombre) 'Green'
}
