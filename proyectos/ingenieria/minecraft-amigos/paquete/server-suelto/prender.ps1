# Prende conejito en ESTA compu y abre el juego. Lo llama "Prender conejito.bat". ENTER lo apaga y guarda.
#   -SoloServer   no abre el juego (para probar)        -Apagar <s>   se apaga solo a los <s> segundos (para probar)
param([switch]$SoloServer, [int]$Apagar = 0)
$ErrorActionPreference = 'Stop'
$aca = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $aca
$puerto = 25570
$instancia = 'Conejito 1.21.1'
$cuenta = 'male'

function Test-Puerto($equipo, $ms = 1200) {
    $c = New-Object Net.Sockets.TcpClient
    try { return ($c.BeginConnect($equipo, $puerto, $null, $null).AsyncWaitHandle.WaitOne($ms) -and $c.Connected) }
    catch { return $false } finally { $c.Close() }
}
function Open-Juego($equipo) {
    if ($SoloServer) { return }
    $prism = Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher\prismlauncher.exe'
    if (-not (Test-Path $prism)) { Write-Host "No encuentro Prism: abri el juego a mano y entra a ${equipo}:$puerto"; return }
    Start-Process $prism -ArgumentList "--launch `"$instancia`" --server ${equipo}:$puerto --profile `"$cuenta`""
    Write-Host "Abriendo el juego (tarda un par de minutos)."
}

# otras-compus.txt: una direccion por linea. Si conejito ya esta prendido en alguna, se entra ahi: asi no quedan dos versiones del mundo.
$otras = @(Get-Content (Join-Path $aca 'otras-compus.txt') -ErrorAction SilentlyContinue | Where-Object { $_ -match '^\d' })
foreach ($o in $otras) {
    if (Test-Puerto $o) {
        Write-Host "Conejito ya esta prendido en otra compu ($o): entras a ese, aca no prendo nada."
        Open-Juego $o
        Start-Sleep 8; exit 0
    }
}
if (Test-Puerto '127.0.0.1') { Write-Host 'Conejito ya esta prendido en esta compu.'; Open-Juego '127.0.0.1'; Start-Sleep 8; exit 0 }

$java = Join-Path $env:APPDATA 'PrismLauncher\java\java-runtime-delta\bin\java.exe'
if (-not (Test-Path $java)) { Write-Host "No encuentro el Java 21 de Prism ($java)."; exit 2 }
$neo = Get-ChildItem 'libraries\net\neoforged\neoforge' -Directory | Select-Object -First 1 -ExpandProperty Name

Write-Host 'Prendiendo conejito en esta compu...'
$i = New-Object Diagnostics.ProcessStartInfo
$i.FileName = "$env:SystemRoot\System32\cmd.exe"
$i.Arguments = "/d /s /c `"`"$java`" @user_jvm_args.txt @libraries/net/neoforged/neoforge/$neo/win_args.txt nogui > pantalla.txt 2>&1`""
$i.WorkingDirectory = $aca; $i.UseShellExecute = $false; $i.RedirectStandardInput = $true
$p = [Diagnostics.Process]::Start($i)
$t = Get-Date
while (-not (Test-Puerto '127.0.0.1' 500)) {
    if ($p.HasExited -or ((Get-Date) - $t).TotalSeconds -gt 420) {
        Write-Host 'No arranco. Lo ultimo que dijo (esta entero en pantalla.txt):'; Get-Content pantalla.txt -Tail 15
        if (-not $p.HasExited) { $p.StandardInput.WriteLine(''); $p.StandardInput.WriteLine('stop') }
        exit 3
    }
    Start-Sleep 2
}
Write-Host ("Listo en {0:n0} s." -f ((Get-Date) - $t).TotalSeconds)
Open-Juego '127.0.0.1'
Write-Host ''
Write-Host '  Cuando terminen de jugar: ENTER en esta ventana. Guarda el mundo y lo apaga.'
Write-Host '  No la cierres con la X, que se pierde lo ultimo.'
if ($Apagar) { Start-Sleep $Apagar } else { [void](Read-Host) }
Write-Host 'Guardando y apagando...'
$p.StandardInput.WriteLine('')   # la primera linea puede llevar una marca de codificacion adelante: que se coma una vacia
$p.StandardInput.WriteLine('stop')
if ($p.WaitForExit(180000)) { Write-Host 'Guardado. Ya podes cerrar.' } else { Write-Host 'Sigue guardando: no apagues la compu todavia.' }
Start-Sleep 4
