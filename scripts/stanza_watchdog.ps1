<#
Stanza CV watchdog: runner to'xtagan bo'lsa, CV'ni README_RUN.md usulida qayta
ishga tushiradi. Task Scheduler har 10 daqiqada va tizimga kirishda chaqiradi.

Qoidalar:
- run.lock band bo'lsa yoki runner jarayoni bo'lsa, hech narsa qilinmaydi.
- Ishga tushirishdan oldin stanza_prepare_restart.py lock ostida uzilgan
  fitlarga restart_from_scratch qo'yadi (har doim noldan).
- Oxirgi qayta ishga tushirishdan beri completed soni oshmagan bo'lsa, bu
  ketma-ket qayta ishga tushirish hisoblanadi. MaxConsecutiveRestarts dan
  ko'p kerak bo'lsa, watchdog to'xtaydi (halted) va logga ogohlantirish yozadi.
  Qayta yoqish: watchdog_state.json ni o'chiring yoki -Reset bilan chaqiring.
#>
param(
    [string]$ResultsRoot = (Join-Path $PSScriptRoot '..\results\_stanza_cv_search_v2'),
    [ValidateSet('full-cv', 'selected-seeds')][string]$RunnerMode = 'full-cv',
    [int]$MaxConsecutiveRestarts = 3,
    # Har qanday Stanza runner: GPU'da ikki runner bir vaqtda ishlamasin.
    [string]$RunnerPattern = '*stanza_cv_runner.py*',
    [switch]$NoLaunch,
    [switch]$Reset
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not (Test-Path -LiteralPath $ResultsRoot)) {
    New-Item -ItemType Directory -Path $ResultsRoot | Out-Null
}
$ResultsRoot = (Resolve-Path $ResultsRoot).Path
$logPath = Join-Path $ResultsRoot 'watchdog.log'
$statePath = Join-Path $ResultsRoot 'watchdog_state.json'
$lockPath = Join-Path $ResultsRoot 'run.lock'
$python = Join-Path $repo 'venv\Scripts\python.exe'
$prepare = Join-Path $repo 'scripts\stanza_prepare_restart.py'

function Write-WatchdogLog([string]$Message) {
    $line = '{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'), $Message
    [System.IO.File]::AppendAllText($logPath, $line + "`n", [System.Text.UTF8Encoding]::new($false))
}

function Save-State($State) {
    $json = $State | ConvertTo-Json
    [System.IO.File]::WriteAllText($statePath, $json, [System.Text.UTF8Encoding]::new($false))
}

function Test-LockBusy {
    if (-not (Test-Path -LiteralPath $lockPath)) { return $false }
    $stream = [System.IO.File]::Open($lockPath, 'Open', 'ReadWrite', 'ReadWrite')
    try {
        try { $stream.Lock(0, 1); $stream.Unlock(0, 1); return $false }
        catch [System.IO.IOException] { return $true }
    } finally { $stream.Dispose() }
}

if ($Reset -and (Test-Path -LiteralPath $statePath)) {
    Remove-Item -LiteralPath $statePath
    Write-WatchdogLog 'RESET: holat tozalandi.'
}
$state = [pscustomobject]@{ consecutive_restarts = 0; completed_at_last_restart = -1; halted = $false; last_restart = $null }
if (Test-Path -LiteralPath $statePath) {
    $state = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
}
if ($state.halted) {
    exit 0
}

if (Test-LockBusy) {
    Write-WatchdogLog 'OK: run.lock band, runner ishlayapti.'
    exit 0
}
$runners = @(Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
    Where-Object { $_.CommandLine -and $_.CommandLine -like $RunnerPattern })
if ($runners.Count -gt 0) {
    Write-WatchdogLog ("OGOHLANTIRISH: run.lock bo'sh, lekin runner jarayoni bor (PID {0}); ishga tushirilmadi." -f (($runners.ProcessId) -join ','))
    exit 0
}

$env:PYTHONUTF8 = '1'
$output = & $python -B $prepare --output $ResultsRoot
$code = $LASTEXITCODE
if ($code -eq 3) {
    Write-WatchdogLog 'OK: tayyorlash paytida lock band bo''ldi; runner ishlayapti.'
    exit 0
}
if ($code -eq 4) {
    # Run hali boshlanmagan: manifest va budget.json runner birinchi ishga tushganda yoziladi.
    Write-WatchdogLog 'BOSHLANMAGAN: manifest/budget.json yo''q; birinchi ishga tushirish.'
    $summary = [pscustomobject]@{ completed = 0; final_failed = 0; remaining = 1; marked = @() }
} elseif ($code -ne 0) {
    Write-WatchdogLog "XATO: stanza_prepare_restart.py chiqish kodi $code; $output"
    exit 1
} else {
    $summary = ($output | Select-Object -Last 1) | ConvertFrom-Json
}
if ($summary.marked.Count -gt 0) {
    Write-WatchdogLog ('Noldan boshlanadigan fitlar: {0}' -f ($summary.marked -join ', '))
}
if ($summary.remaining -le 0) {
    Write-WatchdogLog ('TUGAGAN: completed={0} final_failed={1}; qayta ishga tushirish kerak emas.' -f $summary.completed, $summary.final_failed)
    exit 0
}

if ([int]$summary.completed -gt [int]$state.completed_at_last_restart) {
    $state.consecutive_restarts = 0
}
if ([int]$state.consecutive_restarts -ge $MaxConsecutiveRestarts) {
    $state.halted = $true
    Save-State $state
    Write-WatchdogLog ("OGOHLANTIRISH: ketma-ket {0} qayta ishga tushirishdan keyin ham completed={1} oshmadi; watchdog to'xtadi. Sababni tekshiring, so'ng -Reset bilan yoqing." -f $state.consecutive_restarts, $summary.completed)
    exit 0
}

$state.consecutive_restarts = [int]$state.consecutive_restarts + 1
$state.completed_at_last_restart = [int]$summary.completed
$state.last_restart = (Get-Date -Format o)
if ($NoLaunch) {
    Save-State $state
    Write-WatchdogLog ('NOLAUNCH: ishga tushirilardi (ketma-ket {0}/{1}, completed={2}, qolgan={3}).' -f $state.consecutive_restarts, $MaxConsecutiveRestarts, $summary.completed, $summary.remaining)
    exit 0
}

# README_RUN.md usuli: alohida ko'rinadigan oyna, -NoNewWindow bilan runner.
$inner = @'
$Host.UI.RawUI.WindowTitle = 'Ilmiy hisob — yopmang'
Set-Location -LiteralPath '__REPO__'
Write-Host "Stanza CV runner __MODE__ (watchdog, README_RUN.md usuli). Bu oynani YOPMANG. Holat: .\scripts\stanza_status.ps1 -ResultsRoot '__RESULTS__'"
Start-Process -NoNewWindow -FilePath (Resolve-Path .\venv\Scripts\python.exe) -WorkingDirectory (Get-Location).Path -ArgumentList '-B','-u','.\scripts\stanza_cv_runner.py','__MODE__' -RedirectStandardOutput ('__RESULTS__\restart-{0}-{1}.log' -f $PID,[DateTime]::Now.ToString('yyyyMMdd-HHmmssfff')) -RedirectStandardError ('__RESULTS__\restart-{0}-{1}.err.log' -f $PID,[DateTime]::Now.ToString('yyyyMMdd-HHmmssfff'))
'@
$inner = $inner.Replace('__REPO__', $repo.Replace("'", "''")).Replace('__MODE__', "--$RunnerMode").Replace('__RESULTS__', $ResultsRoot.Replace("'", "''"))
$encoded = [Convert]::ToBase64String([System.Text.Encoding]::Unicode.GetBytes($inner))
# WMI orqali: oyna Task Scheduler vazifasi jarayon daraxtidan tashqarida qoladi.
$created = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine = "powershell.exe -NoProfile -NoExit -ExecutionPolicy Bypass -EncodedCommand $encoded"
    CurrentDirectory = $repo
}
if ($created.ReturnValue -ne 0) {
    Write-WatchdogLog "XATO: oyna ochilmadi, Win32_Process.Create kodi $($created.ReturnValue)."
    exit 1
}
Save-State $state
Write-WatchdogLog ('QAYTA ISHGA TUSHIRILDI: oyna PID {0}; ketma-ket {1}/{2}; completed={3}; qolgan={4}.' -f $created.ProcessId, $state.consecutive_restarts, $MaxConsecutiveRestarts, $summary.completed, $summary.remaining)
