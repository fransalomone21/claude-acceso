# Instala The Binding of Isaac Rebirth desde el repack que bajo Fran, mira que abra y lo cierra.
# Lo corre FRAN (doble clic en "Instalar Isaac.cmd" del Escritorio), en cada maquina: la sesion no corre
# instaladores sin firma. En la notebook, al final, arma el indice de las dos maquinas.
#   Instalador: C:\Games\_instaladores\isaac-elamigos\iso\setup.exe (MD5 abajo, igual en las dos)
#   Destino:    C:\Games\The Binding of Isaac Rebirth (el catalogo lo detecta por "^The Binding of Isaac")
#   Resultado:  C:\Games\_instaladores\isaac-elamigos\resultado.txt (lo lee la sesion)
# Sale 0 si quedo instalado y abrio; 1 si algo fallo (y dice que).

$base      = 'C:\Games\_instaladores\isaac-elamigos'
$setup     = Join-Path $base 'iso\setup.exe'
$md5Setup  = '287134548CDB703A0D312F923AB21A9A'
$destino   = 'C:\Games\The Binding of Isaac Rebirth'
$resultado = Join-Path $base 'resultado.txt'
$esNote    = ($env:USERPROFILE -eq 'C:\Users\frans')   # USERNAME en la note es el nombre largo, no 'frans' (2026-11-29)
$maquina   = if ($esNote) { 'note' } else { 'pc' }

function Anotar($texto) {
    $linea = '{0}  [{1}]  {2}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $maquina, $texto
    Write-Host $linea
    Add-Content -Path $resultado -Value $linea -Encoding UTF8
}
function Terminar($codigo) {
    Write-Host ''
    if ($codigo -eq 0) { Write-Host 'LISTO. Podes cerrar esta ventana.' -ForegroundColor Green }
    else { Write-Host 'ALGO FALLO (arriba dice que). Avisale a Claude.' -ForegroundColor Red }
    Read-Host 'Enter para cerrar'
    exit $codigo
}

Write-Host '=== Isaac: instalar, probar y cerrar ===' -ForegroundColor Cyan
Anotar 'arranca'

# 1. El instalador es el mismo que se copio y escaneo
if (-not (Test-Path $setup)) { Anotar "ROJO: no esta el instalador en $setup"; Terminar 1 }
$md5 = (Get-FileHash $setup -Algorithm MD5).Hash
if ($md5 -ne $md5Setup) { Anotar "ROJO: setup.exe distinto del escaneado (MD5 $md5)"; Terminar 1 }
Anotar 'instalador verificado (MD5 igual al escaneado)'

# 2. Instalar (si ya esta, no se reinstala)
$exe = Join-Path $destino 'isaac-ng.exe'
if (Test-Path $exe) {
    Anotar "ya estaba instalado en $destino"
} else {
    Write-Host 'Instalando... si Windows pregunta permiso, decile que SI. Tarda un par de minutos.' -ForegroundColor Yellow
    $argumentos = @('/SILENT', '/SUPPRESSMSGBOXES', '/NORESTART', "/DIR=`"$destino`"", "/LOG=`"$base\instalacion-$maquina.log`"")
    $p = Start-Process -FilePath $setup -ArgumentList $argumentos -Wait -PassThru
    Anotar "el instalador termino con codigo $($p.ExitCode)"
    if (-not (Test-Path $exe)) {
        $otro = Get-ChildItem $destino -Filter isaac-ng.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($otro) { $exe = $otro.FullName } else { Anotar "ROJO: no aparecio isaac-ng.exe en $destino"; Terminar 1 }
    }
    $mb = [math]::Round(((Get-ChildItem $destino -Recurse -File | Measure-Object Length -Sum).Sum) / 1MB)
    Anotar "instalado: $exe ($mb MB)"
}

# 3. Abrir, ver que tenga ventana, y cerrar
Write-Host 'Abriendo Isaac para probar (se cierra solo en unos segundos)...' -ForegroundColor Yellow
$inicio = Get-Date
$juego = Start-Process -FilePath $exe -WorkingDirectory (Split-Path $exe) -PassThru
$abrio = $false
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Milliseconds 750
    $juego.Refresh()
    if ($juego.HasExited) { break }
    if ($juego.MainWindowHandle -ne 0) { $abrio = $true; break }
}
if ($abrio) {
    Start-Sleep -Seconds 8
    $juego.Refresh()
    $sigue = -not $juego.HasExited
    $log = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Binding of Isaac Repentance+\log.txt'
    $logNuevo = (Test-Path $log) -and ((Get-Item $log).LastWriteTime -ge $inicio)
    Anotar ("ABRIO: ventana '{0}', sigue vivo a los 8 s: {1}, log del juego escrito ahora: {2}" -f $juego.MainWindowTitle, $sigue, $logNuevo)
    if ($sigue) {
        [void]$juego.CloseMainWindow(); Start-Sleep -Seconds 4
        if (-not $juego.HasExited) { Stop-Process -Id $juego.Id -Force }
        Anotar 'cerrado'
    }
    if (-not $sigue) { Anotar 'ROJO: abrio y se cerro solo antes de los 8 s'; Terminar 1 }
} else {
    $codigoJuego = if ($juego.HasExited) { $juego.ExitCode } else { 'sigue sin ventana' }
    if (-not $juego.HasExited) { Stop-Process -Id $juego.Id -Force }
    Anotar "ROJO: no abrio ventana en 30 s (salida: $codigoJuego)"
    Terminar 1
}

# 4. En la notebook: el indice de las dos maquinas (la PC, si ya quedo instalado alla)
if ($esNote) {
    $repo = 'C:\Users\frans\Desktop\claude-acceso'
    $indice = Join-Path $repo 'proyectos\ingenieria\juegos-casa\scripts\indice.py'
    $maquinas = @('note')
    $enPc = Join-Path $repo 'proyectos\ingenieria\pc-casa-control\scripts\en-pc.ps1'
    $dePc = & $enPc -Comando "Get-Content '$resultado' -ErrorAction SilentlyContinue" 2>$null
    if (($dePc -join "`n") -match '\[pc\]\s+ABRIO') { $maquinas += 'pc' } else { Anotar 'la PC todavia no lo tiene probado: su indice queda para despues' }
    foreach ($m in $maquinas) {
        Write-Host "Armando el indice de la $m..." -ForegroundColor Yellow
        & python $indice generar --maquina $m | Select-Object -Last 3 | ForEach-Object { Write-Host $_ }
        $v = & python $indice verificar --maquina $m 2>&1
        $isaacRojo = @($v | Where-Object { $_ -match 'ROJO' -and $_ -match 'Isaac' })
        Anotar ("indice de la {0}: {1}; rojos de Isaac: {2}" -f $m, ($v | Select-Object -First 1), $isaacRojo.Count)
    }
}

Anotar 'FIN OK'
Terminar 0
