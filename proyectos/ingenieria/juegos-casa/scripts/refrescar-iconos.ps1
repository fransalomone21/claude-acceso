# Le pide a Windows que vuelva a leer los iconos de Juegos y de los accesos (2026-12-26): al regenerar el indice, algunos
# quedaban con la hoja en blanco que Explorer guardo mientras se escribian. No cierra Explorer ni ventanas.
# Corre en la sesion de quien mira la pantalla (en la PC: en-pantalla-pc.ps1).
param([string]$Casa = [Environment]::GetFolderPath('Desktop'))
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class Avisar { [DllImport("shell32.dll", CharSet=CharSet.Unicode)] static extern void SHChangeNotify(int e, uint f, string a, IntPtr b); [DllImport("shell32.dll")] static extern void SHChangeNotify(int e, uint f, IntPtr a, IntPtr b); public static void Uno(int e, string r) { SHChangeNotify(e, 0x1005, r, IntPtr.Zero); } [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr FindWindow(string c, string n); [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr FindWindowEx(IntPtr p, IntPtr a, string c, string n); [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l); public static bool F5() { IntPtr v = FindWindowEx(FindWindow("Progman", null), IntPtr.Zero, "SHELLDLL_DefView", null); IntPtr w = IntPtr.Zero; while (v == IntPtr.Zero && (w = FindWindowEx(IntPtr.Zero, w, "WorkerW", null)) != IntPtr.Zero) v = FindWindowEx(w, IntPtr.Zero, "SHELLDLL_DefView", null); return v != IntPtr.Zero && PostMessage(v, 0x111, (IntPtr)0x7103, IntPtr.Zero); } public static void Todo() { SHChangeNotify(0x08000000, 0x1000, IntPtr.Zero, IntPtr.Zero); } }'
$j = Join-Path $Casa 'Juegos'
& "$env:WINDIR\System32\ie4uinit.exe" -show
$n = 0
# Juegos en el Escritorio: sacarle y ponerle el atributo hace que Explorer relea su desktop.ini
$c = Get-Item -LiteralPath $j; $c.Attributes = $c.Attributes -band -bnot [IO.FileAttributes]::ReadOnly; [Avisar]::Uno(0x0800, $j); [Avisar]::Uno(0x2000, $j); Start-Sleep -Milliseconds 700
$c.LastWriteTime = Get-Date      # la miniatura guardada de una carpeta vale mientras no cambie su fecha
$c.Attributes = $c.Attributes -bor [IO.FileAttributes]::ReadOnly; [Avisar]::Uno(0x0800, $j)
foreach ($d in @(Get-Item -LiteralPath $j) + @(Get-ChildItem -LiteralPath $j -Directory)) { [Avisar]::Uno(0x1000, $d.FullName); [Avisar]::Uno(0x2000, $d.FullName); $n++ }
foreach ($d in Get-ChildItem -LiteralPath $j -Directory | Where-Object { $_.Name -match '^(01|02|03|04|05|07|10) - ' }) {
    foreach ($f in Get-ChildItem -LiteralPath $d.FullName -Recurse -File) { [Avisar]::Uno(0x2000, $f.FullName); $n++ }
}
[Avisar]::Todo(); "avisados: $n; F5 del Escritorio: $([Avisar]::F5())"
