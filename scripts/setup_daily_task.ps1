# Registers a daily Windows Scheduled Task to run auto_daily_generator.py at 00:05
# If the PC was turned off at midnight, StartWhenAvailable runs it as soon as the PC turns on.

$TaskName = "PixelArtDailyAutoGen"
$PythonExe = (Get-Command python -ErrorAction Stop).Source
$ScriptPath = "D:\pop-pixel-game\scripts\auto_daily_generator.py"

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$ScriptPath`" --days 1 --size 48" -WorkingDirectory "D:\pop-pixel-game"
$Trigger = New-ScheduledTaskTrigger -Daily -At "00:05"
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Description "Auto-generate daily Pixel Art stickers for D:\pop-pixel-game" -Force | Out-Null
Write-Host "Scheduled task '$TaskName' registered successfully (daily at 00:05, StartWhenAvailable=True)."
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State
