# Corre PowerShell en la NOTEBOOK desde la PC (la vuelta de en-pc.ps1), siempre codificado. Necesita que la notebook
# haya corrido preparar-ssh-note.ps1 una vez. Uso:  en-note.ps1 -Comando 'Get-PSDrive C'
# Sale 0 si el comando remoto salio 0, y 1 si no.
param(
    [Parameter(Mandatory)][string]$Comando,
    [string]$Destino = "frans@10.147.20.2",
    [string]$Llave = (Join-Path $env:USERPROFILE ".ssh\note-desde-pc")
)
$b64 = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($Comando))
ssh -o ConnectTimeout=15 -o BatchMode=yes -i $Llave $Destino "powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand $b64" 2>&1 |
    Where-Object { "$_" -notmatch '^#< CLIXML|^<Objs Version' }
exit $LASTEXITCODE
