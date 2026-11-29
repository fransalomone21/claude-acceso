# Pone (o arregla) el comando previo de una instancia de la tienda: el que corre sincronizar.ps1 antes de abrir el juego
# (L1-03, L1-04). Toca SOLO la linea PreLaunchCommand (y OverrideCommands=true); el nombre, la memoria, el Java y los
# mundos quedan como estan. Correrlo con Prism CERRADO: Prism guarda su copia en memoria al cerrar y la pisaria.
#
# Por que existe (2026-11-29): Prism lee instance.cfg con el INI de Qt. Las comillas crudas que escribia
# crear-instancia.ps1 las toma como comillas de INI, se las come y borra el espacio que sigue, y el comando queda
# "-File ...sincronizar.ps1-Pack ...": PowerShell contesta que el archivo no tiene extension .ps1 y el juego no abre.
# Escapadas (\"), Prism las lee y las vuelve a guardar bien (medido con Prism 9.4 en una instancia de prueba).
#
# Uso: comando-previo.ps1 -Instancia "<carpeta de la instancia>" -Pack http://10.147.20.2:8765/pack/lista.json
# Sale 0 si la linea quedo bien (o ya estaba), 1 si no pudo.
param(
    [Parameter(Mandatory = $true)][string]$Instancia,
    [Parameter(Mandatory = $true)][string]$Pack
)
$cfg = Join-Path $Instancia "instance.cfg"
if (-not (Test-Path -LiteralPath $cfg)) { "no existe $cfg"; exit 1 }
if (Get-Process prismlauncher -ErrorAction SilentlyContinue) { "Prism esta abierto: cerralo y volve a correr esto (si no, al cerrarse pisa el arreglo)"; exit 1 }
$previo = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INST_DIR/sincronizar.ps1" -Pack ' + $Pack + ' -Mods "$INST_MC_DIR/mods"'
$linea = 'PreLaunchCommand=' + $previo.Replace('\', '\\').Replace('"', '\"')
$texto = [IO.File]::ReadAllText($cfg)
$lineas = $texto -split "`r?`n"
if ($lineas -contains $linea) { "comando previo bien: $cfg"; exit 0 }
$copia = "$cfg.antes-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
Copy-Item -LiteralPath $cfg -Destination $copia
$nuevas = @(); $puso = $false; $override = $false
foreach ($l in $lineas) {
    if ($l -match '^PreLaunchCommand=') { if (-not $puso) { $nuevas += $linea; $puso = $true }; continue }
    if ($l -match '^OverrideCommands=') { $nuevas += 'OverrideCommands=true'; $override = $true; continue }
    $nuevas += $l
}
if (-not $puso) { $i = [Array]::IndexOf($nuevas, '[General]'); if ($i -lt 0) { "no hay [General] en $cfg"; exit 1 }; $nuevas = $nuevas[0..$i] + $linea + $nuevas[($i + 1)..($nuevas.Count - 1)] }
if (-not $override) { $nuevas = $nuevas + 'OverrideCommands=true' }
while ($nuevas.Count -and $nuevas[-1] -eq '') { $nuevas = $nuevas[0..($nuevas.Count - 2)] }
[IO.File]::WriteAllText($cfg, (($nuevas -join "`n") + "`n"), (New-Object Text.UTF8Encoding $false))
$ok = ([IO.File]::ReadAllText($cfg) -split "`r?`n") -contains $linea
if ($ok) { "comando previo ARREGLADO: $cfg (copia de antes: $copia)"; exit 0 } else { "no quedo escrito en $cfg"; exit 1 }
