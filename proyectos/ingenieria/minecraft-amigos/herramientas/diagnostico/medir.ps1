param([int]$Puerto = 25568, [int]$Minutos = 10, [string]$Etq = 'apretundo')
# Graba JFR del server, el trafico de red de la note y el ping desde la PC, con los jugadores adentro.
$sp = 'C:\Users\frans\MinecraftServer\diagnostico'
$jdk = 'C:\Users\frans\AppData\Roaming\PrismLauncher\java\java-runtime-delta\bin'
$srvpid = (Get-NetTCPConnection -LocalPort $Puerto -State Listen).OwningProcess
"server pid $srvpid"
& "$jdk\jcmd.exe" $srvpid JFR.start name=lag settings=profile duration=$($Minutos*60)s filename="$sp\$Etq.jfr" | Select-Object -Last 1
# los adaptadores se buscan por patron: el nombre del de ZeroTier lleva el id de la red, que no entra al repo (R-02)
$ad = @(Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and ($_.Name -like 'Wi-Fi*' -or $_.Name -like 'Ethernet*' -or $_.Name -like 'ZeroTier*') } | ForEach-Object Name)
$ant = @{}; foreach ($a in $ad) { $s = Get-NetAdapterStatistics -Name $a; $ant[$a] = @($s.SentBytes, $s.ReceivedBytes) }
$out = "$sp\$Etq-red.csv"; 'hora,adaptador,KBs_salida,KBs_entrada,conexiones' | Set-Content $out
$t0 = Get-Date
while (((Get-Date) - $t0).TotalMinutes -lt $Minutos) {
    Start-Sleep 10
    $con = (Get-NetTCPConnection -LocalPort $Puerto -State Established -EA 0).Count
    foreach ($a in $ad) {
        $s = Get-NetAdapterStatistics -Name $a
        $tx = ($s.SentBytes - $ant[$a][0]) / 10KB; $rx = ($s.ReceivedBytes - $ant[$a][1]) / 10KB
        $ant[$a] = @($s.SentBytes, $s.ReceivedBytes)
        "{0},{1},{2:N0},{3:N0},{4}" -f (Get-Date -Format HH:mm:ss), $a.Split(' ')[0], $tx, $rx, $con | Add-Content $out
    }
}
'listo'
