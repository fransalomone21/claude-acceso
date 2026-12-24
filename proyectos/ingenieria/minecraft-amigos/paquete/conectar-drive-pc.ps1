# La PC entra al Drive de Fran para abrir los mundos con la note apagada (docs/25 5; L1-58). Lo corre Fran en la PC, con el doble
# clic de 'Conectar Drive' del Escritorio: abre Google en el navegador, el elige su cuenta y toca Continuar.
# El permiso es drive.file: esta PC ve SOLO lo que subio Minecraft Casa, no el resto del Drive. Entra con la llave propia de Fran
# (tienda/llave.py), la misma que la note: con otra no veria lo que subio ella. Sin acentos a proposito (PowerShell 5.1).
#   -Medir    no abre nada: dice si ya entra
param([string]$Destino = 'C:\Games\MinecraftCasa', [string]$Carpeta = '1pFJSErCovyryBRfU2RzrSyiufqZDw7Zz', [switch]$Medir)

$ErrorActionPreference = 'Continue'
$rclone = Join-Path $Destino 'rclone.exe'
$conf = Join-Path $env:USERPROFILE '.config\rclone\minecraft-casa.conf'   # en el perfil de Fran: la carpeta de la Casa la pueden leer otros
$llave = Join-Path (Split-Path $conf) 'minecraft-casa-llave.json'         # quien es el programa; el permiso lo da Fran aca
$casa = Join-Path $Destino 'datos\casa.json'

function Ve-Conejito {   # el efecto: ve lo que subio la note
    if (-not (Test-Path -LiteralPath $conf)) { return $false }
    $l = & $rclone --config $conf --contimeout 10s --timeout 30s lsf --dirs-only "minecraft,root_folder_id=${Carpeta}:" 2>$null
    return (@($l) -contains 'conejito/')
}

if (-not $Medir -and -not (Ve-Conejito)) {
    if (-not (Test-Path -LiteralPath $llave)) { Write-Host '  ROJO: falta la llave en esta PC. Avisale a la sesion.' -ForegroundColor Red; Read-Host '  Enter para cerrar'; exit 1 }
    $k = ([IO.File]::ReadAllText($llave) | ConvertFrom-Json).installed
    Write-Host ''
    Write-Host '  Se va a abrir Google en el navegador.' -ForegroundColor Cyan
    Write-Host '  Elegi la cuenta de tu Drive de siempre y toca Continuar (la app se llama Minecraft Casa).' -ForegroundColor Cyan
    Write-Host ''
    # solo se muestra la direccion local, por si el navegador no se abre; nunca la configuracion, que lleva el secreto
    & $rclone --config $conf config create minecraft drive scope=drive.file "client_id=$($k.client_id)" "client_secret=$($k.client_secret)" 2>&1 |
        Where-Object { "$_" -match '127\.0\.0\.1:\d+/auth|Failed|denied' } | ForEach-Object { "  $_" }
}
if (-not (Ve-Conejito)) {
    Write-Host '  ROJO: esta PC todavia no ve los mundos en Drive. Avisale a la sesion.' -ForegroundColor Red
    if (-not $Medir) { Read-Host '  Enter para cerrar' }
    exit 1
}
if (-not $Medir) {
    $c = [IO.File]::ReadAllText($casa) | ConvertFrom-Json
    $n = [pscustomobject]@{ remoto = 'minecraft:Minecraft/Mundos compartidos/Mundos (llave propia)'; carpeta_id = $Carpeta; config = $conf; rclone = $rclone }
    $c | Add-Member -NotePropertyName nube -NotePropertyValue $n -Force
    [IO.File]::WriteAllText($casa, ($c | ConvertTo-Json -Depth 6), (New-Object Text.UTF8Encoding $false))
}
Write-Host '  LISTO: esta PC ya abre los mundos aunque la notebook este apagada.' -ForegroundColor Green
if (-not $Medir) { Start-Sleep 6 }
exit 0
