#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Stanza fold-1 trial: Python subprocess in-venv (activate, then run)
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
model_dir = Path('results') / '_stanza_cv_v2' / f'fold{fold}_{condition}_s{seed}'
model_dir.mkdir(parents=True, exist_ok=True)

print(f"Stanza fold-{fold} {condition} seed {seed}")
print(f"Train: {train_file.stat().st_size} bytes")
print(f"Valid: {valid_file.stat().st_size} bytes")

# PowerShell script to activate venv and run
ps_script = f"""
& "D:\\Maqolar\\uzbek-morphology\\venv-stanza\\Scripts\\activate.bat"
python -m stanza.models.parser `
  --mode train `
  --train_file "{train_file}" `
  --eval_file "{valid_file}" `
  --lang uz `
  --shorthand uz_custom `
  --save_dir "{model_dir}" `
  --seed {seed} `
  --hidden_dim 200 `
  --dropout 0.33 `
  --max_steps_before_stop 1000 `
  --batch_size 5000 `
  --no_pretrain `
  --no_bert_model `
  --cuda
"""

print(f"PowerShell script:\n{ps_script}\n")

start_time = time.time()
result = subprocess.run(
    ['powershell', '-NoProfile', '-Command', ps_script],
    capture_output=True,
    text=True,
    timeout=600,
    cwd='D:\\Maqolar\\uzbek-morphology'
)
elapsed = time.time() - start_time

print("STDOUT (last 50 lines):")
for line in result.stdout.split('\n')[-50:]:
    print(line)

print("\nSTDERR (last 30 lines):")
for line in result.stderr.split('\n')[-30:]:
    print(line)

print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
print(f"Return code: {result.returncode}")
