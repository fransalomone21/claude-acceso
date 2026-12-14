# Mueve segun un plan (CSV origen;destino;motivo, el que arma planificar-cuarentena.ps1), sin perder nada:
#   - solo RENOMBRA en el mismo disco (nunca copia y borra); si origen y destino estan en discos distintos, no mueve;
#   - nunca pisa: si el destino existe, le agrega " (2)", " (3)"...;
#   - escribe la planilla fila por fila EN EL MOMENTO de cada movimiento (mudanza.csv), y genera deshacer.ps1, que
#     devuelve cada cosa a su lugar sin pisar nada que haya aparecido despues.
# -Seco: dice que haria y no mueve. Sale 0 si movio todo lo pedido, 1 si algo quedo sin mover.
param([Parameter(Mandatory)][string]$Plan, [string]$Carpeta = (Split-Path -Parent $Plan), [switch]$Seco)
$filas = Import-Csv -LiteralPath $Plan -Delimiter ';'
$planilla = Join-Path $Carpeta 'mudanza.csv'
if (-not $Seco -and -not (Test-Path -LiteralPath $planilla)) { '"cuando";"origen";"destino";"motivo"' | Set-Content -LiteralPath $planilla -Encoding utf8 }
$ok = 0; $mal = 0
foreach ($f in $filas) {
    if (-not (Test-Path -LiteralPath $f.origen)) { "  no esta (ya se movio?): $($f.origen)"; $mal++; continue }
    if ((Split-Path -Qualifier $f.origen) -ne (Split-Path -Qualifier $f.destino)) { "  otro disco, no se mueve: $($f.origen)"; $mal++; continue }
    $dest = $f.destino; $n = 2
    while (Test-Path -LiteralPath $dest) { $dest = Join-Path (Split-Path $f.destino) ("{0} ({1}){2}" -f [IO.Path]::GetFileNameWithoutExtension($f.destino), $n, [IO.Path]::GetExtension($f.destino)); $n++ }
    if ($Seco) { "  [seco] $($f.origen) -> $dest"; $ok++; continue }
    New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
    try {
        Move-Item -LiteralPath $f.origen -Destination $dest -ErrorAction Stop
        $linea = '"{0}";"{1}";"{2}";"{3}"' -f (Get-Date -Format s), $f.origen.Replace('"','""'), $dest.Replace('"','""'), $f.motivo.Replace('"','""')
        Add-Content -LiteralPath $planilla -Value $linea -Encoding utf8
        $ok++
    } catch { "  no se pudo mover $($f.origen): $($_.Exception.Message)"; $mal++ }
}
if (-not $Seco) {
    $d = Join-Path $Carpeta 'deshacer.ps1'
    @'
# Devuelve a su lugar todo lo que movio mudar-con-planilla.ps1 (lee mudanza.csv de esta carpeta, de la ultima fila
# a la primera). Nunca pisa: si en el lugar original ya hay algo, deja esa fila sin deshacer y lo dice.
$p = Join-Path $PSScriptRoot 'mudanza.csv'
$filas = @(Import-Csv -LiteralPath $p -Delimiter ';'); [array]::Reverse($filas)
foreach ($f in $filas) {
    if (-not (Test-Path -LiteralPath $f.destino)) { "  ya no esta en la cuarentena: $($f.destino)"; continue }
    if (Test-Path -LiteralPath $f.origen) { "  el lugar original esta ocupado, no se pisa: $($f.origen)"; continue }
    New-Item -ItemType Directory -Force -Path (Split-Path $f.origen) | Out-Null
    Move-Item -LiteralPath $f.destino -Destination $f.origen; "  devuelto: $($f.origen)"
}
'@ | Set-Content -LiteralPath $d -Encoding utf8
}
"movidos: $ok | sin mover: $mal" + $(if ($Seco) { ' (seco: no se movio nada)' } else { " | planilla: $planilla" })
if ($mal) { exit 1 } else { exit 0 }
