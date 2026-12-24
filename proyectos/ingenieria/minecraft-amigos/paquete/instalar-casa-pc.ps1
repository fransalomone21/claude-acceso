# La PC de casa tambien puede abrir los mundos compartidos (docs/25; L1-16, L1-58). Lo corre el boton Que esta PC tambien
# abra los mundos, de Minecraft.exe, o a mano. Sin acentos a proposito (PowerShell 5.1 sin BOM).
#   -Casa <host>     la Casa de la note (de ahi salen el codigo y este script); sin nada, 10.147.20.2
#   -Medir           no toca nada: dice si anda (exit 0) o que falta (exit 1)
#   -Desinstalar     saca el arranque y las reglas del firewall; la carpeta con los mundos NO se borra
#   -Destino, -Puerto, -SinSistema: para probarlo en una carpeta de juguete, sin arranque ni firewall
param([string]$Casa = '10.147.20.2', [string]$Destino = 'C:\Games\MinecraftCasa', [int]$Puerto = 8765, [string]$PuertoNote = '8765',
      [int]$RamGB = 6, [switch]$Medir, [switch]$Desinstalar, [switch]$SinSistema)

$ErrorActionPreference = 'Continue'
$python = Join-Path $Destino 'python\pythonw.exe'
$java = Join-Path $env:APPDATA 'PrismLauncher\java\java-runtime-delta\bin\java.exe'
$acceso = Join-Path ([Environment]::GetFolderPath('Startup')) 'Minecraft Casa (server).lnk'
$reglas = @(@{ n = 'Minecraft Casa: la Casa'; p = $python; puerto = "$Puerto" }, @{ n = 'Minecraft Casa: los mundos'; p = $java; puerto = '25565-25650' })
$redes = @('LocalSubnet', '10.147.20.0/24')   # la red de casa y ZeroTier, nada mas
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

function Contesta { try { return ((Invoke-RestMethod -TimeoutSec 4 "http://127.0.0.1:$Puerto/api/relevo").casa -eq 'pc') } catch { return $false } }

function Medir-Todo {
    $mal = 0
    if (Test-Path -LiteralPath $java) { Write-Output 'VERDE: esta el Java 21 de Prism' } else { Write-Output 'ROJO: falta el Java 21 de Prism (abri Prism, Ajustes, Java, Descargar)'; $mal++ }
    if (Contesta) { Write-Output "VERDE: la Casa de esta PC contesta en :$Puerto" } else { Write-Output "ROJO: la Casa de esta PC no contesta en :$Puerto (mirar $Destino\casa.log y tienda.log)"; $mal++ }
    if (-not $SinSistema) {
        if (Test-Path -LiteralPath $acceso) { Write-Output 'VERDE: arranca al iniciar sesion' } else { Write-Output 'ROJO: no arranca al iniciar sesion'; $mal++ }
        foreach ($r in $reglas) {
            $x = Get-NetFirewallRule -DisplayName $r.n -ErrorAction SilentlyContinue | Where-Object { $_.Enabled -eq 'True' -and $_.Action -eq 'Allow' }
            if ($x) { Write-Output "VERDE: firewall, $($r.n)" } else { Write-Output "ROJO: el firewall no deja entrar: $($r.n)"; $mal++ }
        }
    }
    $script:mal = $mal
}

if ($Medir) { Medir-Todo; exit [int]($mal -gt 0) }

if ($Desinstalar) {
    if (Test-Path -LiteralPath $acceso) { Remove-Item -LiteralPath $acceso; Write-Output 'sacado el arranque' }
    foreach ($r in $reglas) { Get-NetFirewallRule -DisplayName $r.n -ErrorAction SilentlyContinue | Remove-NetFirewallRule }
    Get-Process python, pythonw -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$Destino\*" } | Stop-Process -Force
    Write-Output "la Casa de esta PC quedo apagada. Los mundos siguen en $Destino\datos"
    exit 0
}

[Net.ServicePointManager]::SecurityProtocol = 'Tls12'
New-Item -ItemType Directory -Force $Destino, "$Destino\datos" | Out-Null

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
    # 4. al iniciar sesion, sin ventana
    $s = (New-Object -ComObject WScript.Shell).CreateShortcut($acceso)
    $s.TargetPath = $python; $s.Arguments = "`"$Destino\casa_pc.pyw`""; $s.WorkingDirectory = $Destino; $s.Save()
    # 5. el firewall: solo estos dos programas, sus puertos, y desde la red de casa y ZeroTier
    if ($admin) {
        foreach ($r in $reglas) {
            Get-NetFirewallRule -DisplayName $r.n -ErrorAction SilentlyContinue | Remove-NetFirewallRule
            New-NetFirewallRule -DisplayName $r.n -Direction Inbound -Action Allow -Protocol TCP -LocalPort $r.puerto -Program $r.p -RemoteAddress $redes -Profile Any | Out-Null
        }
    } else { Write-Output 'AVISO: sin permiso de administrador no abro el firewall: los demas no van a poder entrar a esta PC' }
}

# 6. prenderla. Desde una ventana de administrador se lanza por el explorador: el server no tiene por que ser administrador
if (-not (Contesta)) {
    if ($admin -and -not $SinSistema) { Start-Process explorer.exe "`"$acceso`"" }
    else { $env:CASA_PUERTO = "$Puerto"; if ($SinSistema) { $env:CASA_HOST = '127.0.0.1' }   # de prueba: sin cuadro del firewall
           Start-Process -FilePath $python -ArgumentList "`"$Destino\casa_pc.pyw`"" -WorkingDirectory $Destino }
    for ($i = 0; $i -lt 60 -and -not (Contesta); $i++) { Start-Sleep 1 }
}
Medir-Todo
exit [int]($mal -gt 0)
