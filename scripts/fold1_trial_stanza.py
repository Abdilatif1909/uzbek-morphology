#!/usr/bin/env python3
"""Stanza fold-1 trial: gold_upos_feats condition, Track A, seed 42."""

import json
import subprocess
import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent
data_splits = project_root / "data" / "splits" / "v4"
save_dir = project_root / "results" / "_trials_2026_12_02" / "stanza"

fold = 1
condition = "gold_upos_feats"
seed = 42

train_file = data_splits / f"fold{fold}_train.conllu"
eval_file = data_splits / f"fold{fold}_valid.conllu"

save_dir.mkdir(parents=True, exist_ok=True)
save_name = f"fold{fold}_{condition}_s{seed}"

# Stanza fixed_settings from siyosat:
# eval_interval: 100, max_steps: 50000, batch_size: 5000
# Track A: --no_pretrain, --no_bert_model

cmd = [
    sys.executable,
    "-m", "stanza.models.parser",
    "--mode", "train",
    "--train_file", str(train_file),
    "--eval_file", str(eval_file),
    "--lang", "uz",
    "--seed", str(seed),
    "--save_dir", str(save_dir),
    "--save_name", save_name,
    "--hidden_dim", "200",  # grid start
    "--dropout", "0.33",    # grid start
    "--max_steps_before_stop", "1000",  # grid start
    "--eval_interval", "100",
    "--max_steps", "50000",
    "--batch_size", "5000",
    "--no_pretrain",
    "--no_bert_model",
    "--cuda",
]

print(f"[Stanza fold-1 trial] condition={condition}, seed={seed}")
print(f"[CMD] {' '.join(cmd)}")
print(f"[save_dir] {save_dir}")
print(f"[save_name] {save_name}")

start = time.time()
try:
    result = subprocess.run(cmd, cwd=project_root / "venv-stanza", check=True)
    elapsed = time.time() - start
    print(f"\n[SUCCESS] Stanza training completed in {elapsed:.1f}s")
except subprocess.CalledProcessError as e:
    elapsed = time.time() - start
    print(f"\n[ERROR] Stanza training failed after {elapsed:.1f}s, exit code {e.returncode}")
    sys.exit(1)
