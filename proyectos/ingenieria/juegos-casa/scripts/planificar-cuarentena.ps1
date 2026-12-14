# Arma el PLAN de cuarentena de una bandeja (Descargas) por reglas, sin mover nada (skill /ordenar, capa cuarentena).
# Sale un CSV origen;destino;motivo que se lee y se corrige antes de pasarlo a mudar-con-planilla.ps1.
# Las reglas son por TIPO y por CONTENIDO, nunca por el nombre de un archivo personal (el repo es publico):
#   1 Copias exactas   : mismo SHA-256 que otro archivo de la bandeja; se queda el de nombre mas corto (sin "(1)").
#   2 Ya instalados    : .jar/.zip con el mismo SHA-256 que uno que ya esta adentro de un juego (mods, shaders, packs).
#   3 Instaladores     : .exe .msi .rpm .gz .pup .7z de instalador, de mas de -Dias dias; nunca los de -Conservar.
#   4 Torrents viejos  : .torrent de mas de -Dias dias (el programa de torrents guarda su propia copia).
#   5 Descargas rotas  : .crdownload / .part / .tmp de mas de -Dias dias.
#   6 Sospechosos      : nombre con PASS/PASSWORD/KEY= (zip con clave: evita al antivirus) o un nombre al azar
#                        (10-16 letras y numeros mezclados, sin espacios) en .zip/.7z/.rar/.exe. No se abren.
# Lo de los ultimos -Dias dias no se toca (salvo un sospechoso). Las carpetas no se tocan (pueden ser un juego que
# un emulador corre desde ahi: medido el 2026-12-13, los God of War de PS3 y BO2 de Plutonium viven en Descargas).
param(
    [string]$Bandeja = (Join-Path $env:USERPROFILE "Downloads"),
    [string]$Cuarentena = (Join-Path $env:USERPROFILE "Desktop\_CUARENTENA - candidatos a borrar"),
    [string[]]$Juegos = @("$env:APPDATA\PrismLauncher\instances", "$env:APPDATA\.minecraft", "$env:USERPROFILE\curseforge", "$env:APPDATA\CurseForge"),
    [string[]]$Conservar = @('plutonium.exe', 'PCSX2-v2.6.3-windows-x64-installer.exe'),   # el lanzador de BO2; la version exacta de BLACK
    [int]$Dias = 7,
    # Opcional: reglas de ARCHIVO (no de cuarentena), un CSV local 'patron;tipos;destino;motivo': si el nombre matchea
    # 'patron' y la extension matchea 'tipos' (regex), va a 'destino' (admite %USERPROFILE%). Corren despues de las
    # copias exactas y antes de las de tipo. Vive en _PLANO, fuera del repo publico: nombra las cosas de Fran.
    [string]$Reglas,
    [string]$Salida
)
if (-not $Salida) { "uso: -Salida plan.csv [-Bandeja ...] [-Cuarentena ...]"; exit 2 }
$limite = (Get-Date).AddDays(-$Dias)
$archivos = Get-ChildItem -LiteralPath $Bandeja -File -Force | Where-Object { $_.Name -ne 'desktop.ini' }
$plan = [ordered]@{}
function Poner($f, $caja, $motivo) { if (-not $plan.Contains($f.FullName)) { $plan[$f.FullName] = [pscustomobject]@{ origen = $f.FullName; destino = (Join-Path (Join-Path $Cuarentena $caja) $f.Name); motivo = $motivo } } }

# 6 primero: un sospechoso va aunque sea nuevo
$azar = '^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[A-Za-z0-9_-]{10,16}$'
foreach ($f in $archivos) {
    $base = [IO.Path]::GetFileNameWithoutExtension($f.Name)
    if ($f.Name -match '(?i)pass(word)?|key\s*=' -and $f.Extension -match '(?i)^\.(zip|7z|rar|exe)$') { Poner $f 'Sospechosos (no abrir)' 'nombre con clave: un zip con contrasena evita al antivirus' }
    # sin .torrent: un torrent es solo un indice, y los de sitios de repacks traen el nombre del juego DISFRAZADO
    # (Bat6tlef6ield6 = Battlefield), que esta regla confunde con azar (medido el 2026-12-13: dos falsos positivos)
    elseif ($f.Extension -match '(?i)^\.(zip|7z|rar|exe)$' -and $base -cmatch $azar) { Poner $f 'Sospechosos (no abrir)' 'nombre al azar, tipico de un sitio de descargas falsas' }
}
# 1 copias exactas (por tamano y despues por hash completo)
$archivos | Group-Object Length | Where-Object { $_.Count -gt 1 -and [long]$_.Name -gt 0 } | ForEach-Object {
    $_.Group | Group-Object { (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash } | Where-Object Count -gt 1 | ForEach-Object {
        $orden = $_.Group | Sort-Object @{e={ $_.Name -match '\(\d+\)' }}, @{e={ $_.Name.Length }}, LastWriteTime
        $queda = $orden[0]
        $orden | Select-Object -Skip 1 | ForEach-Object { Poner $_ 'Copias exactas' "mismo contenido (SHA-256) que '$($queda.Name)', que se queda" }
    }
}
# 2 ya instalados en un juego
$enJuego = @{}
Get-ChildItem -LiteralPath ($Juegos | Where-Object { Test-Path -LiteralPath $_ }) -Recurse -File -Force -Include *.jar,*.zip -ErrorAction SilentlyContinue | ForEach-Object { $enJuego["$($_.Length)"] += @($_.FullName) }
foreach ($f in ($archivos | Where-Object { $_.Extension -match '(?i)^\.(jar|zip)$' })) {
    if ($enJuego.ContainsKey("$($f.Length)")) {
        $h = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash
        $igual = $enJuego["$($f.Length)"] | Where-Object { (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash -eq $h } | Select-Object -First 1
        if ($igual) { Poner $f 'Ya instalados en el juego' "la misma copia esta en $igual" }
    }
}
# reglas de archivo (lo que se guarda va a su area; lo de los ultimos -Dias dias se queda en la bandeja)
if ($Reglas -and (Test-Path -LiteralPath $Reglas)) {
    $rs = @(Import-Csv -LiteralPath $Reglas -Delimiter ';' | Where-Object { $_.patron -and -not $_.patron.StartsWith('#') })
    foreach ($f in ($archivos | Where-Object { $_.LastWriteTime -lt $limite })) {
        $r = $rs | Where-Object { $f.Name -match $_.patron -and $f.Extension -match $_.tipos } | Select-Object -First 1
        if ($r -and -not $plan.Contains($f.FullName)) {
            $dir = [Environment]::ExpandEnvironmentVariables($r.destino)
            $plan[$f.FullName] = [pscustomobject]@{ origen = $f.FullName; destino = (Join-Path $dir $f.Name); motivo = "regla: $($r.motivo)" }
        }
    }
}
# 3, 4, 5 por tipo y edad
foreach ($f in ($archivos | Where-Object { $_.LastWriteTime -lt $limite })) {
    if ($f.Name -in $Conservar) { continue }
    if ($f.Extension -match '(?i)^\.(exe|msi|rpm|gz|pup)$' -or ($f.Extension -eq '.7z' -and $f.Name -match '(?i)win64|setup|install')) { Poner $f 'Instaladores' "instalador de mas de $Dias dias: se vuelve a bajar de su pagina" }
    elseif ($f.Extension -eq '.torrent') { Poner $f 'Torrents viejos' "torrent de mas de $Dias dias" }
    elseif ($f.Extension -match '(?i)^\.(crdownload|part|tmp)$') { Poner $f 'Descargas rotas' 'descarga que no termino' }
}
$plan.Values | Export-Csv -LiteralPath $Salida -Delimiter ';' -NoTypeInformation -Encoding utf8
$t = ($plan.Values | ForEach-Object { (Get-Item -LiteralPath $_.origen -Force -ErrorAction SilentlyContinue).Length } | Measure-Object -Sum).Sum   # un temporal (~$x.doc) puede irse mientras se planifica
"plan: {0} archivos, {1:N2} GB -> {2}" -f $plan.Count, ($t/1GB), $Salida
$plan.Values | Group-Object { Split-Path (Split-Path $_.destino) -Leaf } | ForEach-Object { "  {0,-28} {1,4}" -f $_.Name, $_.Count }
