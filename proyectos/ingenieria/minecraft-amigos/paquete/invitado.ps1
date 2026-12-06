# El kit entero del amigo de otra casa (camino b, docs/22-camino-b.md; L0-16): la red, Prism y la instancia «Casa»,
# que trae sola los mods de cada mundo al conectarse (AutoModpack). Va al lado de invitado-red.ps1 y de red-zerotier.txt.
#   powershell -ExecutionPolicy Bypass -File invitado.ps1
# Lo que hace el amigo a mano, una vez: la cuenta sin conexion de Prism (R-01: la resuelve cada uno) y aceptar el aviso
# de AutoModpack la primera vez que entra a un mundo.
$ErrorActionPreference = 'Continue'
$casa = '10.147.20.2'
$prism = Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher\prismlauncher.exe'

# 1. la red de la casa (ZeroTier): pide el sí de Fran en my.zerotier.com
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'invitado-red.ps1')
if ($LASTEXITCODE -ne 0) { Write-Output "Sin la red de la casa no sigue: hace lo que dice arriba y volve a correr esto."; exit 1 }

# 2. Prism Launcher
if (-not (Test-Path -LiteralPath $prism)) {
    Write-Output "Instalando Prism Launcher..."
    winget install --id PrismLauncher.PrismLauncher -e --silent --accept-package-agreements --accept-source-agreements
    if (-not (Test-Path -LiteralPath $prism)) { Write-Output "Prism no quedo instalado: bajalo de prismlauncher.org y volve a correr esto."; exit 1 }
}

# 3. la instancia «Casa» desde la Casa: Minecraft 1.21.1 + NeoForge + AutoModpack + la lista de mundos
$semilla = Join-Path $env:TEMP 'Casa.mrpack'
try { Invoke-WebRequest -UseBasicParsing -Uri "http://${casa}:8765/pack/Casa.mrpack" -OutFile $semilla -TimeoutSec 60 }
catch { Write-Output "No pude bajar la instancia de la Casa ($casa): ¿la note esta prendida? Volve a correr esto."; exit 1 }
Start-Process -FilePath $prism -ArgumentList @('--import', "`"$semilla`"")
Write-Output @"
LISTO. En Prism:
  1. Si pregunta, aceptá importar la instancia «Casa».
  2. Cuentas: agregá tu cuenta sin conexión (nombre sin espacios ni signos; R-01).
  3. Jugar «Casa» -> Multijugador: están los mundos de la casa. La primera vez AutoModpack muestra un aviso: aceptalo,
     baja los mods (unos minutos) y pide reiniciar el juego. Después entrás directo, y se pone al día solo.
"@
exit 0
