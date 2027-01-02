param([Parameter(Mandatory)][string]$Scanner)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path "$PSScriptRoot\..").Path
$base = Join-Path $env:LOCALAPPDATA 'CivicSense-AI-Backups'
$homeDir = Join-Path $base 'daily'
$python = Join-Path $repo '.venv\Scripts\python.exe'
$owner = [Security.Principal.WindowsIdentity]::GetCurrent().Name
if (!(Test-Path $python) -or (Get-Item $base).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Check protected local storage and Python'}
if ((Get-FileHash $Scanner).Hash -ne '17157E2EE8B76FC8B1D8BEE607A250E34B8A8023C8BC81822D4B5EE4D78FCB7C') {throw 'Unexpected Gitleaks binary'}
if (!(Test-Path $homeDir)) { New-Item -ItemType Directory -Path "$homeDir\scripts" | Out-Null }
foreach ($dir in $homeDir,"$homeDir\scripts"){
    if ((Get-Item $dir).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Redirected task directory'}
}
$files = @{
    'daily.py' = "$PSScriptRoot\daily.py"
    'scripts\private_backup.py' = "$PSScriptRoot\private_backup.py"
    'scripts\backup_reviews.py' = "$PSScriptRoot\backup_reviews.py"
    'gitleaks.exe' = $Scanner
}
$hashes = @{}
foreach ($file in $files.Keys) {
    $hashes[$file] = (Get-FileHash $files[$file]).Hash.ToLowerInvariant()
    Copy-Item -LiteralPath $files[$file] -Destination (Join-Path $homeDir $file)
}
$config = @{repo=$repo;hashes=$hashes} | ConvertTo-Json
[IO.File]::WriteAllText("$homeDir\config.json",$config)
$principal = New-ScheduledTaskPrincipal -UserId $owner -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 20) -ExecutionTimeLimit (New-TimeSpan -Minutes 45) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
foreach ($mode in 'backup','security'){
    $task = "CivicSense-AI-$mode"
    $time = if ($mode -eq 'backup') {'06:00'} else {'07:00'}
    $trigger = New-ScheduledTaskTrigger -Daily -At $time
    $action = New-ScheduledTaskAction -Execute $python -Argument ('-I -B "'+$homeDir+'\daily.py" '+$mode) -WorkingDirectory $homeDir
    $prior = Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
    if ($prior -and ($prior.Actions.Execute -ne $python -or $prior.Actions.Arguments -ne $action.Arguments)) {throw 'Unrelated task exists'}
    Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Select-Object TaskName,State
}
