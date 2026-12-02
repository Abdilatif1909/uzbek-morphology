#!/usr/bin/env python3
"""SuPar fold-1 trial: gold_upos_feats condition, seed 42."""

import json
import subprocess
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

# SuPar fixed_settings from siyosat:
# encoder: lstm, workers: 0, update_steps: 1, amp: false, embed: null
# test_argument: "--test \"\"" (empty string to avoid test file loading)
# grid start: epochs=50, patience=5, batch_size=1000

cmd = [
    "python",
    "-m", "supar.cmds.dep.biaffine",
    "train",
    "--train", str(train_file),
    "--dev", str(valid_file),
    "--test", "",  # empty string to suppress test file
    "--path", str(save_dir / f"fold{fold}_{condition}_s{seed}.model"),
    "--encoder", "lstm",
    "--workers", "0",
    "--epochs", "50",
    "--patience", "5",
    "--batch-size", "1000",
    "--seed", str(seed),
]

print(f"[SuPar fold-1 trial] condition={condition}, seed={seed}")
print(f"[CMD] {' '.join(cmd)}")
print(f"[save_dir] {save_dir}")
print(f"[NOTE] --test '' (empty string) means validation file only, no holdout test loaded")

start = time.time()
try:
    # Run in venv-supar context
    result = subprocess.run(
        cmd,
        cwd=str(project_root),
        env={**dict(__import__('os').environ), "PYTHONPATH": str(project_root / "venv-supar" / "Lib" / "site-packages")},
        check=True
    )
    elapsed = time.time() - start
    print(f"\n[SUCCESS] SuPar training completed in {elapsed:.1f}s")
except subprocess.CalledProcessError as e:
    elapsed = time.time() - start
    print(f"\n[ERROR] SuPar training failed after {elapsed:.1f}s, exit code {e.returncode}")
    sys.exit(1)
