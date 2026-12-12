param(
    [string]$ResultsRoot = (Join-Path $PSScriptRoot '..\results\_stanza_cv_search_v2')
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$budgetPath = Join-Path $ResultsRoot 'budget.json'
$manifestPath = Join-Path $ResultsRoot 'manifest.json'
$lockPath = Join-Path $ResultsRoot 'run.lock'
if (-not (Test-Path -LiteralPath $budgetPath)) {
    throw "CV xarajat qaydi topilmadi: $budgetPath"
}
$budget = Get-Content -LiteralPath $budgetPath -Raw -Encoding UTF8 | ConvertFrom-Json
$entries = @()
if (Test-Path -LiteralPath $manifestPath) {
    $manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $entries = @($manifest.fits.PSObject.Properties)
}

$active = $false
if (Test-Path -LiteralPath $lockPath) {
    $stream = [System.IO.File]::Open(
        $lockPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite,
        [System.IO.FileShare]::ReadWrite)
    try {
        try {
            $stream.Lock(0, 1)
            $stream.Unlock(0, 1)
        } catch [System.IO.IOException] {
            $active = $true
        }
    } finally {
        $stream.Dispose()
    }
}

$completed = @($entries | Where-Object { $_.Value.status -eq 'completed' })
$failed = @($entries | Where-Object { $_.Value.status -eq 'failed' })
$recordedRunning = @($entries | Where-Object { $_.Value.status -eq 'running' })
$recordedInterrupted = @($entries | Where-Object { $_.Value.status -eq 'interrupted' })
$running = 0
$interrupted = $recordedInterrupted.Count
if ($active) {
    $running = $recordedRunning.Count
} else {
    $interrupted += $recordedRunning.Count
}
$last = 'topilmadi'
if ($recordedRunning.Count -gt 0) {
    $last = $recordedRunning[-1].Name
} elseif ($entries.Count -gt 0) {
    $last = $entries[-1].Name
}

$eta = 'jarayon ishlamayapti'
$source = 'hisoblanmadi'
if ($active) {
    $durations = @()
    foreach ($item in $completed) {
        $resultPath = [System.IO.Path]::Combine($repo, [string]$item.Value.result)
        $result = Get-Content -LiteralPath $resultPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($null -eq $result.fit_wall_seconds) {
            continue
        }
        if ($result.fit_wall_seconds -le 0) {
            throw "Fit vaqti noto'g'ri: $resultPath"
        }
        $durations += [double]$result.fit_wall_seconds
    }
    if ($durations.Count -gt 0) {
        $secondsPerFit = ($durations | Measure-Object -Average).Average
        $source = 'tugallangan fitlar o''rtachasi'
    } else {
        $secondsPerFit = [double]$budget.fit_wall_seconds
        $source = 'alohida sinov fiti'
    }
    if ($secondsPerFit -le 0) {
        throw "Taxmin uchun fit vaqti noto'g'ri."
    }
    $remaining = [Math]::Max(0, [int]$budget.planned_fit_count - $completed.Count - $failed.Count)
    $eta = (Get-Date).AddSeconds($remaining * $secondsPerFit).ToString('yyyy-MM-dd HH:mm:ss zzz')
}

Write-Output ("completed={0} failed={1} running={2} interrupted={3} jami={4} oxirgi={5} taxminiy_tugash={6} manba={7}" -f
    $completed.Count, $failed.Count, $running, $interrupted,
    $budget.planned_fit_count, $last, $eta, $source)
