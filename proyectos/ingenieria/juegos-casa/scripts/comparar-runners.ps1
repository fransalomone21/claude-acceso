# comparar-runners.ps1 -- mide los runners del GTA VI con VIrage, todos con los mismos ajustes (2026-12-21)
#
#   comparar-runners.ps1 -Runners vodka077,vodka09,lmb -Vueltas 1
#
# VIrage arranca una partida nueva en una carpeta vacia, recorre seis rutas fijas y anota cada cuadro: no lee ni
# escribe partidas. Los ajustes salen de $Ajustes (un settings.ini neutro, igual para todos). Resultados en
# C:\Games\_pruebas\gta6-comparacion\corridas; el resumen se arma con resumir-comparacion.py.
# Corre como Juegos: a mano, o por la tarea VODKA-sombreadores-Juegos con el pedido "comparar <runners> <vueltas>".
param(
    [string[]]$Runners = @('vodka077', 'vodka09', 'lmb'),
    [int]$Vueltas = 1,
    [string]$Ruta = 'virage-reference',
    [int]$EsperaArranque = 900,
    [int]$FondoCpu = 35,
    [int]$FondoGpu = 35
)
$lista = @($Runners | ForEach-Object { $_ -split ',' } | Where-Object { $_ })     # con -File llega 'a,b' como un texto
$Base = 'C:\Games\_pruebas\gta6-comparacion'
$Virage = 'C:\Games\_herramientas\virage\virage.exe'
$Juego = 'C:\Games\Grand Theft Auto VI\_game\game_scarlett_master.exe'
$Ajustes = "$Base\ajustes\7952987A"
$Corridas = "$Base\corridas"
$registro = "$Base\comparar-{0:yyyy-MM-dd-HHmm}.log" -f (Get-Date)
function Anotar([string]$texto) { Add-Content -LiteralPath $registro -Value "$(Get-Date -Format HH:mm:ss) $texto" -Encoding ASCII; Write-Host $texto }

# Desde el 21/12 (tarde) la 0.8.1 es la principal, en 'GTA VI - VODKA', y la 0.7.7 quedo en 'GTA VI - VODKA 0.7.7 (anterior)'.
$catalogo = @{
    vodka077 = @{ exe = 'C:\Games\GTA VI - VODKA 0.7.7 (anterior)\vodka.exe'; raiz = 'C:\Games\GTA VI - VODKA 0.7.7 (anterior)'
                  dlss = 'dlss'; streamline = 'streamline'; extra = @{ LARP_PINGPONG_EXCHANGE = '0'; LARP_SECONDARY_MIP_BIAS = '0' } }
    vodka081 = @{ exe = 'C:\Games\GTA VI - VODKA\vodka.exe'; raiz = 'C:\Games\GTA VI - VODKA'
                  dlss = 'dlss'; streamline = 'streamline'; extra = @{} }
    vodka09  = @{ exe = 'C:\Games\GTA VI - VODKA 0.9\vodka.exe'; raiz = 'C:\Games\GTA VI - VODKA 0.9'
                  dlss = 'dlss'; streamline = 'streamline'; extra = @{} }
    lmb      = @{ exe = 'C:\Games\GTA VI - LMB\bin\larp.exe'; raiz = 'C:\Games\GTA VI - LMB'
                  dlss = 'bin\streamline'; streamline = 'bin\streamline'; extra = @{} }
}
# Variantes: el mismo runner con interruptores. "ram" es el perfil para 16 GB del reporte 4233; la 0.9 lleva ademas
# ZLIB=0, que saca las congelaciones de segundos de sus versiones de prueba (reporte 4993).
$perfilRam = @{ LARP_PRELOAD_NO_DEPTH = 'drawn'; LARP_INFLATE_CACHE_MB = '64'; LARP_ARENA_KEEP = '128' }
$catalogo.vodka09.extra = @{ LARP_DSTORAGE_STORE_ZLIB = '0' }
foreach ($origen in 'vodka077', 'vodka081', 'vodka09') {
    $copia = $catalogo[$origen].Clone()
    $copia.extra = $catalogo[$origen].extra + $perfilRam
    $catalogo["${origen}ram"] = $copia
}
foreach ($necesario in $Virage, $Juego, "$Ajustes\settings.ini") {
    if (-not (Test-Path -LiteralPath $necesario)) { Anotar "FALLO: no esta $necesario"; exit 1 }
}
New-Item -ItemType Directory -Force $Corridas | Out-Null
Anotar "inicio: usuario $env:USERNAME, sesion $((Get-Process -Id $PID).SessionId), runners $($lista -join ' '), vueltas $Vueltas, ruta $Ruta"

foreach ($vuelta in 1..$Vueltas) {
    foreach ($nombre in $lista) {
        $ficha = $catalogo[$nombre]
        if (-not $ficha) { Anotar "FALLO: runner desconocido $nombre"; continue }
        if (-not (Test-Path -LiteralPath $ficha.exe)) { Anotar "FALLO: no esta $($ficha.exe)"; continue }
        if (Get-Process vodka, larp, larp-znver5, MiniXS -ErrorAction SilentlyContinue) { Anotar "freno: hay un runner abierto"; exit 2 }
        # nada heredado: cada corrida empieza sin variables LARP_ de la anterior
        Get-ChildItem Env: | Where-Object { $_.Name -like 'LARP_*' } | ForEach-Object { Remove-Item "Env:$($_.Name)" }
        $env:LARP_DLSS_PATH = Join-Path $ficha.raiz $ficha.dlss
        $env:LARP_STREAMLINE_DIR = Join-Path $ficha.raiz $ficha.streamline
        $env:LARP_RESOLUTION = '2560x1440'
        $env:LARP_NO_MODS = '1'
        foreach ($clave in $ficha.extra.Keys) { Set-Item -Path "Env:$clave" -Value $ficha.extra[$clave] }
        $destino = Join-Path $Corridas $nombre
        New-Item -ItemType Directory -Force $destino | Out-Null
        Anotar "corre $nombre (vuelta $vuelta)"
        Push-Location $ficha.raiz
        & $Virage --track $Ruta --executable $ficha.exe --game $Juego --title-settings $Ajustes `
            --cache (Join-Path $ficha.raiz 'cache') --runs $destino --env-prefix LARP_ --load-dlls-env LARP_LOAD_DLLS `
            '--arg=--console=series-x' --startup-timeout $EsperaArranque --idle-timeout 60 `
            --max-background-cpu $FondoCpu --max-background-gpu $FondoGpu 2>&1 |
            ForEach-Object { "$_" } | Out-File -LiteralPath (Join-Path $Base "salida-$nombre-$vuelta.txt") -Encoding ascii
        $codigo = $LASTEXITCODE
        Pop-Location
        Anotar "termino $nombre (vuelta $vuelta): codigo $codigo"
        Start-Sleep -Seconds 10
    }
}
Anotar 'fin'
