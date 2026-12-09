# Agranda los juegos que quedan chiquitos en el medio (Flash sin escalado, p. ej. Zombotron): baja la resolucion
# de la pantalla mientras jugas. Ctrl+Alt+Z cambia: 800x600 -> 1024x768 -> 1280x720 -> normal.
# Al cerrar esta ventana con Q, o al cerrar el juego, vuelve la resolucion normal. No guarda nada en Windows.
param([switch]$Probar)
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

"Abri el juego y apreta Ctrl+Alt+Z hasta que se vea grande. Q en esta ventana para salir."
$i = -1; $antes = $false; $jugo = $false
try {
  while ($true) {
    $z = ([Pantalla]::GetAsyncKeyState(0x11) -band 0x8000) -and ([Pantalla]::GetAsyncKeyState(0x12) -band 0x8000) -and ([Pantalla]::GetAsyncKeyState(0x5A) -band 0x8000)
    if ($z -and -not $antes) {
      $i = ($i + 1) % ($modos.Count + 1)
      if ($i -eq $modos.Count) { [Pantalla]::Normal(); $i = -1 } else { [void][Pantalla]::Poner($modos[$i][0], $modos[$i][1], $false) }
    }
    $antes = [bool]$z
    $abierto = Get-Process | Where-Object ProcessName -match 'flashplayer|Basilisk'
    if ($abierto) { $jugo = $true } elseif ($jugo) { [Pantalla]::Normal(); $i = -1; $jugo = $false }
    if ([Console]::KeyAvailable -and [Console]::ReadKey($true).Key -eq 'Q') { break }
    Start-Sleep -Milliseconds 100
  }
} finally { [Pantalla]::Normal() }
