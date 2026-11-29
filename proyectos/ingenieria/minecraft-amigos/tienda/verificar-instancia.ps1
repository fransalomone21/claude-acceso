# L1-03: compara la carpeta mods de una instancia contra el pack publicado, por SHA-1. No cambia nada.
# Sale 0 si es igual; 1 nombrando cada jar de mas, de menos o distinto; 2 si no puede leer el pack (nunca verde a ciegas).
param(
    [string]$Pack = "http://10.147.20.2:8765/pack/lista.json",
    [string]$Mods = (Join-Path $env:APPDATA "PrismLauncher\instances\Tienda 1.21.1\.minecraft\mods")
)
try {
    $wc = New-Object Net.WebClient
    $lista = [Text.Encoding]::UTF8.GetString($wc.DownloadData($Pack)) | ConvertFrom-Json
} catch { "NO SE PUDO LEER EL PACK ($Pack): $($_.Exception.Message)"; exit 2 }
if (-not $lista.mods) { "EL PACK NO TRAE MODS: no se puede verificar"; exit 2 }
$quiero = @{}; foreach ($m in $lista.mods) { if ($m.lado -ne 'server' -and (-not $m.tipo -or $m.tipo -eq 'mod')) { $quiero[$m.archivo] = $m.sha1.ToUpper() } }
$hay = @{}; foreach ($f in Get-ChildItem -LiteralPath $Mods -File) { $hay[$f.Name] = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA1).Hash }
$demas = @($hay.Keys | Where-Object { -not $quiero.ContainsKey($_) })
$faltan = @($quiero.Keys | Where-Object { -not $hay.ContainsKey($_) })
$distintos = @($quiero.Keys | Where-Object { $hay.ContainsKey($_) -and $hay[$_] -ne $quiero[$_] })
"pack '{0}': {1} esperados, {2} en la instancia | de mas: {3} | faltan: {4} | distintos: {5}" -f $lista.nombre, $quiero.Count, $hay.Count, $demas.Count, $faltan.Count, $distintos.Count
foreach ($x in $demas) { "  DE MAS: $x" }; foreach ($x in $faltan) { "  FALTA: $x" }; foreach ($x in $distintos) { "  DISTINTO: $x" }
# El comando previo es lo que mantiene la instancia igual al pack al abrir el juego: si Prism no lo puede correr, el
# juego no abre (2026-11-29: comillas crudas que el INI de Qt se comia). Tiene que ser la linea escapada exacta, y si
# el cfg falta o no la trae, es rojo (nunca verde sin haberla leido).
$cfg = Join-Path (Split-Path (Split-Path $Mods -Parent) -Parent) "instance.cfg"
$previo = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INST_DIR/sincronizar.ps1" -Pack ' + $Pack + ' -Mods "$INST_MC_DIR/mods"'
$linea = 'PreLaunchCommand=' + $previo.Replace('\', '\\').Replace('"', '\"')
$previoMal = 1
if (-not (Test-Path -LiteralPath $cfg)) { "  COMANDO PREVIO: no encuentro $cfg" }
elseif ((Get-Content -LiteralPath $cfg) -notcontains $linea) {
    "  COMANDO PREVIO ROTO en $cfg (arreglo, con Prism cerrado: comando-previo.ps1 -Instancia <carpeta> -Pack $Pack)"
    "    hay   : " + ((Get-Content -LiteralPath $cfg) -match '^PreLaunchCommand=')
} else { "comando previo: bien"; $previoMal = 0 }
if ($demas.Count + $faltan.Count + $distintos.Count + $previoMal) { exit 1 } else { exit 0 }
