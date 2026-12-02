#!/usr/bin/env python3
"""SuPar fold-1 trial: gold_upos_feats condition, seed 42."""

import json
import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent
data_splits = project_root / "data" / "splits" / "v4"
save_dir = project_root / "results" / "_trials_2026_12_02" / "supar"

fold = 1
condition = "gold_upos_feats"
seed = 42

train_file = data_splits / f"fold{fold}_train.conllu"
valid_file = data_splits / f"fold{fold}_valid.conllu"

save_dir.mkdir(parents=True, exist_ok=True)

# SuPar API import
from supar.cmds.dep.biaffine import Parser

# Track A: no external embeddings (embed=None)
# grid start: epochs=50, patience=5, batch_size=1000
# fixed: encoder=lstm, workers=0, update_steps=1, amp=false

print(f"[SuPar fold-1 trial] condition={condition}, seed={seed}")
print(f"[train_file] {train_file}")
print(f"[valid_file] {valid_file}")
print(f"[save_path] {save_dir / f'fold{fold}_{condition}_s{seed}.model'}")
print(f"[NOTE] Track A: no external embeddings (embed=None)")

start = time.time()

try:
    args = {
        'train': str(train_file),
        'dev': str(valid_file),
        'test': '',  # empty string: no test file loaded (validation only)
        'path': str(save_dir / f"fold{fold}_{condition}_s{seed}"),
        'encoder': 'lstm',
        'workers': 0,
        'epochs': 50,
        'patience': 5,
        'batch_size': 1000,
        'seed': seed,
        'embed': None,
        'update_steps': 1,
        'amp': False,
        'cuda': True,
    }
    
    parser = Parser.build(
        **args
    )
    
    elapsed = time.time() - start
    print(f"\n[SUCCESS] SuPar training completed in {elapsed:.1f}s")
    
except Exception as e:
    elapsed = time.time() - start
    print(f"\n[ERROR] SuPar training failed after {elapsed:.1f}s:")
    print(f"  {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
