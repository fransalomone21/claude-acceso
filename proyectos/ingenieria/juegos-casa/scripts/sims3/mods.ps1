# mods.ps1 -- prender y apagar los mods del Sims 3 por categoria (juegos-casa, 2026-12-12).
#
#   Sin argumentos: un menu. Escribis el numero de una categoria y se prende o se apaga. "q" para salir.
#   -Lista                 muestra como esta cada categoria y sale
#   -Prender 3,4           prende esas categorias        -Apagar 5   apaga esas
#   -Seco                  no toca nada: dice que haria  (sirve aunque el juego no este instalado)
#
# Con el juego CERRADO: el juego lee los mods al arrancar.

param([string[]]$Prender, [string[]]$Apagar, [switch]$Lista, [switch]$Seco)

. (Join-Path $PSScriptRoot 'comun.ps1')

# Con -File, "3,4" llega como un solo texto: se parte a mano.
$Prender = @($Prender | ForEach-Object { $_ -split '[,\s]+' } | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ })
$Apagar  = @($Apagar  | ForEach-Object { $_ -split '[,\s]+' } | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ })

$bin = Find-Sims3Bin
$docs = Find-Sims3Docs

function Show-Estado {
    Write-Host ''
    Write-Host '  Los Sims 3 -- mods de la casa' -ForegroundColor Magenta
    if ($bin) { Write-Paso "  Juego:      $bin" } else { Write-Paso '  Juego:      NO INSTALADO todavia (lo del Bin se saltea)' 'Yellow' }
    Write-Paso "  Documentos: $docs"
    if (Get-Process -Name 'TS3W', 'TS3' -ErrorAction SilentlyContinue) { Write-Paso '  ATENCION: el juego esta abierto. Cerralo antes de cambiar mods.' 'Red' }
    Write-Host ''
    foreach ($c in $Categorias) {
        $on = Test-Prendida $docs $c
        $n = @(Get-ArchivosCategoria $c).Count
        $estado = if ($on) { '[PRENDIDA]' } else { '[apagada] ' }
        $color = if ($on) { 'Green' } else { 'Gray' }
        $extra = if ($n -eq 0) { '  (vacia: falta bajar, ver LEEME)' } else { "  ($n archivos)" }
        Write-Host ('  ' + $c.Id + ') ' + $estado + ' ' + $c.Nombre + $extra) -ForegroundColor $color
    }
    Write-Host ''
}

function Switch-Categoria([int]$id, [bool]$prender) {
    $c = $Categorias | Where-Object Id -eq $id
    if (-not $c) { Write-Paso "  No hay categoria $id" 'Red'; return }
    if ($prender) {
        if ($c.Carpeta -match 'Esenciales|Conejos|Mascotas|Comodidad') { Set-ResourceCfg $docs -Seco:$Seco }
        [void](Enable-Categoria $c $bin $docs -Seco:$Seco)
    } else { Disable-Categoria $c $bin $docs -Seco:$Seco }
}

if ($Seco) { Write-Paso '  MODO SECO: no se toca nada, solo se dice que se haria.' 'DarkYellow' }

if ($Lista -or $Prender.Count -or $Apagar.Count) {
    foreach ($i in $Prender) { Switch-Categoria $i $true }
    foreach ($i in $Apagar) { Switch-Categoria $i $false }
    Show-Estado
    return
}

while ($true) {
    Show-Estado
    $r = Read-Host '  Numero para prender/apagar (q para salir)'
    if ($r -match '^\s*[qQ]') { break }
    if ($r -match '^\s*(\d+)\s*$') {
        $id = [int]$Matches[1]
        $c = $Categorias | Where-Object Id -eq $id
        if ($c) { Switch-Categoria $id (-not (Test-Prendida $docs $c)) } else { Write-Paso "  No hay categoria $id" 'Red' }
    }
}
