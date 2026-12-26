# Le pone icono a las carpetas del Escritorio y acomoda las posiciones (2026-12-26). Corre en la sesion de quien mira la
# pantalla (en la PC: en-pantalla-pc.ps1), con la lista local _PLANO\iconos-escritorio.csv: nombre;icono;columna;fila
#   icono   = clave de iconos-carpetas.py (C:\Games\_indice\iconos\carpeta-<clave>.ico) o vacio (no se toca)
#   columna = 0, 1... desde la izquierda; -1, -2... desde la derecha. fila = 0, 1... desde arriba
#   nombre  = como se ve en el Escritorio (sin .lnk), tambien los de Windows: Este equipo, Papelera de reciclaje
# Las posiciones de antes quedan en _PLANO\posiciones-antes.csv; -Deshacer las devuelve y saca los iconos que puso.
param([switch]$Deshacer, [string]$Casa = [Environment]::GetFolderPath('Desktop'))
$plano = Join-Path $Casa '_PLANO'; $lista = Join-Path $plano 'iconos-escritorio.csv'; $guardado = Join-Path $plano 'posiciones-antes.csv'
$MIO = '; juegos-casa poner-iconos.ps1'
Add-Type -TypeDefinition @'
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using System.Text;
public static class Escritorio {
  [StructLayout(LayoutKind.Sequential)] public struct P { public int X, Y; }
  [ComImport, Guid("6D5140C1-7436-11CE-8034-00AA006009FA"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IServiceProvider { [PreserveSig] int QueryService(ref Guid s, ref Guid r, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
  [ComImport, Guid("000214E2-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellBrowser { void a1(); void a2(); void b1(); void b2(); void b3(); void b4(); void b5(); void b6(); void b7(); void b8(); void b9(); void b10();
    [PreserveSig] int QueryActiveShellView([MarshalAs(UnmanagedType.IUnknown)] out object v); }
  [ComImport, Guid("cde725b0-ccc9-4519-917e-325d72fab4ce"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IFolderView {
    void GetCurrentViewMode(out uint m); void SetCurrentViewMode(uint m);
    void GetFolder(ref Guid r, [MarshalAs(UnmanagedType.IUnknown)] out object f);
    void Item(int i, out IntPtr pidl); void ItemCount(uint f, out int n); void Items(uint f, ref Guid r, out IntPtr p);
    void GetSelectionMarkedItem(out int i); void GetFocusedItem(out int i);
    void GetItemPosition(IntPtr pidl, out P p); void GetSpacing(out P p); void GetDefaultSpacing(out P p);
    [PreserveSig] int GetAutoArrange(); void SelectItem(int i, uint f);
    void SelectAndPositionItems(uint n, [MarshalAs(UnmanagedType.LPArray)] IntPtr[] pidls, [MarshalAs(UnmanagedType.LPArray)] P[] pts, uint f); }
  [ComImport, Guid("000214E6-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellFolder { void p1(); void p2(); void p3(); void p4(); void p5(); void p6(); void p7(); void p8();
    void GetDisplayNameOf(IntPtr pidl, uint f, IntPtr strret); }
  [DllImport("shlwapi.dll", CharSet=CharSet.Unicode)] static extern int StrRetToBuf(IntPtr s, IntPtr pidl, StringBuilder b, uint n);
  static IFolderView Vista() {
    dynamic w = Activator.CreateInstance(Type.GetTypeFromProgID("Shell.Application"));
    dynamic ws = w.Windows(); int h; object vacio = null, cero = 0;
    object d = ws.FindWindowSW(ref cero, ref vacio, 8, out h, 1);
    Guid s = new Guid("4C96BE40-915C-11CF-99D3-00AA004AE837"), r = new Guid("000214E2-0000-0000-C000-000000000046"); object b, v;
    ((IServiceProvider)d).QueryService(ref s, ref r, out b); ((IShellBrowser)b).QueryActiveShellView(out v); return (IFolderView)v; }
  static string Nombre(IShellFolder f, IntPtr pidl) {
    IntPtr m = Marshal.AllocCoTaskMem(600); try { f.GetDisplayNameOf(pidl, 0, m); var b = new StringBuilder(260); StrRetToBuf(m, pidl, b, 260); return b.ToString(); }
    finally { Marshal.FreeCoTaskMem(m); } }
  static IShellFolder Carpeta(IFolderView v) { Guid g = new Guid("000214E6-0000-0000-C000-000000000046"); object o; v.GetFolder(ref g, out o); return (IShellFolder)o; }
  public static string[] Leer() { var v = Vista(); var f = Carpeta(v); int n; v.ItemCount(2, out n); var l = new List<string>();
    for (int i = 0; i < n; i++) { IntPtr p; v.Item(i, out p); P q; v.GetItemPosition(p, out q); l.Add(q.X + ";" + q.Y + ";" + Nombre(f, p)); Marshal.FreeCoTaskMem(p); }
    return l.ToArray(); }
  public static int[] Paso() { P p; Vista().GetSpacing(out p); return new[] { p.X, p.Y }; }
  public static bool Automatico() { return Vista().GetAutoArrange() == 0; }
  public static bool Poner(string nombre, int x, int y) { var v = Vista(); var f = Carpeta(v); int n; v.ItemCount(2, out n);
    for (int i = 0; i < n; i++) { IntPtr p; v.Item(i, out p); try { if (Nombre(f, p) == nombre) { P q; q.X = x; q.Y = y; v.SelectAndPositionItems(1, new[] { p }, new[] { q }, 0x80); return true; } } finally { Marshal.FreeCoTaskMem(p); } }
    return false; }
  [DllImport("shell32.dll")] public static extern void SHChangeNotify(int e, uint f, IntPtr a, IntPtr b);
}
'@ -ReferencedAssemblies Microsoft.CSharp, System.Core
Add-Type -AssemblyName System.Windows.Forms
$filas = @(Import-Csv -LiteralPath $lista -Delimiter ';' -Encoding UTF8)
if ($Deshacer) {
    foreach ($f in $filas | Where-Object { $_.icono }) {
        $d = Join-Path $Casa $f.nombre; $ini = Join-Path $d 'desktop.ini'
        if ((Test-Path -LiteralPath $ini) -and (Get-Content -LiteralPath $ini -Raw -Force).Contains($MIO)) { Remove-Item -LiteralPath $ini -Force; (Get-Item -LiteralPath $d).Attributes = 'Directory'; "sin icono: $($f.nombre)" }
    }
    foreach ($l in Get-Content -LiteralPath $guardado -Encoding UTF8) { $x, $y, $n = $l.Split(';', 3); [void][Escritorio]::Poner($n, [int]$x, [int]$y) }
    [Escritorio]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero); 'posiciones devueltas'; return
}
foreach ($f in $filas | Where-Object { $_.icono }) {
    $d = Join-Path $Casa $f.nombre; $ico = "C:\Games\_indice\iconos\carpeta-$($f.icono).ico"; $ini = Join-Path $d 'desktop.ini'
    if (-not (Test-Path -LiteralPath $d -PathType Container) -or -not (Test-Path -LiteralPath $ico)) { "FALTA la carpeta o el icono: $($f.nombre)"; continue }
    if (Test-Path -LiteralPath $ini) { if (-not (Get-Content -LiteralPath $ini -Raw -Force).Contains($MIO)) { "tiene un desktop.ini ajeno, no se pisa: $($f.nombre)"; continue }; (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal' }
    [IO.File]::WriteAllText($ini, "$MIO`r`n[.ShellClassInfo]`r`nIconResource=$ico,0`r`n", (New-Object Text.UnicodeEncoding $false, $true))
    (Get-Item -LiteralPath $ini -Force).Attributes = 'Hidden, System'
    $c = Get-Item -LiteralPath $d; $c.Attributes = $c.Attributes -bor [IO.FileAttributes]::ReadOnly      # sin esto Explorer no lee el .ini
}
# el aviso general no refresca una carpeta que ya tenia su icono en cache (Juegos): se avisa tambien cada una
foreach ($n in @($filas.nombre)) { $r = Join-Path $Casa $n; if (Test-Path -LiteralPath $r -PathType Container) { $s = [Runtime.InteropServices.Marshal]::StringToCoTaskMemUni($r); [Escritorio]::SHChangeNotify(0x00002000, 5, $s, [IntPtr]::Zero); [Escritorio]::SHChangeNotify(0x00001000, 5, $s, [IntPtr]::Zero); [Runtime.InteropServices.Marshal]::FreeCoTaskMem($s) } }
[Escritorio]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero); Start-Sleep -Seconds 2
if (-not (Test-Path -LiteralPath $guardado)) { [IO.File]::WriteAllLines($guardado, [Escritorio]::Leer(), (New-Object Text.UTF8Encoding $true)) }
$paso = [Escritorio]::Paso(); $cols = [Math]::Floor([Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Width / $paso[0])
"paso de la grilla $($paso -join ' x '), $cols columnas, organizar automaticamente: $([Escritorio]::Automatico())"
foreach ($v in 1, 2) {       # dos pasadas: en la primera, el lugar de uno puede estar ocupado por otro que todavia no se movio
    foreach ($f in $filas) {
        $c = [int]$f.columna; if ($c -lt 0) { $c = $cols + $c }
        if (-not [Escritorio]::Poner($f.nombre, $c * $paso[0], [int]$f.fila * $paso[1]) -and $v -eq 2) { "no esta en el Escritorio: $($f.nombre)" }
    }
    Start-Sleep -Seconds 1
}
[Escritorio]::Leer() | Sort-Object { [int]$_.Split(';')[0] }, { [int]$_.Split(';')[1] }
