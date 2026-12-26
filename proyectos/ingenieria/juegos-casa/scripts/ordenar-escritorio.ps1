# Ordena lo SUELTO del Escritorio (el propio y el publico, donde los instaladores tiran sus accesos), por reglas, con
# planilla y deshacer (2026-12-26). Nada se borra: lo que sobra va a la cuarentena. Las carpetas no se tocan nunca.
#
# Que decide, en este orden, para cada archivo suelto:
#   1. la regla de Fran que calce (_PLANO\reglas-escritorio.csv: patron;destino;motivo; destino 'queda' = no se toca);
#   2. un acceso que no abre nada              -> cuarentena\Accesos rotos
#   3. un acceso que ya esta en Juegos o en Herramientas (mismo destino y argumentos) -> cuarentena\Accesos repetidos
#   4. un acceso a un juego que el indice no tiene -> se queda y se AVISA: el juego se suma al catalogo, no a mano
#   5. cualquier otro acceso                   -> Herramientas
#   6. un archivo de mas de 7 dias             -> 00 - Personal\Del Escritorio (los de esta semana se quedan)
#
# -Seco: escribe el plan y no mueve. Lo del Escritorio publico pide administrador: sin el, lo dice y sigue.
param(
    [string[]]$Escritorios = @((Join-Path $env:USERPROFILE 'Desktop'), (Join-Path $env:PUBLIC 'Desktop')),
    [string]$Casa = (Join-Path $env:USERPROFILE 'Desktop'),
    [string]$Cuarentena = (Join-Path $Casa '_CUARENTENA - candidatos a borrar'),
    [string]$Plano = (Join-Path $Casa '_PLANO'),
    [int]$Dias = 7,
    [switch]$Seco
)
$aca = $PSScriptRoot
$ws = New-Object -ComObject WScript.Shell
$herr = Join-Path $Casa 'Herramientas'; $juegos = Join-Path $Casa 'Juegos'
$JUEGO = '(?i)^(steam://|com\.epicgames|[A-Z]:\\Games\\(?!_)|.*\\steamapps\\common\\|.*\\EA Games\\)'
function Leer-Acceso($f) {
    if ($f.Extension -eq '.url') { $u = ([regex]::Match((Get-Content -LiteralPath $f.FullName -Raw), 'URL=(.+)')).Groups[1].Value.Trim(); return @{ destino = $u; args = ''; clave = $u.ToLower(); vivo = $true } }
    $l = $ws.CreateShortcut($f.FullName); $t = "$($l.TargetPath)"
    # sin destino legible (apps de la tienda de Windows): no se sabe si esta roto, no se juzga
    return @{ destino = $t; args = "$($l.Arguments)"; clave = ("$t|$($l.Arguments)").ToLower().Trim(); vivo = (-not $t -or (Test-Path -LiteralPath $t)) }
}
# lo que ya tiene su lugar: las puertas de Juegos (menos Friv, De a dos y Por tipo, que repiten) y Herramientas
$hay = @{}
$puertas = @(Get-ChildItem -LiteralPath $juegos -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch '^(06|08|09) - ' -and $_.Name -notmatch '^Juegos ' })
foreach ($d in @($puertas | ForEach-Object { $_.FullName }) + $herr) {
    # (con -LiteralPath, PowerShell 5.1 ignora -Include y devuelve todo: se filtra por extension)
    foreach ($f in @(Get-ChildItem -LiteralPath $d -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -in '.lnk', '.url' })) { $k = (Leer-Acceso $f).clave; if ($k -and $k -ne '|') { $hay[$k] = $f.FullName } }
}
$reglas = @(); $rf = Join-Path $Plano 'reglas-escritorio.csv'
if (Test-Path -LiteralPath $rf) { $reglas = @(Import-Csv -LiteralPath $rf -Delimiter ';' -Encoding UTF8 | Where-Object { $_.patron -and $_.patron -notmatch '^\s*#' }) }
$plan = @(); $avisos = @()
foreach ($e in $Escritorios) {
    foreach ($f in Get-ChildItem -LiteralPath $e -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -ne 'desktop.ini' }) {
        $a = $null; if ($f.Extension -in '.lnk', '.url') { $a = Leer-Acceso $f }
        $r = $reglas | Where-Object { $f.Name -match $_.patron } | Select-Object -First 1
        $destino = $null; $motivo = ''
        if ($r) {
            if ($r.destino -eq 'queda' -and -not ($a -and -not $a.vivo)) { continue }
            if ($r.destino -ne 'queda') { $destino = $r.destino.Replace('{casa}', $Casa).Replace('{cuarentena}', $Cuarentena); $motivo = $r.motivo }
        }
        if (-not $destino -and $a) {
            if (-not $a.vivo) { $destino = Join-Path $Cuarentena 'Accesos rotos'; $motivo = "no abre nada: falta $($a.destino)" }
            elseif ($hay.ContainsKey($a.clave)) { $destino = Join-Path $Cuarentena 'Accesos repetidos'; $motivo = "ya esta en $($hay[$a.clave].Substring($Casa.Length + 1))" }
            elseif ($a.destino -match $JUEGO) { $avisos += "JUEGO SIN LUGAR: $($f.Name) -> pedile a Claude que lo sume a la carpeta Juegos"; continue }
            else { $destino = $herr; $motivo = 'programa'; if ($a.clave -ne '|') { $hay[$a.clave] = Join-Path $herr $f.Name } }
        }
        elseif (-not $destino) {
            if ($f.LastWriteTime -gt (Get-Date).AddDays(-$Dias)) { $avisos += "se queda por ahora (es de esta semana): $($f.Name)"; continue }
            $destino = Join-Path $Casa '00 - Personal\Del Escritorio'; $motivo = 'archivo suelto'
        }
        $plan += [pscustomobject]@{ origen = $f.FullName; destino = (Join-Path $destino $f.Name); motivo = $motivo }
    }
}
$avisos
if (-not $plan) { 'Escritorio: nada para mover, esta en orden'; exit 0 }
$corrida = Join-Path $Plano ('escritorio-' + (Get-Date -Format 'yyyy-MM-dd_HHmmss'))
New-Item -ItemType Directory -Force -Path $corrida | Out-Null
$csv = Join-Path $corrida 'plan.csv'
$plan | Export-Csv -LiteralPath $csv -Delimiter ';' -NoTypeInformation -Encoding UTF8
& (Join-Path $aca 'mudar-con-planilla.ps1') -Plan $csv -Seco:$Seco
$rc = $LASTEXITCODE
if ($Seco) { Remove-Item -LiteralPath $csv; [IO.Directory]::Delete($corrida) }      # un simulacro no deja carpeta
if ($rc) { 'lo que quedo sin mover es casi seguro del Escritorio publico: pide administrador (Claude lo mueve por SSH)' }
exit $rc
