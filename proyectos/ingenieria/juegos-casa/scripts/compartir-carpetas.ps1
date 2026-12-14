# Comparte carpetas con OTRA compu de la red ZeroTier, de solo lectura y solo para las IPs que se dicen
# (juegos-casa, 2026-12-13: Friv para Agus). Arma el manifiesto (cada archivo con su SHA-256; los ya hasheados se
# recuerdan en inventario\hashes-cache.csv), deja traer.ps1 con la IP de esta compu adentro y abre el servidor en una
# ventana propia: cerrarla corta todo. El que recibe corre UNA linea (la imprime este script y la muestra la pagina).
#   compartir-carpetas.ps1 -Permitir 10.147.20.6                  (por defecto: Friv 2010 + Flashpoint + iconos)
#   compartir-carpetas.ps1 -Permitir 10.147.20.6 -Carpetas 'C:\X=>C:\X','D:\Y\*.ico=>C:\Z'   (cualquier otra cosa)
#   -Seco: arma todo y no abre el servidor. -IP: forzar la IP de escucha (por defecto, la de ZeroTier).
param(
    [Parameter(Mandatory)][string[]]$Permitir,
    [string[]]$Carpetas = @(
        "C:\Flashpoint=>C:\Flashpoint",
        "$env:USERPROFILE\Desktop\Juegos\Friv 2010=>{ESCRITORIO}\Friv 2010",
        "C:\Games\_indice\iconos\fp-*.ico=>C:\Games\_indice\iconos",
        "C:\Games\Ruffle=>C:\Games\Ruffle",                                   # Fireboy y Watergirl 1-4 abren con Ruffle
        "C:\Games\Fireboy y Watergirl=>C:\Games\Fireboy y Watergirl"),
    [string]$Leeme = (Join-Path $PSScriptRoot 'LEEME-friv-para-otra-compu.txt'),
    [string]$LeemeDestino = '{ESCRITORIO}\Friv 2010\LEEME - LEER PRIMERO.txt',
    [string]$IP, [int]$Puerto = 8133, [switch]$Seco,
    [string]$Trabajo = (Join-Path $PSScriptRoot '..\inventario\compartir')
)
$Permitir = @($Permitir | ForEach-Object { $_ -split ',' } | Where-Object { $_ })   # -File pasa '1,2' como un texto
if (-not $IP) { $IP = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object InterfaceAlias -like 'ZeroTier*' | Select-Object -First 1).IPAddress }
if (-not $IP) { "No encuentro la IP de ZeroTier de esta compu: prendé ZeroTier o pasá -IP."; exit 1 }
New-Item -ItemType Directory -Force $Trabajo | Out-Null
$Trabajo = (Resolve-Path $Trabajo).Path
$cacheF = Join-Path $Trabajo '..\hashes-cache.csv'
$cache = @{}; if (Test-Path $cacheF) { Import-Csv $cacheF | ForEach-Object { $cache[$_.clave] = $_.sha256 } }

$lista = New-Object System.Collections.Generic.List[object]
function Sumar($f, $dest) {
    $clave = "$($f.FullName)|$($f.Length)|$($f.LastWriteTimeUtc.Ticks)"
    if (-not $cache.ContainsKey($clave)) { $cache[$clave] = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash }
    $lista.Add([ordered]@{ origen = $f.FullName; destino = $dest; tam = $f.Length; sha256 = $cache[$clave] })
}
foreach ($par in $Carpetas) {
    $o, $d = $par -split '=>', 2
    if ((Split-Path $o -Leaf) -match '[\*\?]') {          # un patron de archivos sueltos
        Get-ChildItem -Path $o -File -Force -ErrorAction SilentlyContinue | ForEach-Object { Sumar $_ (Join-Path $d $_.Name) }
    } elseif (Test-Path -LiteralPath $o -PathType Container) {
        $base = (Get-Item -LiteralPath $o).FullName.TrimEnd('\')
        Get-ChildItem -LiteralPath $base -Recurse -File -Force -ErrorAction SilentlyContinue |
            Where-Object { $_.Extension -notin '.log', '.parte' } |
            ForEach-Object { Sumar $_ (Join-Path $d $_.FullName.Substring($base.Length + 1)) }
    } else { "  no existe, se saltea: $o" }
}
if (Test-Path -LiteralPath $Leeme) { Sumar (Get-Item -LiteralPath $Leeme) $LeemeDestino }
$cache.GetEnumerator() | ForEach-Object { [pscustomobject]@{ clave = $_.Key; sha256 = $_.Value } } | Export-Csv $cacheF -NoTypeInformation -Encoding utf8

$man = Join-Path $Trabajo 'manifiesto.json'
[IO.File]::WriteAllText($man, (@{ archivos = $lista } | ConvertTo-Json -Depth 4 -Compress), (New-Object Text.UTF8Encoding $false))
$srv = "http://${IP}:$Puerto"
$traer = Join-Path $Trabajo 'traer.ps1'
[IO.File]::WriteAllText($traer, (Get-Content (Join-Path $PSScriptRoot 'traer-carpetas.ps1') -Raw -Encoding UTF8).Replace('__SERVIDOR__', $srv), (New-Object Text.UTF8Encoding $true))
$linea = "iwr $srv/traer.ps1 -UseBasicParsing -OutFile `$env:TEMP\traer.ps1; powershell -NoProfile -ExecutionPolicy Bypass -File `$env:TEMP\traer.ps1"
$html = "<html><meta charset='utf-8'><body style='font-family:sans-serif;max-width:46em'><h2>Para traer los juegos</h2>" +
        "<p>Abrí <b>PowerShell</b> (tecla Windows, escribí powershell, Enter), pegá esta línea y Enter:</p>" +
        "<pre style='background:#eee;padding:1em;white-space:pre-wrap'>$linea</pre>" +
        "<p>Son $([math]::Round((($lista | ForEach-Object { $_.tam } | Measure-Object -Sum).Sum)/1GB,1)) GB. Si se corta, volvé a pegar la misma línea: retoma.</p></body></html>"
[IO.File]::WriteAllText((Join-Path $Trabajo 'index.html'), $html, (New-Object Text.UTF8Encoding $false))
$gb = ($lista | ForEach-Object { $_.tam } | Measure-Object -Sum).Sum / 1GB
"Listo para compartir: $($lista.Count) archivos, {0:N1} GB, solo para {1}." -f $gb, ($Permitir -join ', ')
"La linea para el otro (PowerShell):"; "  $linea"; "O que abra en su navegador: $srv/"
if ($Seco) { exit 0 }
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
$args_ = @((Join-Path $PSScriptRoot 'servir_carpetas.py'), '--manifiesto', $man, '--ip', $IP, '--puerto', $Puerto, '--permitir') + $Permitir +
         @('--extra', "traer.ps1=$traer", "index.html=$(Join-Path $Trabajo 'index.html')", '--registro', (Join-Path $Trabajo 'registro.tsv'))
Start-Process -FilePath $py -ArgumentList ($args_ | ForEach-Object { if ("$_" -match '\s') { '"' + $_ + '"' } else { "$_" } }) -WindowStyle Normal
"Servidor abierto en una ventana propia: cerrala cuando el otro termine."
