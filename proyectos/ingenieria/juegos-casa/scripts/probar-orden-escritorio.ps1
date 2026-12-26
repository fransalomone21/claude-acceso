# Prueba de ordenar-escritorio.ps1 en una caja aislada (nunca toca un Escritorio de verdad). Cada decision tiene su caso
# que se mueve y su caso que se queda, mas el deshacer. -ConMutantes rompe una regla por vez en una copia del guion: el
# caso de esa regla tiene que dar rojo. Sale 0 si todo da lo esperado, 1 si no.
param([string]$Guion = (Join-Path $PSScriptRoot 'ordenar-escritorio.ps1'), [switch]$ConMutantes)
$raiz = Join-Path ([IO.Path]::GetTempPath()) ('probar-escritorio-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$casaP = Join-Path $raiz 'mio'; $pub = Join-Path $raiz 'publico'; $progs = Join-Path $raiz 'programas'
$ws = New-Object -ComObject WScript.Shell
New-Item -ItemType Directory -Force "$casaP\Herramientas", "$casaP\Juegos\01 - Juegos de PC", "$casaP\Juegos\06 - Friv 2010", "$casaP\_PLANO", "$casaP\Una carpeta mia", $pub, $progs | Out-Null
foreach ($n in 'nuevo', 'ya-esta', 'fijo', 'solo-en-friv') { Set-Content (Join-Path $progs "$n.exe") $n -NoNewline }
function Acceso($donde, $destino, $arg = '') { $l = $ws.CreateShortcut($donde); $l.TargetPath = $destino; $l.Arguments = $arg; $l.Save() }
Acceso "$pub\Programa nuevo.lnk" "$progs\nuevo.exe"
Acceso "$pub\Repetido.lnk" "$progs\ya-esta.exe"; Acceso "$casaP\Juegos\01 - Juegos de PC\El juego.lnk" "$progs\ya-esta.exe"
Acceso "$casaP\Otro perfil.lnk" "$progs\ya-esta.exe" '--otro'                 # mismo programa, otros argumentos: NO es repetido
Acceso "$casaP\De Friv.lnk" "$progs\solo-en-friv.exe"; Acceso "$casaP\Juegos\06 - Friv 2010\x.lnk" "$progs\solo-en-friv.exe"
Acceso "$casaP\Roto.lnk" "$progs\no-existe.exe"
Acceso "$casaP\Fijo.lnk" "$progs\fijo.exe"                                      # regla 'queda'
Acceso "$casaP\Fijo roto.lnk" "$progs\se-borro.exe"                             # regla 'queda', pero no abre nada
Set-Content "$casaP\Juego nuevo.url" "[InternetShortcut]`r`nURL=steam://rungameid/999999"
Set-Content "$casaP\viejo.zip" 'v'; (Get-Item "$casaP\viejo.zip").LastWriteTime = (Get-Date).AddDays(-30)
Set-Content "$casaP\de-hoy.txt" 'h'
Set-Content "$casaP\mundo-respaldo.zip" 'm'
Set-Content "$casaP\Una carpeta mia\adentro.txt" 'a'
@('patron;destino;motivo', '^Fijo;queda;lo de todos los dias', '(?i)respaldo.*\.zip$;{casa}\00 - Personal\Respaldos;respaldo') | Set-Content "$casaP\_PLANO\reglas-escritorio.csv" -Encoding UTF8
function Lista { @(Get-ChildItem $casaP, $pub -Recurse -File | Where-Object { $_.FullName -notmatch '_PLANO' } | ForEach-Object { $_.FullName } | Sort-Object) }
Set-Content "$casaP\Herramientas\un programa.exe" 'x'                            # en Herramientas hay programas, no solo accesos
$antes = Lista
$Q = "$casaP\_CUARENTENA - candidatos a borrar"
$fallas = 0; $casos = 0
function Esperar($c, $que) { $script:casos++; if ($c) { "  OK   $que" } else { "  ROJO $que"; $script:fallas++ } }
$Error.Clear()
$sal = & $Guion -Escritorios @($casaP, $pub) -Casa $casaP 2>$null | Out-String
Esperar (-not @($Error | Where-Object { "$_" -match '\.lnk' }).Count) 'no lee como acceso lo que no es un acceso'
Esperar (Test-Path "$casaP\Herramientas\Programa nuevo.lnk") 'programa nuevo del Escritorio publico: a Herramientas'
Esperar (Test-Path "$Q\Accesos repetidos\Repetido.lnk") 'acceso que ya esta en Juegos: a repetidos'
Esperar (Test-Path "$casaP\Herramientas\Otro perfil.lnk") 'mismo programa con otros argumentos: no es repetido'
Esperar (Test-Path "$casaP\Herramientas\De Friv.lnk") 'lo que solo esta en Friv no cuenta como repetido'
Esperar (Test-Path "$Q\Accesos rotos\Roto.lnk") 'acceso que no abre nada: a rotos'
Esperar (Test-Path "$casaP\Fijo.lnk") 'lo de todos los dias se queda'
Esperar (Test-Path "$Q\Accesos rotos\Fijo roto.lnk") 'lo de todos los dias, si no abre nada, no se queda'
Esperar ((Test-Path "$casaP\Juego nuevo.url") -and $sal -match 'JUEGO SIN LUGAR: Juego nuevo') 'juego que el indice no tiene: se queda y avisa'
Esperar (Test-Path "$casaP\00 - Personal\Del Escritorio\viejo.zip") 'archivo viejo suelto: a Personal'
Esperar (Test-Path "$casaP\de-hoy.txt") 'archivo de esta semana: se queda'
Esperar (Test-Path "$casaP\00 - Personal\Respaldos\mundo-respaldo.zip") 'regla de Fran gana sobre la edad'
Esperar (Test-Path "$casaP\Una carpeta mia\adentro.txt") 'las carpetas no se tocan'
$c = Get-ChildItem "$casaP\_PLANO" -Directory -Filter 'escritorio-*' | Select-Object -First 1
if ($c) { & (Join-Path $c.FullName 'deshacer.ps1') | Out-Null }
$despues = Lista
Esperar ($c -and -not (Compare-Object $antes $despues)) "deshacer: los $($antes.Count) archivos vuelven a su lugar"
"casos: $casos | rojos: $fallas"
if ((Split-Path $raiz -Leaf) -like 'probar-escritorio-*') { [IO.Directory]::Delete($raiz, $true) }
if ($ConMutantes) {
    $sano = Get-Content -LiteralPath $Guion -Raw -Encoding UTF8
    foreach ($m in @(
            @{ n = 'no mira si el destino existe'; a = 'vivo = (-not $t -or (Test-Path -LiteralPath $t))'; b = 'vivo = $true'; caso = 'a rotos' },
            @{ n = 'compara sin los argumentos'; a = '("$t|$($l.Arguments)")'; b = '("$t|")'; caso = 'otros argumentos' },
            @{ n = 'no ve lo que ya esta'; a = '$hay.ContainsKey($a.clave)'; b = '$false'; caso = 'a repetidos' },
            @{ n = 'cuenta tambien lo de Friv'; a = '(06|08|09)'; b = '(08|09)'; caso = 'solo esta en Friv' },
            @{ n = 'lee cualquier archivo como acceso'; a = '-ErrorAction SilentlyContinue | Where-Object { $_.Extension -in ''.lnk'', ''.url'' }'; b = '-ErrorAction SilentlyContinue'; caso = 'no es un acceso' },
            @{ n = 'mueve lo de hoy'; a = '.AddDays(-$Dias)'; b = '.AddDays(1)'; caso = 'de esta semana' })) {
        if ($sano.IndexOf($m.a) -lt 0) { "  MUTANTE NO APLICA: $($m.n)"; $fallas++; continue }
        $p = Join-Path $PSScriptRoot ('_mutante-' + [guid]::NewGuid().ToString('N').Substring(0, 6) + '.ps1')
        [IO.File]::WriteAllText($p, $sano.Replace($m.a, $m.b), (New-Object Text.UTF8Encoding $true))
        # en su propio proceso: adentro de un try, un error del mutante cortaba la prueba y se leia como "no lo ve"
        try { $o = @(powershell -NoProfile -ExecutionPolicy Bypass -File $PSCommandPath -Guion $p) } finally { Remove-Item -LiteralPath $p -Force }
        $visto = @($o | Where-Object { $_ -match '^\s+ROJO' -and $_ -match $m.caso })
        if ($visto) { "  mutante '$($m.n)': ROJO como debe ($($visto[0].Trim()))" } else { "  mutante '$($m.n)': NO LO VE"; $fallas++ }
    }
}
exit $(if ($fallas) { 1 } else { 0 })
