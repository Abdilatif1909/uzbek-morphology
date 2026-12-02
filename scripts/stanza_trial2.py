#!/usr/bin/env python3
"""Stanza fold-1 trial — direct import."""

import sys
import time
import torch
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / "src"))

from pathlib import Path
from tier23_common import prepare_condition_file

ROOT = Path(__file__).resolve().parents[1]
V4_SPLIT = ROOT / "data" / "splits" / "v4"
OUTPUT_ROOT = ROOT / "results" / "tier3_stanza"

fold_num = 1
condition = "form_only"
seed = 42

# Prepare input
train_split = V4_SPLIT / f"fold{fold_num}_train.conllu"
valid_split = V4_SPLIT / f"fold{fold_num}_valid.conllu"

cond_dir = OUTPUT_ROOT / f"fold{fold_num}" / condition
cond_dir.mkdir(parents=True, exist_ok=True)

train_input = prepare_condition_file(train_split, cond_dir / "train.conllu", condition)
valid_input = prepare_condition_file(valid_split, cond_dir / "valid.conllu", condition)

model_path = cond_dir / f"model_seed{seed}.pt"

# Minimal Stanza training
print(f"Starting Stanza fold-{fold_num} {condition} seed {seed}")
print(f"Train: {train_input.stat().st_size} bytes")
print(f"Valid: {valid_input.stat().st_size} bytes")
print(f"GPU: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")

start_mem = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0
start_time = time.time()

try:
    from stanza.models.parser.main import main as parser_main
    
    args = [
        '--train_file', str(train_input),
        '--eval_file', str(valid_input),
        '--output_file', str(model_path),
        '--hidden_dim', '200',
        '--dropout', '0.33',
        '--max_steps_before_stop', '1000',
        '--eval_interval', '100',
        '--max_steps', '5000',  # Short trial
        '--batch_size', '5000',
        '--seed', str(seed),
        '--mode', 'train',
        '--no_pretrain',
        '--no_bert_model',
    ]
    
    print(f"Running: parser.main with {len(args)} args")
    sys.argv = ['stanza_parser_train'] + args
    parser_main(args)
    
    elapsed = time.time() - start_time
    max_mem = (torch.cuda.memory_allocated() - start_mem) / 1e9 if torch.cuda.is_available() else 0.0
    
    print(f"TRIAL_OK: elapsed={elapsed:.1f}s, max_mem={max_mem:.2f}GB")
    
except Exception as e:
    print(f"TRIAL_FAIL: {type(e).__name__}: {str(e)[:200]}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
