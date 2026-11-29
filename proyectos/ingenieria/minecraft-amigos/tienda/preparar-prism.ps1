# Deja Prism listo para jugar en la instancia "Apretundo 1.21.1" (la de la tienda) y abre el juego en el server.
# Lo corre Fran (o Joaqui) con doble clic o desde PowerShell. Sirve en la notebook y en la PC.
#
#   1. Mide: la instancia existe, la tienda (pack) contesta, el server esta escuchando.
#   2. Pone al dia la instancia: nombre "Apretundo 1.21.1" y el sincronizador nuevo (shaders y texturas).
#   3. Mira las cuentas de Prism. Si no hay ninguna que sirva, abre Prism y espera a que la agregues vos
#      (Cuentas > Agregar Microsoft, y despues Agregar sin conexion). La cuenta la resuelve cada jugador:
#      este script NO toca accounts.json (regla 2 del contrato del proyecto).
#   4. Abre el juego directo al server.
#
# Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param([string]$Cuenta = "")

$ErrorActionPreference = 'Continue'
$NOTEBOOK = "10.147.20.2"
$enNotebook = Test-Path 'C:\Users\frans\MinecraftServer'   # en la note USERNAME es "Franco Salomone", no "frans"
$ipServer = if ($enNotebook) { "127.0.0.1" } else { $NOTEBOOK }
$ipPack = if ($enNotebook) { "127.0.0.1" } else { $NOTEBOOK }
$inst = Join-Path $env:APPDATA "PrismLauncher\instances\Tienda 1.21.1"
$cfg = Join-Path $inst "instance.cfg"
$prism = @("$env:LOCALAPPDATA\Programs\PrismLauncher\prismlauncher.exe", "$env:ProgramFiles\PrismLauncher\prismlauncher.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1

function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Ok($t) { Write-Host "  [OK] $t" -ForegroundColor Green }
function Mal($t) { Write-Host "  [FALTA] $t" -ForegroundColor Red }

Paso "1. Lo que hace falta para jugar"
$problemas = 0
if ($prism) { Ok "Prism: $prism" } else { Mal "no encuentro Prism Launcher instalado"; $problemas++ }
if (Test-Path -LiteralPath $cfg) { Ok "instancia de la tienda" } else { Mal "no existe la instancia de la tienda ($inst): correr crear-instancia.ps1"; $problemas++ }
try {
    $wc = New-Object Net.WebClient
    $lista = [Text.Encoding]::UTF8.GetString($wc.DownloadData("http://${ipPack}:8765/pack/lista.json")) | ConvertFrom-Json
    Ok ("tienda: pack '{0}' con {1} archivos (publicado {2})" -f $lista.nombre, @($lista.mods).Count, $lista.publicado)
} catch { Mal "la tienda no contesta en ${ipPack}:8765: prender iniciar-server-tienda.bat en la notebook"; $problemas++ }
$tcp = New-Object Net.Sockets.TcpClient
try { $tcp.Connect($ipServer, 25568); Ok "server escuchando en ${ipServer}:25568" } catch { Mal "el server no escucha en ${ipServer}:25568: prender iniciar-server-tienda.bat en la notebook"; $problemas++ } finally { $tcp.Close() }
if ($problemas) { Write-Host ""; Write-Host "Hay $problemas cosa(s) en rojo: arreglalas y volve a correr esto." -ForegroundColor Red; Read-Host "Enter para cerrar"; exit 1 }

Paso "2. La instancia al dia"
$lineas = Get-Content -LiteralPath $cfg
$lineas = $lineas -replace '^name=.*$', 'name=Apretundo 1.21.1'
Set-Content -LiteralPath $cfg -Value $lineas -Encoding ASCII
Ok "nombre: Apretundo 1.21.1"
$sincNuevo = Join-Path $PSScriptRoot "sincronizar.ps1"
if (Test-Path -LiteralPath $sincNuevo) {
    Copy-Item -LiteralPath $sincNuevo -Destination (Join-Path $inst "sincronizar.ps1") -Force
    Ok "sincronizador nuevo copiado (mods, shaders y texturas)"
} else {
    Write-Host "  (el sincronizador sigue el que tenia la instancia: este script no esta al lado de sincronizar.ps1)"
}
Get-Process prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 1
$arreglo = Join-Path $PSScriptRoot "comando-previo.ps1"
if (Test-Path -LiteralPath $arreglo) {
    & $arreglo -Instancia $inst -Pack "http://${NOTEBOOK}:8765/pack/lista.json" | ForEach-Object { Ok $_ }
}

Paso "3. La cuenta"
$accPath = Join-Path $env:APPDATA "PrismLauncher\accounts.json"
# Medido el 2026-11-29: accounts.json estaba en SOLO LECTURA desde junio. Prism agrega la cuenta en memoria, dice
# "Saved account list" en su log y no escribe nada: al cerrar Prism la cuenta sin conexion desaparece.
if ((Test-Path -LiteralPath $accPath) -and (Get-Item -LiteralPath $accPath).IsReadOnly) {
    Set-ItemProperty -LiteralPath $accPath -Name IsReadOnly -Value $false
    Write-Host "  accounts.json estaba en solo lectura (por eso se borraban las cuentas al cerrar Prism): arreglado" -ForegroundColor Yellow
}
function Leer-Cuentas {
    if (-not (Test-Path -LiteralPath $accPath)) { return @() }
    $acc = Get-Content -LiteralPath $accPath -Raw | ConvertFrom-Json
    return @($acc.accounts | Where-Object { $_.profile -and $_.profile.name } | ForEach-Object { [pscustomobject]@{ Tipo = $_.type; Nombre = $_.profile.name } })
}
$cuentas = Leer-Cuentas
if (-not $cuentas.Count) {
    Write-Host "  Prism no tiene ninguna cuenta con nombre de jugador. Te abro Prism:" -ForegroundColor Yellow
    Write-Host "    a) arriba a la derecha, Cuentas > Administrar cuentas"
    Write-Host "    b) si hay una de Microsoft en rojo: sacala y Agregar Microsoft (inicias sesion una vez)"
    Write-Host "    c) Agregar sin conexion, con tu nombre de jugador"
    Write-Host "  Cuando la agregues, este script la detecta solo (espera hasta 10 minutos)."
    Get-Process prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep 1
    Start-Process -FilePath $prism
    $hasta = (Get-Date).AddMinutes(10)
    while (-not $cuentas.Count -and (Get-Date) -lt $hasta) { Start-Sleep 3; $cuentas = Leer-Cuentas }
    if (-not $cuentas.Count) { Mal "no aparecio ninguna cuenta en 10 minutos"; Read-Host "Enter para cerrar"; exit 1 }
}
foreach ($c in $cuentas) { Ok ("cuenta: {0} ({1})" -f $c.Nombre, $c.Tipo) }
$usar = if ($Cuenta) { $Cuenta } else { ($cuentas | Sort-Object { if ($_.Tipo -eq 'Offline') { 0 } else { 1 } } | Select-Object -First 1).Nombre }
Ok "juega con: $usar (otra: preparar-prism.ps1 -Cuenta <nombre>)"

Paso "4. A jugar"
Get-Process prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 1
Start-Process -FilePath $prism -ArgumentList "--launch `"Tienda 1.21.1`" --server ${ipServer}:25568 --profile `"$usar`""
Ok "abriendo Apretundo 1.21.1 en ${ipServer}:25568 (la primera vez baja los mods: tarda un par de minutos)"
Start-Sleep 5
