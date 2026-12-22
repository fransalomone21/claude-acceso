# Todo lo de la notebook vieja en un solo pegado (2026-12-21, pedido de Fran):
#   1) deja entrar a la PC por SSH (permitir-pc.ps1)   2) instala Moonlight   3) abre Moonlight
# Se corre en PowerShell de ADMINISTRADOR:
#   irm https://raw.githubusercontent.com/fransalomone21/claude-acceso/main/proyectos/ingenieria/juegos-casa/scripts/todo-note-vieja.ps1 | iex
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$base = 'https://raw.githubusercontent.com/fransalomone21/claude-acceso/main/proyectos/ingenieria/juegos-casa/scripts'
"== 1/3  SSH para la PC"
Invoke-RestMethod "$base/permitir-pc.ps1" | Invoke-Expression

"== 2/3  Moonlight"
$exe = Join-Path $env:ProgramFiles 'Moonlight Game Streaming\Moonlight.exe'
if (-not (Test-Path $exe)) {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install --id MoonlightGameStreamingProject.Moonlight -e --source winget --silent --accept-source-agreements --accept-package-agreements
    }
}
if (-not (Test-Path $exe)) {
    "winget no pudo: lo bajo de la pagina oficial (GitHub de moonlight-stream)"
    $rel = Invoke-RestMethod 'https://api.github.com/repos/moonlight-stream/moonlight-qt/releases/latest'
    $asset = $rel.assets | Where-Object { $_.name -like 'MoonlightSetup-*.exe' } | Select-Object -First 1
    $dest = Join-Path $env:TEMP $asset.name
    Invoke-WebRequest $asset.browser_download_url -OutFile $dest -UseBasicParsing
    "instalador bajado ($([math]::Round((Get-Item $dest).Length/1MB,1)) MB): segui la ventana del instalador"
    Start-Process $dest -Wait
}

"== 3/3  Resultado"
if (Test-Path $exe) {
    "LISTO: Moonlight instalado. Se abre ahora: toca PCFRAN (o + y 10.147.20.3) y carga el PIN en el panel de Sunshine de la PC"
    Start-Process $exe
} else { "FALLO: Moonlight no quedo instalado. Mandale una foto de esto a Claude" }
