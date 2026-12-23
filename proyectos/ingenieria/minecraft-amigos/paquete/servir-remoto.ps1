# En la note: pone en la carpeta servida (puerto 8790) una copia de conectar-remoto.ps1 con la llave PUBLICA de la note y
# sus IP de hoy, e imprime la linea que se pega en la maquina invitada (Terminal de administrador). L0-16.
#   powershell -ExecutionPolicy Bypass -File paquete\servir-remoto.ps1 [-Quitar]
param([switch]$Quitar)
$sale = 'C:\Users\frans\MinecraftServer\kit-casa\bajar\conectar.ps1'
if ($Quitar) { Remove-Item -LiteralPath $sale -Force -ErrorAction SilentlyContinue; Write-Output 'sacado'; exit 0 }
$pub = ((Get-Content -LiteralPath (Join-Path $env:USERPROFILE '.ssh\pc-cable.pub') -TotalCount 1) -split ' ')[0, 1] -join ' '
$casa = @((Invoke-RestMethod 'http://127.0.0.1:8765/api/programa' -TimeoutSec 10).red_casa)
$ips = $casa + '10.147.20.2'   # la red de casa primero: la invitada todavia no tiene ZeroTier
$txt = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'conectar-remoto.ps1')).Replace('@LLAVE@', $pub).Replace('@IPS@', ($ips -join ','))
[IO.File]::WriteAllText($sale, $txt, (New-Object Text.ASCIIEncoding))
$err = $null; [void][Management.Automation.Language.Parser]::ParseFile($sale, [ref]$null, [ref]$err)
if ($err.Count) { Write-Output "ROJO: $($err[0].Message)"; exit 1 }
foreach ($ip in $casa) { Write-Output "irm http://${ip}:8790/conectar.ps1 | iex" }
