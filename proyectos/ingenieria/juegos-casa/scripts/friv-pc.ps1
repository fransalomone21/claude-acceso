# Lleva «Friv 2010» a la PC (se corre DESDE LA NOTEBOOK): CLIFp y los iconos de la note, los 56 juegos bajados
# en el Flashpoint de la PC con su sha256 (era-flash.py, en la PC), la lista del launcher y el indice de la PC.
# OJO (2026-12-26): la PC tiene su propia lista (era-flash-pc.json, la elige catalogo.json); este script baja los juegos de la
# de la note, pero el indice de la PC sigue mostrando la suya hasta que se cambie el catalogo (docs/era-flash.md, 12).
# Frena si en la PC hay un juego abierto (regla 3 de juegos-casa: nada mientras juegan).
# Uso:  & C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\juegos-casa\scripts\friv-pc.ps1
param([string]$Destino = "Fran@10.147.20.3", [switch]$AunqueJueguen)
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$enpc = Join-Path $aqui "..\..\pc-casa-control\scripts\en-pc.ps1"
$k = Join-Path $env:USERPROFILE ".ssh\pc-cable"
$py = 'C:\Users\Fran\AppData\Local\Programs\Python\Python312\python.exe'

$jugando = & $enpc -Comando 'Get-Process | ? { $_.ProcessName -match "isaac|SparkingZERO|retroarch|java|Flashpoint|CLIFp" -or ($_.MainWindowTitle -and $_.ProcessName -notmatch "explorer|Spotify") } | % ProcessName | Select -Unique'
if ($jugando -and -not $AunqueJueguen) { "La PC esta en uso ($($jugando -join ', ')): no se toca. Probar mas tarde."; exit 1 }

# 1. CLIFp (el mismo de la note) y los iconos
scp -q -i $k C:\Flashpoint\CLIFp.exe C:\Flashpoint\CLIFp-C.exe "${Destino}:C:/Flashpoint/"
if ($LASTEXITCODE -ne 0) { "no se pudo copiar CLIFp a la PC"; exit 1 }
& $enpc -Comando 'New-Item -ItemType Directory -Force C:\Games\_indice\iconos | Out-Null' | Out-Null
scp -q -i $k (Get-ChildItem C:\Games\_indice\iconos -Filter 'fp-*.ico' | % FullName) "${Destino}:C:/Games/_indice/iconos/"
# 1b. las herramientas de los lanzadores del catalogo (RunAsDate y finn-and-bones.ps1)
& $enpc -Comando 'New-Item -ItemType Directory -Force C:\Games\_herramientas | Out-Null' | Out-Null
scp -q -r -i $k C:\Games\_herramientas\RunAsDate (Join-Path $aqui finn-and-bones.ps1) "${Destino}:C:/Games/_herramientas/"
# 2. los juegos, la lista del launcher y la medicion, en la PC
scp -q -i $k (Join-Path $aqui era-flash.py) (Join-Path $aqui era-flash.json) "${Destino}:C:/Games/_scripts/"
& $enpc -Comando "& '$py' -I C:\Games\_scripts\era-flash.py bajar C:\Games\_scripts\era-flash.json 2>&1 | Select-String -NotMatch 'ya estaba'; & '$py' -I C:\Games\_scripts\era-flash.py playlist C:\Games\_scripts\era-flash.json; & '$py' -I C:\Games\_scripts\era-flash.py medir C:\Games\_scripts\era-flash.json 2>&1 | Select-String '^NO|en disco'"
# 3. el indice de la PC
Push-Location $aqui
python indice.py inventario --maquina pc | Select-Object -Last 1
python indice.py generar --maquina pc | Select-Object -Last 2
python indice.py verificar --maquina pc | Select-Object -Last 4
Pop-Location
