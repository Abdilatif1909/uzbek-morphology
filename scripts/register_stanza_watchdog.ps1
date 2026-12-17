param(
    [string]$TaskName = 'StanzaCvWatchdog',
    [int]$IntervalMinutes = 10,
    [string]$ResultsRoot = (Join-Path $PSScriptRoot '..\results\_stanza_cv_search_v2'),
    [ValidateSet('full-cv', 'selected-seeds')][string]$RunnerMode = 'full-cv'
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$watchdog = Join-Path $repo 'scripts\stanza_watchdog.ps1'
$ResultsRoot = (Resolve-Path $ResultsRoot).Path
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name

# conhost --headless: watchdog o'zi oyna ochmaydi; CV oynasini u alohida ochadi.
$action = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" `
    -Argument ("--headless powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File `"{0}`" -ResultsRoot `"{1}`" -RunnerMode {2}" -f $watchdog, $ResultsRoot, $RunnerMode) `
    -WorkingDirectory $repo
$logon = New-ScheduledTaskTrigger -AtLogOn -User $user
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
# Interactive: faqat foydalanuvchi tizimda bo'lganda ishlaydi, oyna ko'rinadi.
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger @($logon, $repeat) `
    -Settings $settings -Principal $principal `
    -Description "Stanza CV watchdog ($RunnerMode): $ResultsRoot" -Force | Out-Null
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State
(Get-ScheduledTask -TaskName $TaskName).Triggers |
    Select-Object @{n = 'Trigger'; e = { $_.CimClass.CimClassName } },
        @{n = 'Repetition'; e = { $_.Repetition.Interval } }, StartBoundary
