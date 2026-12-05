# Pone (o arregla) el comando previo de la instancia de un mundo (L1-03, L1-04): lo hace Minecraft.exe (--preparar
# <mundo>), que es el unico que arma esa linea (la misma que Prism corre antes de abrir el juego y que llama al programa
# con --previo). Antes la armaba este script con el sincronizador contra el pack generico: esa linea le deshizo el mundo a
# Joaqui el 2026-12-05 (docs/20-plan-hasta-terminar.md, incremento 1). Toca la memoria y el comando previo de la
# instancia; los mundos, los mods y las cuentas quedan como estan. Con Prism CERRADO: Prism guarda su copia en memoria al
# cerrar y la pisaria (el programa tampoco toca nada si ve a Prism abierto).
#
# Por que las comillas van escapadas (2026-11-29): Prism lee instance.cfg con el INI de Qt, que se come las comillas
# crudas y el espacio que sigue; el exe escribe la linea con \" como la guarda Prism mismo.
#
# Uso: comando-previo.ps1 -Mundo apretundo [-Exe C:\Games\_scripts\Minecraft.exe]
# Sale 0 si la instancia quedo preparada, 1 si no pudo.
# Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param(
    [Parameter(Mandatory = $true)][string]$Mundo,
    [string]$Exe = ""
)
# el valor por defecto va aca y no en param(): $PSScriptRoot vale vacio en los valores por defecto con -File (PS 5.1)
# el exe que corre la gente en esta maquina es el del acceso del escritorio (la linea lleva la ruta de ESE exe); el de
# lanzador\ es el que se compila y se publica, y en la note no es el mismo archivo
if (-not $Exe) {
    $lnk = Join-Path $env:USERPROFILE "Desktop\Juegos\Minecraft\Minecraft.lnk"
    $Exe = if (Test-Path -LiteralPath $lnk) { (New-Object -ComObject WScript.Shell).CreateShortcut($lnk).TargetPath } else { Join-Path $PSScriptRoot "lanzador\Minecraft.exe" }
}
if (-not (Test-Path -LiteralPath $Exe)) { "no encuentro Minecraft.exe en $Exe (-Exe <ruta>)"; exit 1 }
if (Get-Process prismlauncher -ErrorAction SilentlyContinue) { "Prism esta abierto: cerralo y volve a correr esto (si no, al cerrarse pisa el arreglo)"; exit 1 }
$salida = Join-Path (Split-Path -Parent (Resolve-Path -LiteralPath $Exe).Path) "preparar.txt"
Remove-Item -LiteralPath $salida -ErrorAction SilentlyContinue
Start-Process -FilePath $Exe -ArgumentList @('--preparar', $Mundo) -Wait -WindowStyle Hidden
$r = if (Test-Path -LiteralPath $salida) { (Get-Content -LiteralPath $salida -Raw).Trim() } else { "el programa no dejo preparar.txt" }
if ($r -match ' \| OK$') { "comando previo y memoria al dia para '$Mundo': $r"; exit 0 } else { "no quedo: $r"; exit 1 }
