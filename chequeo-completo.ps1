# chequeo-completo.ps1 -- TODA la bateria de verificadores del sistema, en un comando.
#
# POR QUE EXISTE
#   Hasta el 2026-08-29 la bateria eran siete scripts sueltos, cada uno
#   nombrado en una linea distinta de CLAUDE.md, y correrlos dependia de que
#   alguien se acordara. Eso no es una regla: es una intencion (la misma
#   razon por la que existe cascada.ps1). Peor todavia, la unica capa que
#   avisaba era el HANDOFF de la sesion anterior -- o sea, el estado del
#   sistema dependia de un texto escrito por otra sesion en vez de medirse.
#
#   Una regla que se incumple no se escribe mas fuerte: se le agrega el flujo
#   de informacion que falta (Meadows). El flujo que faltaba es este comando,
#   y el hook SessionStart que corre su mitad rapida y EMITE EL RESULTADO.
#
# LAS DOS CAPAS, Y POR QUE ESTAN SEPARADAS  (medido el 2026-08-29)
#   medidores    7,0 s   miden el estado. No escriben nada. Corren en CADA
#                        arranque, por el hook: entran en el timeout.
#   saboteadores 96,2 s  rompen cada alarma a proposito y exigen el rojo.
#                        Escriben y restauran archivos reales. NO entran en
#                        un arranque: van por ANTIGUEDAD, y el hook avisa
#                        cuando se pasaron de viejos.
#
#   Los saboteadores son los que hacen que los medidores valgan algo: un
#   chequeo que nunca fallo esta sin verificar. Por eso no alcanza con
#   correr la capa rapida y darse por servido.
#
# USO
#   .\chequeo-completo.ps1                  las dos capas (~103 s)
#   .\chequeo-completo.ps1 -SoloMedidores   la capa rapida (~7 s)
#   .\chequeo-completo.ps1 -Compacto        una linea por chequeo, sin cuerpo
#
# Sale con codigo 1 si algo esta en rojo.
# Sin acentos a proposito: la consola de Windows lo lee como cp1252.

[CmdletBinding()]
param(
    [switch]$SoloMedidores,
    [switch]$SoloSaboteadores,
    [switch]$Compacto,
    [int]$DiasSaboteadores = 7,
    # > 0: los medidores corren EN PARALELO y a los N segundos se entrega lo
    # que termino y se NOMBRA lo que no. Lo usa el hook de arranque (T1 de
    # arquitectura-se): en serie tardaban ~58 s contra un timeout de 60 y el
    # harness se corto en 13 de 30 sesiones -- y un hook cortado no entrega
    # NADA, ni lo que ya habia medido.
    [int]$FechaLimite = 0,
    # Con -FechaLimite: el instante ABSOLUTO (ISO 8601) en que se corta, en vez
    # de "N segundos desde que este script arranca". Lo pasa el hook de
    # arranque contado desde que ARRANCO EL HOOK: el 2026-10-29 la maquina
    # arranco 7 veces mas lenta (hooks triviales de 7,6 s), los dos arranques
    # de PowerShell se comieron ~14 s antes de que corriera el reloj de 40, y el
    # hook llego a 60,8 s contra 60 de timeout: el harness no entrego nada.
    [string]$Hasta = ''
)

$ErrorActionPreference = 'Stop'
$raiz  = $PSScriptRoot
$sello = Join-Path $raiz '.claude\ultimo-chequeo.json'

$medidores = @(
    @{ nombre = 'estructura del repo';      cmd = '.\verificar-estructura.ps1' }
    @{ nombre = 'perfil global instalado';  cmd = '.\perfil-global\verify-install.ps1' }
    @{ nombre = 'triage de lecciones';      cmd = 'python perfil-global\herramientas\aprender.py sin-triage' }
    # Bimodal, medido el 2026-09-28: 10-11 s o 45-46 s, corriendo SOLO. Con
    # -FechaLimite 40 el modo lento sale "SIN MEDIR", que es lo que tiene que
    # decir. (La sonda S3 de T1 lo atribuyo a correr junto al de abajo; corrido
    # solo tambien tarda 45: la causa es otra y no esta medida.)
    @{ nombre = 'apuntes publicados en Drive'; cmd = '.\publicar-apuntes.ps1 -Verificar' }
    # El de arriba mide si lo que esta en el REPO llego a Drive. Este mide lo
    # de al lado y no se solapa: si algo en Drive quedo PUBLICO POR LINK donde
    # no corresponde. Un verificador solo ve donde vive -- el publicador mira
    # el repo, asi que no podia ver los dos informes del grupo que estuvieron
    # publicos 25 dias sin estar declarados en ningun lado. 5 s.
    @{ nombre = 'estructura y permisos de Drive'; cmd = '.\verificar-drive.ps1' }
    # Con una sola maquina este medidor no tenia sentido: no habia otra copia
    # que pudiera estar mas adelante. Con dos, abrir una sesion sobre un arbol
    # atrasado es la falla nueva, y es de las que no duelen el mismo dia.
    @{ nombre = 'sincronia con origin';     cmd = '.\verificar-sincronia.ps1' }
    # La senal de desuso (criterio C6 del trade study de arquitectura-se).
    # Una matriz de cumplimiento se deja de usar por el camino comodo: marcar
    # 'recortado' y dejar la justificacion vacia. Nadie miente, nadie discute,
    # y la disciplina se evapora sin dejar rastro, porque ahi el silencio es el
    # DEFAULT. Va en la capa rapida a proposito: es de las que no duelen el
    # mismo dia.
    @{ nombre = 'restas de las matrices';   cmd = 'python perfil-global\herramientas\medir-matriz.py' }
    # Pieza P4: un criterio de salida sin su medidor es una intencion, y el
    # medidor escrito DESPUES se elige sabiendo que resultado se quiere.
    @{ nombre = 'certificacion de las fases'; cmd = 'python perfil-global\herramientas\medir-fase.py' }
    # T1 de arquitectura-se: el harness corta cada hook a 10 000 caracteres y
    # la sesion ve 2 000; un hook que pasa su timeout no entrega nada. Mide lo
    # emitido (corriendo los hooks) y lo que el harness hizo (transcripts).
    # ~3,5 s. No se mide a si mismo en bucle: ver MEDIR_INYECCION en el script.
    @{ nombre = 'presupuesto de inyeccion';  cmd = 'python perfil-global\herramientas\medir-inyeccion.py' }
    # T11 de arquitectura-se: la puerta de la cascada. Mide que el catalogo resuelva contra el disco (rutas,
    # secciones, que cada rango entre en una lectura, que cada proyecto tenga entrada) Y que la puerta este
    # REGISTRADA en settings.json: un freno desinstalado es la forma de fallar que nadie mira.
    @{ nombre = 'catalogo de la cascada';    cmd = 'python .claude\hooks\cascada_puerta.py --verificar' }
    # Lo que una sesion NUEVA de la nube recibe: cada repo (claude-acceso, perfil-global y los propios de MAPA.md
    # seccion 2) commiteado y pusheado, y la memoria de la PC espejada en perfil-global/memoria. Nacio el
    # 2026-10-06 con cinco rojos que nadie veia (dos repos sin pushear, el nucleo sin commitear, 43 memorias).
    @{ nombre = 'listo para la nube';        cmd = 'python .claude\nube\estado-nube.py' }
    # El papel que define el telescopio (2026-10-07): la traza cierra y el GtWR da 0 VIOLA. Un requisito que
    # alguien edita mal se ve al abrir la sesion siguiente, no en la SRR.
    @{ nombre = 'requisitos del telescopio';  cmd = 'python proyectos\ingenieria\telescopio\docs\verificar-requisitos.py' }
    # T20 de arquitectura-se (L1-06, L2-DIV-01..05; ley de Fran: cero divergencias): cada dato vigente de
    # .claude\datos.json con UN dueno; una copia vista que difiere, o un puntero que copia el valor, es ROJO con el
    # dato, el dueno y la copia. Falla cerrado. ~0,3 s.
    @{ nombre = 'cero divergencias';          cmd = 'python divergencias.py' }
    # T16 de arquitectura-se (L1-11, L2-MVR-01..10): cada proyecto con prueba de requisitos corre su prueba; ROJO si la
    # cadena se rompe (ID que no existe, evidencia sin puntero, prueba que revienta o calla) o si la matriz escrita
    # quedo vieja contra el resultado de hoy. Una FALLA de diseno NO es rojo: se ve al entrar. ~1 s.
    @{ nombre = 'matriz de verificacion';     cmd = 'python matriz-verificacion.py --verificar' }
    # T18 de arquitectura-se (L1-17/18, L2-RET-07..09): ROJO si hay vinetas vencidas (20 sesiones auditadas sin uso) y
    # nadie paso desde la ultima auditada, si una retirada se volvio a usar, o si el sensor quedo ciego. Lee los
    # transcripts por el registro de usos (que conserva lo que la app borra). ~8 s la primera vez, ~0,4 s despues.
    @{ nombre = 'el metodo retira (T18)';     cmd = 'python perfil-global\herramientas\retiro.py verificar' }
    # DA-013 de arquitectura-se: cada cita en cursiva del libro de bolsillo (nucleo-ise.md, alcance-como-se-escribe.md)
    # tiene que estar en un destilado de pilares/, que a su vez se mide contra el PDF. El libro es lo que la puerta
    # hace leer SIEMPRE y era el unico texto del metodo sin medidor contra su fuente. ~0,5 s.
    @{ nombre = 'el libro contra sus fuentes'; cmd = 'python perfil-global\herramientas\verificar-libro.py' }
    @{ nombre = 'registros de problemas (DA-080)'; cmd = 'python problemas.py verificar' }
    # DA-065: cada seccion de un destilado del libro que trata el tema de un concepto (requisitos, alcance) cae en lo
    # que ese concepto hace leer, o esta declarada afuera con motivo. El App. C vivia en el glosario y no llegaba. ~1 s.
    @{ nombre = 'el mapa de lecturas';        cmd = 'python mapa-lecturas.py' }
    # T19, pieza D (L2-USO-06/07): ROJO si un registro del lazo de uso trae un renglon roto o si un retiro aprobado por
    # Fran sigue exigido en una sesion posterior. Las propuestas pendientes NO son rojo: las decide Fran y las imprime
    # la cascada al declarar (L2-USO-02). ~0,2 s.
    @{ nombre = 'el lazo de uso (T19)';       cmd = 'python uso-lecturas.py verificar' }
)

$saboteadores = @(
    @{ nombre = 'saboteador de la estructura';   cmd = '.\probar-verificador.ps1' }
    @{ nombre = 'saboteador de los frenos';      cmd = '.\probar-hooks.ps1' }
    @{ nombre = 'saboteador del guardia fanout'; cmd = '.\perfil-global\probar-guardia-fanout.ps1' }
    @{ nombre = 'saboteador del triage';         cmd = '.\perfil-global\probar-chequeo-lecciones.ps1' }
    @{ nombre = 'saboteador del ASCII puro';    cmd = '.\perfil-global\probar-chequeo-ascii.ps1' }
    @{ nombre = 'saboteador del desuso';      cmd = '.\perfil-global\probar-medidor-matriz.ps1' }
    @{ nombre = 'saboteador del molde de fase'; cmd = '.\perfil-global\probar-medidor-fase.ps1' }
    @{ nombre = 'saboteador del heredoc';    cmd = '.\perfil-global\probar-guardia-heredoc.ps1' }
    @{ nombre = 'saboteador de la inyeccion'; cmd = '.\perfil-global\probar-medir-inyeccion.ps1' }
    @{ nombre = 'saboteador del hook al paso'; cmd = '.\perfil-global\probar-al-paso.ps1' }
    @{ nombre = 'saboteador del publicador';      cmd = '.\probar-publicacion.ps1' }
    @{ nombre = 'saboteador de Drive';            cmd = '.\probar-verificar-drive.ps1' }
    @{ nombre = 'saboteador de la sincronia';     cmd = '.\probar-sincronia.ps1' }
    @{ nombre = 'saboteador de la cascada';       cmd = '.\probar-cascada.ps1' }
    @{ nombre = 'saboteador de nuevo-proyecto';   cmd = '.\probar-nuevo-proyecto.ps1' }
    @{ nombre = 'saboteador de la puerta';        cmd = 'python .claude\hooks\cascada_puerta.py --autotest' }
    @{ nombre = 'saboteador de fase_activa';      cmd = 'python .claude\hooks\fase_activa.py --autotest' }
    # El chequeo del GtWR tenia saboteador y nadie lo corria solo; el 2026-10-07 aparecio ciego a las tildes.
    @{ nombre = 'saboteador del GtWR';            cmd = '.\perfil-global\pilares\incose-gtwr\probar-verificar-requisito.ps1' }
    @{ nombre = 'saboteador de los requisitos';   cmd = 'python proyectos\ingenieria\telescopio\docs\verificar-requisitos.py --autotest' }
    # El bash de Git, no 'bash' a secas: en PowerShell 'bash' es el alias de WSL de WindowsApps.
    @{ nombre = 'saboteador de traer-perfil';     cmd = '& "$env:ProgramFiles\Git\bin\bash.exe" .claude/nube/traer-perfil.sh --probar' }
    # El simulacro (lo que la puerta exige, contra un clon armado desde GitHub) y el saboteador de estado-nube.
    # Lentos (~10 y ~20 s): van aca y no en el arranque.
    @{ nombre = 'simulacro de la nube';           cmd = 'python .claude\nube\estado-nube.py --simular' }
    @{ nombre = 'saboteador de estado-nube';      cmd = 'python .claude\nube\estado-nube.py --probar' }
    # La auditoria tenia --autotest y no estaba aca: su ceguera a los repos propios duro dos dias (2026-10-09).
    @{ nombre = 'saboteador de la auditoria';     cmd = 'python auditar-sesion.py --autotest' }
    @{ nombre = 'saboteador de divergencias';     cmd = 'python probar-divergencias.py' }
    # T16: el autotest del medidor (14 casos), sus tres mutantes, y el sabotaje de la prueba del telescopio (una prueba
    # que siempre dice PASA no prueba: con la base angosta L1-13 y L1-14 tienen que caer).
    @{ nombre = 'saboteador de la matriz';        cmd = 'python matriz-verificacion.py --autotest' }
    @{ nombre = 'mutantes de la matriz (T16)';    cmd = 'python proyectos\ingenieria\arquitectura-se\probar-t16.py' }
    @{ nombre = 'sabotaje de la prueba del telescopio'; cmd = 'node proyectos\ingenieria\telescopio\docs\probar-requisitos.js --sabotaje' }
    # T17: la puerta desenganchada de los conectores (o con un matcher que no atrapa un id real) da ROJO en --verificar.
    # Los casos de la puerta y sus 4 mutantes estan en su autotest (caso 19).
    @{ nombre = 'conectores bajo la puerta (T17)'; cmd = 'python proyectos\ingenieria\arquitectura-se\probar-t17.py' }
    # T15: el renglon y la recurrencia de las lecciones, el costo del fan-out, la caja negra fuera de %TEMP% y el aviso
    # del concepto freno; cada pieza sana y 11 mutantes vistos en su caso.
    @{ nombre = 'el aprendizaje se cierra (T15)'; cmd = 'python proyectos\ingenieria\arquitectura-se\probar-t15.py' }
    # T18: el autotest de retiro.py (25+ casos sobre el chequeo real, git y transcripts sinteticos) y 12 mutantes de
    # retiro.py y nucleo-chequeo.py, cada uno visto en su caso. ~90 s.
    @{ nombre = 'el metodo retira (T18)';         cmd = 'python proyectos\ingenieria\arquitectura-se\probar-t18.py' }
    # DA-064: el concepto alcance sobre el catalogo y los artefactos REALES (el informe del TP, el PDP, los
    # requisitos), el verificador con un patron roto y el mutante sin 'secciones'. Los sinteticos y sus 5 mutantes,
    # en el autotest de la puerta (caso 20).
    @{ nombre = 'el libro al escribir el alcance (DA-064)'; cmd = 'python proyectos\ingenieria\arquitectura-se\probar-da064.py' }
    # DA-013 y DA-066: el medidor del libro con una palabra cambiada en una cita, la elision dada vuelta, el libro sin
    # cursivas, un archivo que falta, el corpus vacio, una cita que vive solo en el libro y la clausula de escape del
    # 2026-10-19 puesta de vuelta (y la excepcion con su quien en verde); y el libro real en verde.
    @{ nombre = 'el libro contra sus fuentes (DA-013)'; cmd = 'python perfil-global\herramientas\verificar-libro.py --autotest' }
    # DA-079: la llave fija de Typst -- cada regla ve su caso, lo bien escrito pasa, y el guardia niega el compile en rojo
    @{ nombre = 'las trampas de Typst (DA-079)'; cmd = 'python perfil-global\herramientas\lint-typst.py --sabotaje' }
    @{ nombre = 'el registro de problemas (DA-080)'; cmd = 'python problemas.py --autotest' }
    @{ nombre = 'el guardia de Typst (DA-079)';  cmd = 'python perfil-global\hooks\guardia-typst.py --autotest' }
    # DA-065: el mapa sin el App. C (tiene que salir huerfana ESA seccion), una exclusion borrada, una muerta, un
    # lo_lee mentiroso, una regex ciega y ningun concepto con temas; y el catalogo real en verde.
    @{ nombre = 'el mapa de lecturas (DA-065)'; cmd = 'python mapa-lecturas.py --autotest' }
    # Leccion 293 (herramienta): la reescritura que cambia bytes fuera del cambio, medida contra HEAD despues de cada
    # comando. Tres sabotajes (acentos dobles, '?', BOM), cuatro controles y cuatro mutantes, en un repo sintetico.
    @{ nombre = 'reescritura con encoding (293)';  cmd = 'python .claude\hooks\medir-reescritura.py --autotest' }
    # T19, piezas D y E: P12 (la quinta pregunta), P13 y la muestra de uso en la auditoria, y el lazo (uso-lecturas.py):
    # los dos autotests sanos y 14 mutantes, cada uno visto en SU caso. ~40 s.
    @{ nombre = 'el arbol: procedimiento y lazo (T19)'; cmd = 'python proyectos\ingenieria\arquitectura-se\probar-t19de.py' }
    # DA-095: el espejo de fuentes sobre un espejo local sintetico (8 casos) y 4 mutantes, cada uno visto en SU caso.
    @{ nombre = 'el espejo de fuentes (DA-095)';  cmd = 'python fuentes.py --sabotaje' }
    # DA-094: el aviso de lo sin guardar (hook Stop, se instala con el si de Fran): 7 casos y 4 mutantes.
    @{ nombre = 'el aviso de lo sin guardar (DA-094)'; cmd = 'python .claude\hooks\sin-guardar.py --sabotaje' }
)

function Correr($lista, $titulo) {
    if (-not $Compacto) { Write-Host ""; Write-Host $titulo }
    $rojos = 0
    foreach ($c in $lista) {
        $sw = [Diagnostics.Stopwatch]::StartNew()
        # Con 'Stop' (arriba), PS 5.1 convierte cada renglon de stderr de un .exe en un error que CORTA el chequeo
        # entero: el 2026-12-05 un aviso de git ('LF will be replaced by CRLF') del saboteador de traer-perfil lo
        # mato a mitad y 22 saboteadores no corrieron. La senal es el codigo de salida; stderr es detalle.
        $eapAntes = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $salida = & powershell -NoProfile -ExecutionPolicy Bypass -Command `
                        "Set-Location '$raiz'; $($c.cmd); exit `$LASTEXITCODE" 2>&1 | Out-String
            $code = $LASTEXITCODE
        } finally {
            $ErrorActionPreference = $eapAntes
        }
        $sw.Stop()

        # El codigo de salida es la senal; la salida de texto es el detalle.
        # No se lee el texto para decidir: eso ata el chequeo a la redaccion
        # de cada script y se rompe cuando alguien cambia una palabra.
        if ($code -eq 0) {
            Write-Host ("  [OK  ] {0,-32} {1,5:N1} s" -f $c.nombre, $sw.Elapsed.TotalSeconds) -ForegroundColor Green
        } else {
            Write-Host ("  [FAIL] {0,-32} {1,5:N1} s   exit={2}" -f $c.nombre, $sw.Elapsed.TotalSeconds, $code) -ForegroundColor Red
            Write-Host ("         {0}" -f $c.cmd) -ForegroundColor Red
            if (-not $Compacto) {
                foreach ($l in ($salida -split "`r?`n" | Where-Object { $_ -match '\[FAIL\]|FALLIDA|FALLA|FALLO|CIEGO|RUIDO|ALARMA|no discrimin|^MAL\s' })) {
                    Write-Host ("         {0}" -f $l.Trim()) -ForegroundColor Red
                }
            }
            $rojos++
        }
    }
    return $rojos
}

# La misma bateria, en paralelo y con fecha limite. Lo que termino se informa
# igual que en Correr; lo que no, se NOMBRA ("sin medir"), que es distinto de
# verde y distinto de rojo: no se sabe. Un arranque que se corta entero por
# timeout no dice ni eso.
function CorrerConFecha($lista, $titulo, [int]$segundos) {
    if (-not $Compacto) { Write-Host ""; Write-Host $titulo }
    $dir = Join-Path $env:TEMP ('chequeo-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    $res   = @{}
    $vivos = @{}
    $limite = if ($Hasta) { ([datetime]::Parse($Hasta, $null, 'RoundtripKind')).ToUniversalTime() }
              else { [datetime]::UtcNow.AddSeconds($segundos) }

    function Lanzar($i) {
        $script = "Set-Location '$raiz'; $($lista[$i].cmd); exit `$LASTEXITCODE"
        $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($script))
        $out = Join-Path $dir "$i.out"
        $p = Start-Process powershell -NoNewWindow -PassThru `
                -ArgumentList "-NoProfile -ExecutionPolicy Bypass -EncodedCommand $enc" `
                -RedirectStandardOutput $out -RedirectStandardError "$out.err"
        $null = $p.Handle   # sin esto, ExitCode sale vacio en PS 5.1
        $vivos[$i] = @{ p = $p; i = $i; sw = [Diagnostics.Stopwatch]::StartNew(); out = $out }
    }

    try {
        for ($i = 0; $i -lt $lista.Count; $i++) {
            if ([datetime]::UtcNow -ge $limite) { break }   # sin tiempo: lo que falta sale "no llego a arrancar"
            Lanzar $i
        }
        while ($vivos.Count -gt 0) {
            foreach ($k in @($vivos.Keys)) {
                $v = $vivos[$k]
                if (-not $v.p.HasExited) { continue }
                $v.p.WaitForExit()
                $res[$v.i] = @{ estado = 'fin'; seg = $v.sw.Elapsed.TotalSeconds; code = $v.p.ExitCode; out = $v.out }
                $vivos.Remove($k)
            }
            if ([datetime]::UtcNow -ge $limite) {
                $kills = @()
                foreach ($k in @($vivos.Keys)) {
                    $v = $vivos[$k]
                    # /T: matar powershell no mata a sus hijos (rclone, git, python)
                    # Y taskkill escribe a stderr por cada hijo que ya habia
                    # muerto: con EAP=Stop eso tiraba el chequeo entero, que
                    # es justo lo que la fecha limite existe para evitar.
                    # En PARALELO y con espera acotada: uno por uno y con -Wait,
                    # en una maquina cargada, el corte mismo se pasaba del tiempo.
                    $kills += Start-Process taskkill -ArgumentList "/T /F /PID $($v.p.Id)" -NoNewWindow -PassThru `
                        -RedirectStandardOutput (Join-Path $dir "tk$k.out") -RedirectStandardError (Join-Path $dir "tk$k.err")
                    $res[$v.i] = @{ estado = 'corte'; seg = $v.sw.Elapsed.TotalSeconds }
                }
                if ($kills) { $kills | Wait-Process -Timeout 5 -ErrorAction SilentlyContinue }
                $vivos.Clear()
                break
            }
            Start-Sleep -Milliseconds 200
        }

        $rojos = 0; $sinMedir = 0
        for ($i = 0; $i -lt $lista.Count; $i++) {
            $c = $lista[$i]; $r = $res[$i]
            if (-not $r) {
                Write-Host ("  [----] {0,-32}   SIN MEDIR: no llego a arrancar antes de los {1} s" -f $c.nombre, $segundos) -ForegroundColor Yellow
                $sinMedir++
            } elseif ($r.estado -eq 'corte') {
                Write-Host ("  [----] {0,-32} {1,5:N1} s   SIN MEDIR: cortado a los {2} s" -f $c.nombre, $r.seg, $segundos) -ForegroundColor Yellow
                $sinMedir++
            } elseif ($r.code -eq 0) {
                Write-Host ("  [OK  ] {0,-32} {1,5:N1} s" -f $c.nombre, $r.seg) -ForegroundColor Green
            } else {
                Write-Host ("  [FAIL] {0,-32} {1,5:N1} s   exit={2}" -f $c.nombre, $r.seg, $r.code) -ForegroundColor Red
                Write-Host ("         {0}" -f $c.cmd) -ForegroundColor Red
                if (-not $Compacto -and (Test-Path -LiteralPath $r.out)) {
                    foreach ($l in (Get-Content -LiteralPath $r.out | Where-Object { $_ -match '\[FAIL\]|FALLIDA|FALLA|FALLO|CIEGO|RUIDO|ALARMA|no discrimin|^MAL\s' })) {
                        Write-Host ("         {0}" -f $l.Trim()) -ForegroundColor Red
                    }
                }
                $rojos++
            }
        }
        if ($sinMedir -gt 0) {
            Write-Host ("  {0} medidor(es) SIN MEDIR en este arranque: no es verde. A mano:  .\chequeo-completo.ps1 -SoloMedidores" -f $sinMedir) -ForegroundColor Yellow
        }
        return @{ rojos = $rojos; sinMedir = $sinMedir }
    } finally {
        Remove-Item -LiteralPath $dir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

function LeerSello {
    if (-not (Test-Path -LiteralPath $sello)) { return $null }
    try { return (Get-Content -LiteralPath $sello -Raw -Encoding UTF8 | ConvertFrom-Json) }
    catch { return $null }   # sello ilegible se trata como ausente: falla CERRADO
}

function EscribirSello($capa, $verde) {
    $s = LeerSello
    $o = [ordered]@{}
    if ($s) { foreach ($p in $s.PSObject.Properties) { $o[$p.Name] = $p.Value } }
    $o[$capa] = [ordered]@{ fecha = (Get-Date -Format 'yyyy-MM-dd'); verde = [bool]$verde }
    $o | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $sello -Encoding UTF8
}

# Antiguedad de la capa lenta. Un sello ausente o ilegible cuenta como
# "nunca se corrio": se avisa, no se calla.
function EstadoSaboteadores {
    $s = LeerSello
    if (-not $s -or -not $s.saboteadores) {
        return @{ texto = 'NUNCA se corrieron (o el sello no se puede leer)'; viejo = $true }
    }
    $d = (New-TimeSpan -Start ([datetime]$s.saboteadores.fecha) -End (Get-Date)).Days
    if (-not $s.saboteadores.verde) {
        return @{ texto = ("la ultima corrida ({0}, hace {1} dia(s)) quedo EN ROJO" -f $s.saboteadores.fecha, $d); viejo = $true }
    }
    if ($d -gt $DiasSaboteadores) {
        return @{ texto = ("corridos hace {0} dia(s) -- pasaron los {1} de tolerancia" -f $d, $DiasSaboteadores); viejo = $true }
    }
    return @{ texto = ("corridos hace {0} dia(s), en verde -- al dia" -f $d); viejo = $false }
}

# ---------------------------------------------------------------------------

if (-not $Compacto) {
    Write-Host "=== chequeo completo del sistema ==="
    Write-Host "  Raiz: $raiz"
}

$rojos = 0

if (-not $SoloSaboteadores) {
    $titulo = "MEDIDORES -- que mide el estado (rapido, no escribe nada)"
    if ($FechaLimite -gt 0) {
        $rf = CorrerConFecha $medidores $titulo $FechaLimite
        $rojos += $rf.rojos
        EscribirSello 'medidores' ($rf.rojos -eq 0 -and $rf.sinMedir -eq 0)
    } else {
        $r = Correr $medidores $titulo
        $rojos += $r
        EscribirSello 'medidores' ($r -eq 0)
    }
}

if (-not $SoloMedidores) {
    $r = Correr $saboteadores "SABOTEADORES -- rompen cada alarma y exigen el rojo (lento, escribe y restaura)"
    $rojos += $r
    EscribirSello 'saboteadores' ($r -eq 0)

    # Los medidores otra vez, DESPUES de sabotear. Un saboteador que restaura
    # el archivo fuente pero deja sucio el efecto (la copia instalada, un
    # atributo, un settings.json) da verde en su propio control positivo y
    # ensucia la maquina en silencio. Eso paso de verdad el 2026-08-29:
    # probar-chequeo-lecciones dejaba "las 76 lecciones" en ~/.claude.
    # Con este segundo pase la clase entera de suciedad se ve, no solo la
    # que ya conocemos.
    # Sin guardia por -SoloSaboteadores: esa es JUSTO la corrida en la que
    # mas importa mirar si la maquina quedo limpia.
    if ($true) {
        $r2 = Correr $medidores "LIMPIEZA -- los mismos medidores, ya saboteado y restaurado"
        if ($r2 -gt 0) {
            Write-Host "  >>> Un saboteador restauro la FUENTE y no el EFECTO: la maquina quedo sucia." -ForegroundColor Red
        }
        $rojos += $r2
        EscribirSello 'medidores' ($r2 -eq 0)
    }
} else {
    $e = EstadoSaboteadores
    $color = if ($e.viejo) { 'Yellow' } else { 'DarkGray' }
    Write-Host ("  saboteadores: {0}" -f $e.texto) -ForegroundColor $color
    if ($e.viejo) {
        Write-Host "                los medidores no valen si nadie probo que discriminan:" -ForegroundColor Yellow
        Write-Host "                .\chequeo-completo.ps1 -SoloSaboteadores   (~96 s)" -ForegroundColor Yellow
    }
}

Write-Host ""
if ($rojos -gt 0) {
    Write-Host "CHEQUEO CON $rojos ROJO(S). Corregir antes de seguir con la tarea." -ForegroundColor Red
    exit 1
}
Write-Host "Chequeo OK. Ningun rojo." -ForegroundColor Green
exit 0
