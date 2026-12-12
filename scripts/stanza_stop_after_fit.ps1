param(
    [Parameter(Mandatory = $true)][int]$RunnerProcessId,
    [Parameter(Mandatory = $true)][string]$FitId
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$output = Join-Path $root 'results\_stanza_cv_search_v2'
$manifestPath = Join-Path $output 'manifest.json'
$lockPath = Join-Path $output 'run.lock'
$runner = Get-CimInstance Win32_Process -Filter "ProcessId = $RunnerProcessId"
if ($null -eq $runner -or $runner.CommandLine -notlike '*stanza_cv_runner.py*--full-cv*') {
    throw "Ko'rsatilgan PID Stanza CV runner emas: $RunnerProcessId"
}
$runnerCreated = $runner.CreationDate
Write-Output ("Kuzatuv boshlandi: fit={0}, runner_pid={1}, vaqt={2}" -f
    $FitId, $RunnerProcessId, (Get-Date -Format o))

while ($true) {
    $manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $property = $manifest.fits.PSObject.Properties[$FitId]
    if ($null -eq $property) {
        throw "Kuzatilayotgan fit manifestda topilmadi: $FitId"
    }
    $entry = $property.Value
    Write-Output ("{0} fit={1} status={2} attempts={3}" -f
        (Get-Date -Format o), $FitId, $entry.status, $entry.attempts)
    if ($entry.status -eq 'completed') {
        break
    }
    $failures = @($entry.history | Where-Object { $_.status -eq 'failed' }).Count
    if ($entry.status -eq 'failed' -and $failures -ge 2) {
        throw "Kuzatilayotgan fit ikki marta failed; runnerga tegilmadi."
    }
    $current = Get-CimInstance Win32_Process -Filter "ProcessId = $RunnerProcessId"
    if ($null -eq $current -or $current.CreationDate -ne $runnerCreated) {
        throw "Runner fit tugashidan oldin to'xtagan yoki PID o'zgargan."
    }
    Start-Sleep -Seconds 10
}

$before = @(Get-CimInstance Win32_Process)
$current = Get-CimInstance Win32_Process -Filter "ProcessId = $RunnerProcessId"
if ($null -eq $current -or $current.CreationDate -ne $runnerCreated) {
    throw "To'xtatishdan oldin runner PID mos kelmadi."
}
Stop-Process -Id $RunnerProcessId -Force -ErrorAction Stop
Write-Output "Runner to'xtatildi: PID=$RunnerProcessId"
$after = @(Get-CimInstance Win32_Process)
$processes = @($before + $after | Group-Object ProcessId | ForEach-Object { $_.Group[-1] })
$known = @{}
$known[$RunnerProcessId] = $true
$descendants = @()
do {
    $added = 0
    foreach ($process in $processes) {
        $id = [int]$process.ProcessId
        if (-not $known.ContainsKey($id) -and $known.ContainsKey([int]$process.ParentProcessId)) {
            $known[$id] = $true
            $descendants += $process
            $added++
        }
    }
} while ($added -gt 0)
for ($i = $descendants.Count - 1; $i -ge 0; $i--) {
    $expected = $descendants[$i]
    $id = [int]$expected.ProcessId
    $current = Get-CimInstance Win32_Process -Filter "ProcessId = $id"
    if ($null -ne $current -and $current.CreationDate -eq $expected.CreationDate) {
        try {
            Stop-Process -Id $id -Force -ErrorAction Stop
            Write-Output "Bola jarayon to'xtatildi: PID=$id"
        } catch {
            $stillRunning = Get-CimInstance Win32_Process -Filter "ProcessId = $id"
            if ($null -ne $stillRunning -and $stillRunning.CreationDate -eq $expected.CreationDate) {
                throw
            }
        }
    }
}

$lock = [System.IO.File]::Open(
    $lockPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite,
    [System.IO.FileShare]::ReadWrite)
try {
    $lock.Lock(0, 1)
    $lock.Unlock(0, 1)
    Write-Output 'run.lock bo''sh.'
} finally {
    $lock.Dispose()
}
$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($fit in @($manifest.fits.PSObject.Properties | Where-Object { $_.Value.status -eq 'running' })) {
    $attempt = Join-Path $output ("fits\{0}\attempt{1:d3}" -f $fit.Name, [int]$fit.Value.attempts)
    Write-Output ("QISMAN_FIT={0} attempt={1} checkpoint={2} model={3}" -f
        $fit.Name, $fit.Value.attempts,
        (Test-Path -LiteralPath (Join-Path $attempt 'model_checkpoint.pt')),
        (Test-Path -LiteralPath (Join-Path $attempt 'model.pt')))
}
Write-Output ("Kuzatuv tugadi: {0}" -f (Get-Date -Format o))
