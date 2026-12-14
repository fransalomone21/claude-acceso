# Prueba del orden automatico en una caja aislada (nunca toca Descargas). Las cuatro ENTRADAS del mecanismo tienen
# su caso: los archivos de la bandeja (tipo, edad, contenido), lo que ya hay en la cuarentena (destino ocupado), las
# carpetas de los juegos (mod ya instalado) y la lista de lo que se conserva. Cada regla en rojo y en verde, el
# deshacer, y los que NO se tienen que mover. Sale 0 si todo da lo esperado, 1 si no.
param([string]$Caja = (Join-Path $env:TEMP ("probar-orden-" + [guid]::NewGuid().ToString('N').Substring(0,8))))
$aca = $PSScriptRoot
$B = Join-Path $Caja 'Descargas'; $Q = Join-Path $Caja 'Cuarentena'; $P = Join-Path $Caja 'Plano'; $J = Join-Path $Caja 'juego\mods'
New-Item -ItemType Directory -Force $B, $J, (Join-Path $Q 'Instaladores'), (Join-Path $B 'Un juego') | Out-Null
# (PowerShell no distingue mayusculas: una variable $viejo al lado del switch -Viejo es LA MISMA, y los archivos no se
#  envejecian. Medido en la primera corrida: 7 rojos que eran del armado, no del orden. De ahi el control de abajo.)
$fechaVieja = (Get-Date).AddDays(-30)
function Hacer($n, $txt, [switch]$Viejo) { $p = Join-Path $B $n; Set-Content -LiteralPath $p -Value $txt -NoNewline; if ($Viejo) { (Get-Item -LiteralPath $p).LastWriteTime = $fechaVieja } }
Hacer 'apunte.pdf' 'AAA' -Viejo;            Hacer 'apunte (1).pdf' 'AAA' -Viejo       # copia exacta -> la (1) va
Hacer 'otro.pdf' 'BBB' -Viejo;              Hacer 'otro (1).pdf' 'BBX' -Viejo         # mismo tamano, distinto -> quedan
Hacer 'viejo-setup.exe' 'EXE1' -Viejo;      Hacer 'nuevo-setup.exe' 'EXE2'            # el viejo va, el nuevo queda
Hacer 'lanzador.exe' 'KEEP' -Viejo                                                    # en -Conservar: queda aunque sea viejo
Set-Content (Join-Path $Q 'Instaladores\viejo-setup.exe') 'OCUPADO' -NoNewline         # destino ocupado: no se pisa
$clave = 'SETUP_X_(PASS' + '_KEY=1).zip'                                               # armado por partes
Hacer $clave 'Z1';                          Hacer 'Xk3mQp9LzR2a.7z' 'Z2'              # sospechosos, aunque sean nuevos
Hacer 'Bat6tlef6ield6.torrent' 'T1' -Viejo                                            # torrent viejo, NO sospechoso
Hacer 'mod.jar' 'JARJAR' -Viejo;            Set-Content (Join-Path $J 'mod.jar') 'JARJAR' -NoNewline   # ya instalado
Hacer 'roto.crdownload' 'R' -Viejo
Set-Content (Join-Path $B 'Un juego\juego.exe') 'J'                                    # una carpeta: no se toca
Hacer 'Parcial 1.pdf' 'P1' -Viejo;          Hacer 'Parcial 2.pdf' 'P2'                # regla de archivo: el viejo va al area
New-Item -ItemType Directory -Force $P | Out-Null
$R = Join-Path $P 'reglas-orden.csv'
@('patron;tipos;destino;motivo', '# un comentario no es una regla;.;x;x', ('(?i)parcial;(?i)^\.pdf$;' + (Join-Path $Caja 'Area\De Descargas') + ';apuntes')) | Set-Content $R -Encoding utf8

$fallas = 0; $casos = 0
function Esperar($cond, $que) { $script:casos++; if ($cond) { "  OK   $que" } else { "  ROJO $que"; $script:fallas++ } }
# precondicion: si el armado no quedo como se pidio, la prueba no mide el orden -> REVENTO, no rojo
if ((Get-Item (Join-Path $B 'viejo-setup.exe')).LastWriteTime -gt (Get-Date).AddDays(-20) -or (Get-Item (Join-Path $B 'nuevo-setup.exe')).LastWriteTime -lt (Get-Date).AddDays(-1)) {
    Remove-Item -LiteralPath $Caja -Recurse -Force; "PRUEBA: REVENTO el armado (las fechas de los archivos de prueba no quedaron como se pidio)"; exit 1 }
$plan = Join-Path $Caja 'plan.csv'
& (Join-Path $aca 'planificar-cuarentena.ps1') -Bandeja $B -Cuarentena $Q -Juegos @((Split-Path $J)) -Conservar @('lanzador.exe') -Reglas $R -Salida $plan | Out-Null
$filas = @(Import-Csv $plan -Delimiter ';')
function Caja($n) { ($filas | Where-Object { (Split-Path $_.origen -Leaf) -eq $n } | ForEach-Object { Split-Path (Split-Path $_.destino) -Leaf }) }
"plan ($($filas.Count) filas):"
Esperar ((Caja 'apunte (1).pdf') -eq 'Copias exactas') 'la copia exacta va a Copias exactas'
Esperar (-not (Caja 'apunte.pdf')) 'el original de la copia se queda'
Esperar (-not (Caja 'otro (1).pdf') -and -not (Caja 'otro.pdf')) 'mismo tamano y distinto contenido: no es copia'
Esperar ((Caja 'viejo-setup.exe') -eq 'Instaladores') 'instalador viejo a Instaladores'
Esperar (-not (Caja 'nuevo-setup.exe')) 'instalador de esta semana se queda'
Esperar (-not (Caja 'lanzador.exe')) 'lo de -Conservar se queda aunque sea un instalador viejo'
Esperar ((Caja $clave) -eq 'Sospechosos (no abrir)') 'zip con clave en el nombre: sospechoso'
Esperar ((Caja 'Xk3mQp9LzR2a.7z') -eq 'Sospechosos (no abrir)') 'nombre al azar: sospechoso'
Esperar ((Caja 'Bat6tlef6ield6.torrent') -eq 'Torrents viejos') 'torrent con nombre disfrazado: torrent viejo, no sospechoso'
Esperar ((Caja 'mod.jar') -eq 'Ya instalados en el juego') 'mod igual al instalado: Ya instalados'
Esperar ((Caja 'roto.crdownload') -eq 'Descargas rotas') 'descarga que no termino'
Esperar (-not ($filas | Where-Object { $_.origen -like '*Un juego*' })) 'las carpetas no entran al plan'
Esperar ((Caja 'Parcial 1.pdf') -eq 'De Descargas') 'regla de archivo: el apunte viejo va a su area'
Esperar (-not (Caja 'Parcial 2.pdf')) 'regla de archivo: el de esta semana se queda'

"mudanza (el doble clic, ordenar-descargas.ps1):"
$o = @{ Bandeja = $B; Cuarentena = $Q; Plano = $P; Juegos = @((Split-Path $J)); Conservar = @('lanzador.exe') }
& (Join-Path $aca 'ordenar-descargas.ps1') @o | Out-Null
$c = Get-ChildItem $P -Directory | Select-Object -First 1
Esperar (Test-Path (Join-Path $Q 'Copias exactas\apunte (1).pdf')) 'la copia quedo en la cuarentena'
Esperar ((Get-Content (Join-Path $Q 'Instaladores\viejo-setup.exe') -Raw) -eq 'OCUPADO') 'el destino ocupado no se piso'
Esperar (Test-Path (Join-Path $Q 'Instaladores\viejo-setup (2).exe')) 'el que llego despues se renombro (2)'
Esperar ((Test-Path (Join-Path $B 'nuevo-setup.exe')) -and (Test-Path (Join-Path $B 'Un juego\juego.exe'))) 'lo nuevo y la carpeta siguen en la bandeja'
Esperar ((Get-Content (Join-Path $Q 'LEEME.txt') -Raw) -match 'Copias exactas\s+1 archivos') 'el LEEME cuenta lo de cada caja'
# se comparan los NOMBRES movidos contra el plan, no la cantidad: con la cantidad, un archivo de mas y uno de menos se
# compensaban y daba verde (medido el 2026-12-13: el doble clic no recibia -Juegos ni -Conservar y nadie lo vio)
$movidos = if ($c) { @(Import-Csv (Join-Path $c.FullName 'mudanza.csv') -Delimiter ';' | ForEach-Object { Split-Path $_.origen -Leaf }) } else { @() }
$dif = Compare-Object @($filas | ForEach-Object { Split-Path $_.origen -Leaf }) $movidos
Esperar ($c -and -not $dif -and (Test-Path (Join-Path $c.FullName 'deshacer.ps1'))) "la planilla tiene exactamente lo del plan, y hay deshacer (diferencia: $($dif.InputObject -join ', '))"

"deshacer:"
Set-Content (Join-Path $B 'roto.crdownload') 'OTRO' -NoNewline        # el lugar original se ocupo despues: no se pisa
& (Join-Path $c.FullName 'deshacer.ps1') | Out-Null
Esperar (Test-Path (Join-Path $B 'apunte (1).pdf')) 'la copia volvio a la bandeja'
Esperar ((Test-Path (Join-Path $B 'viejo-setup.exe')) -and ((Get-Content (Join-Path $Q 'Instaladores\viejo-setup.exe') -Raw) -eq 'OCUPADO')) 'volvio el instalador y el que ya estaba en la cuarentena sigue ahi'
Esperar (((Get-Content (Join-Path $B 'roto.crdownload') -Raw) -eq 'OTRO') -and (Test-Path (Join-Path $Q 'Descargas rotas\roto.crdownload'))) 'deshacer no pisa lo que aparecio despues'

"dos corridas mas sobre la bandeja:"
& (Join-Path $aca 'ordenar-descargas.ps1') @o | Out-Null
& (Join-Path $aca 'ordenar-descargas.ps1') @o | Out-Null
$quedan = 'nuevo-setup.exe','otro.pdf','otro (1).pdf','apunte.pdf','lanzador.exe','roto.crdownload','Parcial 2.pdf'
$hay = @(Get-ChildItem $B -File | ForEach-Object Name)
$dif = Compare-Object $quedan $hay
Esperar (-not $dif) "en la bandeja queda exactamente lo que se queda (diferencia: $($dif | ForEach-Object { "$($_.InputObject) $($_.SideIndicator)" }))"
# roto.crdownload: el que volvio es NUEVO (escrito hoy), asi que queda por la regla de los 7 dias -- correcto

Remove-Item -LiteralPath $Caja -Recurse -Force
if ($casos -lt 24) { "PRUEBA: solo corrieron $casos casos de 24: algo revento antes"; exit 1 }
if ($fallas) { "PRUEBA: $fallas de $casos en rojo"; exit 1 } else { "PRUEBA: $casos de $casos en verde"; exit 0 }
