#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SuPar fold-1 trial: measure wall time for 12-hour gate decision
Standalone, no imports from src/
"""

import sys
import time
import subprocess
from pathlib import Path

def main():
    os.chdir(r'D:\Maqolar\uzbek-morphology')
    
    fold = 1
    seed = 42
    condition = 'gold_upos_feats'
    
    fold_dir = Path('results') / 'tier4_supar' / f'fold{fold}' / condition
    train_file = fold_dir / 'train.conllu'
    valid_file = fold_dir / 'valid.conllu'
    model_dir = Path('results') / '_supar_trial_v3' / f'fold{fold}_{condition}_s{seed}'
    model_dir.mkdir(parents=True, exist_ok=True)
    model_path = model_dir / 'model'
    
    print(f"SuPar fold-{fold} {condition} seed {seed}")
    print(f"Train: {train_file.stat().st_size} bytes")
    print(f"Valid: {valid_file.stat().st_size} bytes")
    
    # Check GPU
    try:
        import torch
        print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
    except Exception as e:
        print(f"GPU check failed: {e}")
    
    # Train
    cmd = [
        sys.executable, '-m', 'supar.cmds.biaffine_dep',
        '--device', '0',
        'train',
        '--train', str(train_file),
        '--dev', str(valid_file),
        '--path', str(model_path),
        '--epochs', '2',
        '--batch-size', '1000',
        '--seed', str(seed),
        '--build'
    ]
    print(f"\nCommand: {' '.join(cmd)}\n")
    
    start_time = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        elapsed = time.time() - start_time
        
        print("STDOUT (last 50 lines):")
        for line in result.stdout.split('\n')[-50:]:
            print(line)
        print("\nSTDERR (last 20 lines):")
        for line in result.stderr.split('\n')[-20:]:
            print(line)
        
        print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
        print(f"Return code: {result.returncode}")
        
        if result.returncode != 0:
            print("TRIAL_FAIL: subprocess returned non-zero")
            return 1
        
        return 0
        
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start_time
        print(f"TRIAL_FAIL: Timeout after {elapsed:.2f} seconds")
        return 1
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"TRIAL_FAIL: {type(e).__name__}: {e}")
        return 1

if __name__ == '__main__':
    import os
    sys.exit(main())
