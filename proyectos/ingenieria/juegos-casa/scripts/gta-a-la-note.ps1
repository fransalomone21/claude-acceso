# EN LA PC: deja el GTA VI y VODKA servidos, de solo lectura y solo para la red de casa, para que la notebook los traiga
# con UNA linea (la imprime al final). 2026-12-15. No cambia nada del juego de la PC.
#   gta-a-la-note.ps1            arma todo y abre el servidor en una ventana propia (cerrarla corta todo)
#   gta-a-la-note.ps1 -Seco      arma todo y no abre el servidor
# Lo que corre en la notebook: instalar-gta-note.ps1 (viaja servido; mide disco, cable y recien ahi copia).
# NO viajan: los sombreadores (son de la placa de cada compu) ni la ventana del lanzador. La partida y los ajustes viajan
# a una carpeta aparte (_desde-la-pc) y en la note solo se ponen si no habia: repetir la copia no pisa lo jugado alla.
param([switch]$Seco, [string]$IP, [string]$Red, [int]$Puerto = 8135)
$Juego = 'C:\Games\Grand Theft Auto VI'
$Vodka = 'C:\Games\GTA VI - VODKA'
$Herr = 'C:\Games\_herramientas'
$Trabajo = Join-Path $PSScriptRoot '..\inventario\gta-a-la-note'

if (Get-Process vodka, vodka-launcher -ErrorAction SilentlyContinue) { 'VODKA esta abierto: cerralo antes (la partida se copia quieta).'; exit 1 }
if (-not $IP) {
    $cable = Get-NetIPAddress -AddressFamily IPv4 -AddressState Preferred | Where-Object { $_.IPAddress -like '192.168.*' -and $_.InterfaceAlias -notlike 'ZeroTier*' } |
        Sort-Object { (Get-NetAdapter -InterfaceIndex $_.InterfaceIndex -ErrorAction SilentlyContinue).MediaType -ne '802.3' } | Select-Object -First 1
    if (-not $cable) { 'No encuentro la direccion de esta PC en la red de casa.'; exit 1 }
    $IP = $cable.IPAddress
}
if (-not $Red) { $Red = ($IP -replace '\.\d+$', '.0') + '/24' }
New-Item -ItemType Directory -Force $Trabajo | Out-Null
$Trabajo = (Resolve-Path $Trabajo).Path

# 1. la partida y los ajustes, con los valores de la notebook (RTX 4060 de 8 GB): docs/gta-vi-comunidad.md, seccion de la note
$alla = Join-Path $Trabajo 'desde-la-pc'
if (Test-Path -LiteralPath $alla) { Remove-Item -LiteralPath $alla -Recurse -Force }
New-Item -ItemType Directory -Force (Join-Path $alla 'data\7952987A') | Out-Null
Copy-Item -LiteralPath "$Vodka\data\7952987A\saves" -Destination "$alla\data\7952987A" -Recurse -Force
Copy-Item -LiteralPath "$Vodka\data\7952987A\settings.ini" -Destination "$alla\data\7952987A\settings.ini"
Copy-Item -LiteralPath "$Vodka\launcher-config.json" -Destination "$alla\launcher-config.json"
& python -X utf8 (Join-Path $PSScriptRoot 'ajustar-vodka.py') aplicar note $alla
if ($LASTEXITCODE -ne 0) { 'FALLO al preparar los ajustes de la notebook.'; exit 1 }

# 2. el manifiesto, con el SHA-256 de cada archivo (la primera vez tarda unos 5 minutos)
$carpetas = @("$Juego\_game=>$Juego\_game", "$Juego\gta6*.ico=>$Juego", "$alla=>$Vodka\_desde-la-pc",
              "$Herr\vodka-*.cmd=>$Herr", "$Herr\vodka-variables*.txt=>$Herr", "$Herr\vodka-preparar*.ps1=>$Herr")
$carpetas += 'vodka*', 'SDL3*', 'sdl3-license*', 'LICENSE*', 'README*', 'CHANGELOG*' | ForEach-Object { "$Vodka\$_=>$Vodka" }
$carpetas += 'D3D12', 'dlss', 'fsr', 'licenses', 'scripts', 'shader-replace', 'streamline', 'xess' | ForEach-Object { "$Vodka\$_=>$Vodka\$_" }
& (Join-Path $PSScriptRoot 'compartir-carpetas.ps1') -Permitir $Red -IP $IP -Puerto $Puerto -Carpetas $carpetas -Leeme "$Trabajo\sin-leeme" -Trabajo $Trabajo -Seco |
    Where-Object { $_ -match '^(Listo|  no existe)' }
if (-not (Test-Path -LiteralPath "$Trabajo\manifiesto.json")) { 'FALLO: no quedo el manifiesto.'; exit 1 }

# 3. el instalador de la note, con la direccion de esta PC adentro
$srv = "http://${IP}:$Puerto"
$inst = Join-Path $Trabajo 'gta.ps1'
[IO.File]::WriteAllText($inst, (Get-Content (Join-Path $PSScriptRoot 'instalar-gta-note.ps1') -Raw -Encoding UTF8).Replace('__SERVIDOR__', $srv), (New-Object Text.UTF8Encoding $true))
"EN LA NOTEBOOK, en PowerShell:"
"  iwr $srv/gta.ps1 -UseBasicParsing -OutFile `$env:TEMP\gta.ps1; powershell -NoProfile -ExecutionPolicy Bypass -File `$env:TEMP\gta.ps1"
if ($Seco) { exit 0 }
if (Get-NetTCPConnection -State Listen -LocalPort $Puerto -ErrorAction SilentlyContinue) { "Ya hay un servidor en el puerto ${Puerto}: cerra esa ventana antes."; exit 1 }
$py = (Get-Command python).Source
$args_ = @((Join-Path $PSScriptRoot 'servir_carpetas.py'), '--manifiesto', "$Trabajo\manifiesto.json", '--ip', $IP, '--puerto', $Puerto, '--permitir', $Red,
           '--extra', "gta.ps1=$inst", "traer.ps1=$Trabajo\traer.ps1", '--registro', "$Trabajo\registro.tsv")
Start-Process -FilePath $py -ArgumentList ($args_ | ForEach-Object { if ("$_" -match '\s') { '"' + $_ + '"' } else { "$_" } }) -WindowStyle Normal
'Servidor abierto en una ventana propia: no la cierres hasta que la notebook diga LISTO.'
