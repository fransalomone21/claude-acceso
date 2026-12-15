# Prueba de compartir-carpetas.ps1 + servir_carpetas.py + traer-carpetas.ps1 en una caja aislada (127.0.0.1, puerto de
# prueba). Casos: baja todo igual (SHA-256), retoma un .parte cortado, un archivo que cambio despues del manifiesto
# NO se acepta (rojo en el traedor), y una IP que no esta en la lista recibe 403. Sale 0 si todo da lo esperado.
param([int]$Puerto = 8134)
$aca = $PSScriptRoot
$C = Join-Path $env:TEMP ("probar-compartir-" + [guid]::NewGuid().ToString('N').Substring(0,8))
$O = Join-Path $C 'origen'; $T = Join-Path $C 'trabajo'; $D = Join-Path $C 'destino'
New-Item -ItemType Directory -Force (Join-Path $O 'juegos\sub'), (Join-Path $O 'iconos') | Out-Null
$grande = New-Object byte[] (3MB); (New-Object Random 7).NextBytes($grande)
[IO.File]::WriteAllBytes((Join-Path $O 'juegos\sub\grande.dat'), $grande)
Set-Content (Join-Path $O 'juegos\a.txt') 'uno' -NoNewline; Set-Content (Join-Path $O 'juegos\b.txt') 'dos' -NoNewline
Set-Content (Join-Path $O 'iconos\fp-1.ico') 'ico' -NoNewline; Set-Content (Join-Path $O 'iconos\otro.ico') 'no' -NoNewline
[IO.File]::WriteAllBytes((Join-Path $O 'juegos\vacio.txt'), (New-Object byte[] 0))
$fallas = 0; $casos = 0; $procs = @()
function Esperar($cond, $que) { $script:casos++; if ($cond) { "  OK   $que" } else { "  ROJO $que"; $script:fallas++ } }
function Servidor($permitir) {
    & (Join-Path $aca 'compartir-carpetas.ps1') -Permitir $permitir -IP 127.0.0.1 -Puerto $Puerto -Trabajo $T -Seco `
        -Carpetas "$O\juegos=>C:\Juegos", "$O\iconos\fp-*.ico=>{ESCRITORIO}\iconos" -Leeme (Join-Path $O 'juegos\a.txt') -LeemeDestino 'C:\Juegos\LEEME.txt' | Out-Null
    $py = (Get-Command python).Source
    $p = Start-Process $py -PassThru -WindowStyle Hidden -ArgumentList @("`"$(Join-Path $aca 'servir_carpetas.py')`"", '--manifiesto', "`"$T\manifiesto.json`"",
        '--ip', '127.0.0.1', '--puerto', $Puerto, '--permitir', $permitir, '--extra', "`"traer.ps1=$T\traer.ps1`"", '--registro', "`"$T\registro.tsv`"")
    $script:procs += $p; Start-Sleep -Seconds 2; $p
}
try {
    "manifiesto:"
    $p = Servidor '127.0.0.1'
    $m = @((Get-Content "$T\manifiesto.json" -Raw | ConvertFrom-Json).archivos)
    Esperar ($m.Count -eq 6) "los 5 archivos + el LEEME, sin el .ico que no es fp-* ($($m.Count))"
    "bajada:"
    $out = & (Join-Path $aca 'traer-carpetas.ps1') -Servidor "http://127.0.0.1:$Puerto" -Raiz $D; $rc = $LASTEXITCODE
    $esc = [Environment]::GetFolderPath('Desktop') -replace '^([A-Za-z]):\\', '$1\'
    $g = Join-Path $D 'C\Juegos\sub\grande.dat'
    Esperar ($rc -eq 0) "el traedor termina en 0 ($($out | Select-Object -Last 1))"
    Esperar ((Test-Path $g) -and (Get-FileHash $g).Hash -eq (Get-FileHash (Join-Path $O 'juegos\sub\grande.dat')).Hash) 'el archivo grande llego igual (SHA-256)'
    Esperar (Test-Path (Join-Path (Join-Path $D $esc) 'iconos\fp-1.ico')) '{ESCRITORIO} se resolvio al Escritorio del que recibe'
    Esperar (((Get-Content (Join-Path $D 'C\Juegos\LEEME.txt') -Raw) -eq 'uno')) 'el LEEME viaja a su destino'
    $reg = @(Get-Content "$T\registro.tsv" -ErrorAction SilentlyContinue | ForEach-Object { $c = $_ -split "`t"; [pscustomobject]@{ ip = $c[1]; cod = $c[2]; bytes = [long]$c[4] } })
    Esperar (($reg | Where-Object { $_.ip -eq '127.0.0.1' -and $_.cod -eq '200' } | Measure-Object bytes -Sum).Sum -ge 3MB) "el registro anota quien bajo y cuanto ($($reg.Count) renglones)"
    $vacio = Join-Path $D 'C\Juegos\vacio.txt'
    Esperar ((Test-Path $vacio) -and (Get-Item $vacio).Length -eq 0) 'un archivo vacio tambien llega'
    "retomar:"
    Remove-Item $g; [IO.File]::WriteAllBytes("$g.parte", [byte[]]$grande[0..(1MB-1)])
    $out = & (Join-Path $aca 'traer-carpetas.ps1') -Servidor "http://127.0.0.1:$Puerto" -Raiz $D; $rc = $LASTEXITCODE
    Esperar ($rc -eq 0 -and (Get-FileHash $g).Hash -eq (Get-FileHash (Join-Path $O 'juegos\sub\grande.dat')).Hash -and -not (Test-Path "$g.parte")) 'un .parte cortado se completa y queda igual'
    # sin esto el caso de arriba pasaba igual con un servidor que no retoma (bajaba entero de nuevo)
    Esperar ("$out" -match 'retoma grande\.dat\.parte desde el byte 1048576 \(206\)') 'y se completo RETOMANDO desde el byte 1048576, no bajando todo de nuevo'
    "sabotaje, el origen cambia despues del manifiesto:"
    Set-Content (Join-Path $O 'juegos\b.txt') 'DOS' -NoNewline; Remove-Item (Join-Path $D 'C\Juegos\b.txt')
    $out = & (Join-Path $aca 'traer-carpetas.ps1') -Servidor "http://127.0.0.1:$Puerto" -Raiz $D; $rc = $LASTEXITCODE
    Esperar ($rc -eq 1 -and -not (Test-Path (Join-Path $D 'C\Juegos\b.txt')) -and ("$out" -match 'SIN BAJAR')) 'lo que no coincide con su huella NO se pone en su lugar, y sale 1'
    Stop-Process -Id $p.Id -Force
    "sabotaje, una IP que no esta en la lista:"
    $p = Servidor '10.147.20.6'
    foreach ($ruta in '/manifiesto.json', '/a/0', '/traer.ps1') {
        $cod = try { (Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:$Puerto$ruta").StatusCode } catch { [int]$_.Exception.Response.StatusCode }
        Esperar ($cod -eq 403) "fuera de la lista, $ruta da 403 ($cod)"
    }
    Start-Sleep -Milliseconds 500
    Esperar (@(Get-Content "$T\registro.tsv" | Where-Object { $_ -match "`t127\.0\.0\.1`t403`t" }).Count -ge 3) 'y los negados tambien quedan anotados'
    Stop-Process -Id $p.Id -Force
    "una red entera (la de casa):"
    foreach ($par in @('127.0.0.0/24', 200), @('127.0.1.0/24', 403)) {
        $p = Servidor $par[0]
        $cod = try { (Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:$Puerto/a/0").StatusCode } catch { [int]$_.Exception.Response.StatusCode }
        Esperar ($cod -eq $par[1]) "con $($par[0]) permitida, 127.0.0.1 da $($par[1]) ($cod)"
        Stop-Process -Id $p.Id -Force
    }
} finally { $procs | ForEach-Object { Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue }; Remove-Item $C -Recurse -Force -ErrorAction SilentlyContinue }
if ($casos -lt 16) { "PRUEBA: solo corrieron $casos de 16: algo revento antes"; exit 1 }
if ($fallas) { "PRUEBA: $fallas de $casos en rojo"; exit 1 } else { "PRUEBA: $casos de $casos en verde"; exit 0 }
