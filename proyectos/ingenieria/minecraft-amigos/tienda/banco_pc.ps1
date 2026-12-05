# El lado PC del banco de la noche (V1, docs/16-producto-v2.md 5.3). Lo copia banco_noche.py a
# C:\Games\_scripts\banco\ (con sincronizar.ps1) y lo corre por SSH. Cada modo imprime UNA linea 'BANCO-JSON:' con su
# resultado; lo demas es log. Solo toca la instancia de prueba 'Banco noche' (entra a Prism al empezar y sale a
# %USERPROFILE%\MinecraftServer\banco-instancia al cerrar) y los procesos que el banco abrio.
# ASCII a proposito: PowerShell 5.1 lee un .ps1 sin BOM como ANSI.
param(
    [Parameter(Mandatory = $true)][ValidateSet('estado', 'enuso', 'red', 'latencia', 'instancia', 'abrir', 'fps', 'logs', 'cerrar')][string]$Modo,
    [string]$Ips = "", [string]$Puertos = "",
    [string]$Pack = "", [string]$Nombre = "Banco noche", [string]$Semilla = "Tienda 1.21.1",
    [string]$Server = "", [string]$Cuenta = "", [int]$Memoria = 8192, [int]$Segundos = 30,
    [string]$Desde = "", [string]$PrismAntes = "si", [string]$Mc = "1.21.1", [string]$NeoForge = "21.1.267"
)
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$prismDir = Join-Path $env:APPDATA 'PrismLauncher'
$prismExe = Join-Path $env:LOCALAPPDATA 'Programs\PrismLauncher\prismlauncher.exe'
$inst = Join-Path $prismDir "instances\$Nombre"
$guardada = Join-Path $env:USERPROFILE "MinecraftServer\banco-instancia\$Nombre"
$pm = Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Packages') -Recurse -Filter presentmon.exe -ErrorAction SilentlyContinue |
    Select-Object -First 1 -ExpandProperty FullName
function Salir($o) { Write-Output ("BANCO-JSON:" + ($o | ConvertTo-Json -Compress -Depth 6)); exit 0 }

# Lo que presenta cuadros y NO es un juego (si solo esta esto, la PC esta libre)
$sistema = @('dwm.exe', 'explorer.exe', 'spotify.exe', 'msedge.exe', 'chrome.exe', 'firefox.exe', 'msiafterburner.exe',
    'rtss.exe', 'epicgameslauncher.exe', 'eosoverlayrenderer-win64-shipping.exe', 'steamwebhelper.exe', 'steam.exe',
    'discord.exe', 'nvcontainer.exe', 'textinputhost.exe', 'shellexperiencehost.exe', 'searchhost.exe',
    'startmenuexperiencehost.exe', 'applicationframehost.exe', 'nvidia overlay.exe', 'widgets.exe', '<unknown>')

switch ($Modo) {
    'estado' {
        $exe = 'C:\Games\_scripts\Minecraft.exe'
        $acc = Join-Path $prismDir 'accounts.json'
        $cuentas = @(); $ro = $null
        if (Test-Path $acc) {
            $ro = (Get-Item $acc).IsReadOnly
            try { $cuentas = @((Get-Content $acc -Raw | ConvertFrom-Json).accounts | ForEach-Object { $_.profile.name } | Where-Object { $_ }) } catch { }
        }
        $java = Join-Path $prismDir 'java\java-runtime-delta\bin\javaw.exe'
        Salir @{ exe_sha1 = $(if (Test-Path $exe) { (Get-FileHash $exe -Algorithm SHA1).Hash.ToLower() } else { $null })
            prism = (Test-Path $prismExe); java = (Test-Path $java); java_ruta = $java
            cuentas_existe = (Test-Path $acc); cuentas = $cuentas; cuentas_ro = $ro
            presentmon = [bool]$pm; libre_gb = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 1) }
    }
    'enuso' {
        # quien presenta cuadros en el escritorio de la PC ahora (ETW: necesita el token de administrador del SSH)
        if (-not $pm) { Salir @{ ok = $false; motivo = 'no esta PresentMon en la PC' } }
        $csv = Join-Path $env:TEMP 'banco-enuso.csv'; Remove-Item $csv -ErrorAction SilentlyContinue
        $sal = & $pm --timed 3 --terminate_after_timed --output_file $csv --no_console_stats 2>&1
        if (-not (Test-Path $csv)) { Salir @{ ok = $false; motivo = ("PresentMon no escribio: " + (($sal | Select-Object -Last 2) -join ' ')) } }
        $apps = @(Import-Csv $csv | Group-Object Application | Where-Object { $_.Count -ge 30 } |
            ForEach-Object { @{ app = $_.Name; cuadros_3s = $_.Count; juego = ($sistema -notcontains $_.Name.ToLower()) } })
        Salir @{ ok = $true; apps = $apps }
    }
    'red' {
        $res = @()
        foreach ($ip in ($Ips -split ',')) {
            foreach ($p in ($Puertos -split ',')) {
                if (-not $ip -or -not $p) { continue }
                $c = New-Object Net.Sockets.TcpClient
                $ok = $false
                try { $r = $c.BeginConnect($ip, [int]$p, $null, $null); $ok = $r.AsyncWaitHandle.WaitOne(4000) -and $c.Connected } catch { }
                $c.Close()
                $res += @{ ip = $ip; puerto = [int]$p; conecta = [bool]$ok }
            }
        }
        Salir @{ pruebas = $res }
    }
    'latencia' {
        # la linea de base para elegir la red en V2 (Fran, 2026-12-05): 20 pings y 10 conexiones TCP al puerto del
        # mundo de prueba, por cada IP de la note. El ping puede no volver (el firewall de la note no deja entrar ICMP
        # en perfil Publico): el dato que manda es el TCP.
        $res = @()
        foreach ($ip in ($Ips -split ',')) {
            if (-not $ip) { continue }
            $pg = New-Object Net.NetworkInformation.Ping
            $ms = @(); $perdidos = 0
            for ($i = 0; $i -lt 20; $i++) {
                try { $r = $pg.Send($ip, 1000); if ($r.Status -eq 'Success') { $ms += [double]$r.RoundtripTime } else { $perdidos++ } } catch { $perdidos++ }
                Start-Sleep -Milliseconds 100
            }
            $tcp = @()
            for ($i = 0; $i -lt 10; $i++) {
                $c = New-Object Net.Sockets.TcpClient; $ok = $false
                $sw = [Diagnostics.Stopwatch]::StartNew()
                try { $a = $c.BeginConnect($ip, [int]$Puertos, $null, $null); $ok = $a.AsyncWaitHandle.WaitOne(3000) -and $c.Connected } catch { }
                $sw.Stop(); $c.Close()
                if ($ok) { $tcp += [math]::Round($sw.Elapsed.TotalMilliseconds, 2) }
                Start-Sleep -Milliseconds 100
            }
            $res += @{ ip = $ip; ping_ms = $ms; perdidos = $perdidos; tcp_ms = $tcp }
        }
        Salir @{ pruebas = $res }
    }
    'instancia' {
        # la instancia de prueba por el camino de sincronizar.ps1 (el mismo contrato que el programa: la lista del mundo
        # en la Casa y el SHA-1 de cada archivo); semilla por enlace duro desde la instancia de jugar, sin tocarla
        $t0 = Get-Date
        if (-not (Test-Path $inst) -and (Test-Path $guardada)) { Move-Item $guardada $inst }
        $dotmc = Join-Path $inst '.minecraft'
        foreach ($sub in 'mods', 'shaderpacks', 'resourcepacks', 'config') { New-Item -ItemType Directory -Force (Join-Path $dotmc $sub) | Out-Null }
        $sem = Join-Path $prismDir "instances\$Semilla\.minecraft"
        $sembrados = 0
        foreach ($sub in 'mods', 'shaderpacks', 'resourcepacks') {
            $src = Join-Path $sem $sub
            if (-not (Test-Path $src)) { continue }
            foreach ($f in Get-ChildItem -LiteralPath $src -File) {
                $dst = Join-Path (Join-Path $dotmc $sub) $f.Name
                if (Test-Path -LiteralPath $dst) { continue }
                try { New-Item -ItemType HardLink -Path $dst -Target $f.FullName -ErrorAction Stop | Out-Null } catch { Copy-Item -LiteralPath $f.FullName $dst }
                $sembrados++
            }
        }
        # la memoria de la instancia de jugar (la noche real), si la dice
        $semCfg = Join-Path $prismDir "instances\$Semilla\instance.cfg"
        if (Test-Path -LiteralPath $semCfg) {
            $mm = Select-String -LiteralPath $semCfg -Pattern '^MaxMemAlloc=(\d+)' | Select-Object -First 1
            if ($mm) { $Memoria = [int]$mm.Matches[0].Groups[1].Value }
        }
        $cfg = "[General]`r`nConfigVersion=1.2`r`nInstanceType=OneSix`r`niconKey=default`r`nname=$Nombre`r`nOverrideMemory=true`r`nMinMemAlloc=2048`r`nMaxMemAlloc=$Memoria`r`nOverrideCommands=false`r`n"
        [IO.File]::WriteAllText((Join-Path $inst 'instance.cfg'), $cfg)
        $mmc = '{"components":[{"important":true,"uid":"net.minecraft","version":"' + $Mc + '"},{"uid":"net.neoforged","version":"' + $NeoForge + '"}],"formatVersion":1}'
        [IO.File]::WriteAllText((Join-Path $inst 'mmc-pack.json'), $mmc)
        # las opciones de la instancia de jugar (distancia, graficos: la noche real), en cada corrida; encima, sin las
        # pantallas de la primera vez, sin sonido (de noche) y sin bajar los FPS por inactividad (mediria eso)
        $semOpc = Join-Path $sem 'options.txt'
        $lineas = New-Object System.Collections.ArrayList
        if (Test-Path -LiteralPath $semOpc) { foreach ($l in Get-Content -LiteralPath $semOpc) { [void]$lineas.Add($l) } } else { [void]$lineas.Add('resourcePacks:["vanilla"]') }
        $forzar = [ordered]@{ onboardAccessibility = 'false'; skipMultiplayerWarning = 'true'; joinedFirstServer = 'true'
            soundCategory_master = '0.0'; inactivityFpsLimit = 'minimized'; pauseOnLostFocus = 'false' }
        foreach ($k in $forzar.Keys) {
            $i = -1; for ($j = 0; $j -lt $lineas.Count; $j++) { if ($lineas[$j] -like "${k}:*") { $i = $j; break } }
            if ($i -ge 0) { $lineas[$i] = "${k}:$($forzar[$k])" } else { [void]$lineas.Add("${k}:$($forzar[$k])") }
        }
        [IO.File]::WriteAllLines((Join-Path $dotmc 'options.txt'), [string[]]$lineas)
        Remove-Item (Join-Path $dotmc 'tienda-texturas-prendidas.txt') -ErrorAction SilentlyContinue   # sincronizar de instancia nueva
        $sal = & (Join-Path $PSScriptRoot 'sincronizar.ps1') -Pack $Pack -Mods (Join-Path $dotmc 'mods') 2>&1 | ForEach-Object { "$_" }
        $rc = $LASTEXITCODE
        # options.txt legible por el juego (docs/17 3b): las listas tienen que ser de strings; si no, se anota la linea
        # rota y se repara SOLO esta copia de prueba (el JSON se arma a mano: ConvertTo-Json es lo que la rompe)
        $rota = $null
        $ls = [IO.File]::ReadAllLines((Join-Path $dotmc 'options.txt'))
        for ($i = 0; $i -lt $ls.Count; $i++) {
            if ($ls[$i] -match '^(resourcePacks|incompatibleResourcePacks):(.*)$') {
                $k = $matches[1]; $v = $matches[2]   # antes de otro -match: pisa $matches
                if (-not $v.Contains('{')) { continue }
                if (-not $rota) { $rota = $ls[$i].Substring(0, [math]::Min(160, $ls[$i].Length)) }
                $plano = @()
                foreach ($x in ($v | ConvertFrom-Json)) { foreach ($y in @($x)) { if ($y -is [string]) { $plano += $y } elseif ($null -ne $y.value) { $plano += @($y.value) } } }
                $ls[$i] = "${k}:[" + (($plano | ForEach-Object { '"' + $_ + '"' }) -join ',') + ']'
            }
        }
        if ($rota) { [IO.File]::WriteAllLines((Join-Path $dotmc 'options.txt'), $ls) }
        Salir @{ ok = ($rc -eq 0); rc = $rc; salida = ($sal -join ' | '); sembrados = $sembrados; segundos = [int]((Get-Date) - $t0).TotalSeconds; memoria_mb = $Memoria; opciones_rota = $rota
            mods = @(Get-ChildItem (Join-Path $dotmc 'mods') -File).Count }
    }
    'abrir' {
        # Prism y el juego tienen que nacer en el escritorio de la PC (sesion 1), no en la del SSH: una tarea interactiva
        # de una sola vez, que se borra apenas arranca
        $prismYa = [bool](Get-Process prismlauncher -ErrorAction SilentlyContinue)
        $lg = Join-Path $inst '.minecraft\logs'
        foreach ($f in 'latest.log', 'debug.log') { Remove-Item (Join-Path $lg $f) -ErrorAction SilentlyContinue }
        $s = Join-Path $PSScriptRoot 'banco-abrir.ps1'
        $args_ = "--launch ""$Nombre"" --server $Server --profile ""$Cuenta"""
        [IO.File]::WriteAllText($s, "Start-Process -FilePath '$prismExe' -ArgumentList '$($args_.Replace("'", "''"))'")
        $tn = 'banco-noche-abrir'
        $a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File ""$s"""
        # el usuario solo, sin dominio: por SSH "$env:USERDOMAIN\..." no mapea a un SID (medido 2026-12-05); la forma
        # que ya anda en la PC es la de juegos-casa/scripts/en-pantalla-pc.ps1
        $p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
        Register-ScheduledTask -TaskName $tn -Action $a -Principal $p -Force | Out-Null
        $arranque = Get-Date   # no $desde: es el parametro -Desde ([string]; PowerShell no distingue mayusculas)
        Start-ScheduledTask -TaskName $tn
        Start-Sleep 4
        Unregister-ScheduledTask -TaskName $tn -Confirm:$false
        Salir @{ desde = $arranque.ToString('o'); prism_antes = $prismYa }
    }
    'fps' {
        if (-not $pm) { Salir @{ ok = $false; motivo = 'no esta PresentMon en la PC' } }
        $csv = Join-Path $env:TEMP 'banco-fps.csv'; Remove-Item $csv -ErrorAction SilentlyContinue
        $sal = & $pm --process_name javaw.exe --timed $Segundos --terminate_after_timed --output_file $csv --no_console_stats 2>&1
        if (-not (Test-Path $csv)) { Salir @{ ok = $false; motivo = ("PresentMon no escribio: " + (($sal | Select-Object -Last 2) -join ' ')) } }
        $v = @(Import-Csv $csv | ForEach-Object { [double]$_.MsBetweenPresents } | Where-Object { $_ -gt 0 } | Sort-Object)
        if ($v.Count -lt 10) { Salir @{ ok = $false; motivo = "PresentMon vio $($v.Count) cuadros de javaw.exe en $Segundos s" } }
        $med = $v[[int][math]::Floor($v.Count / 2)]
        $p99 = $v[[int][math]::Min($v.Count - 1, [math]::Floor($v.Count * 0.99))]
        Salir @{ ok = $true; cuadros = $v.Count; segundos = $Segundos; ms_mediana = [math]::Round($med, 2); ms_p99 = [math]::Round($p99, 2)
            fps_mediana = [math]::Round(1000 / $med, 1); fps_1pct_bajo = [math]::Round(1000 / $p99, 1) }
    }
    'logs' {
        $dotmc = Join-Path $inst '.minecraft'
        $dbg = @(Get-Content (Join-Path $dotmc 'logs\debug.log') -ErrorAction SilentlyContinue)
        $falla = @($dbg | Where-Object { $_ -like '*Caught exception during event*' })
        $iris = @($dbg | Where-Object { $_ -match '/ERROR\]' -and $_ -match '(?i)iris|shader' })
        $took = @($dbg | Select-String 'Game took ([\d.]+) seconds' | Select-Object -Last 1 | ForEach-Object { $_.Matches[0].Groups[1].Value })
        $crash = @()
        if ($Desde) { $crash = @(Get-ChildItem (Join-Path $dotmc 'crash-reports') -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt [datetime]$Desde } | ForEach-Object Name) }
        $ip = Join-Path $dotmc 'config\iris.properties'
        Salir @{ debug = ($dbg.Count -gt 0); lineas = $dbg.Count; falla = $falla.Count; falla_1 = $(if ($falla) { $falla[0].Substring(0, [math]::Min(240, $falla[0].Length)) } else { '' })
            iris = $iris.Count; iris_1 = @($iris | Select-Object -First 2 | ForEach-Object { $_.Substring(0, [math]::Min(240, $_.Length)) })
            cargo_s = $(if ($took) { [double]$took[0] } else { $null }); crash = $crash
            shader = @(Get-Content $ip -ErrorAction SilentlyContinue | ForEach-Object { "$_" }) }
    }
    'cerrar' {
        $d = [datetime]$Desde
        $j = @(Get-CimInstance Win32_Process -Filter "name='javaw.exe' or name='java.exe'" |
            Where-Object { $_.CreationDate -gt $d -and $_.CommandLine -notmatch 'nogui' })
        foreach ($p in $j) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
        if ($PrismAntes -eq 'no') { Stop-Process -Name prismlauncher -Force -ErrorAction SilentlyContinue }
        Start-Sleep 3
        $movida = $false
        if (Test-Path $inst) {
            New-Item -ItemType Directory -Force (Split-Path $guardada) | Out-Null
            if (Test-Path $guardada) { Rename-Item $guardada ("$Nombre-" + (Get-Date -Format 'yyyyMMdd-HHmmss')) }
            try { Move-Item $inst $guardada -ErrorAction Stop; $movida = $true } catch { }
        }
        Salir @{ cerrados = $j.Count; instancia_fuera = $movida; java_vivos = @(Get-Process javaw -ErrorAction SilentlyContinue).Count }
    }
}
