# Un doble clic para jugar: prende el server si hace falta (solo en la notebook, que es donde viven) y abre el juego
# directo adentro del mundo. Lo llaman "Jugar Vegeta.bat" y "Jugar Apretundo.bat" del Escritorio de cada maquina.
# Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param([ValidateSet('vegeta', 'apretundo')][string]$Mundo = 'vegeta', [string]$Cuenta = '')
$NOTE = '10.147.20.2'
# La maquina se reconoce por lo que tiene, no por el usuario: en la note USERNAME es "Franco Salomone" (2026-11-29).
$enNote = Test-Path 'C:\Users\frans\MinecraftServer'
Start-Transcript -Path (Join-Path $env:TEMP "jugar-$Mundo.log") -Force | Out-Null
# En la PC juega Agus con deadshot1234 (Fran, 2026-11-29); para otro, -Cuenta o Minecraft.exe (elige quien juega).
$cuenta = if ($Cuenta) { $Cuenta } elseif ($enNote) { 'fran' } else { 'deadshot1234' }
$ip = if ($enNote) { '127.0.0.1' } else { $NOTE }
if ($Mundo -eq 'vegeta') { $inst = 'Nuevo 1.21.4'; $puerto = 25566; $bat = 'C:\Users\frans\MinecraftServer\agus-1.21.4\start.bat' }
else { $inst = 'Tienda 1.21.1'; $puerto = 25568; $bat = 'C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\tienda\iniciar-server-tienda.bat' }
function Escucha($p = $puerto) { $c = New-Object Net.Sockets.TcpClient; try { $c.Connect($ip, $p); $true } catch { $false } finally { $c.Close() } }
function Aviso($t) { Add-Type -AssemblyName PresentationFramework; [Windows.MessageBox]::Show($t, "Jugar $Mundo") | Out-Null }
# Todo oculto (Fran, 2026-11-29): la tienda (pack, puerto 8765) y los servers corren sin ventana. Un server oculto se
# apaga con herramientas/escribir-en-consola.ps1 -Proceso <pid del java> (le escribe 'stop'), o cerrando su java.
if ($enNote -and $Mundo -eq 'apretundo' -and -not (Escucha 8765)) {
    Start-Process -FilePath python -ArgumentList "`"$(Join-Path (Split-Path $bat) 'tienda.py')`"" -WorkingDirectory (Split-Path $bat) -WindowStyle Hidden
    $h = (Get-Date).AddSeconds(40); while (-not (Escucha 8765) -and (Get-Date) -lt $h) { Start-Sleep 2 }   # si no, el .bat del server prende otra
}
if (-not (Escucha)) {
    if ($enNote) { Start-Process -FilePath $bat -WorkingDirectory (Split-Path $bat) -WindowStyle Hidden }
    $hasta = (Get-Date).AddMinutes(8)
    while (-not (Escucha) -and (Get-Date) -lt $hasta) { Start-Sleep 5 }
    if (-not (Escucha)) {
        if ($enNote) { Aviso "El server de $Mundo no prendio en 8 minutos." }
        else { Aviso "El server de $Mundo esta en la notebook y esta apagado: en la notebook, doble clic en 'Jugar $Mundo', y despues aca de nuevo." }
        exit 1
    }
}
$prism = @("$env:LOCALAPPDATA\Programs\PrismLauncher\prismlauncher.exe", "$env:ProgramFiles\PrismLauncher\prismlauncher.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
Get-Process prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 1
Start-Process -FilePath $prism -ArgumentList "--launch `"$inst`" --server ${ip}:$puerto --profile `"$cuenta`""
