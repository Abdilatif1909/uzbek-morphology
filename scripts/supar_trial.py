#!/usr/bin/env python3
"""SuPar fold-1 trial."""

import sys
import time
import torch
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / "src"))

from pathlib import Path
from tier23_common import prepare_condition_file

ROOT = Path(__file__).resolve().parents[1]
V4_SPLIT = ROOT / "data" / "splits" / "v4"
OUTPUT_ROOT = ROOT / "results" / "tier4_supar"

fold_num = 1
condition = "gold_upos_feats"
seed = 42

# Prepare input
train_split = V4_SPLIT / f"fold{fold_num}_train.conllu"
valid_split = V4_SPLIT / f"fold{fold_num}_valid.conllu"

cond_dir = OUTPUT_ROOT / f"fold{fold_num}" / condition
cond_dir.mkdir(parents=True, exist_ok=True)

train_input = prepare_condition_file(train_split, cond_dir / "train.conllu", condition)
valid_input = prepare_condition_file(valid_split, cond_dir / "valid.conllu", condition)

model_path = cond_dir / f"model_seed{seed}.pt"

print(f"SuPar fold-{fold_num} {condition} seed {seed}")
print(f"Train: {train_input.stat().st_size} bytes")
print(f"Valid: {valid_input.stat().st_size} bytes")
print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")

# SuPar training
start_mem = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0
start_time = time.time()

try:
    from supar import Parser
    
    parser = Parser.build(
        n_embed=100,
        n_embed_proj=100,
        n_rnn=200,
        n_rnn_hidden=200,
        n_mlp_arc=500,
        n_mlp_rel=100,
        mlp_dropout=.33,
        pad_index=0,
        unk_index=1,
    )
    
    parser.train()
    
    # Minimal epoch for trial
    parser.fit(
        train=str(train_input),
        dev=str(valid_input),
        test="",  # No test file (siyosat)
        epochs=2,  # Short trial
        patience=10,
        batch_size=1000,
        workers=0,
        buckets=32,
        amp=False,
        seed=seed,
        verbose=True,
    )
    
    parser.save(str(model_path))
    
    elapsed = time.time() - start_time
    max_mem = (torch.cuda.memory_allocated() - start_mem) / 1e9 if torch.cuda.is_available() else 0.0
    
    print(f"TRIAL_OK: elapsed={elapsed:.1f}s, max_mem={max_mem:.2f}GB, model={model_path}")
    
except Exception as e:
    print(f"TRIAL_FAIL: {type(e).__name__}: {str(e)[:200]}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
