# L1-03, L1-04: compara la carpeta mods de una instancia contra el pack publicado, por SHA-1, y el comando previo de
# su instance.cfg contra la linea que dice Minecraft.exe (--linea-previo <mundo>, la unica fuente). No cambia nada.
# Sale 0 si es igual; 1 nombrando cada jar de mas, de menos o distinto, o un comando previo distinto del actual; 2 si no
# puede leer el pack o la linea (nunca verde a ciegas).
param(
    [Parameter(Mandatory = $true)][string]$Mundo,
    [string]$Pack = "http://10.147.20.2:8765/pack/mundo-$Mundo.json",
    [string]$Mods = (Join-Path $env:APPDATA "PrismLauncher\instances\Tienda 1.21.1\.minecraft\mods"),
    [string]$Exe = ""
)
# el valor por defecto va aca y no en param(): $PSScriptRoot vale vacio en los valores por defecto con -File (PS 5.1)
# el exe que corre la gente en esta maquina es el del acceso del escritorio (la linea lleva la ruta de ESE exe); el de
# lanzador\ es el que se compila y se publica, y en la note no es el mismo archivo
if (-not $Exe) {
    $lnk = Join-Path $env:USERPROFILE "Desktop\Juegos\Minecraft\Minecraft.lnk"
    $Exe = if (Test-Path -LiteralPath $lnk) { (New-Object -ComObject WScript.Shell).CreateShortcut($lnk).TargetPath } else { Join-Path $PSScriptRoot "lanzador\Minecraft.exe" }
}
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
# El comando previo es lo que mantiene la instancia igual al pack al abrir Prism directo (L1-04): llama a Minecraft.exe
# (--previo). La linea la arma SOLO el exe; aca se compara la del instance.cfg con la que el exe dice hoy. Una linea vieja
# (la del sincronizador contra el pack generico le deshizo el mundo a Joaqui el 2026-12-05), una faltante o una de otro
# mundo es rojo; si el exe no contesta, es 2 (nunca verde sin haberla leido).
$cfg = Join-Path (Split-Path (Split-Path $Mods -Parent) -Parent) "instance.cfg"
$salida = Join-Path (Split-Path $Exe -Parent) "linea-previo.txt"
Remove-Item -LiteralPath $salida -ErrorAction SilentlyContinue
try { Start-Process -FilePath $Exe -ArgumentList @('--linea-previo', $Mundo) -Wait -WindowStyle Hidden } catch { "NO SE PUDO CORRER $Exe : $($_.Exception.Message)"; exit 2 }
$linea = if (Test-Path -LiteralPath $salida) { (Get-Content -LiteralPath $salida -Raw).Trim() } else { $null }
if (-not $linea -or -not $linea.StartsWith('PreLaunchCommand=')) { "EL EXE NO DIO LA LINEA DEL COMANDO PREVIO ($Exe --linea-previo $Mundo)"; exit 2 }
$previoMal = 1
if (-not (Test-Path -LiteralPath $cfg)) { "  COMANDO PREVIO: no encuentro $cfg" }
elseif ((Get-Content -LiteralPath $cfg) -notcontains $linea) {
    "  COMANDO PREVIO ROTO o viejo en $cfg (arreglo, con Prism cerrado: Minecraft.exe --preparar $Mundo, o abrir Minecraft.exe)"
    "    hay   : " + ((Get-Content -LiteralPath $cfg) -match '^PreLaunchCommand=')
    "    va    : $linea"
} else { "comando previo: bien"; $previoMal = 0 }
if ($demas.Count + $faltan.Count + $distintos.Count + $previoMal) { exit 1 } else { exit 0 }
