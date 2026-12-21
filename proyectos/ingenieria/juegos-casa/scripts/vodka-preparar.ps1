# vodka-preparar.ps1 -- prepara los sombreadores de VODKA como el usuario que lo corre (2026-12-14)
#
# Lo corre la tarea VODKA-sombreadores-Juegos (usuario Juegos), porque la parte que compila la placa probablemente
# se guarda por usuario de Windows. Solo trabaja si existe el pedido C:\Games\_herramientas\vodka-preparar.pedido
# (adentro, el modo: full, balanced o fast; vacio = full): asi la sesion de Claude puede pedir otra corrida sin
# admin, creando el archivo y arrancando la tarea. Al terminar borra el pedido. Log en C:\Games\_registros.

$pedido = 'C:\Games\_herramientas\vodka-preparar.pedido'
$V = 'C:\Games\GTA VI - VODKA'
$log = 'C:\Games\_registros\vodka-sombreadores-{0}-{1:yyyy-MM-dd-HHmm}.log' -f $env:USERNAME, (Get-Date)

if (-not (Test-Path -LiteralPath $pedido)) { exit 0 }
$modo = ((Get-Content -LiteralPath $pedido -ErrorAction SilentlyContinue) -join '').Trim()
# "comparar <runners> <vueltas> [ruta]": mide los runners con VIrage (comparar-runners.ps1) en vez de preparar
if ($modo -like 'comparar *') {
    Remove-Item -LiteralPath $pedido -Force -ErrorAction SilentlyContinue
    $partes = $modo -split '\s+'
    $opciones = @{ Runners = $partes[1]; Vueltas = [int]$partes[2] }
    if ($partes[3]) { $opciones.Ruta = $partes[3] }
    & 'C:\Games\_herramientas\comparar-runners.ps1' @opciones
    exit $LASTEXITCODE
}
# "precompilar-lmb <full|essential>": las tuberias de LARP More Better sin abrir el juego (hace falta haberlo abierto una
# vez: ahi anota la lista). Con el juego abierto y 16 GB se frena solo por falta de memoria (medido 2026-12-21).
if ($modo -match '^precompilar-lmb\s+(full|essential)$') {
    $nivel = $Matches[1]
    Remove-Item -LiteralPath $pedido -Force -ErrorAction SilentlyContinue
    $registroLmb = 'C:\Games\_registros\lmb-precompilar-{0:yyyy-MM-dd-HHmm}.log' -f (Get-Date)
    & 'C:\Games\GTA VI - LMB\bin\larp.exe' precompile --cache-dir 'C:\Games\GTA VI - LMB\cache' --tier $nivel 2>&1 |
        ForEach-Object { "$_" } | Out-File -LiteralPath $registroLmb -Encoding ascii
    Add-Content -LiteralPath $registroLmb -Value "fin: codigo $LASTEXITCODE" -Encoding ASCII
    exit 0
}
# "<modo> <carpeta>": prepara otra instalacion de VODKA (las pruebas) en vez de la principal
if ($modo -match '^(full|balanced|fast)\s+(C:\\Games\\.+)$') { $modo = $Matches[1]; $V = $Matches[2] }
if ($modo -notin @('full', 'balanced', 'fast')) { $modo = 'full' }
if (Get-Process vodka, larp -ErrorAction SilentlyContinue) {
    Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) no arranco: hay un juego o runner abierto" -Encoding ASCII
    exit 0
}

$env:LARP_GAME_DIR = 'C:\Games\Grand Theft Auto VI\_game'
$env:LARP_CACHE_DIR = Join-Path $V 'cache'
$env:LARP_DATA_DIR = Join-Path $V 'data'
$env:NO_COLOR = '1'
# los mismos interruptores con los que abre el juego (vodka-jugar.cmd): si difieren, se preparan sombreadores que no usa
# (las instalaciones de prueba van sin interruptores: se miden como vienen)
$interruptores = 'C:\Games\_herramientas\vodka-variables.txt'
if ($V -ne 'C:\Games\GTA VI - VODKA') { $interruptores = 'C:\Games\_herramientas\sin-interruptores.txt' }
$puestas = @(Get-Content -LiteralPath $interruptores -ErrorAction SilentlyContinue |
    Where-Object { $_ -match '^LARP_[A-Z0-9_]+=' } | ForEach-Object {
        $clave, $valor = $_.Trim() -split '=', 2      # ojo: PowerShell no distingue $v de $V
        Set-Item -Path "Env:$clave" -Value $valor
        "$clave=$valor" })
if (-not (Test-Path -LiteralPath "$V\vodka.exe")) {
    Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) FALLO: no esta $V\vodka.exe" -Encoding ASCII
    exit 1
}
Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) inicio: usuario $env:USERNAME, sesion $((Get-Process -Id $PID).SessionId), modo $modo, interruptores: $($puestas -join ' ')" -Encoding ASCII
& "$V\vodka.exe" prepare-shaders --prepare-mode $modo 2>&1 | ForEach-Object { "$_" } | Out-File -LiteralPath $log -Append -Encoding ascii
$codigo = $LASTEXITCODE
Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) fin: codigo $codigo" -Encoding ASCII
if ($codigo -eq 0) { Remove-Item -LiteralPath $pedido -Force -ErrorAction SilentlyContinue }
