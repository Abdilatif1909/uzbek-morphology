# Data Sources for Uzbek Morphology Project

## Environment

| Item | Value |
|---|---|
| OS | Windows |
| Python (project venv) | 3.12.10 (`py -3.12 -m venv .venv`) |
| Python (system default, not used) | 3.14.8 |
| git | 2.56.0.windows.4 (installed via winget) |
| conllu | 6.0.0 |
| pandas | 3.1.1 |
| numpy | 2.5.4 (pandas dependency) |
| python-dateutil | 4.0.0 (pandas dependency) |
| tzdata | 2026.6 (pandas dependency) |

Package versions were taken from `pip freeze` in `.venv` and are recorded in `requirements.txt`. The audit script `src/audit_treebanks.py` uses only the standard library.

## Data Repositories

Both repositories were cloned with `git clone` (default branch, full history) on 2026-11-10 into `data/raw/`.

### 1. UD_Uzbek-UzUDT

- Repository URL: https://github.com/UniversalDependencies/UD_Uzbek-UzUDT
- Branch: `master`
- Commit hash: `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9`
- Commit date: 2026-05-06T13:53:31+02:00
- Clone date: 2026-11-10
- `.conllu` files:
  - `uz_uzudt-ud-train.conllu` (304709 bytes)
  - `uz_uzudt-ud-test.conllu` (119470 bytes)
- LICENSE: `LICENSE.txt`, CC BY-SA 4.0 (text read from the file)
- README version line: not verified (README states `License: CC BY-SA 4.0`; no version string found)

### 2. UD_Uzbek-UT

- Repository URL: https://github.com/UniversalDependencies/UD_Uzbek-UT
- Branch: `master`
- Commit hash: `65cbf83058a121826ca30cd3bb33e6c48bec81a9`
- Commit date: 2026-05-06T13:53:28+02:00
- Clone date: 2026-11-10
- `.conllu` files:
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
