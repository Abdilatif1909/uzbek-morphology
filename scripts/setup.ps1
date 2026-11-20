[CmdletBinding()]
param(
    [switch]$ForceDownload
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $Root

function Assert-Command {
    param([string]$Name)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Kerakli buyruq topilmadi: $Name"
    }
}

function Get-Sha256 {
    param([string]$Path)
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Initialize-PinnedRepository {
    param(
        [string]$Url,
        [string]$Path,
        [string]$Commit
    )
    if (Test-Path $Path) {
        if (-not (Test-Path (Join-Path $Path ".git"))) {
            throw "Mavjud yo'l Git kloni emas: $Path"
        }
    } else {
        git clone -c core.autocrlf=false $Url $Path
        if ($LASTEXITCODE -ne 0) { throw "Clone muvaffaqiyatsiz: $Url" }
    }
    git -C $Path config core.autocrlf false
    git -C $Path checkout --detach $Commit
    if ($LASTEXITCODE -ne 0) { throw "Commitni checkout qilib bo'lmadi: $Commit" }
    $actual = (git -C $Path rev-parse HEAD).Trim()
    if ($actual -ne $Commit) {
        throw "Kutilmagan commit: $Path ($actual)"
    }
}

Assert-Command git
Assert-Command python
$BootstrapPython = (& python -c "import sys; print(sys.executable)").Trim()
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $BootstrapPython)) {
    throw "Python interpreteri aniqlanmadi"
}
$BootstrapVersion = (& $BootstrapPython --version).Trim()
if ($LASTEXITCODE -ne 0 -or $BootstrapVersion -notmatch '^Python 3\.12(?:\.\d+)?$') {
    throw "Python 3.12 talab qilinadi: $BootstrapVersion"
}

$Venv = Join-Path $Root "venv"
if (-not (Test-Path (Join-Path $Venv "Scripts\python.exe"))) {
    & $BootstrapPython -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw "venv yaratilmadi" }
}
$Python = Join-Path $Venv "Scripts\python.exe"
& $Python -m pip install --upgrade pip
& $Python -m pip install -r (Join-Path $Root "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "requirements.txt o'rnatilmadi" }

$UzUDT = Join-Path $Root "data\raw\UD_Uzbek-UzUDT"
$UT = Join-Path $Root "data\raw\UD_Uzbek-UT"
$Tools = Join-Path $Root "data\external\UD-tools"
Initialize-PinnedRepository `
    "https://github.com/UniversalDependencies/UD_Uzbek-UzUDT.git" `
    $UzUDT "170a1b303619b58273b4bc84fe45c241a039101f"
Initialize-PinnedRepository `
    "https://github.com/UniversalDependencies/UD_Uzbek-UT.git" `
    $UT "95d31e8a28d999365c5f241d6a2731745ce70234"
Initialize-PinnedRepository `
    "https://github.com/UniversalDependencies/tools.git" `
    $Tools "c616a8ce0e2a54af6864157bd747db640cbb281e"

$HfDir = Join-Path $Root "data\external\hf"
$HfFile = Join-Path $HfDir "train-00025-of-00136.parquet"
$HfUrl = "https://huggingface.co/datasets/Digitaluz/uzbek-language-corpus/resolve/" +
    "ba08f75ce2680c5fe35921ff45905f8c709db534/data/train-00025-of-00136.parquet"
$HfHash = "c030d26a7aa04b85ed8a1be158ec97b3a354b73fc43d5fa9316e2ecf0eb1c16b"
New-Item -ItemType Directory -Force $HfDir | Out-Null
if ((Test-Path $HfFile) -and ((Get-Sha256 $HfFile) -ne $HfHash)) {
    if (-not $ForceDownload) {
        throw "HF shard hash nomuvofiq: $HfFile"
    }
    Remove-Item -LiteralPath $HfFile
}
if (-not (Test-Path $HfFile)) {
    Invoke-WebRequest -Uri $HfUrl -OutFile $HfFile
}
if ((Get-Sha256 $HfFile) -ne $HfHash) {
    throw "HF shard SHA-256 mos kelmadi"
}

$Normalized = Join-Path $Root "data\normalized\r2.19"
if (-not (Test-Path $Normalized)) {
    & $Python -B (Join-Path $Root "src\normalize_apostrophes.py") `
        --output-root $Normalized `
        --csv (Join-Path $Root "data\external\setup\normalization_changes.csv") `
        --report (Join-Path $Root "data\external\setup\normalization_report.json")
    if ($LASTEXITCODE -ne 0) { throw "Normalizatsiya muvaffaqiyatsiz" }
}

$ExpectedNormalized = @{
    "UD_Uzbek-UzUDT\uz_uzudt-ud-train.conllu" =
        "476479be0fb99c6badee78b6f35f2f40850e7c72f94a89671d6ea63e1c09a878"
    "UD_Uzbek-UzUDT\uz_uzudt-ud-test.conllu" =
        "c26657c78cd04d49b1300aa146bfb3360445fc1af507611b607e0feb36a0b0ec"
    "UD_Uzbek-UT\uz_ut-ud-test.conllu" =
        "478183ef09cea1e82ddb1f19a1c37e7198968b7f3c72dba1a0b5139fe222dbc0"
}
foreach ($relative in $ExpectedNormalized.Keys) {
    $path = Join-Path $Normalized $relative
    if ((Get-Sha256 $path) -ne $ExpectedNormalized[$relative]) {
        throw "Normalizatsiyalangan fayl SHA-256 mos kelmadi: $relative"
    }
}

$Rebuilt = Join-Path $Root "data\external\rebuilt-v4"
if (Test-Path $Rebuilt) {
    Remove-Item -LiteralPath $Rebuilt -Recurse
}
& $Python -B (Join-Path $Root "src\make_splits.py") --output $Rebuilt
if ($LASTEXITCODE -ne 0) { throw "make_splits.py muvaffaqiyatsiz" }

$BuiltManifestPath = Join-Path $Rebuilt "manifest.json"
$TrackedManifestPath = Join-Path $Root "data\splits\v4\manifest.json"
$BuiltManifest = [IO.File]::ReadAllText($BuiltManifestPath).Replace("`r`n", "`n")
$TrackedManifest = [IO.File]::ReadAllText($TrackedManifestPath).Replace("`r`n", "`n")
if ($BuiltManifest -ne $TrackedManifest) {
    throw "V4 manifest qayta hosil qilingan nusxa bilan mos kelmadi"
}

$Manifest = Get-Content -Raw -LiteralPath $TrackedManifestPath | ConvertFrom-Json
$LocalSplit = Join-Path $Root "data\splits\v4"
foreach ($property in $Manifest.files.PSObject.Properties) {
    $builtFile = Join-Path $Rebuilt $property.Name
    if ((Get-Sha256 $builtFile) -ne $property.Value.sha256) {
        throw "V4 fayl SHA-256 mos kelmadi: $($property.Name)"
    }
    Copy-Item -LiteralPath $builtFile -Destination (Join-Path $LocalSplit $property.Name) -Force
}

Write-Host "Setup tayyor. PyTorch alohida o'rnatiladi. GPU tekshiruvi:" -ForegroundColor Green
& $Python -B (Join-Path $Root "scripts\check_gpu.py")
