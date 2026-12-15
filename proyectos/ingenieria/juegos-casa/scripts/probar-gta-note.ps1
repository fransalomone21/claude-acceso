# Prueba de instalar-gta-note.ps1 EN LA PC, en una carpeta aparte (2026-12-15). Antes: gta-a-la-note.ps1 -Seco.
# El juego entero no entra dos veces en la PC, asi que hay dos listas: la de verdad (tiene que decir NO ENTRA y no bajar
# nada) y una recortada (todo VODKA, los ajustes y un archivo grande del juego), que se instala de punta a punta.
# No prueba: el cable de la note, los sombreadores ni el juego en pantalla. Sale 0 si todo da lo esperado.
param([int]$Puerto = 8137)
$aca = $PSScriptRoot
$T = (Resolve-Path (Join-Path $aca '..\inventario\gta-a-la-note')).Path
$C = Join-Path $env:TEMP ('probar-gta-note-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory -Force $C | Out-Null
$fallas = 0; $casos = 0; $procs = @()
function Esperar($cond, $que) { $script:casos++; if ($cond) { "  OK   $que" } else { "  ROJO $que"; $script:fallas++ } }
function Servir($man, $puerto) {
    $script:procs += Start-Process (Get-Command python).Source -PassThru -WindowStyle Hidden -ArgumentList @("`"$aca\servir_carpetas.py`"", '--manifiesto', "`"$man`"",
        '--ip', '127.0.0.1', '--puerto', $puerto, '--permitir', '127.0.0.1', '--extra', "`"traer.ps1=$T\traer.ps1`"")
    Start-Sleep -Seconds 2
}
function Correr($puerto, $raiz) {
    $script:sal = & powershell -NoProfile -ExecutionPolicy Bypass -File "$aca\instalar-gta-note.ps1" -Servidor "http://127.0.0.1:$puerto" -Raiz $raiz
    $script:rc = $LASTEXITCODE
}
try {
    $todo = Get-Content "$T\manifiesto.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    "la lista de verdad:"
    $n = @($todo.archivos | Where-Object destino -like '*\_game\*')
    $real = @(Get-ChildItem 'C:\Games\Grand Theft Auto VI\_game' -Recurse -File -Force)
    Esperar ($n.Count -eq $real.Count -and ($n | Measure-Object tam -Sum).Sum -eq ($real | Measure-Object Length -Sum).Sum) "el juego va entero ($($n.Count) archivos)"
    Esperar (-not ($todo.archivos | Where-Object { $_.destino -match 'VODKA\\(cache|data|webview|logs)\\|VODKA\\launcher' })) 'no viajan sombreadores, ni la partida sobre su lugar'
    Servir "$T\manifiesto.json" $Puerto
    Correr $Puerto "$C\lleno"
    if ((Get-PSDrive C).Free -lt 229GB) {
        Esperar ($rc -eq 2 -and "$sal" -match 'NO ENTRA' -and -not (Test-Path "$C\lleno")) "sin lugar: frena con 2 y no baja nada ($rc)"
    } else { '  (sin medir: en esta PC ahora entra)' ; $casos++ }

    "la lista recortada, de punta a punta:"
    $grande = $n | Sort-Object { [math]::Abs($_.tam - 2.6GB) } | Select-Object -First 1
    $corta = @($todo.archivos | Where-Object destino -notlike '*\_game\*') + $grande
    [IO.File]::WriteAllText("$C\corta.json", (@{ archivos = $corta } | ConvertTo-Json -Depth 4 -Compress), (New-Object Text.UTF8Encoding $false))
    Servir "$C\corta.json" ($Puerto + 1)
    $t = Measure-Command { Correr ($Puerto + 1) "$C\note" }
    Esperar ($rc -eq 0 -and "$sal" -match 'VODKA contesta: .*0\.7\.5') "instala y vodka.exe de la copia contesta 0.7.5 ($rc)"
    '       {0:N1} GB en {1:N0} s = {2:N0} MB/s, con la verificacion' -f (($corta | Measure-Object tam -Sum).Sum/1GB), $t.TotalSeconds, (($corta | Measure-Object tam -Sum).Sum/1MB/$t.TotalSeconds)
    $V = "$C\note\C\Games\GTA VI - VODKA"
    $ini = Get-Content "$V\data\7952987A\settings.ini" -Raw; $conf = Get-Content "$V\launcher-config.json" -Raw | ConvertFrom-Json
    Esperar ($conf.launch.console -eq 'series-s' -and $conf.launch.resolution -eq '1920x1080' -and $ini -match '(?m)^frame_rate = 30') 'quedo con los valores de la note'
    $confPC = Get-Content 'C:\Games\GTA VI - VODKA\launcher-config.json' -Raw | ConvertFrom-Json
    Esperar ($confPC.launch.console -eq 'series-x' -and $confPC.launch.resolution -eq '2560x1440') 'y la PC sigue con los suyos'
    $a = @(Get-ChildItem 'C:\Games\GTA VI - VODKA\data\7952987A\saves' -Recurse -File | Get-FileHash | ForEach-Object Hash); $b = @(Get-ChildItem "$V\data\7952987A\saves" -Recurse -File | Get-FileHash | ForEach-Object Hash)
    Esperar ($a.Count -gt 0 -and -not (Compare-Object $a $b)) "la partida llego igual ($($b.Count) archivos)"

    "correrla de nuevo despues de jugar alla:"
    $s = Get-ChildItem "$V\data\7952987A\saves" -Recurse -File | Select-Object -First 1
    Set-Content -LiteralPath $s.FullName 'jugado en la note' -NoNewline
    Correr ($Puerto + 1) "$C\note"
    Esperar ($rc -eq 0 -and (Get-Content -LiteralPath $s.FullName -Raw) -eq 'jugado en la note') 'no pisa la partida de la note'
} finally { $procs | ForEach-Object { Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue }; Remove-Item -LiteralPath $C -Recurse -Force -ErrorAction SilentlyContinue }
if ($casos -lt 8) { "PRUEBA: solo corrieron $casos de 8: algo revento antes"; $sal | Select-Object -Last 15; exit 1 }
if ($fallas) { "PRUEBA: $fallas de $casos en rojo"; $sal | Select-Object -Last 15; exit 1 } else { "PRUEBA: $casos de $casos en verde"; exit 0 }
