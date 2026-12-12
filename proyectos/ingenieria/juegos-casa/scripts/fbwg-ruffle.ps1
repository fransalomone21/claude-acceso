# Fireboy y Watergirl 1-4 con Ruffle (reproductor Flash que dibuja con la placa de video), en la maquina donde corre.
# Saca el .swf de cada juego del Flashpoint (htdocs o paquete .zip), descomprime Ruffle (zip oficial de GitHub,
# sha256 comprobado) y crea los accesos en Escritorio\Juegos\Friv 2010\De a dos en el mismo teclado.
# No ejecuta ningun juego. Uso: & C:\Games\_scripts\fbwg-ruffle.ps1
$D = 'C:\Games\_descargas\ruffle-2026-12-03'
$R = 'C:\Games\Ruffle'
$J = 'C:\Games\Fireboy y Watergirl'
$h = (Get-FileHash "$D\ruffle-win64.zip" -Algorithm SHA256).Hash.ToLower()
if ($h -ne ((Get-Content "$D\SHA256.txt") -split '\s+')[0]) { "SHA DISTINTO: no se abre Ruffle"; exit 1 }
if (-not (Test-Path "$R\ruffle.exe")) { & 'C:\Program Files\7-Zip\7z.exe' e "$D\ruffle-win64.zip" -o"$R" ruffle.exe LICENSE.md README.md -y | Out-Null }
New-Item -ItemType Directory -Force $J | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
$juegos = [ordered]@{
  '1 - Forest Temple'  = 'chat.kongregate.com/gamez/0006/3684/live/FireBoyAndWaterGirl_Kong.swf'
  '2 - Light Temple'   = 'chat.kongregate.com/gamez/0009/5410/live/FireBoyAndWaterGirl.swf'
  '3 - Ice Temple'     = 'chat.kongregate.com/gamez/0014/1555/live/FireBoyAndWaterGirl.swf'
  '4 - Crystal Temple' = 'assets.kongregate.com/gamez/0017/1099/live/FireBoyAndWaterGirl_KONG.swf'
}
$zips = Get-ChildItem C:\Flashpoint\Data\Games -Filter *.zip
$ws = New-Object -ComObject WScript.Shell
$carp = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Juegos\06 - Friv 2010\De a dos en el mismo teclado'   # 2026-12-12: numerada
foreach ($n in $juegos.Keys) {
  $swf = "$J\Fireboy y Watergirl $n.swf"
  if (-not (Test-Path $swf)) {
    $leg = 'C:\Flashpoint\Legacy\htdocs\' + ($juegos[$n] -replace '/', '\')
    if (Test-Path $leg) { Copy-Item $leg $swf }
    else {
      $buscado = ('content/' + $juegos[$n]).ToLower()
      foreach ($z in $zips) {
        $a = [IO.Compression.ZipFile]::OpenRead($z.FullName)
        $e = $a.Entries | ? { $_.FullName.ToLower() -eq $buscado } | Select -First 1
        if ($e) { [IO.Compression.ZipFileExtensions]::ExtractToFile($e, $swf, $true); $a.Dispose(); break }
        $a.Dispose()
      }
    }
  }
  if (-not (Test-Path $swf)) { "NO ENCONTRADO: $n"; continue }
  $l = $ws.CreateShortcut("$carp\Fireboy y Watergirl $n - RAPIDO (Ruffle).lnk")
  $l.TargetPath = "$R\ruffle.exe"; $l.Arguments = "`"$swf`""; $l.WorkingDirectory = $J; $l.IconLocation = "$R\ruffle.exe,0"; $l.Save()
  "ok: $n ($((Get-Item $swf).Length) bytes)"
}
