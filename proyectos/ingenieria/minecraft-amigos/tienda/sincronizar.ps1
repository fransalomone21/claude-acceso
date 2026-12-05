# Pone la instancia de Prism IGUAL al pack publicado por la tienda (L1-03, L1-04).
# Prism lo corre antes de abrir el juego (comando previo de la instancia). Compara por SHA-1:
#   - mods/: baja lo que falta o lo que cambio (verifica el SHA-1 de lo bajado); lo que sobra va a
#     mods_fuera_de_pack (no se borra);
#   - shaderpacks/ y resourcepacks/ (tipo 'shader' y 'resourcepack' del pack, 2026-11-29): baja lo que falta y
#     NO saca nada (ahi el jugador puede tener lo suyo). La primera vez deja prendido el shader por defecto del pack
#     (config/iris.properties) y los packs de texturas (options.txt); si el jugador despues los cambia, no se pisan.
# Si la tienda de la notebook no contesta, avisa y deja jugar con lo que hay.
param(
    [string]$Pack = "http://10.147.20.2:8765/pack/lista.json",
    [Parameter(Mandatory = $true)][string]$Mods
)
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$wc = New-Object Net.WebClient
$wc.Headers.Add("User-Agent", "minecraft-amigos-tienda")
try {
    $lista = [Text.Encoding]::UTF8.GetString($wc.DownloadData($Pack)) | ConvertFrom-Json
} catch {
    Write-Output "AVISO: la tienda no contesta en $Pack ($($_.Exception.Message)). Se juega con los mods que ya hay."
    exit 0
}
$base = $Pack.Substring(0, $Pack.LastIndexOf('/') + 1)
$mc = Split-Path $Mods
$carpeta = @{ 'mod' = $Mods; 'shader' = (Join-Path $mc 'shaderpacks'); 'resourcepack' = (Join-Path $mc 'resourcepacks') }
foreach ($c in $carpeta.Values) { New-Item -ItemType Directory -Force $c | Out-Null }
$fuera = Join-Path $mc "mods_fuera_de_pack"
$quiero = @{}; $extras = @()
foreach ($m in $lista.mods) {
    if ($m.lado -eq 'server') { continue }
    $t = if ($m.tipo) { $m.tipo } else { 'mod' }
    if ($t -eq 'mod') { $quiero[$m.archivo] = $m } else { $extras += $m }
}

$movidos = 0
foreach ($f in Get-ChildItem -LiteralPath $Mods -File) {
    if (-not $quiero.ContainsKey($f.Name)) {
        New-Item -ItemType Directory -Force $fuera | Out-Null
        Move-Item -LiteralPath $f.FullName -Destination (Join-Path $fuera $f.Name) -Force
        $movidos++
    }
}
$bajados = 0; $mal = @()
$todos = @($quiero.Values) + $extras
foreach ($m in $todos) {
    $t = if ($m.tipo) { $m.tipo } else { 'mod' }
    $dst = Join-Path $carpeta[$t] $m.archivo
    if ((Test-Path -LiteralPath $dst) -and ((Get-FileHash -LiteralPath $dst -Algorithm SHA1).Hash -eq $m.sha1.ToUpper())) { continue }
    # al cambiar de mundo vuelven los apartados, sin bajarlos otra vez
    $viejo = Join-Path $fuera $m.archivo
    if ($t -eq 'mod' -and (Test-Path -LiteralPath $viejo) -and ((Get-FileHash -LiteralPath $viejo -Algorithm SHA1).Hash -eq $m.sha1.ToUpper())) { Move-Item -LiteralPath $viejo -Destination $dst -Force; continue }
    $url = if ($m.url -match '^https?://') { $m.url } else { $base + $m.url }
    try { $wc.DownloadFile($url, "$dst.part"); Move-Item -LiteralPath "$dst.part" -Destination $dst -Force } catch { $mal += "$($m.archivo) (no bajo: $($_.Exception.Message))"; continue }
    if ((Get-FileHash -LiteralPath $dst -Algorithm SHA1).Hash -ne $m.sha1.ToUpper()) { Remove-Item -LiteralPath $dst; $mal += "$($m.archivo) (SHA-1 distinto)" } else { $bajados++ }
}

# El shader por defecto: solo si la instancia nunca eligio uno (no existe iris.properties)
$iris = Join-Path $mc "config\iris.properties"
if ($lista.shader_defecto -and -not (Test-Path -LiteralPath $iris)) {
    New-Item -ItemType Directory -Force (Split-Path $iris) | Out-Null
    [IO.File]::WriteAllText($iris, "enableShaders=true`r`nshaderPack=$($lista.shader_defecto)`r`n")
}
# Los packs de texturas del pack, prendidos una sola vez (se anota cuales ya se prendieron)
$hechos = Join-Path $mc "tienda-texturas-prendidas.txt"
$prendidos = if (Test-Path -LiteralPath $hechos) { @(Get-Content -LiteralPath $hechos) } else { @() }
$nuevos = @($extras | Where-Object { $_.tipo -eq 'resourcepack' -and $prendidos -notcontains $_.archivo })
$opciones = Join-Path $mc "options.txt"
if ($nuevos.Count -and (Test-Path -LiteralPath $opciones)) {
    $lineas = [IO.File]::ReadAllLines($opciones)
    for ($i = 0; $i -lt $lineas.Count; $i++) {
        if ($lineas[$i] -like 'resourcePacks:*') {
            # La lista es de strings y el JSON se arma a mano: en PS 5.1 ConvertFrom-Json entrega el array como UN
            # objeto y ConvertTo-Json lo escribia {"value":[...],"Count":1}; el juego descartaba options.txt entero
            # (rojo 2 de V1, docs/17 3b). Una linea que ya quedo rota se aplana. Lo prueba tienda/probar_opciones.py.
            $lst = New-Object System.Collections.Generic.List[string]
            foreach ($e in ($lineas[$i].Substring(14) | ConvertFrom-Json)) {
                foreach ($x in @($e)) {
                    if ($null -ne $x -and $x.PSObject.Properties['value']) { foreach ($v in @($x.value)) { [void]$lst.Add([string]$v) } }
                    elseif ($null -ne $x) { [void]$lst.Add([string]$x) }
                }
            }
            foreach ($n in $nuevos) { if (-not $lst.Contains("file/$($n.archivo)")) { [void]$lst.Add("file/$($n.archivo)") } }
            $lineas[$i] = 'resourcePacks:[' + (($lst | ForEach-Object { '"' + ($_ -replace '\\', '\\' -replace '"', '\"') + '"' }) -join ',') + ']'
        }
    }
    [IO.File]::WriteAllLines($opciones, $lineas)
    Add-Content -LiteralPath $hechos -Value ($nuevos | ForEach-Object { $_.archivo })
}

Write-Output ("pack '{0}' ({1}): {2} mods de cliente, {3} shaders/texturas, {4} bajados, {5} apartados a mods_fuera_de_pack" -f $lista.nombre, $lista.publicado, $quiero.Count, $extras.Count, $bajados, $movidos)
if ($mal) { Write-Output ("FALTAN: " + ($mal -join ' | ')); exit 1 }
exit 0
