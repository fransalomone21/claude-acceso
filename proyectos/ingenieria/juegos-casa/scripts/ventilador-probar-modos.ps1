# ventilador-probar-modos.ps1 -- que modo del Afterburner mueve de verdad el ventilador de la 3090 (2026-12-14)
#
# Medido 12:04 y 12:18: con la curva propia escrita y [Startup] FanMode=1, el ventilador sigue en 78 % a 61 C
# (la curva pide 100 %). Hipotesis: FanMode=1 es el automatico de FABRICA, no la curva. Esto lo decide midiendo
# (con admin: Fran acepta la ventana) y deja la mejor configuracion que ande:
#   A) [Startup] fijo 60 %  -> si va a ~60, el Afterburner LLEGA al ventilador (sin esto, B y C no prueban nada)
#   B) [Startup] automatico -> ~100 = la curva anda (queda asi); ~78 = es el automatico de fabrica
#   C) si B da fabrica: perfiles 2D/3D. Con un juego 3D el Afterburner pone el perfil 2 (100 % fijo) y en el
#      escritorio el perfil 3 (automatico). Se mide con el GTA abierto: tiene que dar ~100.
#   Si A no mueve nada: el Afterburner no puede con este ventilador; vuelve a [Startup] automatico y lo dice.
# Informe: C:\Games\_respaldos\afterburner-2026-12-14\informe.txt (los originales estan respaldados ahi).

$ErrorActionPreference = 'Continue'
$abdir = 'C:\Program Files (x86)\MSI Afterburner'
$cfg   = Join-Path $abdir 'Profiles\MSIAfterburner.cfg'
$inf   = 'C:\Games\_respaldos\afterburner-2026-12-14\informe.txt'
$enc   = [Text.Encoding]::GetEncoding(1252)
$perfil = (Get-ChildItem -LiteralPath (Join-Path $abdir 'Profiles') -Filter 'VEN_10DE&DEV_2204*.cfg' | Select-Object -First 1).FullName
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l }

$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $adm) { Log 'sin admin: no se probo nada'; exit 2 }

function Parar-AB {
    Get-Process MSIAfterburner -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.Id -Force }
    for ($i = 0; $i -lt 20 -and (Get-Process MSIAfterburner -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 500 }
}
function Arrancar-AB { Start-ScheduledTask -TaskName 'MSIAfterburner'; Start-Sleep 14 }
function Ventilador { [int]((& nvidia-smi --query-gpu=fan.speed --format=csv,noheader,nounits).Trim()) }
function Temp { [int]((& nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader,nounits).Trim()) }

# pone campos dentro de una seccion de un .cfg del Afterburner (crea la seccion si falta)
function Poner($archivo, $seccion, [hashtable]$campos) {
    $l = [Collections.Generic.List[string]]($enc.GetString([IO.File]::ReadAllBytes($archivo)) -split "`r`n")
    $ini = $l.IndexOf("[$seccion]")
    if ($ini -lt 0) {
        while ($l.Count -gt 0 -and $l[$l.Count - 1] -eq '') { $l.RemoveAt($l.Count - 1) }
        $l.Add("[$seccion]"); $l.Add('Format=2'); $ini = $l.Count - 2
    }
    $fin = $l.Count
    for ($k = $ini + 1; $k -lt $l.Count; $k++) { if ($l[$k] -match '^\[') { $fin = $k; break } }
    foreach ($c in $campos.Keys) {
        $hecho = $false
        for ($k = $ini + 1; $k -lt $fin; $k++) { if ($l[$k] -like "$c=*") { $l[$k] = "$c=$($campos[$c])"; $hecho = $true; break } }
        if (-not $hecho) { $l.Insert($fin, "$c=$($campos[$c])"); $fin++ }
    }
    [IO.File]::WriteAllBytes($archivo, $enc.GetBytes(($l -join "`r`n")))
}
function Leer($archivo, $seccion) {
    $l = $enc.GetString([IO.File]::ReadAllBytes($archivo)) -split "`r`n"; $ini = [Array]::IndexOf($l, "[$seccion]")
    if ($ini -lt 0) { return '(sin seccion)' }
    $out = @(); for ($k = $ini + 1; $k -lt $l.Count; $k++) { if ($l[$k] -match '^\[') { break }; if ($l[$k] -match '^(FanMode|FanSpeed|Profile2D|Profile3D)=') { $out += $l[$k] } }
    $out -join ' '
}

Log '=== PROBAR MODOS DEL VENTILADOR'
Log ("antes: ventilador {0} %, {1} C; GTA abierto: {2}" -f (Ventilador), (Temp), [bool](Get-Process larp -ErrorAction SilentlyContinue))

Parar-AB; Poner $perfil 'Startup' @{ FanMode = '0'; FanSpeed = '60' }; Arrancar-AB
$fA = Ventilador; Log "A) [Startup] fijo 60: ventilador $fA % ($(Leer $perfil 'Startup'))"
if ([Math]::Abs($fA - 60) -gt 5) {
    Parar-AB; Poner $perfil 'Startup' @{ FanMode = '1'; FanSpeed = '30' }; Arrancar-AB
    Log "NO: el Afterburner no mueve este ventilador (pedi 60, quedo $fA). Vuelto a [Startup] automatico; ventilador $(Ventilador) %."
    exit 3
}
Log 'SI: el Afterburner llega al ventilador'

Parar-AB; Poner $perfil 'Startup' @{ FanMode = '1'; FanSpeed = '30' }; Arrancar-AB
$fB = Ventilador; $tB = Temp; Log "B) [Startup] automatico: ventilador $fB % a $tB C (la curva pide 100 desde 52 C)"
if ($fB -ge 95) { Log 'SI: el automatico ES la curva propia. Queda asi.'; Log '=== FIN'; exit 0 }
Log "el automatico es el de fabrica ($fB %): paso a perfiles automaticos 2D/3D"

Parar-AB
Poner $perfil 'Profile2' @{ FanMode = '0'; FanSpeed = '100' }
Poner $perfil 'Profile3' @{ FanMode = '1'; FanSpeed = '30' }
Poner $cfg 'Settings' @{ Profile2D = '3'; Profile3D = '2' }
Log ("perfil: Profile2 = {0} | Profile3 = {1} | cfg: {2}" -f (Leer $perfil 'Profile2'), (Leer $perfil 'Profile3'), (Leer $cfg 'Settings'))
Arrancar-AB; Start-Sleep 10
$fC = Ventilador; Log ("C) con el GTA abierto ({0}): ventilador {1} % a {2} C" -f [bool](Get-Process larp -ErrorAction SilentlyContinue), $fC, (Temp))
if ($fC -ge 95) { Log 'SI: con juego 3D el Afterburner pone 100 % solo' } else { Log "NO: el cambio 2D/3D no se vio ($fC %). Queda el automatico de fabrica." }
Log '=== FIN'
