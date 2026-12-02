#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SuPar fold-1 trial: measure wall time and VRAM for 12-hour gate decision
"""

import os
import sys
import time
import subprocess
import json
from pathlib import Path

os.chdir(r'D:\Maqolar\uzbek-morphology')
sys.path.insert(0, '.')

from src.tier23_common import prepare_condition_file, validate_predictions

def main():
    fold = 1
    seed = 42
    condition = 'gold_upos_feats'
    
    fold_dir = Path('results') / 'tier4_supar' / f'fold{fold}' / condition
    train_file = fold_dir / 'train.conllu'
    valid_file = fold_dir / 'valid.conllu'
    model_dir = Path('results') / '_supar_trial_v2' / f'fold{fold}_{condition}_s{seed}'
    model_dir.mkdir(parents=True, exist_ok=True)
    model_path = model_dir / 'model'
    pred_file = model_dir / 'valid_pred.conllu'
    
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
        '--device', '0' if True else '-1',  # GPU 0
        'train',
        '--train', str(train_file),
        '--dev', str(valid_file),
        '--path', str(model_path),
        '--epochs', '2',  # Short trial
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
        print('\n'.join(result.stdout.split('\n')[-50:]))
        print("\nSTDERR (last 20 lines):")
        print('\n'.join(result.stderr.split('\n')[-20:]))
        
        print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
        print(f"Return code: {result.returncode}")
        
        if result.returncode != 0:
            print("TRIAL_FAIL: subprocess returned non-zero")
            return 1
        
        # Try to predict
        if model_path.exists():
            pred_cmd = [
                sys.executable, '-m', 'supar.cmds.biaffine_dep',
                '--device', '0',
                'predict',
                '--path', str(model_path),
                '--output', str(pred_file),
                str(valid_file)
            ]
            print(f"\nPredicting: {' '.join(pred_cmd)}\n")
            pred_result = subprocess.run(pred_cmd, capture_output=True, text=True, timeout=300)
            print(f"Predict return code: {pred_result.returncode}")
        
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
    sys.exit(main())
