<#
Stanza CV runnerni oynaga bog'lanmagan, oynasiz alohida jarayon sifatida ishga
tushiradi (Win32_Process.Create, conhost --headless). Chiqish restart-*.log /
restart-*.err.log fayllariga yoziladi. Ixtiyoriy ko'rinadigan oyna faqat logni
ko'rsatadi (Get-Content -Wait); uni yopish runnerni to'xtatmaydi.

Ishga tushirishdan oldin stanza_prepare_restart.py chaqirilgan bo'lishi kerak
(watchdog buni o'zi qiladi). Natija: bitta JSON satr (cmd/runner/oyna PID, log).
#>
param(
    [string]$ResultsRoot = (Join-Path $PSScriptRoot '..\results\_stanza_cv_search_v2'),
    [ValidateSet('full-cv', 'selected-seeds', 'final-c33')][string]$RunnerMode = 'full-cv',
    [switch]$NoLogWindow
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not (Test-Path -LiteralPath $ResultsRoot)) {
    New-Item -ItemType Directory -Path $ResultsRoot | Out-Null
}
$ResultsRoot = (Resolve-Path $ResultsRoot).Path
$python = Join-Path $repo 'venv\Scripts\python.exe'
$stamp = [DateTime]::Now.ToString('yyyyMMdd-HHmmssfff')
$log = Join-Path $ResultsRoot "restart-detached-$stamp.log"
$err = Join-Path $ResultsRoot "restart-detached-$stamp.err.log"
New-Item -ItemType File -Path $log, $err | Out-Null

# conhost --headless: oynasiz konsol; runner va uning bolalari shu konsolni meros qiladi.
$conhost = Join-Path $env:SystemRoot 'System32\conhost.exe'
# final-c33: C33 yakuniy o'qitish skripti (argumentsiz); qolganlari CV runner rejimlari.
if ($RunnerMode -eq 'final-c33') { $script = 'scripts\final_train_c33.py'; $scriptArgs = '' }
else { $script = 'scripts\stanza_cv_runner.py'; $scriptArgs = "--$RunnerMode" }
$runnerCommand = '"{0}" --headless cmd.exe /d /s /c ""{1}" -B -u {2} {3} 1>>"{4}" 2>>"{5}""' -f $conhost, $python, $script, $scriptArgs, $log, $err
$created = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine = $runnerCommand; CurrentDirectory = $repo
}
if ($created.ReturnValue -ne 0) {
    throw "Runner ishga tushmadi: Win32_Process.Create kodi $($created.ReturnValue)"
}
$cmdPid = [int]$created.ProcessId
$runnerPid = $null
for ($i = 0; $i -lt 50 -and -not $runnerPid; $i++) {
    Start-Sleep -Milliseconds 200
    $all = @(Get-CimInstance Win32_Process)
    $tree = @{ $cmdPid = $true }
    do {
        $added = 0
        foreach ($p in $all) {
            if (-not $tree.ContainsKey([int]$p.ProcessId) -and $tree.ContainsKey([int]$p.ParentProcessId)) {
                $tree[[int]$p.ProcessId] = $true; $added++
            }
        }
    } while ($added)
    $child = $all | Where-Object { $tree.ContainsKey([int]$_.ProcessId) -and $_.Name -eq 'python.exe' -and
        $_.CommandLine -like "*$(Split-Path $script -Leaf)*" } | Select-Object -First 1
    if ($child) { $runnerPid = [int]$child.ProcessId }
}

$windowPid = $null
if (-not $NoLogWindow) {
    $inner = @'
$Host.UI.RawUI.WindowTitle = 'Ilmiy hisob — log (yopish ishni to''xtatmaydi)'
Write-Host "Stanza CV __MODE__: runner oynasiz alohida jarayon (cmd PID __CMDPID__). Bu oyna faqat logni ko'rsatadi; yopsangiz ham hisob davom etadi."
Write-Host "Holat: .\scripts\stanza_status.ps1 -ResultsRoot '__RESULTS__'"
Get-Content -LiteralPath '__LOG__' -Wait -Encoding UTF8
'@
    $inner = $inner.Replace('__MODE__', "--$RunnerMode").Replace('__CMDPID__', "$cmdPid").
        Replace('__RESULTS__', $ResultsRoot.Replace("'", "''")).Replace('__LOG__', $log.Replace("'", "''"))
    $encoded = [Convert]::ToBase64String([System.Text.Encoding]::Unicode.GetBytes($inner))
    $window = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
        CommandLine = "powershell.exe -NoProfile -NoExit -ExecutionPolicy Bypass -EncodedCommand $encoded"
        CurrentDirectory = $repo
    }
    if ($window.ReturnValue -eq 0) { $windowPid = [int]$window.ProcessId }
}

[pscustomobject]@{
    cmd_pid = $cmdPid; runner_pid = $runnerPid; log_window_pid = $windowPid
    log = $log; err_log = $err; mode = $RunnerMode
} | ConvertTo-Json -Compress
