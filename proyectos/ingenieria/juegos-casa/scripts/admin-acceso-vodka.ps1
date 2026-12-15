# admin-acceso-vodka.ps1 -- el acceso "GTA VI (VODKA)" del Escritorio publico pasa a abrir vodka-jugar.cmd (2026-12-15)
#
# Pide admin porque el Escritorio publico solo lo escriben los administradores. Solo toca ese acceso.
# Volver atras: copiar el .lnk de C:\Games\_respaldos\vodka-config-2026-12-15-pre075. Informe en C:\Games\_registros.
$lnk = 'C:\Users\Public\Desktop\GTA VI (VODKA).lnk'
$sh = New-Object -ComObject WScript.Shell
$a = $sh.CreateShortcut($lnk)
$a.TargetPath = 'C:\Games\_herramientas\vodka-jugar.cmd'
$a.Arguments = ''
$a.WorkingDirectory = 'C:\Games\GTA VI - VODKA'
$a.WindowStyle = 7
$a.Save()
$b = $sh.CreateShortcut($lnk)
"$(Get-Date -Format s) destino: $($b.TargetPath) | icono: $($b.IconLocation)" | Out-File 'C:\Games\_registros\acceso-vodka.txt' -Encoding ascii
