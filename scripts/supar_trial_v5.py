#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
from pathlib import Path

fold = 1
seed = 42
condition = 'gold_upos_feats'

fold_dir = Path('results') / 'tier4_supar' / f'fold{fold}' / condition
train_file = str(fold_dir / 'train.conllu')
valid_file = str(fold_dir / 'valid.conllu')
model_dir = Path('results') / '_supar_trial_v5' / f'fold{fold}_{condition}_s{seed}'
model_dir.mkdir(parents=True, exist_ok=True)
model_path = str(model_dir / 'model')

print(f"SuPar fold-{fold} {condition} seed {seed}")
print(f"Train: {Path(train_file).stat().st_size} bytes")
print(f"Valid: {Path(valid_file).stat().st_size} bytes")

try:
    import torch
    print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
except Exception as e:
    print(f"GPU check: {e}")

try:
    from supar import Parser
    import random
    import numpy as np
    
    # Set seed
    random.seed(seed)
    np.random.seed(seed)
    
    print("\nBuilding and training Parser...")
    start_time = time.time()
    
    # Build and train
    parser = Parser.build(
        path=model_path,
        epochs=2,  # Short trial
        patience=100,
        batch_size=1000,
        seed=seed,
        device='0'  # GPU
    )
    
    parser.train(
        train=train_file,
        dev=valid_file,
        test=None,  # No test file (siyosat requirement)
        epochs=2,
        patience=100,
        batch_size=1000
    )
    
    elapsed = time.time() - start_time
    print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
    print("SUCCESS")
    
except Exception as e:
    elapsed = time.time() - start_time if 'start_time' in locals() else 0
    print(f"\nFAILED after {elapsed:.2f} seconds: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
