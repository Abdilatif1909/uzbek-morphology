#!/usr/bin/env python3
"""SuPar fold-1 trial: direct CLI via os.system (PowerShell venv-activated)."""

import os
import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent
data_splits = project_root / "data" / "splits" / "v4"
save_dir = project_root / "results" / "_trials_2026_12_02" / "supar"

fold = 1
condition = "gold_upos_feats"
seed = 42

train_file = data_splits / f"fold{fold}_train.conllu"
valid_file = data_splits / f"fold{fold}_valid.conllu"

save_dir.mkdir(parents=True, exist_ok=True)

print(f"[SuPar fold-1 trial] condition={condition}, seed={seed}")
print(f"[train_file] {train_file}")
print(f"[valid_file] {valid_file}")
print(f"[save_path] {save_dir / f'fold{fold}_{condition}_s{seed}'}")

# PowerShell command with venv activation then SuPar CLI
ps_cmd = (
    f'. D:\\Maqolar\\uzbek-morphology\\venv-supar\\Scripts\\Activate.ps1; '
    f'python -m supar.cmds.dep.biaffine train '
    f'--train "{train_file}" '
    f'--dev "{valid_file}" '
    f'--test "" '
    f'--path "{save_dir / f"fold{fold}_{condition}_s{seed}"}" '
    f'--encoder lstm '
    f'--workers 0 '
    f'--epochs 50 '
    f'--patience 5 '
    f'--batch-size 1000 '
    f'--seed {seed}'
)

start = time.time()

print(f"\n[CMD] {ps_cmd[:100]}...\n")

# Run PowerShell command
result = os.system(ps_cmd)

elapsed = time.time() - start

if result == 0:
    print(f"\n[SUCCESS] SuPar training completed in {elapsed:.1f}s")
else:
    print(f"\n[ERROR] SuPar training failed with code {result} after {elapsed:.1f}s")
    sys.exit(1)
