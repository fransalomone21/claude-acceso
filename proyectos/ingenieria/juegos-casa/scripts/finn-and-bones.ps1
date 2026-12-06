# Abre Finn and Bones (Flashpoint) con la fecha de un evento de 2013, para jugar las mazmorras legendarias,
# sin cambiar el reloj de Windows: RunAsDate (NirSoft, 32 bits) se engancha SOLO al Flash Player del juego.
# Antes de abrir respalda el guardado (cbjs.sol) con MD5. El guardado es el mismo con cualquier fecha.
# Investigacion: docs/finn-and-bones.md
# Uso:  & C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\juegos-casa\scripts\finn-and-bones.ps1 -Evento hielo
#       -Evento hielo  (25/11/2013: legendaria de hielo)   -Evento fuego (29/11/2013: legendaria de fuego)
param([ValidateSet('hielo', 'fuego')][string]$Evento = 'hielo')

$id = 'cd5d8a3f-bfa3-4e19-9b3a-a16f1cd1193f'
$fecha = @{ hielo = '25\11\2013'; fuego = '29\11\2013' }[$Evento]
$rad = 'C:\Games\_herramientas\RunAsDate\x86\RunAsDate.exe'
$sol = Join-Path $env:APPDATA 'Macromedia\Flash Player\#SharedObjects\CZ6TWAEK\i.cartoonnetwork.com\games\adventuretime\finn-and-bones\main.swf\cbjs.sol'
$resp = 'C:\Games\_partidas\Finn and Bones'

if (-not (Test-Path $rad)) { "Falta RunAsDate en $rad"; exit 1 }
if (Get-Process flashplayer_32_sa -ErrorAction SilentlyContinue) { "Hay un Flash Player abierto: cerralo antes (para no pisar el guardado)."; exit 1 }

# 1. respaldo del guardado, con MD5
if (Test-Path -LiteralPath $sol) {
    $dest = Join-Path $resp ((Get-Date -Format 'yyyy-MM-dd HHmm') + ' antes de ' + $Evento)
    New-Item -ItemType Directory -Force $dest | Out-Null
    Copy-Item -LiteralPath $sol -Destination $dest
    $a = (Get-FileHash -Algorithm MD5 -LiteralPath $sol).Hash
    $b = (Get-FileHash -Algorithm MD5 -LiteralPath (Join-Path $dest 'cbjs.sol')).Hash
    if ($a -ne $b) { "El respaldo no coincide con el guardado: no se abre."; exit 1 }
    "respaldo: $dest (MD5 $a)"
}

# 2. el juego por Flashpoint, como siempre
Start-Process -FilePath 'C:\Flashpoint\CLIFp.exe' -ArgumentList @('play', '-i', $id) -WorkingDirectory 'C:\Flashpoint'

# 3. ni bien aparece el Flash Player, RunAsDate le cambia la fecha (antes de que el juego termine de cargar)
$fp = $null
for ($i = 0; $i -lt 300 -and -not $fp; $i++) { Start-Sleep -Milliseconds 100; $fp = Get-Process flashplayer_32_sa -ErrorAction SilentlyContinue | Select-Object -First 1 }
if (-not $fp) { "No aparecio el Flash Player en 30 s."; exit 1 }
& $rad /movetime "$fecha" 12:00:00 "Attach:$($fp.Id)"
"Finn and Bones abierto con fecha $fecha (evento: $Evento). Pantalla completa: Ctrl+F."
