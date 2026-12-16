# Reinicio de Vegeta con los ajustes del 2026-12-16 (L1-14, L1-37). No saca ningun mod: las cuatro partes siguen iguales.
#   -Probar   aplica los cambios sobre una copia de los archivos y los muestra; no toca el server.
#   (solo)    apaga por la Casa (guarda), respalda mundo y ajustes, aplica, prende y espera el 'Done'.
# Cambios: 1) Glares apagados (enableGlare=false: el propio mod los borra; 30 salvajes, ninguno con dueno);
# 2) True Ending corre solo si hay alguien en el End; 3) caja negra JFR prendida desde el arranque, para ver la proxima traba.
# 4) allow-flight=true: a deadshot1234 lo echo el server a las 00:35:34 por "floating too long" (traba, no trampa). de comandos ya estan en ops.json y se leen al prender.
param([switch]$Probar)
$V = 'C:\Users\frans\MinecraftServer\agus-1.21.4'
$Casa = 'http://127.0.0.1:8765'
$utf8 = New-Object Text.UTF8Encoding $false
$archivos = 'config\friendsandfoes.json', 'start.bat', 'ops.json',
            'world\datapacks\vegeta-optimizacion\data\minecraft\tags\function\tick.json',
            'world\datapacks\vegeta-optimizacion\data\vegeta_opt\function\tick.mcfunction',
            'server.properties'

function Set-Cambio([string]$base, [string]$rel, [string]$viejo, [string]$nuevo) {
    $f = Join-Path $base $rel
    $t = [IO.File]::ReadAllText($f)
    if ($(if ($nuevo) { $t.Contains($nuevo) } else { -not $t.Contains($viejo) })) { "  ya estaba: $rel"; return }
    if (-not $t.Contains($viejo)) { throw "no encuentro lo que habia que cambiar en $rel" }
    [IO.File]::WriteAllText($f, $t.Replace($viejo, $nuevo), $utf8)
    "  cambiado: $rel"
}
function Set-Todo([string]$base) {
    Set-Cambio $base $archivos[0] '"enableGlare": true' '"enableGlare": false'
    Set-Cambio $base $archivos[0] '"enableGlareSpawn": true' '"enableGlareSpawn": false'
    Set-Cambio $base $archivos[1] ' -jar fabric-server-launch.jar' ' -XX:StartFlightRecording=name=caja,settings=default,maxage=2h,maxsize=250m -jar fabric-server-launch.jar'
    Set-Cambio $base $archivos[5] 'allow-flight=false' 'allow-flight=true'
    Set-Cambio $base $archivos[3] '"true_ending:tick",' ''
    $pred = Join-Path $base 'world\datapacks\vegeta-optimizacion\data\vegeta_opt\predicate\en_el_end.json'
    [IO.File]::WriteAllText($pred, '{"condition":"minecraft:entity_properties","entity":"this","predicate":{"location":{"dimension":"minecraft:the_end"}}}', $utf8)
    $tick = Join-Path $base $archivos[4]
    $linea = 'execute if entity @a[predicate=vegeta_opt:en_el_end] run function true_ending:tick'
    if (-not [IO.File]::ReadAllText($tick).Contains($linea)) { [IO.File]::AppendAllText($tick, "`n# True Ending: solo con alguien en el End (2026-12-16)`n$linea`n", $utf8) }
    "  True Ending: solo con alguien en el End"
}

if ($Probar) {
    $copia = Join-Path $env:TEMP 'vegeta-prueba-reinicio'
    if (Test-Path $copia) { Remove-Item $copia -Recurse -Force }
    foreach ($a in $archivos) { $d = Join-Path $copia $a; New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null; Copy-Item (Join-Path $V $a) $d }
    New-Item -ItemType Directory -Force (Join-Path $copia 'world\datapacks\vegeta-optimizacion\data\vegeta_opt\predicate') | Out-Null
    Set-Todo $copia; "segunda pasada (tiene que decir ya estaba):"; Set-Todo $copia
    foreach ($a in $archivos) { "--- $a"; Compare-Object (Get-Content (Join-Path $V $a)) (Get-Content (Join-Path $copia $a)) | ForEach-Object { "  $($_.SideIndicator) $($_.InputObject)" } }
    foreach ($a in $archivos | Where-Object { $_ -like '*.json' }) { Get-Content (Join-Path $copia $a) -Raw | ConvertFrom-Json | Out-Null; "json sano: $a" }
    return
}

$ErrorActionPreference = 'Stop'
"apagando (guarda el mundo)..."
$r = Invoke-RestMethod "$Casa/api/server/vegeta/apagar" -Method Post -Body '{}' -ContentType 'application/json' -TimeoutSec 200
if (-not $r.ok) { throw "no se apago: $($r.motivo)" }
$resp = "C:\Users\frans\MinecraftServer\tienda\respaldos\vegeta\$(Get-Date -Format yyyyMMdd-HHmm)-antes-glare"
New-Item -ItemType Directory -Force $resp | Out-Null
robocopy "$V\world" "$resp\world" /E /MT:16 /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "fallo el respaldo: no cambio nada (robocopy $LASTEXITCODE)" }
foreach ($a in $archivos[0,1,2,5]) { Copy-Item (Join-Path $V $a) $resp }
"respaldo: $resp"
Set-Todo $V
"prendiendo..."
$r = Invoke-RestMethod "$Casa/api/server/vegeta/prender" -Method Post -Body '{}' -ContentType 'application/json' -TimeoutSec 330
"prendido: $($r.ok) $($r.motivo)"
for ($i = 0; $i -lt 60; $i++) { if (Select-String "$V\logs\latest.log" -Pattern 'Done \(' -Quiet) { break }; Start-Sleep 2 }
Select-String "$V\logs\latest.log" -Pattern 'Done \(|true_ending|vegeta_opt|en_el_end' | ForEach-Object { $_.Line }
