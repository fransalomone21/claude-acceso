# fijar-paginacion.ps1 -- deja fijo el archivo de paginacion de C: (2026-12-17, con el si de Fran)
#
#   fijar-paginacion.ps1                 lo fija en 32768 MB (pide admin; rige al reiniciar)
#   fijar-paginacion.ps1 -Deshacer       vuelve al valor guardado antes del primer cambio
#   fijar-paginacion.ps1 -Ver            solo muestra lo que hay (sin admin)
#
# Por que: con 16 GB de RAM el GTA VI dejo 359 MB de memoria comprometida libre (docs/gta-vi-comunidad.md, seccion 6).
# No reinicia nada. Informe y valor anterior: C:\Games\_respaldos\paginacion-2026-12-17.
param([int]$MB = 32768, [switch]$Deshacer, [switch]$Ver)

$clave = 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management'
$carpeta = 'C:\Games\_respaldos\paginacion-2026-12-17'
$anterior = Join-Path $carpeta 'PagingFiles.antes.txt'
$informe = Join-Path $carpeta 'informe.txt'

function Get-Paginacion { @((Get-ItemProperty -LiteralPath $clave -Name PagingFiles).PagingFiles) }
function Write-Informe($texto) { Add-Content -LiteralPath $informe -Value "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $texto" -Encoding ASCII }

if ($Ver) { Get-Paginacion; exit 0 }
try {
    New-Item -ItemType Directory -Force -Path $carpeta -ErrorAction Stop | Out-Null
    $hoy = Get-Paginacion
    if ($Deshacer) {
        $nuevo = @(Get-Content -LiteralPath $anterior -ErrorAction Stop)
    } else {
        # el valor original se guarda una sola vez: una segunda corrida no lo pisa con el nuestro
        if (-not (Test-Path -LiteralPath $anterior)) { Set-Content -LiteralPath $anterior -Value $hoy -Encoding ASCII -ErrorAction Stop }
        $libre = [int]((Get-PSDrive C).Free / 1MB)
        if ($libre -lt $MB + 20480) { throw "no entra: quedan $libre MB libres en C:" }
        $nuevo = @("C:\pagefile.sys $MB $MB")
    }
    Set-ItemProperty -LiteralPath $clave -Name PagingFiles -Value ([string[]]$nuevo) -Type MultiString -ErrorAction Stop
    $quedo = Get-Paginacion
    if (($quedo -join '|') -ne ($nuevo -join '|')) { throw "quedo '$($quedo -join '|')'" }
    Write-Informe "OK: '$($hoy -join '|')' -> '$($quedo -join '|')' (rige al reiniciar)"
} catch {
    try { Write-Informe "FALLO: $($_.Exception.Message)" } catch { }
    exit 1
}
