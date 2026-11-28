# Mixed Jarvis - Windows 11 Task Scheduler Autostart Installer
# Run this script once as Administrator or normal user in PowerShell.

$Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-WindowStyle Hidden -ExecutionPolicy Bypass -Command `"cd '$PSScriptRoot\..'; python -m mixed_jarvis.pc_worker.worker_daemon`""
$Trigger = New-ScheduledTaskTrigger -AtLogOn
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName "MixedJarvisWorker" -Action $Action -Trigger $Trigger -Settings $Settings -Description "Mixed Jarvis Persistent PC Daemon & SQLite Storage Vault" -Force

Write-Host "Mixed Jarvis Worker task successfully registered in Windows Task Scheduler!" -ForegroundColor Green
Write-Host "It will now start automatically whenever you log into Windows." -ForegroundColor Cyan
