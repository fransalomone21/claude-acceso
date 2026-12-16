# Deja andando Fireboy and Watergirl 4 en Ruffle (quedaba en negro: le pide datos a un servidor que ya no existe).
# Compila ruffle-con-respuestas.cs, saca las respuestas del zip de Flashpoint y apunta el acceso al lanzador.
# No modifica el juego. Para deshacer: -Deshacer (vuelve el acceso de antes y saca lo instalado).
param([switch]$Deshacer)
$raiz = 'C:\Games\Fireboy y Watergirl'
$resp = "$raiz\respuestas-4"
$exe = 'C:\Games\Ruffle\ruffle-con-respuestas.exe'
$swf = "$raiz\Fireboy y Watergirl 4 - Crystal Temple.swf"
$direccion = 'http://assets.kongregate.com/gamez/0017/1099/live/FireBoyAndWaterGirl_KONG.swf'
$acceso = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Juegos\Friv 2010\De a dos en el mismo teclado\Fireboy and Watergirl 4 - Crystal Temple.lnk'
$copia = "$raiz\acceso-4-antes.lnk"

if ($Deshacer) {
    if (Test-Path -LiteralPath $copia) { Move-Item -LiteralPath $copia -Destination $acceso -Force }
    Remove-Item -LiteralPath $resp -Recurse -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $exe -ErrorAction SilentlyContinue
    'deshecho'; return
}

$zip = Get-ChildItem 'C:\Flashpoint\Data\Games\aedea00b-4e68-446d-b847-cad06d9d49b0-*.zip' | Select-Object -First 1
foreach ($f in @($zip.FullName, $swf, 'C:\Games\Ruffle\ruffle.exe', $acceso)) {
    if (-not $f -or -not (Test-Path -LiteralPath $f)) { "FALLO: falta $f"; exit 1 }
}
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe "/out:$exe" "$PSScriptRoot\ruffle-con-respuestas.cs"
if ($LASTEXITCODE -ne 0) { 'FALLO: no compilo'; exit 1 }

Add-Type -AssemblyName System.IO.Compression.FileSystem
$z = [System.IO.Compression.ZipFile]::OpenRead($zip.FullName)
$n = 0
foreach ($e in $z.Entries) {
    if ($e.FullName -like 'content/*' -and $e.Name -and $e.FullName -notlike '*FireBoyAndWaterGirl_KONG.swf') {
        $d = Join-Path $resp ($e.FullName.Substring(8) -replace '/', '\')
        New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null
        [System.IO.Compression.ZipFileExtensions]::ExtractToFile($e, $d, $true); $n++
    }
}
$z.Dispose()

if (-not (Test-Path -LiteralPath $copia)) { Copy-Item -LiteralPath $acceso -Destination $copia }
$l = (New-Object -ComObject WScript.Shell).CreateShortcut($acceso)
$l.TargetPath = $exe
$l.Arguments = "`"$resp`" $direccion C:\Games\Ruffle\ruffle.exe `"$swf`""
$l.WorkingDirectory = $raiz
$l.Save()
"ok: $n respuestas, acceso -> $($l.TargetPath) $($l.Arguments)"
