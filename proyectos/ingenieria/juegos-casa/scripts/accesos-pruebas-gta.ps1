# accesos-pruebas-gta.ps1 -- pone en el Escritorio publico (lo ve Juegos) un acceso para cada runner de prueba del GTA VI.
# Pide admin (el Escritorio publico es solo de administradores). No ejecuta ningun runner.
# Para sacarlos: borrar los tres .lnk "GTA VI (... prueba)" del Escritorio publico.
$pub = 'C:\Users\Public\Desktop'
$ico = 'C:\Games\_herramientas\gta6-2.ico'
$ws = New-Object -ComObject WScript.Shell
$lista = @(
    @{ n = 'GTA VI (Gimzzy, prueba)';   t = 'C:\Games\GTA VI - Gimzzy\GimzzyLarp.exe'; d = 'C:\Games\GTA VI - Gimzzy' },
    @{ n = 'GTA VI (Dagorhir, prueba)'; t = 'C:\Games\GTA VI - Dagorhir\jugar.cmd';    d = 'C:\Games\GTA VI - Dagorhir' },
    @{ n = 'GTA VI (MiniXS, prueba)';   t = 'C:\Games\GTA VI - MiniXS\jugar.cmd';      d = 'C:\Games\GTA VI - MiniXS' }
)
foreach ($x in $lista) {
    $l = $ws.CreateShortcut((Join-Path $pub ($x.n + '.lnk')))
    $l.TargetPath = $x.t; $l.WorkingDirectory = $x.d
    if (Test-Path $ico) { $l.IconLocation = $ico }
    $l.Save()
}
Get-ChildItem $pub -Filter 'GTA VI*' | ForEach-Object { $_.Name } | Out-File 'C:\Games\_registros\accesos-pruebas.txt' -Encoding ascii
