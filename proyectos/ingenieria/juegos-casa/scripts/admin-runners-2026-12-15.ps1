# admin-runners-2026-12-15.ps1 -- un clic de admin (Fran acepta la ventana). No ejecuta ningun runner. Hace tres cosas:
#  1. Gimzzy guarda sus ajustes en el perfil de Juegos: los respalda y les pone los mismos valores que a los otros tres.
#     Copia ademas su log a C:\Games\_registros\gimzzy para leer los cuadros por segundo de la partida.
#  2. Instala el registro de rendimiento que tambien reconoce MiniXS.
#  3. Perfil de NVIDIA de MiniXS.exe: memoria de sombreadores 0x001abc0f = 2 GB (lo que pide su guia para 12 GB o mas).
# Deshacer: 1) copiar settings.ini.antes encima; 2) version anterior del repo; 3) borrar el perfil "MiniXS (shader heap)".
$ErrorActionPreference = 'Continue'
$out = 'C:\Games\_registros\gimzzy'
New-Item -ItemType Directory -Force $out | Out-Null
$inf = Join-Path $out 'informe-admin.txt'
function Log($t) { $l = '{0:HH:mm:ss} {1}' -f (Get-Date), $t; Write-Host $l; Add-Content -LiteralPath $inf -Value $l -Encoding ASCII }
Log '=== ADMIN RUNNERS'

# 1. Gimzzy
$h = 'C:\Users\Juegos\AppData\Roaming\GimzzyLarp'
if (Test-Path -LiteralPath $h) {
    Get-ChildItem -LiteralPath (Join-Path $h 'logs') -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending |
        Select-Object -First 4 | ForEach-Object { Copy-Item -LiteralPath $_.FullName $out -Force; Log ('log copiado: {0} {1:N0} KB' -f $_.Name, ($_.Length / 1KB)) }
    $s = Join-Path $h 'data\7952987A\settings.ini'
    if (Test-Path -LiteralPath $s) {
        Copy-Item -LiteralPath $s (Join-Path $out 'settings.ini.antes') -Force
        $bom = ([IO.File]::ReadAllBytes($s))[0] -eq 0xEF
        $t = [IO.File]::ReadAllText($s)
        $nl = if ($t.Contains("`r`n")) { "`r`n" } else { "`n" }
        $val = [ordered]@{ resolution = '2560x1440'; frame_rate = '30'; upscaler = 'dlss'; upscaler_mode = 'quality'
            frame_generation = '2x'; frame_generator = 'fsr'; reflex = 'on'; motion_blur = 'off' }
        foreach ($k in $val.Keys) {
            if ($t -match "(?m)^$k = ") { $t = [regex]::Replace($t, "(?m)^$k = [^\r\n]*", "$k = $($val[$k])") }
            else { $t = ([regex]'(?m)^\[picture\][^\r\n]*\r?\n').Replace($t, { param($m) $m.Value + "$k = $($val[$k])" + $nl }, 1) }
        }
        [IO.File]::WriteAllText($s, $t, (New-Object Text.UTF8Encoding $bom))
        Copy-Item -LiteralPath $s (Join-Path $out 'settings.ini.despues') -Force
        foreach ($k in $val.Keys) { $m = [regex]::Match([IO.File]::ReadAllText($s), "(?m)^$k = [^\r\n]*").Value; Log "gimzzy $m" }
    } else { Log 'ROJO: gimzzy no tiene settings.ini' }
} else { Log 'ROJO: no esta la carpeta de Gimzzy en Juegos' }

# 2. registro
$sis = 'C:\Games\_herramientas\sistema'
$src = Join-Path $PSScriptRoot 'registro-rendimiento.ps1'
Copy-Item -LiteralPath $src $sis -Force
& icacls (Join-Path $sis 'registro-rendimiento.ps1') /reset | Out-Null
$ta = Get-ScheduledTask | Where-Object { $_.Actions.Arguments -match 'registro-rendimiento' }
$ta | Stop-ScheduledTask; $ta | Start-ScheduledTask; Start-Sleep 3
$ta | ForEach-Object { Log ('tarea {0}: {1}' -f $_.TaskName, (Get-ScheduledTask -TaskName $_.TaskName).State) }
Log ('registro igual al repo: ' + ((Get-FileHash $src).Hash -eq (Get-FileHash (Join-Path $sis 'registro-rendimiento.ps1')).Hash))

# 3. perfil NVIDIA de MiniXS
try {
    Add-Type -Path (Join-Path $sis 'NvAPIWrapper.dll')
    [NvAPIWrapper.NVIDIA]::Initialize()
    $ses = [NvAPIWrapper.DRS.DriverSettingsSession]::CreateAndLoad()
    $p = $null; try { $p = $ses.FindApplicationProfile('MiniXS.exe') } catch {}
    if (-not $p) {
        $p = [NvAPIWrapper.DRS.DriverSettingsProfile]::CreateProfile($ses, 'MiniXS (shader heap)', $null)
        [void][NvAPIWrapper.DRS.ProfileApplication]::CreateApplication($p, 'minixs.exe', 'MiniXS', '', @(), $false, '')
    }
    $p.SetSetting([uint32]0x001abc0f, [uint32]2147483648)
    $ses.Save()
    $ses2 = [NvAPIWrapper.DRS.DriverSettingsSession]::CreateAndLoad()
    $x = $ses2.FindApplicationProfile('MiniXS.exe').Settings | Where-Object { $_.SettingId -eq 0x001abc0f }
    Log ('MiniXS perfil NVIDIA: 0x{0:X}' -f $x.CurrentValue)
} catch { Log "ROJO: perfil NVIDIA de MiniXS: $($_.Exception.Message) $($_.Exception.InnerException.Message)" }
Log '=== FIN'
