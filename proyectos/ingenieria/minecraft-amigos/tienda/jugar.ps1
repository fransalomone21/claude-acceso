# Un doble clic para jugar: prende el server si hace falta (solo en la notebook, que es donde viven) y abre el juego
# directo adentro del mundo. Lo llaman "Jugar Vegeta.bat" y "Jugar Apretundo.bat" del Escritorio de cada maquina.
# Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param([ValidateSet('vegeta', 'apretundo')][string]$Mundo = 'vegeta')
$NOTE = '10.147.20.2'
$enNote = ($env:USERNAME -eq 'frans')
$cuenta = if ($enNote) { 'fran' } else { 'APRETIN1' }
$ip = if ($enNote) { '127.0.0.1' } else { $NOTE }
if ($Mundo -eq 'vegeta') { $inst = 'Nuevo 1.21.4'; $puerto = 25566; $bat = 'C:\Users\frans\MinecraftServer\agus-1.21.4\start.bat' }
else { $inst = 'Tienda 1.21.1'; $puerto = 25568; $bat = 'C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\tienda\iniciar-server-tienda.bat' }
function Escucha { $c = New-Object Net.Sockets.TcpClient; try { $c.Connect($ip, $puerto); $true } catch { $false } finally { $c.Close() } }
if (-not (Escucha)) {
    if ($enNote) {
        Write-Host "Prendiendo el server de $Mundo (queda una ventana minimizada: no cerrarla)..." -ForegroundColor Cyan
        Start-Process -FilePath $bat -WorkingDirectory (Split-Path $bat) -WindowStyle Minimized
    } else {
        Write-Host "El server de $Mundo esta en la notebook y esta apagado: en la notebook, doble clic en 'Jugar $Mundo'." -ForegroundColor Yellow
        Write-Host "Espero a que se prenda..."
    }
    $hasta = (Get-Date).AddMinutes(8)
    while (-not (Escucha) -and (Get-Date) -lt $hasta) { Start-Sleep 5; Write-Host -NoNewline '.' }
    Write-Host ''
    if (-not (Escucha)) { Write-Host "El server no prendio en 8 minutos." -ForegroundColor Red; Read-Host 'Enter para cerrar'; exit 1 }
}
$prism = @("$env:LOCALAPPDATA\Programs\PrismLauncher\prismlauncher.exe", "$env:ProgramFiles\PrismLauncher\prismlauncher.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
Get-Process prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 1
Start-Process -FilePath $prism -ArgumentList "--launch `"$inst`" --server ${ip}:$puerto --profile `"$cuenta`""
Write-Host "Abriendo $Mundo con $cuenta, directo al mundo (tarda un par de minutos en cargar)." -ForegroundColor Green
Start-Sleep 4
