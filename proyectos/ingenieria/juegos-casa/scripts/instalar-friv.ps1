# Instala Friv 2010 desde el pendrive (lo lanza INSTALAR-FRIV.cmd). No toca Windows: solo crea carpetas.
# 7-Zip revisa la suma de cada archivo al extraer. Se puede volver a correr: pisa y completa.
# -Raiz y -Escritorio: para probarlo en otra carpeta.
param([string]$Raiz = 'C:\', [string]$Escritorio = [Environment]::GetFolderPath('Desktop'))
$z = Join-Path $PSScriptRoot '7z.exe'; $t0 = Get-Date
if (Get-Process | Where-Object { $_.Path -like 'C:\Flashpoint*' }) { 'Flashpoint esta abierto: cerralo y volve a abrir este instalador.'; exit 1 }
$libre = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Raiz))).AvailableFreeSpace / 1GB
if ($libre -lt 17) { "Faltan {0:N0} GB libres en el disco (hacen falta 17 y hay {1:N0})." -f (17 - $libre), $libre; exit 1 }
$destino = Join-Path $Escritorio 'Friv 2010'
$pasos = @(@('friv-programa.7z', $Raiz, '1 de 3: el programa'), @('friv-juegos.7z.001', $Raiz, '2 de 3: los juegos (lo mas largo)'),
           @('friv-accesos.7z', $destino, '3 de 3: los accesos del Escritorio'))
foreach ($p in $pasos) {
    "Paso $($p[2])..."
    & $z x (Join-Path $PSScriptRoot $p[0]) "-o$($p[1])" -aoa -bso0 -bsp1
    if ($LASTEXITCODE -ne 0) { "ALGO FALLO en $($p[0]) (codigo $LASTEXITCODE). Volve a abrir el instalador; si se repite, avisale a Fran."; exit 1 }
}
$n = @(Get-ChildItem -LiteralPath $destino -Recurse -Filter *.lnk).Count
if (-not (Test-Path (Join-Path $Raiz 'Flashpoint\CLIFp.exe')) -or $n -lt 1000) { "ALGO FALTA: $n accesos. Avisale a Fran."; exit 1 }
"LISTO en {0:N0} min: $n accesos en la carpeta 'Friv 2010' del Escritorio." -f ((Get-Date) - $t0).TotalMinutes
"La primera vez: abri 'Flashpoint - buscar mas juegos', espera que cargue y cerralo. Despues, doble clic en cualquier juego."
exit 0
