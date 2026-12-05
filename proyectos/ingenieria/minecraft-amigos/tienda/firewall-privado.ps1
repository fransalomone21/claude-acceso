# El firewall de la note deja entrar a la Casa y a los servers tambien con la red en perfil Privado (rojo 5 de V1; L1-12, L1-13).
# Hoy las reglas de entrada de java (delta), python y pythonw (3.11) son solo del perfil Publico: si Windows marca la red
# de casa o ZeroTier como Privada, la PC deja de entrar.
#   (sin nada)   mide, sin permisos: por programa, si hay una regla de entrada activa que deja pasar en Privado
#   -Arreglar    pide permiso de administrador (aviso de Windows) y suma el perfil Privado a esas reglas; despues mide
#   -Sabotaje    corre la medicion sobre una copia de las reglas sin el perfil Privado: tiene que dar ROJO por ese motivo
param([switch]$Arreglar, [switch]$Sabotaje)

$programas = @(
    (Join-Path $env:APPDATA 'PrismLauncher\java\java-runtime-delta\bin\java.exe'),
    (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python311\python.exe'),
    (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python311\pythonw.exe'))

function Leer-Reglas {
    foreach ($f in Get-NetFirewallApplicationFilter) {
        if ($programas -notcontains $f.Program) { continue }
        $r = $f | Get-NetFirewallRule
        foreach ($x in @($r)) {
            [pscustomobject]@{ Programa = $f.Program; Nombre = $x.Name; Dir = "$($x.Direction)"; Accion = "$($x.Action)"
                               Activa = "$($x.Enabled)"; Perfil = "$($x.Profile)" }
        }
    }
}

# devuelve las lineas del informe; la ultima es 0 (verde) o 1 (rojo)
function Medir($reglas) {
    $mal = 0
    foreach ($p in $programas) {
        $ok = @($reglas | Where-Object { $_.Programa -eq $p -and $_.Dir -eq 'Inbound' -and $_.Accion -eq 'Allow' -and
                $_.Activa -eq 'True' -and ($_.Perfil -match 'Private' -or $_.Perfil -eq 'Any') })
        $hay = @($reglas | Where-Object { $_.Programa -eq $p })
        if ($ok.Count) { "VERDE: $(Split-Path $p -Leaf) entra con la red en perfil Privado ($($ok.Count) regla(s))" }
        elseif (-not $hay.Count) { "ROJO: $(Split-Path $p -Leaf): sin ninguna regla de entrada ($p)"; $mal++ }
        else { "ROJO: $(Split-Path $p -Leaf): sin regla de entrada en perfil Privado (las que hay: $((($hay | ForEach-Object Perfil) | Sort-Object -Unique) -join ', '))"; $mal++ }
    }
    if ($mal) { 1 } else { 0 }
}

function Informe($lineas) { $lineas[0..($lineas.Count - 2)] | ForEach-Object { Write-Host $_ }; return $lineas[-1] }

if ($Sabotaje) {
    $copia = @(Leer-Reglas | ForEach-Object { $c = $_.PSObject.Copy(); $c.Perfil = 'Public'; $c })
    $out = @(Medir $copia)
    $codigo = Informe $out
    $motivo = @($out | Where-Object { "$_" -like 'ROJO:*sin regla de entrada en perfil Privado*' }).Count -eq $programas.Count
    $bienS = ($codigo -eq 1 -and $motivo)
    Write-Output ("[{0}] sabotaje (reglas sin Privado): ROJO por 'sin regla en perfil Privado'" -f $(if ($bienS) { 'BIEN' } else { 'MAL' }))
    # control: las mismas reglas con Privado sumado (lo que deja -Arreglar) tienen que dar VERDE
    $arreglada = @(Leer-Reglas | ForEach-Object { $c = $_.PSObject.Copy(); $c.Perfil = 'Public, Private'; $c })
    $codigoC = Informe @(Medir $arreglada)
    Write-Output ("[{0}] control (reglas con Privado): VERDE" -f $(if ($codigoC -eq 0) { 'BIEN' } else { 'MAL' }))
    if ($bienS -and $codigoC -eq 0) { exit 0 } else { exit 1 }
}

if ($Arreglar) {
    $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $admin) {
        Write-Output "Windows va a pedir permiso de administrador: decile que si."
        $p = Start-Process powershell -Verb RunAs -Wait -PassThru -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass',
            '-File', "`"$PSCommandPath`"", '-Arreglar')
        Write-Output "el arreglo termino (codigo $($p.ExitCode)); midiendo:"
    } else {
        foreach ($r in Leer-Reglas) {
            if ($r.Dir -ne 'Inbound' -or $r.Accion -ne 'Allow' -or $r.Perfil -match 'Private' -or $r.Perfil -eq 'Any') { continue }
            $perfiles = @(($r.Perfil -split ',\s*') | Where-Object { $_ }) + 'Private'
            Set-NetFirewallRule -Name $r.Nombre -Profile $perfiles
            Write-Output "regla de $(Split-Path $r.Programa -Leaf): perfil $($perfiles -join ', ')"
        }
        exit 0
    }
}

$codigo = Informe @(Medir @(Leer-Reglas))
exit $codigo
