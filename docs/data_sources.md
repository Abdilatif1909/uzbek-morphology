# Data Sources for Uzbek Morphology Project

## Environment

| Item | Value |
|---|---|
| OS | Windows |
| Python (project venv) | 3.12.10 (`venv\Scripts\python.exe`) |
| Python (PATH default, 2026-11-19) | `C:\Python315\python.exe`; no `conllu` module |
| git | 2.56.0.windows.4 (installed via winget) |
| conllu | 6.0.0 |
| pandas | 3.1.1 |
| numpy | 2.5.4 (pandas dependency) |
| python-dateutil | 4.0.0 (pandas dependency) |
| tzdata | 2026.6 (pandas dependency) |

The project environment is `venv`, not `.venv`. On 2026-11-19 the
activated environment reported `conllu==6.0.0`; the unactivated PATH
interpreter did not contain that module. The earlier missing-module
finding therefore used the wrong interpreter. Recorded pinned versions
are in `requirements.txt`. The audit script uses only the standard library.

## Data Repositories

Both repositories were cloned with `git clone` (default branch, full history) on 2026-11-10 into `data/raw/`.

2026-11-19: UD `r2.19` is selected. UT was checked out at its
`r2.19` tag; UzUDT remains at its original local HEAD, whose CoNLL-U
blobs match the identical `r2.18` and `r2.19` tag commits.
The historical local pins below are retained for the `r2.18` snapshot.

## Windows newline reproducibility

2026-11-19: both existing clones now have local `core.autocrlf=false`.
Changing this setting did not rewrite raw files: the three CoNLL-U file
SHA-256 values were checked before and after. Their existing working-tree
bytes still contain CRLF. Consequently Git reports 7 UzUDT and 2 UT files
as modified; each reported file was compared with its HEAD blob after
CRLF-to-LF conversion, and the bytes matched. This is a working-tree
newline difference, not a local annotation edit. The historical r2.19 UT
raw validation reported a CRLF FORMAT error. The later authorized LF
restoration is recorded below.

For a future setup script, configure the clone **before checkout**, e.g.:

```powershell
git clone -c core.autocrlf=false https://github.com/UniversalDependencies/UD_Uzbek-UzUDT.git data\raw\UD_Uzbek-UzUDT
git clone -c core.autocrlf=false https://github.com/UniversalDependencies/UD_Uzbek-UT.git data\raw\UD_Uzbek-UT
```

Use fresh destinations only; pin and verify the chosen release commits,
file hashes and LF endings after checkout. The future setup script is
not yet implemented.

### LF tiklash va SHA-256, 2026-11-19

Foydalanuvchi ruxsati bilan ikkala klondagi modified fayllar tiklandi.
Oldin `git diff --ignore-space-at-eol --exit-code` va har bir modified
fayl uchun `working bytes.replace(CRLF, LF) == HEAD bytes` tekshirildi:
UzUDT 7, UT 2 faylda mazmun farqi yo'q edi. `git checkout -- .` dan
keyin ikkala klon `git status --porcelain` natijasi bo'sh; quyidagi
fayllarda CRLF soni 0.

| Raw fayl | LF SHA-256 |
|---|---|
| UzUDT train | `c1fb9548cbba34e3dddd5ca2af7d5eb3e37f1e8a6e640e29061ff5b9e581aa12` |
| UzUDT test | `6a191e59b6cbaade250463109581e95350702eb85fff765f407eca00ed1937dc` |
| UT test | `0a11276eed9f2d9332e211a7f2b7cde1b6532be44acf547679f914814d758808` |

V3 split alohida vaqtinchalik joyda qayta yaratildi: 13 ta CoNLL-U
faylning baytlari va manifestdagi output SHA-256 qiymatlari avvalgi V3
bilan bir xil. Manifestning boshqa maydonlari ham teng; faqat uchta raw
`raw_sha256` qiymati CRLF'dan LF'ga o'tgani uchun o'zgardi va V3
manifestida yangi qiymatlar yozildi. V2 manifest tarixiy snapshot bo'lib,
uning eski raw hashlari ataylab saqlangan. LF tiklashdan keyin validator
qayta ishga tushirildi; [natijalar](validation_and_sample_v2.md) da.
Avvalgi CRLF FORMAT natijasi tarixiy.

### 1. UD_Uzbek-UzUDT

- Repository URL: https://github.com/UniversalDependencies/UD_Uzbek-UzUDT
- Branch: `master`
- Commit hash: `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9`
- `r2.18` and `r2.19` tag commit: `170a1b303619b58273b4bc84fe45c241a039101f`
- Commit date: 2026-05-06T13:53:31+02:00
- Clone date: 2026-11-10
- `.conllu` files:
  - `uz_uzudt-ud-train.conllu` (304709 bytes)
  - `uz_uzudt-ud-test.conllu` (119470 bytes)
- LICENSE: `LICENSE.txt`, CC BY-SA 4.0 (text read from the file)
- README version line: not verified (README states `License: CC BY-SA 4.0`; no version string found)

### 2. UD_Uzbek-UT

- Repository URL: https://github.com/UniversalDependencies/UD_Uzbek-UT
- Current checkout: detached at `r2.19`
- Historical local commit, `r2.18` data snapshot: `65cbf83058a121826ca30cd3bb33e6c48bec81a9`
- Historical `r2.18` tag commit: `7e326ddd6e911273d0d477eb222a3a584bd8e7f2`
- Current `r2.19` checkout: `95d31e8a28d999365c5f241d6a2731745ce70234`
- Historical local commit date: 2026-05-06T13:53:28+02:00
- Clone date: 2026-11-10
- Historical `.conllu` file:
  - `uz_ut-ud-test.conllu` (376298 bytes)
- LICENSE: `LICENSE.txt`, CC BY-SA 4.0 (text read from the file)
- README version line: not verified (README states `License: CC BY-SA 4.0`; no version string found)

## Audit Results

Produced by `src/audit_treebanks.py` (Python 3.12.10):

| Treebank | Sentences | Tokens | Invalid trees |
|---|---:|---:|---:|
| UD_Uzbek-UT | 500 | 5930 | 0 |
| UD_Uzbek-UzUDT | 684 | 7582 | 0 |

Shared sentence texts across treebanks: 0.

Outputs: `results/dataset_audit.md`, `results/dataset_audit.json`.

## Notes

- The files `data/raw/UD_Uzbek-UT.placeholder.txt` and `data/raw/UD_Uzbek-UzUDT.placeholder.txt` are the original placeholders, renamed to keep them out of the clone directories.
- The cloned repositories in `data/raw/` are excluded from git (see `.gitignore`); this document is the record of their URL and commit.
