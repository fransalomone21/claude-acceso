# Mide la prioridad (CPU, disco, memoria) de los procesos que escuchan en los puertos dados; con -Normal la pone en normal
# sin reiniciarlos. La baja se hereda de padre a hijo: la Casa prendida por el Programador de tareas se la pasa a los servers.
# Uso: .\prioridad.ps1 8765,25570            (ROJO y salida 1 si alguno esta por debajo de normal)
#      .\prioridad.ps1 8765 -Normal
param([string]$Puertos, [switch]$Normal)   # texto y no [int[]]: con powershell -File, 8765,25570 llega pegado como un solo numero
Add-Type -Namespace W -Name N -MemberDefinition @'
[DllImport("ntdll.dll")] public static extern int NtQueryInformationProcess(System.IntPtr h, int c, ref int v, int n, System.IntPtr r);
[DllImport("ntdll.dll")] public static extern int NtSetInformationProcess(System.IntPtr h, int c, ref int v, int n);
'@
$rojo = $false
foreach ($p in [int[]]($Puertos -split "[ ,]+")) {
    $c = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $c) { Write-Output ":$p nadie escucha"; continue }
    $q = Get-Process -Id $c.OwningProcess
    if ($Normal) {
        $q.PriorityClass = 'Normal'; $io = 2; $mem = 5
        [void][W.N]::NtSetInformationProcess($q.Handle, 33, [ref]$io, 4)
        [void][W.N]::NtSetInformationProcess($q.Handle, 39, [ref]$mem, 4)
        $q.Refresh()
    }
    $io = -1; $mem = -1
    [void][W.N]::NtQueryInformationProcess($q.Handle, 33, [ref]$io, 4, [IntPtr]::Zero)
    [void][W.N]::NtQueryInformationProcess($q.Handle, 39, [ref]$mem, 4, [IntPtr]::Zero)
    $baja = ("$($q.PriorityClass)" -in 'Idle', 'BelowNormal') -or ($io -ge 0 -and $io -lt 2) -or ($mem -ge 0 -and $mem -lt 5)
    if ($baja) { $rojo = $true }
    Write-Output (":{0} {1} {2}: CPU {3}, disco {4} (normal 2), memoria {5} (normal 5) {6}" -f $p, $q.ProcessName, $q.Id, $q.PriorityClass, $io, $mem, $(if ($baja) { '<- ROJO: baja' } else { 'OK' }))
}
exit [int]$rojo
