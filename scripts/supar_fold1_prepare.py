#!/usr/bin/env python3
"""
SuPar fold-1 trial preparation (manual command construction).
Reference for fold-1 optimization before full CV.
"""

import subprocess
import sys
from pathlib import Path

print("[SUPAR FOLD-1 TRIAL PREPARATION]")
print("Goal: Verify SuPar training arguments before full CV")
print()

# Paths
train_file = Path('data/splits/v4/fold1_train.conllu')
valid_file = Path('data/splits/v4/fold1_valid.conllu')
save_dir = Path('results/_trials_2026_12_02/supar')
save_dir.mkdir(parents=True, exist_ok=True)

# Config 1: epochs=50, patience=5, batch_size=1000
config_name = 'fold1_gold_upos_feats_s42_e50_p5_b1000'

# Note: SuPar expects fold-1 valid as --dev (dev set, not test!)
# --test should be omitted or same as --dev (we don't use separate test during tuning)

print(f"Configuration: {config_name}")
print(f"  epochs: 50")
print(f"  patience: 5")
print(f"  batch_size: 1000")
print(f"  seed: 42")
print(f"  condition: gold_upos_feats")
print()

# SuPar CLI arguments
# python -m supar.cmds.biaffine_dep train \
#   --train <train_file> \
#   --dev <dev_file> \
#   --save <save_path> \
#   --epochs <epochs> --patience <patience> --batch-size <batch_size> \
#   --seed <seed> \
#   --cuda

print("Example command (do not run - venv-supar context required):")
print(f"  python -m supar.cmds.biaffine_dep train \\")
print(f"    --train {train_file} \\")
print(f"    --dev {valid_file} \\")
print(f"    --save {save_dir / config_name} \\")
print(f"    --epochs 50 \\")
print(f"    --patience 5 \\")
print(f"    --batch-size 1000 \\")
print(f"    --seed 42 \\")
print(f"    --cuda")
print()

# Key notes
print("Important notes:")
print("  1. --dev file: use fold-1 valid (held-out development set, NOT test)")
print("  2. No --test argument (testing is separate, after CV)")
print("  3. Argument format: --key value (not --key=value)")
print("  4. --batch-size not --batch_size (hyphen, not underscore)")
print("  5. --epochs and --patience are integers")
print()

# For subprocess, build command list
cmd = [
    'python', '-m', 'supar.cmds.biaffine_dep', 'train',
    '--train', str(train_file),
    '--dev', str(valid_file),
    '--save', str(save_dir / config_name),
    '--epochs', '50',
    '--patience', '5',
    '--batch-size', '1000',
    '--seed', '42',
    '--cuda'
]

print("Command list for subprocess:")
for i, arg in enumerate(cmd):
    print(f"  [{i}] {repr(arg)}")

print()
print("To run this trial:")
print(f"  cd {Path.cwd()}")
print(f"  source venv-supar/bin/activate  # or use .\venv-supar\Scripts\Activate.ps1 (Windows)")
print(f"  python -m supar.cmds.biaffine_dep train \\")
print(f"    --train {train_file} \\")
print(f"    --dev {valid_file} \\")
print(f"    --save {save_dir / config_name} \\")
print(f"    --epochs 50 --patience 5 --batch-size 1000 --seed 42 --cuda")
