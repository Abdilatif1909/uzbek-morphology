#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Stanza fold-1 trial: run_depparse with correct arguments
Stanza expects: treebank (e.g., 'UD_Uzbek-TurkuNLP' or custom name)
"""
import sys
import os
import time
from pathlib import Path

os.chdir(r'D:\Maqolar\uzbek-morphology')
sys.path.insert(0, '.')

fold = 1
seed = 42
condition = 'gold_upos_feats'

fold_dir = Path('results') / 'tier4_supar' / f'fold{fold}' / condition
train_file = fold_dir / 'train.conllu'
valid_file = fold_dir / 'valid.conllu'
model_dir = Path('results') / '_stanza_trial_v4' / f'fold{fold}_{condition}_s{seed}'
model_dir.mkdir(parents=True, exist_ok=True)

print(f"Stanza fold-{fold} {condition} seed {seed}")
print(f"Train: {train_file.stat().st_size} bytes")
print(f"Valid: {valid_file.stat().st_size} bytes")

try:
    import torch
    print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
except Exception as e:
    print(f"GPU check: {e}")

try:
    from stanza.utils.training import run_depparse
    import random
    import numpy as np
    
    random.seed(seed)
    np.random.seed(seed)
    
    print("\nCalling run_depparse.main() with arguments...")
    start_time = time.time()
    
    # Stanza expects TREEBANK as first arg, then other options
    sys.argv = [
        'run_depparse',
        'uz_custom',  # Treebank name (custom)
        '--train_file', str(train_file),
        '--eval_file', str(valid_file),
        '--output_dir', str(model_dir),
        '--hidden_dim', '200',
        '--dropout', '0.33',
        '--max_steps_before_stop', '1000',
        '--num_epochs', '2',
        '--batch_size', '5000',
        '--seed', str(seed),
        '--cuda'
    ]
    
    print(f"Command: {' '.join(sys.argv)}\n")
    
    run_depparse.main()
    
    elapsed = time.time() - start_time
    print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
    print("SUCCESS")
    
except Exception as e:
    elapsed = time.time() - start_time if 'start_time' in locals() else 0
    print(f"\nFAILED after {elapsed:.2f} seconds: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
