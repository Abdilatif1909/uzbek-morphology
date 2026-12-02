#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SuPar fold-1 trial: Use cmd.exe to activate venv and run
"""
import sys
import subprocess
import time
from pathlib import Path

fold = 1
seed = 42
condition = 'gold_upos_feats'

fold_dir = Path('results') / 'tier4_supar' / f'fold{fold}' / condition
train_file = fold_dir / 'train.conllu'
valid_file = fold_dir / 'valid.conllu'
model_dir = Path('results') / '_supar_cv_v2' / f'fold{fold}_{condition}_s{seed}'
model_dir.mkdir(parents=True, exist_ok=True)
model_path = model_dir / 'model'

print(f"SuPar fold-{fold} {condition} seed {seed}")
print(f"Train: {train_file.stat().st_size} bytes")
print(f"Valid: {valid_file.stat().st_size} bytes")

# Batch script: activate venv, then run python
bat_script = f"""@echo off
cd /d D:\\Maqolar\\uzbek-morphology
call venv-supar\\Scripts\\activate.bat
python -m supar.cmds.biaffine_dep train ^
  --train {train_file} ^
  --dev {valid_file} ^
  --test {valid_file} ^
  --path {model_path} ^
  --epochs 2 ^
  --batch-size 1000 ^
  --seed {seed} ^
  --build
"""

print(f"Batch script:\n{bat_script}\n")

# Write batch file
bat_file = Path('scripts/_supar_train_fold1.bat')
bat_file.write_text(bat_script)

start_time = time.time()
result = subprocess.run(
    [str(bat_file)],
    capture_output=True,
    text=True,
    timeout=600,
    cwd='D:\\Maqolar\\uzbek-morphology',
    shell=True
)
elapsed = time.time() - start_time

print("Output (last 80 lines):")
output_lines = (result.stdout + '\n' + result.stderr).split('\n')
for line in output_lines[-80:]:
    if line.strip():
        print(line)

print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
print(f"Return code: {result.returncode}")
