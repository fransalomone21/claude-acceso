# Trae lo que sirve servir_carpetas.py (lo corre el que RECIBE: Agus). Para cada archivo del manifiesto:
#   - si ya esta en su lugar y verificado, lo saltea (se puede cortar y volver a correr: retoma);
#   - lo baja a <archivo>.parte, retomando desde donde quedo si se corto (Range);
#   - verifica el SHA-256 contra el manifiesto y recien ahi lo pone en su lugar. Si no coincide, lo borra y lo reintenta.
# {ESCRITORIO} en el destino es el Escritorio de quien lo corre. -Raiz (para probar) manda todo adentro de otra carpeta.
# Sale 0 si quedo todo verificado; 1 si algo fallo (y dice que).
param([string]$Servidor = '__SERVIDOR__', [string]$Raiz)
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::DefaultConnectionLimit = 8
$esc = [Environment]::GetFolderPath('Desktop')
try { $m = Invoke-RestMethod -UseBasicParsing "$Servidor/manifiesto.json" -TimeoutSec 20 }
catch { "No llego al servidor $Servidor ($($_.Exception.Message)). Fijate que ZeroTier este conectado y que Fran tenga abierta la ventana de compartir."; exit 1 }
function Destino($d) {
    $d = $d.Replace('{ESCRITORIO}', $esc)
    if ($Raiz) { $d = Join-Path $Raiz ($d -replace '^([A-Za-z]):\\', '$1\') }
    $d
}
$hechos = Join-Path $env:LOCALAPPDATA 'traer-carpetas-hechos.txt'      # lo ya verificado: no se vuelve a hashear
$ya = @{}; if (-not $Raiz -and (Test-Path $hechos)) { Get-Content $hechos | ForEach-Object { $ya[$_] = 1 } }
function Bajar($url, $parte, $tam) {
    $desde = if (Test-Path -LiteralPath $parte) { (Get-Item -LiteralPath $parte).Length } else { 0 }
    if ($desde -gt $tam) { Remove-Item -LiteralPath $parte -Force; $desde = 0 }
    if ($tam -eq 0) { [IO.File]::WriteAllBytes($parte, (New-Object byte[] 0)); return }      # un archivo vacio no se pide
    if ($desde -eq $tam) { return }
    $req = [Net.HttpWebRequest]::Create($url); $req.Timeout = 60000; $req.ReadWriteTimeout = 120000
    if ($desde -gt 0) { $req.AddRange([long]$desde) }
    $resp = $req.GetResponse(); $in = $resp.GetResponseStream()
    $modo = [IO.FileMode]::Append
    if ($desde -gt 0) {
        if ([int]$resp.StatusCode -eq 206) { "  retoma $(Split-Path $parte -Leaf) desde el byte $desde (206)" }
        else { "  el servidor no retomo: $(Split-Path $parte -Leaf) se baja entero"; $modo = [IO.FileMode]::Create }
    }
    $out = [IO.File]::Open($parte, $modo, [IO.FileAccess]::Write)
    $reloj = [Diagnostics.Stopwatch]::StartNew(); $van = [long]$desde; $antes = $van
    try {
        $buf = New-Object byte[] (1MB)
        while (($n = $in.Read($buf, 0, $buf.Length)) -gt 0) {
            $out.Write($buf, 0, $n); $van += $n
            if ($reloj.Elapsed.TotalSeconds -ge 20) {      # en un archivo grande, que se vea que avanza
                $vel = ($van - $antes) / 1MB / $reloj.Elapsed.TotalSeconds
                "    {0}: {1:N1} de {2:N1} GB, a {3:N0} MB/s" -f ((Split-Path $parte -Leaf) -replace '\.parte$'), ($van/1GB), ($tam/1GB), $vel
                $antes = $van; $reloj.Restart()
            }
        }
    }
    finally { $out.Close(); $in.Close(); $resp.Close() }
}
$arch = @($m.archivos); $total = ($arch | Measure-Object tam -Sum).Sum; $hecho = 0; $mal = @(); $t0 = Get-Date
"Trayendo $($arch.Count) archivos ($([math]::Round($total/1GB,1)) GB) de $Servidor. Se puede cortar y volver a correr: retoma."
for ($i = 0; $i -lt $arch.Count; $i++) {
    $a = $arch[$i]; $d = Destino $a.destino; $clave = "$d|$($a.tam)|$($a.sha256)"
    $listo = $false
    if ($ya.ContainsKey($clave) -and (Test-Path -LiteralPath $d) -and (Get-Item -LiteralPath $d).Length -eq $a.tam) { $listo = $true }
    elseif ((Test-Path -LiteralPath $d) -and (Get-Item -LiteralPath $d).Length -eq $a.tam -and (Get-FileHash -LiteralPath $d -Algorithm SHA256).Hash -eq $a.sha256) { $listo = $true }
    if (-not $listo) {
        New-Item -ItemType Directory -Force -Path (Split-Path $d) | Out-Null
        $parte = "$d.parte"
        foreach ($intento in 1..3) {
            try { Bajar "$Servidor/a/$i" $parte ([long]$a.tam) } catch { Start-Sleep -Seconds 3; continue }
            if ((Get-Item -LiteralPath $parte -ErrorAction SilentlyContinue).Length -eq $a.tam -and (Get-FileHash -LiteralPath $parte -Algorithm SHA256).Hash -eq $a.sha256) {
                Move-Item -LiteralPath $parte -Destination $d -Force; $listo = $true; break
            }
            Remove-Item -LiteralPath $parte -Force -ErrorAction SilentlyContinue   # llego distinto: se baja de nuevo
        }
    }
    if ($listo) { if (-not $Raiz) { Add-Content -LiteralPath $hechos -Value $clave }; $hecho += $a.tam } else { $mal += $d }
    if ($i % 100 -eq 0 -or $a.tam -gt 200MB) {
        $seg = ((Get-Date) - $t0).TotalSeconds; $pct = [math]::Round(100 * $hecho / [math]::Max($total,1))
        "  {0}% ({1} de {2} archivos, {3:N1} GB)" -f $pct, ($i + 1), $arch.Count, ($hecho/1GB)
    }
}
if ($mal) { "TERMINO CON $($mal.Count) ARCHIVOS SIN BAJAR (volve a correrlo: retoma):"; $mal | Select-Object -First 10 | ForEach-Object { "  $_" }; exit 1 }
"LISTO: $($arch.Count) archivos verificados. Si vino un LEEME, empeza por ahi."
exit 0
