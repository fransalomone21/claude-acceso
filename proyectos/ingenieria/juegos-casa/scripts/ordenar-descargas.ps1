# UN doble clic (o la tarea semanal): ordena la bandeja (Descargas) mandando a la cuarentena lo borrable, por reglas.
# 1) planificar-cuarentena.ps1 arma el plan; 2) mudar-con-planilla.ps1 mueve con planilla y deshacer; 3) deja un
# LEEME en la cuarentena con lo que hay en cada caja, para que Fran la mire y la vacie cuando quiera (R-02: borrar
# es SIEMPRE de Fran). Cada corrida tiene su carpeta en _PLANO\orden-<fecha>, con plan.csv, mudanza.csv y deshacer.ps1.
# No toca: carpetas, lo de los ultimos 7 dias, ni nada que este afuera de la bandeja.
param(
    [string]$Bandeja = (Join-Path $env:USERPROFILE "Downloads"),
    [string]$Cuarentena = (Join-Path $env:USERPROFILE "Desktop\_CUARENTENA - candidatos a borrar"),
    [string]$Plano = (Join-Path $env:USERPROFILE "Desktop\_PLANO"),
    [string[]]$Juegos,      # vacio = los de planificar-cuarentena.ps1 (Minecraft, CurseForge)
    [string[]]$Conservar,   # vacio = los de planificar-cuarentena.ps1
    [switch]$Seco
)
$aca = $PSScriptRoot
$corrida = Join-Path $Plano ("orden-" + (Get-Date -Format 'yyyy-MM-dd_HHmmss'))
New-Item -ItemType Directory -Force -Path $corrida | Out-Null
$plan = Join-Path $corrida 'plan.csv'
$arg = @{ Bandeja = $Bandeja; Cuarentena = $Cuarentena; Salida = $plan }
$reglas = Join-Path $Plano 'reglas-orden.csv'          # las reglas de archivo de Fran (locales; si no estan, no pasa nada)
if (Test-Path -LiteralPath $reglas) { $arg.Reglas = $reglas }
if ($Juegos) { $arg.Juegos = $Juegos }; if ($Conservar) { $arg.Conservar = $Conservar }
& (Join-Path $aca 'planificar-cuarentena.ps1') @arg
if (-not (Test-Path -LiteralPath $plan) -or -not (Import-Csv -LiteralPath $plan -Delimiter ';')) { "nada para mover: la bandeja esta en orden"; Remove-Item -LiteralPath $corrida -Recurse -Force; exit 0 }
& (Join-Path $aca 'mudar-con-planilla.ps1') -Plan $plan -Seco:$Seco
$rc = $LASTEXITCODE
if (-not $Seco -and (Test-Path -LiteralPath $Cuarentena)) {
    $l = @("CUARENTENA - candidatos a borrar", "", "Aca va lo que el orden automatico de Descargas cree que se puede borrar. Nada se borra solo:",
           "miralo y, si estas de acuerdo, borra la caja entera (Shift+Supr). Para devolver todo a Descargas:",
           "  doble clic en _PLANO\orden-<fecha>\deshacer.ps1 (clic derecho > Ejecutar con PowerShell).", "",
           "Actualizado: $(Get-Date -Format 'yyyy-MM-dd HH:mm')", "")
    Get-ChildItem -LiteralPath $Cuarentena -Directory | ForEach-Object {
        $a = Get-ChildItem -LiteralPath $_.FullName -Recurse -File -Force
        $l += "{0,-30} {1,4} archivos  {2,7:N2} GB" -f $_.Name, $a.Count, (($a | Measure-Object Length -Sum).Sum/1GB)
    }
    $l += "", "Sospechosos (no abrir): zips con clave en el nombre o nombres al azar. No se abren; se borran o se suben a",
          "virustotal.com si hace falta saber que eran."
    $l | Set-Content -LiteralPath (Join-Path $Cuarentena 'LEEME.txt') -Encoding utf8
    Copy-Item -LiteralPath (Join-Path $Cuarentena 'LEEME.txt') -Destination (Join-Path $Plano 'ultimo-orden.txt') -Force
}
exit $rc
