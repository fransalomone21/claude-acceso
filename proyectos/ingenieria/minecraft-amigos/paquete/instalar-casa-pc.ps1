# La PC de casa tambien puede abrir los mundos compartidos (docs/25; L1-16, L1-58). Lo corre el boton Que esta PC tambien
# abra los mundos, de Minecraft.exe, o a mano. Sin acentos a proposito (PowerShell 5.1 sin BOM).
#   -Casa <host>     la Casa de la note (de ahi salen el codigo y este script); sin nada, 10.147.20.2
#   -Medir           no toca nada: dice si anda (exit 0) o que falta (exit 1)
#   -Desinstalar     saca el arranque y las reglas del firewall; la carpeta con los mundos NO se borra
#   -Destino, -Puerto, -SinSistema: para probarlo en una carpeta de juguete, sin arranque ni firewall
# Arranca al ENCENDER la PC, sin que nadie inicie sesion: en la pantalla puede estar otro usuario (juegos). Corre como quien lo
# instala, sin privilegios de administrador y sin guardar la clave (S4U); por eso en su carpeta solo escriben el y los administradores.
param([string]$Casa = '10.147.20.2', [string]$Destino = 'C:\Games\MinecraftCasa', [int]$Puerto = 8765, [string]$PuertoNote = '8765',
      [int]$RamGB = 6, [switch]$Medir, [switch]$Desinstalar, [switch]$SinSistema)

$ErrorActionPreference = 'Continue'
$python = Join-Path $Destino 'python\pythonw.exe'
$java = Join-Path $env:APPDATA 'PrismLauncher\java\java-runtime-delta\bin\java.exe'
$tarea = 'mc-casa-pc'
$reglas = @(@{ n = 'Minecraft Casa: la Casa'; p = $python; puerto = "$Puerto" }, @{ n = 'Minecraft Casa: los mundos'; p = $java; puerto = '25565-25650' })
$redes = @('LocalSubnet', '10.147.20.0/24')   # la red de casa y ZeroTier, nada mas
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

function Contesta { try { return ((Invoke-RestMethod -TimeoutSec 4 "http://127.0.0.1:$Puerto/api/relevo").casa -eq 'pc') } catch { return $false } }

function Medir-Todo {
    $mal = 0
    if (Test-Path -LiteralPath $java) { Write-Output 'VERDE: esta el Java 21 de Prism' } else { Write-Output 'ROJO: falta el Java 21 de Prism (abri Prism, Ajustes, Java, Descargar)'; $mal++ }
    if (Contesta) { Write-Output "VERDE: la Casa de esta PC contesta en :$Puerto" } else { Write-Output "ROJO: la Casa de esta PC no contesta en :$Puerto (mirar $Destino\casa.log y tienda.log)"; $mal++ }
    if (-not $SinSistema) {
        $ta = Get-ScheduledTask -TaskName $tarea -ErrorAction SilentlyContinue
        # prioridad 4: la de fabrica (7) se la hereda al server y lo traba (2026-12-17)
        if ($ta -and $ta.Settings.Priority -le 4 -and $ta.State -ne 'Disabled') { Write-Output "VERDE: arranca al encender la PC, como $($ta.Principal.UserId)" } else { Write-Output 'ROJO: no arranca al encender la PC'; $mal++ }
        foreach ($r in $reglas) {
            $x = Get-NetFirewallRule -DisplayName $r.n -ErrorAction SilentlyContinue | Where-Object { $_.Enabled -eq 'True' -and $_.Action -eq 'Allow' }
            if ($x) { Write-Output "VERDE: firewall, $($r.n)" } else { Write-Output "ROJO: el firewall no deja entrar: $($r.n)"; $mal++ }
        }
    }
    $script:mal = $mal
}

if ($Medir) { Medir-Todo; exit [int]($mal -gt 0) }

if ($Desinstalar) {
    if (Get-ScheduledTask -TaskName $tarea -ErrorAction SilentlyContinue) { Stop-ScheduledTask -TaskName $tarea; Unregister-ScheduledTask -TaskName $tarea -Confirm:$false; Write-Output 'sacado el arranque' }
    foreach ($r in $reglas) { Get-NetFirewallRule -DisplayName $r.n -ErrorAction SilentlyContinue | Remove-NetFirewallRule }
    Get-Process python, pythonw -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$Destino\*" } | Stop-Process -Force
    Write-Output "la Casa de esta PC quedo apagada. Los mundos siguen en $Destino\datos"
    exit 0
}

[Net.ServicePointManager]::SecurityProtocol = 'Tls12'
if (-not $SinSistema -and -not $admin) { Write-Output 'ROJO: hace falta permiso de administrador (el arranque y el firewall). No toque nada'; exit 1 }
New-Item -ItemType Directory -Force $Destino, "$Destino\datos" | Out-Null
if (-not $SinSistema) {   # C:\Games lo puede escribir cualquiera de la PC; lo que corre solo, no
    icacls $Destino /inheritance:r /grant '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' "$([Security.Principal.WindowsIdentity]::GetCurrent().Name):(OI)(CI)F" '*S-1-5-32-545:(OI)(CI)RX' | Out-Null
}

# 1. Python embebido, oficial, con la huella fija (python.org, 3.11.9: la misma version que la note)
if (-not (Test-Path -LiteralPath $python)) {
    $zip = Join-Path $Destino 'python.zip'
    Invoke-WebRequest -UseBasicParsing 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip' -OutFile $zip
    if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne '009D6BF7E3B2DDCA3D784FA09F90FE54336D5B60F0E0F305C37F400BF83CFD3B') { Write-Output 'ROJO: Python llego distinto del oficial: no sigo'; exit 1 }
    Expand-Archive -LiteralPath $zip -DestinationPath "$Destino\python" -Force
    Remove-Item -LiteralPath $zip
    Remove-Item -LiteralPath "$Destino\python\python311._pth"   # con ese archivo no importa los .py de al lado
    Write-Output 'Python puesto'
}

# 2. quien es esta Casa. Si ya estaba, no se pisa
$cfg = "$Destino\datos\casa.json"
if (-not (Test-Path -LiteralPath $cfg)) {
    $texto = '{"casa": "pc", "nombre": "la PC", "orden": 1, "publica": false, "ram_max_gb": ' + $RamGB + ', "hosts": ["10.147.20.3"],' + "`r`n" +
             ' "vecinas": [{"casa": "note", "nombre": "la notebook", "orden": 0, "publica": true, "hosts": ["' + $Casa + $(if ($PuertoNote -ne '8765') { ":$PuertoNote" }) + '"]}]}'
    [IO.File]::WriteAllText($cfg, $texto, (New-Object Text.UTF8Encoding $false))
}

# 3. el lanzador (el codigo lo trae el, igual al de la note, y lo sigue igualando)
Invoke-WebRequest -UseBasicParsing "http://${Casa}:$PuertoNote/casa/casa_pc.pyw" -OutFile "$Destino\casa_pc.pyw"
if (-not (Test-Path -LiteralPath "$Destino\casa_pc.pyw")) { Write-Output 'ROJO: no pude traer el lanzador de la note'; exit 1 }

if (-not $SinSistema) {
    # 4. el firewall, antes de prender nada: solo estos dos programas, sus puertos, y desde la red de casa y ZeroTier
    foreach ($r in $reglas) {
        Get-NetFirewallRule -DisplayName $r.n -ErrorAction SilentlyContinue | Remove-NetFirewallRule
        New-NetFirewallRule -DisplayName $r.n -Direction Inbound -Action Allow -Protocol TCP -LocalPort $r.puerto -Program $r.p -RemoteAddress $redes -Profile Any | Out-Null
    }
    # 5. al encender, sin ventana y sin que nadie inicie sesion
    $viejo = Join-Path ([Environment]::GetFolderPath('Startup')) 'Minecraft Casa (server).lnk'   # como arrancaba la primera version
    if (Test-Path -LiteralPath $viejo) { Remove-Item -LiteralPath $viejo }
    $accion = New-ScheduledTaskAction -Execute $python -Argument "`"$Destino\casa_pc.pyw`"" -WorkingDirectory $Destino
    $quien = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType S4U -RunLevel Limited
    $como = New-ScheduledTaskSettingsSet -Priority 4 -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
    Register-ScheduledTask -TaskName $tarea -Action $accion -Principal $quien -Settings $como -Trigger (New-ScheduledTaskTrigger -AtStartup) -Force -Description 'Minecraft Casa: esta PC tambien abre los mundos compartidos. Se saca con instalar-casa-pc.ps1 -Desinstalar' | Out-Null
}

# 6. prenderla
if (-not (Contesta)) {
    if (-not $SinSistema) { Start-ScheduledTask -TaskName $tarea }
    else { $env:CASA_PUERTO = "$Puerto"; $env:CASA_HOST = '127.0.0.1'   # de prueba: sin cuadro del firewall
           Start-Process -FilePath $python -ArgumentList "`"$Destino\casa_pc.pyw`"" -WorkingDirectory $Destino }
    for ($i = 0; $i -lt 60 -and -not (Contesta); $i++) { Start-Sleep 1 }
}
Medir-Todo
exit [int]($mal -gt 0)
