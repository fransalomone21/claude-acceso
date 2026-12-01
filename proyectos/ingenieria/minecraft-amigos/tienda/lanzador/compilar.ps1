# Compila Minecraft.exe con el csc del .NET Framework que trae Windows (no hace falta instalar nada).
# Sin acentos a proposito: PowerShell 5.1 lee los .ps1 sin BOM como ANSI.
param([string]$Salida = (Join-Path $PSScriptRoot 'Minecraft.exe'))
$iconos = Join-Path $PSScriptRoot '..\iconos'
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $csc /nologo /target:winexe /optimize "/out:$Salida" /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll "/win32icon:$iconos\gatito.ico" "/resource:$iconos\vegeta.png,vegeta.png" "/resource:$iconos\conejitos.png,conejitos.png" "/resource:$iconos\gatito.png,gatito.png" (Join-Path $PSScriptRoot 'Lanzador.cs')
exit $LASTEXITCODE
