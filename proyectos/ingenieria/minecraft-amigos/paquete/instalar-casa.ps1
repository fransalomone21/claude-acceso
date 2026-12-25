# Minecraft de la casa en una maquina invitada (la notebook de Agus, 2026-12-05; L0-16, L1-04): Prism, el Java 21 de
# Prism, el mundo Vegeta (la instancia copiada de la note: es congelado y el exe no le pone mods), Minecraft.exe con
# las IP de la Casa al lado (casa-red.txt) y la red de ZeroTier (invitado-red.ps1: Fran autoriza el dispositivo).
# Apretundo y los demas mundos vivos los arma el exe al apretar JUGAR. El kit lo arma la note con armar-kit-casa.ps1.
#   doble clic en INSTALAR.bat        todo
#   instalar-casa.ps1 -SinRed         sin ZeroTier (solo se juega en la red de casa)
# Lo que no hace, a proposito: las cuentas sin conexion de Prism (R-01: las crea Fran o cada uno).
param([switch]$SinRed)
$ErrorActionPreference = 'Continue'
$aqui = $PSScriptRoot
$pd = Join-Path $env:APPDATA 'PrismLauncher'

# pone Clave=Valor en un .cfg de Prism (lo crea si falta) sin tocar las otras lineas
function Set-Claves([string]$ruta, [hashtable]$claves) {
    $ls = New-Object System.Collections.Generic.List[string]
    if (Test-Path -LiteralPath $ruta) { foreach ($l in [IO.File]::ReadAllLines($ruta)) { $ls.Add($l) } }
    if (-not $ls.Contains('[General]')) { $ls.Insert(0, '[General]') }
    foreach ($k in $claves.Keys) {
        $linea = $k + '=' + $claves[$k]
        $i = -1
        for ($n = 0; $n -lt $ls.Count; $n++) { if ($ls[$n].StartsWith($k + '=')) { $i = $n; break } }
        if ($i -ge 0) { $ls[$i] = $linea } else { $ls.Insert($ls.IndexOf('[General]') + 1, $linea) }
    }
    [IO.File]::WriteAllLines($ruta, $ls, (New-Object Text.UTF8Encoding($false)))
}

function Find-Prism {
    @((Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher\prismlauncher.exe'), 'C:\Program Files\PrismLauncher\prismlauncher.exe') |
        Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
}

if (Get-Process -Name prismlauncher -ErrorAction SilentlyContinue) {
    Write-Output 'Cerra Prism Launcher y volve a correr esto: Prism pisa la configuracion al cerrarse.'; exit 1
}

# 1. Prism Launcher: el 9.4 que viene en el kit (el zip oficial, sin permisos de administrador); winget solo si falta
$zipPrism = Join-Path $aqui 'PrismLauncher-9.4.zip'
if (-not (Find-Prism) -and (Test-Path -LiteralPath $zipPrism)) {
    Write-Output 'Instalando Prism Launcher 9.4...'
    $dp = Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher'
    Expand-Archive -LiteralPath $zipPrism -DestinationPath $dp -Force
    $lp = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Prism Launcher.lnk'))
    $lp.TargetPath = Join-Path $dp 'prismlauncher.exe'; $lp.WorkingDirectory = $dp; $lp.Save()
}
if (-not (Find-Prism)) {
    Write-Output 'Instalando Prism Launcher...'
    winget install --id PrismLauncher.PrismLauncher -e --silent --accept-package-agreements --accept-source-agreements
    if (-not (Find-Prism)) { Write-Output 'Prism no quedo instalado: bajalo de prismlauncher.org, instalalo y volve a correr esto.'; exit 1 }
}
Write-Output ('Prism: ' + (Find-Prism))

# 2. el Java 21 de Prism (el que busca Minecraft.exe y usa Vegeta)
$java = Join-Path $pd 'java\java-runtime-delta\bin\javaw.exe'
if (-not (Test-Path -LiteralPath $java)) {
    robocopy (Join-Path $aqui 'java\java-runtime-delta') (Join-Path $pd 'java\java-runtime-delta') /E /NFL /NDL /NJH /NJS /NP | Out-Null
}
if (-not (Test-Path -LiteralPath $java)) { Write-Output "No pude copiar el Java 21 a $java"; exit 1 }
Write-Output 'Java 21: listo'

# 3. Prism elige y baja solo el Java de cada instancia, como en la note (Apretundo lo crea el exe sin Java propio)
Set-Claves (Join-Path $pd 'prismlauncher.cfg') @{ AutomaticJavaDownload = 'true'; AutomaticJavaSwitch = 'true';
    Language = 'es'; IgnoreJavaWizard = 'true'; UserAskedAboutAutomaticJavaDownload = 'true'; ApplicationTheme = 'system'; IconTheme = 'pe_colored' }

# 4. las instancias del kit (Vegeta). La que ya hubiera con el mismo nombre queda aparte: <nombre>.antes-<fecha>
$inst = Join-Path $pd 'instances'
New-Item -ItemType Directory -Force -Path $inst | Out-Null
$fecha = Get-Date -Format 'yyyyMMdd-HHmmss'
foreach ($d in @(Get-ChildItem -LiteralPath (Join-Path $aqui 'instancias') -Directory -ErrorAction SilentlyContinue)) {
    $dest = Join-Path $inst $d.Name
    if (Test-Path -LiteralPath $dest) {
        Rename-Item -LiteralPath $dest -NewName ($d.Name + '.antes-' + $fecha)
        Write-Output ('La instancia {0} que habia quedo aparte: {0}.antes-{1}' -f $d.Name, $fecha)
    }
    robocopy $d.FullName $dest /E /NFL /NDL /NJH /NJS /NP | Out-Null
    Set-Claves (Join-Path $dest 'instance.cfg') @{ OverrideJavaLocation = 'true'; JavaPath = $java.Replace('\', '/') }
    $n = @(Get-ChildItem -LiteralPath (Join-Path $dest '.minecraft\mods') -Filter *.jar).Count
    Write-Output ('Instancia lista: {0} ({1} mods)' -f $d.Name, $n)
}

# 5. Minecraft.exe con las IP de la Casa al lado, y su acceso en el Escritorio
$prog = Join-Path $env:LOCALAPPDATA 'MinecraftCasa'
New-Item -ItemType Directory -Force -Path $prog | Out-Null
Copy-Item -LiteralPath (Join-Path $aqui 'Minecraft.exe'), (Join-Path $aqui 'casa-red.txt') -Destination $prog -Force
$lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Minecraft Casa.lnk'
$sh = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$sh.TargetPath = Join-Path $prog 'Minecraft.exe'; $sh.WorkingDirectory = $prog; $sh.Save()
Write-Output "Acceso: $lnk"

# 6. la red de la casa (ZeroTier): pide permiso de administrador y espera a que Fran autorice el dispositivo
if (-not $SinRed) {
    Write-Output 'Ahora ZeroTier: Windows pide permiso de administrador (decile que si) y Fran autoriza el dispositivo en my.zerotier.com.'
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $aqui 'invitado-red.ps1')
    if ($LASTEXITCODE -ne 0) { Write-Output 'ZeroTier todavia no llega a la Casa. En la red de casa igual se juega; cuando Fran lo autorice, volve a correr invitado-red.ps1.' }
}

Write-Output @'

LISTO. Lo que falta, una sola vez:
  1. Abri Prism Launcher -> Cuentas -> agregar la cuenta sin conexion (la crea cada uno, o Fran). El nombre: hasta 16 letras,
     sin espacios ni tildes. Dos jugadores no pueden entrar con el mismo nombre.
  2. Cerra Prism.
  3. Doble clic en "Minecraft Casa" del Escritorio, elegi el mundo y JUGAR.
     La primera vez baja Minecraft y los mods (unos minutos, con internet).
'@
exit 0
