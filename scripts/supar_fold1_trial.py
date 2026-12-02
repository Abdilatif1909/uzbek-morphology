#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SuPar fold-1 trial: Python subprocess in venv-supar with explicit paths
Using --test = same as --dev (validation file, not test file)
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
valid_file = fold_dir / 'valid.conllu'  # For --dev
model_dir = Path('results') / '_supar_cv_v1' / f'fold{fold}_{condition}_s{seed}'
model_dir.mkdir(parents=True, exist_ok=True)
model_path = model_dir / 'model'

print(f"SuPar fold-{fold} {condition} seed {seed}")
print(f"Train: {train_file.stat().st_size} bytes")
print(f"Valid: {valid_file.stat().st_size} bytes")
print(f"Note: --test argument will be set to {valid_file} to prevent test file loading")

try:
    import torch
    print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
except Exception as e:
    print(f"GPU check: {e}")

# Use venv-supar Python (absolute path)
venv_python = r"D:\Maqolar\uzbek-morphology\venv-supar\Scripts\python.exe"

# Arguments as list (proper argument parsing)
cmd = [
    venv_python,
    '-m', 'supar.cmds.biaffine_dep',
    'train',
    '--train', str(train_file),
    '--dev', str(valid_file),
    '--test', str(valid_file),  # Set to validation file, NOT test file
    '--path', str(model_path),
    '--epochs', '2',
    '--batch-size', '1000',
    '--seed', str(seed),
    '--build'
]

print(f"\nCommand:")
print(f"  {' '.join(cmd)}\n")

start_time = time.time()
result = subprocess.run(
    cmd,
    capture_output=True,
    text=True,
    timeout=600,
    cwd='D:\\Maqolar\\uzbek-morphology',
    env={**__import__('os').environ, 'PYTHONPATH': 'D:\\Maqolar\\uzbek-morphology\\venv-supar'}
)
elapsed = time.time() - start_time

print("STDOUT (last 50 lines):")
stdout_lines = result.stdout.split('\n')
for line in stdout_lines[-50:]:
    print(line)

print("\nSTDERR (last 30 lines):")
stderr_lines = result.stderr.split('\n')
for line in stderr_lines[-30:]:
    print(line)

print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
print(f"Return code: {result.returncode}")

# Check for training output metrics
if result.returncode == 0:
    print("\n✓ TRAINING SUCCESSFUL")
else:
    print(f"\n✗ TRAINING FAILED (return code {result.returncode})")
