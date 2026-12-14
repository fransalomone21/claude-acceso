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
if ($modo -notin @('full', 'balanced', 'fast')) { $modo = 'full' }
if (Get-Process vodka, larp -ErrorAction SilentlyContinue) {
    Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) no arranco: hay un juego o runner abierto" -Encoding ASCII
    exit 0
}

$env:LARP_GAME_DIR = 'C:\Games\Grand Theft Auto VI\_game'
$env:LARP_CACHE_DIR = Join-Path $V 'cache'
$env:LARP_DATA_DIR = Join-Path $V 'data'
$env:NO_COLOR = '1'
Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) inicio: usuario $env:USERNAME, sesion $((Get-Process -Id $PID).SessionId), modo $modo" -Encoding ASCII
& "$V\vodka.exe" prepare-shaders --prepare-mode $modo 2>&1 | ForEach-Object { "$_" } | Out-File -LiteralPath $log -Append -Encoding ascii
$codigo = $LASTEXITCODE
Add-Content -LiteralPath $log -Value "$(Get-Date -Format HH:mm:ss) fin: codigo $codigo" -Encoding ASCII
if ($codigo -eq 0) { Remove-Item -LiteralPath $pedido -Force -ErrorAction SilentlyContinue }
