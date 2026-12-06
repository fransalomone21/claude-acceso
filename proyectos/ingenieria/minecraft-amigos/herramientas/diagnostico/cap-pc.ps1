$s = 'C:\Users\Fran\lp-todo\cap-mc.ps1'
$cuerpo = @'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type 'using System.Runtime.InteropServices; public class D { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }'
[D]::SetProcessDPIAware() | Out-Null
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
$bmp.Save('C:\Users\Fran\lp-todo\cap-mc.png', [System.Drawing.Imaging.ImageFormat]::Png)
'@
Set-Content -Path $s -Value $cuerpo -Encoding UTF8
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File $s"
$p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'cap-mc' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName 'cap-mc'
Start-Sleep 6
Unregister-ScheduledTask -TaskName 'cap-mc' -Confirm:$false
'captura ' + (Get-Item 'C:\Users\Fran\lp-todo\cap-mc.png').LastWriteTime
$log = Join-Path $env:APPDATA 'PrismLauncher\instances\Tienda 1.21.1\.minecraft\logs\latest.log'
'--- log del cliente: ' + (Get-Item $log).LastWriteTime
Select-String -Path $log -Pattern 'Disconnect|disconnect|Timed out|lost connection|Connecting to|lagging|Can.t keep up|ERROR\]|Exception' | Select-Object -Last 25 | ForEach-Object { $_.Line.Substring(0, [Math]::Min(220, $_.Line.Length)) }
