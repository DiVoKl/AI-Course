# Stops only dnbres_run.py, in the rest after days 8400-8499, when no run is going.
$log = Join-Path $PSScriptRoot 'DNBRES\DNBRES_progress.log'
while (-not (Select-String -Path $log -Pattern 'PROGRESS .*days 8400-8499 finished' -Quiet)) { Start-Sleep 5 }
$p = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -match 'dnbres_run\.py' }
$p | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; "stopped $($_.ProcessId) $($_.CommandLine)" }
Get-Date
