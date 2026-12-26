# Fotos del Escritorio y de carpetas SIN molestar a quien usa la maquina: no minimiza nada ni roba el foco. El
# Escritorio se dibuja con PrintWindow aunque este tapado; cada carpeta se abre en una ventana propia, al fondo, se
# dibuja y se cierra (solo las que abrio esta corrida). Corre en la sesion de quien mira la pantalla:
#   en la PC:  en-pantalla-pc.ps1 -Script foto-orden.ps1 -Argumentos '-Salida C:\Games\_pruebas\orden\antes -Carpetas "C:\x|C:\y"'
# Las fotos llevan nombres personales: nunca van al repo.
param([Parameter(Mandatory)][string]$Salida, [string]$Carpetas = "", [int]$Ancho = 1500, [int]$Alto = 950, [int]$Asentar = 4, [switch]$SoloFunciones)
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class Foto {
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Ri, B; }
  [StructLayout(LayoutKind.Sequential)] public struct LI { public uint s; public uint t; }
  public delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string c, string n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindowEx(IntPtr p, IntPtr a, string c, string n);
  [DllImport("user32.dll")] public static extern bool EnumWindows(P f, IntPtr l);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int t, uint f);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref LI l);
  public static uint Quieto() { var l = new LI(); l.s = 8; GetLastInputInfo(ref l); return ((uint)Environment.TickCount - l.t) / 1000; }
  public static IntPtr Escritorio() {
    IntPtr r = FindWindow("Progman", null);
    if (FindWindowEx(r, IntPtr.Zero, "SHELLDLL_DefView", null) != IntPtr.Zero) return r;
    EnumWindows((h, l) => { if (FindWindowEx(h, IntPtr.Zero, "SHELLDLL_DefView", null) != IntPtr.Zero) { r = h; return false; } return true; }, IntPtr.Zero);
    return r; }
}
'@
[Foto]::SetProcessDPIAware() | Out-Null
New-Item -ItemType Directory -Force $Salida | Out-Null
function Save-Ventana([IntPtr]$h, [string]$archivo) {
    $r = New-Object Foto+R; [Foto]::GetWindowRect($h, [ref]$r) | Out-Null
    $w = $r.Ri - $r.L; $a = $r.B - $r.T
    $b = New-Object Drawing.Bitmap $w, $a; $g = [Drawing.Graphics]::FromImage($b); $dc = $g.GetHdc()
    $ok = [Foto]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc); $g.Dispose()
    $b.Save($archivo, [Drawing.Imaging.ImageFormat]::Png); $b.Dispose()
    "foto {0} {1}x{2} ok={3}" -f $archivo, $w, $a, $ok
}
if ($SoloFunciones) { return }
"segundos sin tocar mouse ni teclado: $([Foto]::Quieto())"
Save-Ventana ([Foto]::Escritorio()) (Join-Path $Salida 'escritorio.png')
if ($Carpetas) {
    $sh = New-Object -ComObject Shell.Application
    $n = 0
    foreach ($c in $Carpetas.Split('|')) {
        $n++; $antes = @($sh.Windows() | ForEach-Object { $_.HWND }); $foco = [Foto]::GetForegroundWindow()
        Start-Process explorer.exe "`"$c`"" -WindowStyle Minimized
        $v = $null
        for ($i = 0; $i -lt 40 -and -not $v; $i++) {
            Start-Sleep -Milliseconds 250
            $v = @($sh.Windows()) | Where-Object { $antes -notcontains $_.HWND } | Select-Object -First 1
        }
        if (-not $v) { "no se abrio $c"; continue }
        $h = [IntPtr]$v.HWND
        [Foto]::ShowWindow($h, 4) | Out-Null                                              # restaurada, sin activar
        [Foto]::SetWindowPos($h, [IntPtr]1, 40, 40, $Ancho, $Alto, 0x0010) | Out-Null     # al fondo de todo
        [Foto]::SetForegroundWindow($foco) | Out-Null
        Start-Sleep -Seconds $Asentar
        Save-Ventana $h (Join-Path $Salida ("carpeta-{0}.png" -f $n))
        $v.Quit()
    }
}
