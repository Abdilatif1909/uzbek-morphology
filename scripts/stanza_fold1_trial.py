#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Stanza fold-1 trial: python -m stanza.models.parser (direct, Track A)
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
model_dir = Path('results') / '_stanza_cv_v1' / f'fold{fold}_{condition}_s{seed}'
model_dir.mkdir(parents=True, exist_ok=True)

print(f"Stanza fold-{fold} {condition} seed {seed}")
print(f"Train: {train_file.stat().st_size} bytes")
print(f"Valid: {valid_file.stat().st_size} bytes")

try:
    import torch
    print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
except Exception as e:
    print(f"GPU check: {e}")

# Use venv-stanza Python
venv_python = r"D:\Maqolar\uzbek-morphology\venv-stanza\Scripts\python.exe"

# Track A: --no_pretrain --no_bert_model
cmd = [
    venv_python, '-m', 'stanza.models.parser',
    '--mode', 'train',
    '--train_file', str(train_file),
    '--eval_file', str(valid_file),
    '--lang', 'uz',
    '--shorthand', 'uz_custom',
    '--save_dir', str(model_dir),
    '--seed', str(seed),
    '--hidden_dim', '200',
    '--dropout', '0.33',
    '--max_steps_before_stop', '1000',
    '--batch_size', '5000',
    '--no_pretrain',  # Track A
    '--no_bert_model',  # Track A
    '--cuda'  # GPU
]

print(f"\nCommand (Track A):")
for arg in cmd:
    print(f"  {arg}")
print()

start_time = time.time()
result = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd='D:\\Maqolar\\uzbek-morphology')
elapsed = time.time() - start_time

print("STDOUT (last 50 lines):")
for line in result.stdout.split('\n')[-50:]:
    print(line)

print("\nSTDERR (last 30 lines):")
for line in result.stderr.split('\n')[-30:]:
    print(line)

print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
print(f"Return code: {result.returncode}")
