# Compila Minecraft.exe con el csc del .NET Framework que trae Windows (no hace falta instalar nada).
# WebView2 (la tienda adentro de la ventana, L1-60) sale de NuGet una sola vez, con version y SHA-1 fijos, y viaja adentro
# del exe. Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param([string]$Salida = (Join-Path $PSScriptRoot 'Minecraft.exe'))
$iconos = Join-Path $PSScriptRoot '..\iconos'
$wv = Join-Path $PSScriptRoot 'webview2'   # en .gitignore
$version = '1.0.4443.33'
$dlls = @(
    @{ n = 'Microsoft.Web.WebView2.Core.dll';     de = 'lib/net462/Microsoft.Web.WebView2.Core.dll';     sha = '70FA2D1EFE046328C7E6F05E50F04D3D8B36802B' },
    @{ n = 'Microsoft.Web.WebView2.WinForms.dll'; de = 'lib/net462/Microsoft.Web.WebView2.WinForms.dll'; sha = 'F30951996F94C2F1E20D7C2D310CA27DE18A4FDF' },
    @{ n = 'WebView2Loader.dll';                  de = 'runtimes/win-x64/native/WebView2Loader.dll';     sha = '2E017A7C64FED31810EDBDBD6C661DB6FB247E85' }
)
function Falta { @($dlls | Where-Object { $f = Join-Path $wv $_.n; -not (Test-Path -LiteralPath $f) -or (Get-FileHash -LiteralPath $f -Algorithm SHA1).Hash -ne $_.sha }).Count -gt 0 }
if (Falta) {
    New-Item -ItemType Directory -Force $wv | Out-Null
    [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
    $zip = Join-Path $wv 'paquete.zip'
    Invoke-WebRequest -UseBasicParsing "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/$version/microsoft.web.webview2.$version.nupkg" -OutFile $zip
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $z = [IO.Compression.ZipFile]::OpenRead($zip)
    foreach ($d in $dlls) { [IO.Compression.ZipFileExtensions]::ExtractToFile($z.GetEntry($d.de), (Join-Path $wv $d.n), $true) }
    $z.Dispose(); Remove-Item -LiteralPath $zip
    if (Falta) { Write-Output 'ERROR: WebView2 llego distinto de lo esperado (SHA-1)'; exit 1 }
}
# la version: un numero que solo sube (la hora UTC). La Casa la lee de adentro del exe, sin abrirlo (tienda.py)
$ver = Join-Path ([IO.Path]::GetTempPath()) "mccasa-version-$PID.txt"
[IO.File]::WriteAllText($ver, "MCCASA-VERSION:$((Get-Date).ToUniversalTime().ToString('yyyyMMddHHmm'));", [Text.Encoding]::ASCII)
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$res = @($dlls | ForEach-Object { "/resource:$(Join-Path $wv $_.n),$($_.n)" }) + "/resource:$ver,version.txt"
$web = Join-Path $PSScriptRoot '..\web'   # los textos de los globitos y los colores de cada mundo, los mismos de las paginas
& $csc /nologo /codepage:65001 /target:winexe /platform:x64 /optimize "/out:$Salida" /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll "/r:$wv\Microsoft.Web.WebView2.Core.dll" "/r:$wv\Microsoft.Web.WebView2.WinForms.dll" $res "/win32icon:$iconos\gatito.ico" "/resource:$iconos\vegeta.png,vegeta.png" "/resource:$iconos\conejitos.png,conejitos.png" "/resource:$iconos\gatito.png,gatito.png" "/resource:$web\opciones.json,opciones.json" "/resource:$web\caras.js,caras.js" "/resource:$web\casa.css,casa.css" (Join-Path $PSScriptRoot 'Lanzador.cs')
$salio = $LASTEXITCODE
Remove-Item -LiteralPath $ver
exit $salio
