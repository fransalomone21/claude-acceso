# corre en la notebook de Male: instala el kit, suma el Minecraft ya bajado y deja conejito al dia y liviano
$ProgressPreference='SilentlyContinue'
$kit="$env:USERPROFILE\Minecraft-casa"; $pd="$env:APPDATA\PrismLauncher"; $prog="$env:LOCALAPPDATA\MinecraftCasa"
& powershell -NoProfile -ExecutionPolicy Bypass -File "$kit\instalar-casa.ps1" -SinRed | Select-Object -First 12
"instalador: $LASTEXITCODE"

foreach($d in 'libraries','meta','icons','assets'){ robocopy "$kit\prism-base\$d" "$pd\$d" /E /NFL /NDL /NJH /NJS /NP | Out-Null; if($LASTEXITCODE -ge 8){ "ROJO: robocopy $d dio $LASTEXITCODE" } }
Copy-Item -LiteralPath "$kit\prism-base\metacache" -Destination $pd -Force

# Prism sin las preguntas del primer arranque (idioma, Java, aspecto)
$cfg="$pd\prismlauncher.cfg"
$ls=New-Object System.Collections.Generic.List[string]; foreach($l in [IO.File]::ReadAllLines($cfg)){ $ls.Add($l) }
$java="$pd\java\java-runtime-delta\bin\javaw.exe".Replace('\','/')
$claves=@{ Language='es'; JavaPath=$java; IgnoreJavaWizard='true'; UserAskedAboutAutomaticJavaDownload='true'; ApplicationTheme='system'; IconTheme='pe_colored' }
foreach($k in $claves.Keys){ if(-not ($ls | Where-Object { $_.StartsWith("$k=") })){ $ls.Insert($ls.IndexOf('[General]')+1, "$k=$($claves[$k])") } }
[IO.File]::WriteAllLines($cfg,$ls,(New-Object Text.UTF8Encoding($false)))

# el programa: conejito elegido y memoria liviana (16 GB con video compartido)
[IO.File]::WriteAllLines("$prog\lanzador.ini",[string[]]('conejito','','liviano'))
$mc="$pd\instances\Conejito 1.21.1\.minecraft"
$p=Start-Process "$prog\Minecraft.exe" -ArgumentList '--preparar conejito' -Wait -PassThru -WorkingDirectory $prog; "preparar: $($p.ExitCode) $(Get-Content "$prog\preparar.txt" -EA SilentlyContinue)"

# opciones livianas, solo si es nueva
if(-not (Test-Path -LiteralPath "$mc\options.txt")){
    $o='version:3955','lang:es_ar','onboardAccessibility:false','skipMultiplayerWarning:true','joinedFirstServer:true','tutorialStep:none',
       'renderDistance:10','simulationDistance:6','graphicsMode:0','renderClouds:"fast"','particles:1','entityShadows:false','entityDistanceScaling:0.75',
       'biomeBlendRadius:1','mipmapLevels:2','maxFps:60','enableVsync:true','ao:true'
    [IO.File]::WriteAllLines("$mc\options.txt",[string[]]$o)
}
$p=Start-Process "$prog\Minecraft.exe" -ArgumentList "--al-dia conejito `"$mc`"" -Wait -PassThru -WorkingDirectory $prog; "al dia: $($p.ExitCode) $(Get-Content "$prog\al-dia.txt" -EA SilentlyContinue)"
$p=Start-Process "$prog\Minecraft.exe" -ArgumentList '--semaforo' -Wait -PassThru -WorkingDirectory $prog; "semaforo: $($p.ExitCode)"; Get-Content "$prog\semaforo.txt" -Encoding UTF8 | ForEach-Object { "  $_" }
"mods: $(@(Get-ChildItem "$mc\mods" -Filter *.jar).Count)"
Get-Content "$pd\instances\Conejito 1.21.1\instance.cfg" | ForEach-Object { "  cfg $_" }
foreach($q in 8765,25570){ $c=New-Object Net.Sockets.TcpClient; $r=$c.BeginConnect('192.168.100.37',$q,$null,$null); $ok=$r.AsyncWaitHandle.WaitOne(3000) -and $c.Connected; $c.Close(); "puerto $q de tu note desde Male: $ok" }
Get-ChildItem ([Environment]::GetFolderPath('Desktop')) -Filter *.lnk | Where-Object Name -match 'Minecraft|Prism' | ForEach-Object { "acceso: $($_.Name)" }
