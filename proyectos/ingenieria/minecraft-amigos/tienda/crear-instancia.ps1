# Crea (o pone al dia) la instancia de un MUNDO en el Prism de esta maquina (L1-01, L1-04, L1-26, L1-50). Desde el
# 2026-12-05 la hace Minecraft.exe (--preparar <mundo>): la instancia, la memoria y el comando previo de Prism, que es
# una linea que llama al mismo programa (--previo) para dejar el juego al dia al abrir Prism directo. Este script ya no
# arma esa linea: el exe es su unico dueno (docs/20-plan-hasta-terminar.md, incremento 1).
# Uso: .\crear-instancia.ps1 -Mundo apretundo                  (el id del mundo en la Casa)
#      .\crear-instancia.ps1 -Mundo apretundo -Exe C:\Games\_scripts\Minecraft.exe
#      .\crear-instancia.ps1 -Version 1.21.4                   (la tienda 1.21.4, Fabric, con otra Casa en :8766: sigue como era)
# Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param(
    [string]$Mundo = "",
    [string]$Exe = "",
    [string]$Prism = (Join-Path $env:APPDATA "PrismLauncher"),
    [string]$Notebook = "10.147.20.2",
    [ValidateSet("1.21.1", "1.21.4")][string]$Version = "1.21.1",
    [string]$NeoForge = "21.1.267",
    [string]$FabricLoader = "0.20.1",   # el de la tienda 1.21.4 (perfil.py); el mundo con Agus sigue en 0.19.3
    [int]$MemoriaMB = 0
)
# no en param(): $PSScriptRoot vale vacio ahi con -File (PS 5.1). El exe que corre la gente es el del acceso del escritorio
# (la linea del comando previo lleva la ruta de ESE exe); el de lanzador\ es el que se compila y se publica.
if (-not $Exe) {
    $lnk = Join-Path $env:USERPROFILE "Desktop\Juegos\Minecraft\Minecraft.lnk"
    $Exe = if (Test-Path -LiteralPath $lnk) { (New-Object -ComObject WScript.Shell).CreateShortcut($lnk).TargetPath } else { Join-Path $PSScriptRoot "lanzador\Minecraft.exe" }
}
if ($Version -eq "1.21.1") {
    if (-not $Mundo) { "falta -Mundo: el id del mundo en la Casa (apretundo, conejito...)"; exit 1 }
    if (-not (Test-Path -LiteralPath $Exe)) { "no encuentro Minecraft.exe en $Exe (-Exe <ruta>)"; exit 1 }
    $prismPropio = Join-Path $env:APPDATA "PrismLauncher"
    if ((Test-Path -LiteralPath $Prism) -and ((Resolve-Path -LiteralPath $Prism).Path -ne $prismPropio)) { "el programa trabaja sobre $prismPropio, no sobre $Prism"; exit 1 }
    $dir = Split-Path -Parent (Resolve-Path -LiteralPath $Exe).Path
    $salida = Join-Path $dir "preparar.txt"
    Remove-Item -LiteralPath $salida -ErrorAction SilentlyContinue
    Start-Process -FilePath $Exe -ArgumentList @('--preparar', $Mundo) -Wait -WindowStyle Hidden
    $r = if (Test-Path -LiteralPath $salida) { (Get-Content -LiteralPath $salida -Raw).Trim() } else { "el programa no dejo preparar.txt" }
    if ($r -notmatch ' \| OK$') { "no se pudo preparar la instancia de '$Mundo': $r"; exit 1 }
    # primera puesta al dia ya (la instancia es la que dice la Casa), para que el primer arranque no espere la bajada
    $casa = if (Test-Path 'C:\Users\frans\MinecraftServer') { '127.0.0.1' } else { $Notebook }
    try {
        $m = ((New-Object Net.WebClient).DownloadString("http://${casa}:8765/api/mundos") | ConvertFrom-Json).mundos | Where-Object { $_.id -eq $Mundo } | Select-Object -First 1
        $nombre = if ($m.instancia) { $m.instancia } else { $m.nombre }
        $mc = Join-Path $Prism "instances\$nombre\.minecraft"
        Start-Process -FilePath $Exe -ArgumentList @('--al-dia', $Mundo, ('"' + $mc + '"')) -Wait -WindowStyle Hidden
        $aldia = (Get-Content -LiteralPath (Join-Path $dir "al-dia.txt") -ErrorAction SilentlyContinue) -join ' '
        "instancia de '$Mundo': $mc | al dia: $aldia"
    } catch { "instancia preparada ($r), pero no pude leer la Casa para la primera puesta al dia: $($_.Exception.Message)" }
    exit 0
}

# ---- la tienda 1.21.4 (Fabric): otra Casa (:8766) que el programa no maneja; sigue como era (comando previo con sincronizar.ps1)
$PuertoWeb = 8766
$PuertoServer = 25569
$Nombre = "Tienda $Version"
$Pack = "http://${Notebook}:${PuertoWeb}/pack/lista.json"
if ($MemoriaMB -le 0) {
    $ramGB = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
    $MemoriaMB = if ($ramGB -ge 15) { 8192 } elseif ($ramGB -ge 11) { 6144 } else { 4096 }
}
$inst = Join-Path $Prism "instances\$Nombre"
New-Item -ItemType Directory -Force (Join-Path $inst ".minecraft\mods") | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "sincronizar.ps1") -Destination (Join-Path $inst "sincronizar.ps1") -Force
# Prism lee instance.cfg con el INI de Qt: unas comillas crudas en el valor son comillas de INI, se las come y borra el
# espacio que sigue ("...sincronizar.ps1-Pack": PowerShell contesta que el archivo no tiene extension .ps1). Medido el
# 2026-11-29 con Prism 9.4. Por eso las comillas del comando van escapadas (\"), que es como Prism mismo las guarda.
$previo = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INST_DIR/sincronizar.ps1" -Pack ' + $Pack + ' -Mods "$INST_MC_DIR/mods"'
$previoIni = $previo.Replace('\', '\\').Replace('"', '\"')
$cfg = @"
[General]
ConfigVersion=1.2
InstanceType=OneSix
iconKey=default
name=$Nombre
OverrideMemory=true
MinMemAlloc=2048
MaxMemAlloc=$MemoriaMB
OverrideCommands=true
PreLaunchCommand=$previoIni
JoinServerOnLaunch=true
JoinServerOnLaunchAddress=${Notebook}:${PuertoServer}
"@
[IO.File]::WriteAllText((Join-Path $inst "instance.cfg"), $cfg.Replace("`r`n", "`n"), (New-Object Text.UTF8Encoding $false))
$mmc = '{"components":[{"important":true,"uid":"net.minecraft","version":"1.21.4"},{"uid":"net.fabricmc.intermediary","version":"1.21.4"},{"uid":"net.fabricmc.fabric-loader","version":"' + $FabricLoader + '"}],"formatVersion":1}'
[IO.File]::WriteAllText((Join-Path $inst "mmc-pack.json"), $mmc, (New-Object Text.UTF8Encoding $false))
# primera sincronizacion ya, para que el primer arranque no espere la bajada
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $inst "sincronizar.ps1") -Pack $Pack -Mods (Join-Path $inst ".minecraft\mods")
"instancia: $inst (memoria $MemoriaMB MB, entra a ${Notebook}:${PuertoServer})"
