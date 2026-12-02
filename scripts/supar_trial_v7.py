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
model_dir = Path('results') / '_supar_trial_v7' / f'fold{fold}_{condition}_s{seed}'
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
    from supar.models.dep_biaffine import BiaffineDependencyModel
    from supar.parsers.biaffine_dep import BiaffineDepParser
    import random
    import numpy as np
    
    # Set seed
    random.seed(seed)
    np.random.seed(seed)
    
    print("\nBuilding and training Parser...")
    start_time = time.time()
    
    # Create parser directly
    parser = BiaffineDepParser(
        BiaffineDependencyModel(
            n_words=10000,
            n_feats=100,
            n_rels=50,
            pad_index=0,
            unk_index=1,
            hidden_size=400,
            encoder='lstm',
            encoder_layers=3,
            encoder_hidden_size=400,
            encoder_dropout=0.33,
            n_mlp_arc=500,
            n_mlp_rel=100,
            mlp_dropout=0.33,
            feat_proj_dim=None,
            freeze_embeddings=False
        )
    )
    
    # Train
    parser.train(
        train=train_file,
        dev=valid_file,
        test=None,
        epochs=2,
        patience=100,
        batch_size=1000,
        update_steps=1,
        clip=5.0,
        buckets=32
    )
    
    # Save
    parser.save(model_path)
    
    elapsed = time.time() - start_time
    print(f"\nElapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
    print("SUCCESS")
    
except Exception as e:
    elapsed = time.time() - start_time if 'start_time' in locals() else 0
    print(f"\nFAILED after {elapsed:.2f} seconds: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
