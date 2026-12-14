# user.ps1 de LarpCity para la PC de casa (RTX 3090, Ryzen 7 5700G, 16 GB) -- juegos-casa, 2026-12-14
# Va en C:\Games\GTA VI - LarpCity\Larp\user.ps1. Lo lee bin\launch.ps1 en CADA arranque, despues de sus ajustes y
# antes del juego; si algo falla aca, el juego arranca igual. Sacar este archivo = volver a como estaba.
# Por que cada ajuste: docs/gta-vi-larpcity.md (repo claude-acceso).
#   - DLSS en Equilibrado: el juego venia con su propio escalador (2/3 de 1440p) y su antialiasing, que a pocos
#     cuadros deja estela; DLSS es mas estable y Equilibrado le saca carga a la placa.
#   - Reflex prendido: menos demora entre el mando y la pantalla.
#   - Motion blur apagado: es la estela al mover la camara (con 19-30 cuadros el desenfoque se estira mucho).
#   - Tope de 30 cuadros: la meta es 30 parejos; sin tope el ritmo sube y baja y se siente peor.
# Lo que se cambie en F10 para estas cuatro cosas se vuelve a poner asi en el arranque siguiente (a proposito).

$env:LARP_FRAME_RATE = '30'

$carpetaLarp = if ($here) { $here } else { $PSScriptRoot }
$ini = Join-Path $carpetaLarp 'data\7952987A\settings.ini'
if (Test-Path -LiteralPath $ini) {
    $b = [IO.File]::ReadAllBytes($ini)
    $bom = ($b.Length -ge 3 -and $b[0] -eq 0xEF -and $b[1] -eq 0xBB -and $b[2] -eq 0xBF)
    $ini0 = if ($bom) { 3 } else { 0 }
    $t = [Text.Encoding]::UTF8.GetString($b, $ini0, $b.Length - $ini0)
    $quiero = [ordered]@{ upscaler = 'dlss'; upscaler_mode = 'balanced'; reflex = 'on'; motion_blur = 'off' }
    $nuevo = $t
    foreach ($k in $quiero.Keys) { $nuevo = [regex]::Replace($nuevo, "(?m)^$k = [^\r\n]*", "$k = $($quiero[$k])") }
    if ($nuevo -ne $t) {
        $sal = [Text.Encoding]::UTF8.GetBytes($nuevo)
        if ($bom) { $sal = [byte[]](0xEF, 0xBB, 0xBF) + $sal }
        [IO.File]::WriteAllBytes($ini, $sal)
    }
    Write-Host 'user.ps1 (juegos-casa): DLSS equilibrado, Reflex, sin motion blur, tope 30'
}
