# Agranda solo los juegos Flash que quedan chiquitos en el medio: corre escondido desde que prende Windows, y al
# abrirse un juego baja la resolucion a la mas chica donde entra (lee el tamano del .swf; si no puede, 800x600).
# Al cerrar el juego vuelve la normal. Ctrl+Alt+Z cambia a mano. No guarda nada en Windows.
# Instalar: -Instalar. Sacar: -Sacar.
param([switch]$Probar, [switch]$Instalar, [switch]$Sacar, [string]$Medir)
$arranque = Join-Path ([Environment]::GetFolderPath('Startup')) 'pantalla-grande.vbs'
if ($Sacar) { Remove-Item $arranque -ErrorAction SilentlyContinue; Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -match 'pantalla-grande' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }; return }
if ($Instalar) {
  Set-Content $arranque -Encoding ascii "CreateObject(""WScript.Shell"").Run ""powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File """"$PSCommandPath"""""", 0"
  Start-Process wscript.exe "`"$arranque`""; return
}
function Get-TamanoSwf([byte[]]$b) {
  if ($b.Length -lt 12) { return }
  $firma = [Text.Encoding]::ASCII.GetString($b, 0, 3)
  if ($firma -eq 'CWS') {
    $d = New-Object IO.Compression.DeflateStream((New-Object IO.MemoryStream($b, 10, ($b.Length - 10))), [IO.Compression.CompressionMode]::Decompress)
    $c = New-Object byte[] 32; [void]$d.Read($c, 0, 32)
  } elseif ($firma -eq 'FWS') { $c = $b[8..([Math]::Min(39, $b.Length - 1))] } else { return }
  $bits = -join ($c | ForEach-Object { [Convert]::ToString($_, 2).PadLeft(8, '0') })
  $n = [Convert]::ToInt32($bits.Substring(0, 5), 2); if ($n -lt 2) { return }
  $v = 0..3 | ForEach-Object { [Convert]::ToInt32($bits.Substring(5 + $_ * $n, $n), 2) }
  [int](($v[1] - $v[0]) / 20); [int](($v[3] - $v[2]) / 20)
}
if ($Medir) { (Get-TamanoSwf ([IO.File]::ReadAllBytes($Medir))) -join 'x'; return }
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Pantalla {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Ansi)]
  public struct DEVMODE {
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmDeviceName;
    public short dmSpecVersion, dmDriverVersion, dmSize, dmDriverExtra; public int dmFields;
    public int dmPositionX, dmPositionY, dmDisplayOrientation, dmDisplayFixedOutput;
    public short dmColor, dmDuplex, dmYResolution, dmTTOption, dmCollate;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmFormName;
    public short dmLogPixels; public int dmBitsPerPel, dmPelsWidth, dmPelsHeight, dmDisplayFlags, dmDisplayFrequency;
    public int dmICMMethod, dmICMIntent, dmMediaType, dmDitherType, dmReserved1, dmReserved2, dmPanningWidth, dmPanningHeight;
  }
  [DllImport("user32.dll", CharSet = CharSet.Ansi)] static extern bool EnumDisplaySettings(string d, int i, ref DEVMODE m);
  [DllImport("user32.dll", CharSet = CharSet.Ansi)] static extern int ChangeDisplaySettings(ref DEVMODE m, int f);
  [DllImport("user32.dll", EntryPoint = "ChangeDisplaySettingsA")] static extern int Volver(IntPtr m, int f);
  [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int k);
  public static int Poner(int w, int h, bool probar) {
    var m = new DEVMODE(); m.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
    EnumDisplaySettings(null, -1, ref m);
    m.dmPelsWidth = w; m.dmPelsHeight = h; m.dmFields = 0x80000 | 0x100000;
    return ChangeDisplaySettings(ref m, probar ? 2 : 4);   // 2 = solo probar, 4 = temporal
  }
  public static void Normal() { Volver(IntPtr.Zero, 0); }
}
'@
$modos = @(@(800, 600), @(1024, 768), @(1280, 720))
if ($Probar) { foreach ($m in $modos) { "{0}x{1}: {2}" -f $m[0], $m[1], $(if ([Pantalla]::Poner($m[0], $m[1], $true) -eq 0) { 'sirve' } else { 'NO sirve' }) }; return }

$unica = New-Object Threading.Mutex($false, 'pantalla-grande'); if (-not $unica.WaitOne(0)) { return }
$i = -1; $antes = $false; $jugo = $false; $vuelta = 0
try {
  while ($true) {
    $z = ([Pantalla]::GetAsyncKeyState(0x11) -band 0x8000) -and ([Pantalla]::GetAsyncKeyState(0x12) -band 0x8000) -and ([Pantalla]::GetAsyncKeyState(0x5A) -band 0x8000)
    if ($z -and -not $antes) {
      $i = ($i + 1) % ($modos.Count + 1)
      if ($i -eq $modos.Count) { [Pantalla]::Normal(); $i = -1 } else { [void][Pantalla]::Poner($modos[$i][0], $modos[$i][1], $false) }
    }
    $antes = [bool]$z
    if (($vuelta++ % 10) -eq 0) {   # una vez por segundo
      $juego = Get-Process | Where-Object ProcessName -match 'flashplayer' | Select-Object -First 1
      if ($juego -and -not $jugo) {
        $jugo = $true; $w = 800; $h = 600
        try {
          $linea = (Get-CimInstance Win32_Process -Filter "ProcessId=$($juego.Id)").CommandLine
          if ($linea -match 'https?://[^"]+?\.swf[^"]*') {
            $r = Invoke-WebRequest -UseBasicParsing -Proxy 'http://127.0.0.1:22500' -Uri $Matches[0] -TimeoutSec 20
            $tam = @(Get-TamanoSwf $r.RawContentStream.ToArray()); if ($tam.Count -eq 2) { $w = $tam[0]; $h = $tam[1] }
          }
        } catch {}
        $i = 0; while ($i -lt $modos.Count -and ($modos[$i][0] -lt $w -or $modos[$i][1] -lt $h)) { $i++ }
        if ($i -lt $modos.Count) { [void][Pantalla]::Poner($modos[$i][0], $modos[$i][1], $false) } else { $i = -1 }
      } elseif (-not $juego -and $jugo) { [Pantalla]::Normal(); $i = -1; $jugo = $false }
    }
    Start-Sleep -Milliseconds 100
  }
} finally { [Pantalla]::Normal() }
