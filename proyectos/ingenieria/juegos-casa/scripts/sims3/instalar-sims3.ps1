# instalar-sims3.ps1 -- instala Los Sims 3 Ultimate Collection desde el ISO ya extraido (juegos-casa, 2026-12-12).
#
# Lo corre Fran (el instalador es un ejecutable bajado de internet: la sesion no lo corre).
# Mide el disco, monta el ISO, abre el instalador y espera; al terminar desmonta y sigue con despues-de-instalar.ps1.
#
#   -Seco     no toca nada: dice que haria
#   -Forzar   instala aunque haya menos de 45 GB libres

param([switch]$Seco, [switch]$Forzar)

. (Join-Path $PSScriptRoot 'comun.ps1')

$iso = 'C:\Games\_instaladores\Sims 3 Ultimate Collection\The Sims 3 Ultimate Collection 1.67.2\The Sims 3 Ultimate Collection.iso'
$necesarioGB = 45   # el juego ocupa ~33 GB y la tienda que pone en Documentos ~8 GB; el resto es margen para Windows

if ($Seco) { Write-Paso 'MODO SECO: no se toca nada, solo se dice que se haria.' 'DarkYellow' }
Write-Host ''
Write-Host '== Instalar Los Sims 3 (con las 11 expansiones y los 9 packs de accesorios) ==' -ForegroundColor Magenta

if (-not (Test-Path -LiteralPath $iso)) { Write-Paso "No encuentro el ISO: $iso" 'Red'; if (-not $Seco) { Read-Host 'Enter para cerrar' }; return }

$ya = Find-Sims3Bin
if ($ya) { Write-Paso "Ojo: ya hay un Sims 3 instalado en $ya. Si es este mismo, no hace falta instalar: corre 'Despues de instalar'." 'Yellow' }

$libre = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
if ($libre -lt $necesarioGB) {
    Write-Paso "En C: hay $libre GB libres y hacen falta unos $necesarioGB GB." 'Red'
    Write-Paso '  Primero vacia la cuarentena del Escritorio (los .rar del Sims y el zip de TLOU de PS3: ~57 GB), y volve a correr esto.' 'Red'
    if (-not $Forzar) { if (-not $Seco) { Read-Host 'Enter para cerrar' }; return }
    Write-Paso '  -Forzar: sigo igual.' 'Yellow'
} else { Write-Paso "Disco: $libre GB libres (hacen falta ~$necesarioGB). Bien." 'Green' }

Write-Host ''
Write-Paso 'En el instalador:' 'Cyan'
Write-Paso '  1. Idioma: Espanol. (Cualquiera de los dos anda; los scripts encuentran solos la carpeta "Los Sims 3" o "The Sims 3".)'
Write-Paso '  2. Carpeta: C:\Games\The Sims 3   (borra lo que proponga y escribi esa)'
Write-Paso '  3. Lo demas, como viene: si ofrece DirectX o Visual C++, dejalos tildados.'
Write-Paso '  4. Tarda (descomprime 28 GB). Al terminar, NO abras el juego todavia: este script sigue solo.'
Write-Host ''

if ($Seco) {
    Write-Paso "[seco] montaria $iso, abriria setup.exe y esperaria; despues desmontaria y correria despues-de-instalar.ps1" 'DarkYellow'
    return
}

Read-Host 'Enter para abrir el instalador' | Out-Null
$img = Mount-DiskImage -ImagePath $iso -PassThru
Start-Sleep -Seconds 2
$letra = ($img | Get-Volume).DriveLetter
if (-not $letra) { Write-Paso 'No pude montar el ISO. Doble clic sobre el .iso en el Explorador y abri setup.exe a mano.' 'Red'; Read-Host 'Enter para cerrar'; return }
$setup = $letra + ':\setup.exe'
Write-Paso "ISO montado en $letra`:. Abriendo el instalador (Windows te va a pedir permiso)..." 'Gray'
Start-Process -FilePath $setup -WorkingDirectory ($letra + ':\') -Wait
Write-Paso 'El instalador se cerro.' 'Gray'
Dismount-DiskImage -ImagePath $iso | Out-Null

if (Find-Sims3Bin) {
    Write-Paso 'Juego instalado. Sigue "Despues de instalar":' 'Green'
    & (Join-Path $PSScriptRoot 'despues-de-instalar.ps1')
} else {
    Write-Paso 'No encuentro el juego instalado (TS3W.exe). Si el instalador termino bien en otra carpeta, corre "Despues de instalar" igual.' 'Yellow'
    Read-Host 'Enter para cerrar' | Out-Null
}
