# Arma en la note el kit de una maquina invitada (la notebook de Agus, 2026-12-05; L0-16): el instalador (INSTALAR.bat,
# instalar-casa.ps1, invitado-red.ps1 y red-zerotier.txt), el Minecraft.exe publicado, casa-red.txt (lo que la Casa
# publica en red_casa), el Java 21 de Prism y la instancia de Vegeta sin lo de cada uno (mundos de un jugador, mapas,
# capturas, logs, caches). Deja MinecraftServer\kit-casa\bajar\Minecraft-casa.zip; con -Servir lo sirve en la red de
# casa (puerto 8790) para bajarlo con el navegador. Lleva el id de ZeroTier (R-02): no se sube a ningun lado.
#   powershell -ExecutionPolicy Bypass -File paquete\armar-kit-casa.ps1 [-Servir]
param([switch]$Servir)
$ErrorActionPreference = 'Continue'
$base = 'C:\Users\frans\MinecraftServer\kit-casa'
$kit = Join-Path $base 'Minecraft-casa'
$bajar = Join-Path $base 'bajar'
$pd = Join-Path $env:APPDATA 'PrismLauncher'
$veg = Join-Path $pd 'instances\Nuevo 1.21.4'
$paq = $PSScriptRoot
$exe = 'C:\Users\frans\MinecraftServer\lanzador\Minecraft.exe'

$prog = Invoke-RestMethod 'http://127.0.0.1:8765/api/programa' -TimeoutSec 10
if ((Get-FileHash -LiteralPath $exe -Algorithm SHA1).Hash -ne $prog.sha1) {
    Write-Output "ROJO: el Minecraft.exe de la note no es el publicado ($($prog.sha1)): abrilo una vez y volve."; exit 1
}
if (-not (Test-Path -LiteralPath (Join-Path $paq 'red-zerotier.txt'))) {
    Write-Output 'ROJO: falta paquete\red-zerotier.txt (el id de la red de ZeroTier, fuera del repo).'; exit 1
}

# Prism 9.4 (la version de la note y la PC) adentro del kit: winget instala la ultima, que es otra
$prism = Join-Path $base 'prism\PrismLauncher-9.4.zip'
if (-not (Test-Path -LiteralPath $prism)) {
    New-Item -ItemType Directory -Force -Path (Split-Path $prism) | Out-Null
    & curl.exe -4 -s -L --fail -o $prism 'https://github.com/PrismLauncher/PrismLauncher/releases/download/9.4/PrismLauncher-Windows-MinGW-w64-9.4.zip'
}
if (-not (Test-Path -LiteralPath $prism) -or (Get-Item -LiteralPath $prism).Length -ne 40284279) { Write-Output 'ROJO: no baje entero Prism 9.4 de GitHub'; exit 1 }

if (Test-Path -LiteralPath $kit) { Remove-Item -LiteralPath $kit -Recurse -Force }
New-Item -ItemType Directory -Force -Path $kit, $bajar | Out-Null
$fuera = 'saves', 'screenshots', 'logs', 'crash-reports', 'xaero', 'XaeroWaypoints_BACKUP240807', '.fabric', 'frozenlib',
    'mods_fuera_de_pack', 'debug', 'downloads', '.cache' | ForEach-Object { Join-Path $veg ".minecraft\$_" }
robocopy $veg (Join-Path $kit 'instancias\Nuevo 1.21.4') /E /XD $fuera /XF command_history.txt usercache.json servers.dat_old /NFL /NDL /NJH /NJS /NP | Out-Null
robocopy (Join-Path $pd 'java\java-runtime-delta') (Join-Path $kit 'java\java-runtime-delta') /E /NFL /NDL /NJH /NJS /NP | Out-Null
Copy-Item -LiteralPath $exe, (Join-Path $paq 'instalar-casa.ps1'), (Join-Path $paq 'INSTALAR.bat'), (Join-Path $paq 'invitado-red.ps1'),
    (Join-Path $paq 'red-zerotier.txt'), $prism -Destination $kit
[IO.File]::WriteAllLines((Join-Path $kit 'casa-red.txt'), [string[]]$prog.red_casa)

$m = @(Get-ChildItem -LiteralPath (Join-Path $veg '.minecraft\mods') -Filter *.jar).Count
$n = @(Get-ChildItem -LiteralPath (Join-Path $kit 'instancias\Nuevo 1.21.4\.minecraft\mods') -Filter *.jar).Count
if ($n -ne $m) { Write-Output "ROJO: Vegeta lleva $n de $m mods"; exit 1 }

$zip = Join-Path $bajar 'Minecraft-casa.zip'
if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }
& python -I -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', sys.argv[2], sys.argv[3])" (Join-Path $bajar 'Minecraft-casa') $base 'Minecraft-casa'
if (-not (Test-Path -LiteralPath $zip)) { Write-Output 'ROJO: no se armo el zip'; exit 1 }
Write-Output ('Kit: Vegeta {0} de {1} mods, zip {2:N0} MB en {3}' -f $n, $m, ((Get-Item -LiteralPath $zip).Length / 1MB), $zip)

if ($Servir) {
    if (-not (Get-NetTCPConnection -LocalPort 8790 -State Listen -ErrorAction SilentlyContinue)) {
        Start-Process -FilePath (Get-Command python).Source -ArgumentList @('-m', 'http.server', '8790', '--bind', '0.0.0.0', '--directory', $bajar) -WindowStyle Hidden
        Start-Sleep 2
    }
    foreach ($ip in $prog.red_casa) { Write-Output "Para bajarlo en la red de casa: http://${ip}:8790/Minecraft-casa.zip" }
}
exit 0
