$ErrorActionPreference = "Stop"

# Define project paths
$projectPath = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectPath ".venv\Scripts\python.exe"
$scriptPath = Join-Path $projectPath "run_pipeline.py"

# Define scheduled task name
$taskName = "US Weather Disaster Intelligence Pipeline"

# Validate required files
if (-not (Test-Path $pythonPath -PathType Leaf)) {
    throw "Python virtual environment not found: $pythonPath"
}

if (-not (Test-Path $scriptPath -PathType Leaf)) {
    throw "Pipeline script not found: $scriptPath"
}

# Prevent accidental replacement of an existing task
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    Write-Host "Scheduled task already exists."
    Write-Host "Existing configuration has been preserved."
    return
}

# Define pipeline execution action
$action = New-ScheduledTaskAction `
    -Execute $pythonPath `
    -Argument "`"$scriptPath`"" `
    -WorkingDirectory $projectPath

# Schedule execution every six hours
$triggers = @(
    New-ScheduledTaskTrigger -Daily -At "12:00 AM"
    New-ScheduledTaskTrigger -Daily -At "6:00 AM"
    New-ScheduledTaskTrigger -Daily -At "12:00 PM"
    New-ScheduledTaskTrigger -Daily -At "6:00 PM"
)

# Preserve local execution times
foreach ($trigger in $triggers) {
    $trigger.StartBoundary = $trigger.StartBoundary -replace 'Z$', ''
}

# Configure execution reliability
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5) `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)

# Configure the current Windows user
$currentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name

$principal = New-ScheduledTaskPrincipal `
    -UserId $currentUser `
    -LogonType Interactive `
    -RunLevel Limited

# Register the scheduled task
Register-ScheduledTask `
    -TaskName $taskName `
    -Action $action `
    -Trigger $triggers `
    -Settings $settings `
    -Principal $principal `
    -Description "Automatically execute all four weather and disaster ETL pipelines every six hours."

# Display registration summary
Write-Host ""
Write-Host "Pipeline scheduling configured successfully."
Write-Host "Task name: $taskName"
Write-Host "Execution frequency: Every six hours"
Write-Host "Execution times: 12 AM, 6 AM, 12 PM, 6 PM"
Write-Host "Execution mode: Logged-in Windows user"