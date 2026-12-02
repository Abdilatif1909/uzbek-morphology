#!/usr/bin/env python3
"""Stanza fold-1 pipeline trial for time and VRAM estimation."""

import sys
import json
import time
import subprocess
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / "venv-stanza" / "Scripts" / "python.exe"
V4_SPLIT = ROOT / "data" / "splits" / "v4"
OUTPUT_ROOT = ROOT / "results" / "tier3_stanza"

def prepare_condition_input(split_path: Path, out_path: Path, condition: str) -> Path:
    """Prepare input file for the given condition (simple; no gold tagger pipeline yet)."""
    sys.path.insert(0, str(ROOT / "src"))
    from tier23_common import prepare_condition_file
    out_path.parent.mkdir(parents=True, exist_ok=True)
    return prepare_condition_file(split_path, out_path, condition)

def run_stanza_trial(fold_num: int, condition: str, seed: int):
    """Run Stanza training for fold-1, record timing and VRAM."""
    
    # Prepare input
    train_split = V4_SPLIT / f"fold{fold_num}_train.conllu"
    valid_split = V4_SPLIT / f"fold{fold_num}_valid.conllu"
    
    if not train_split.exists() or not valid_split.exists():
        print(f"ERROR: Split files not found", file=sys.stderr)
        return False
    
    cond_dir = OUTPUT_ROOT / f"fold{fold_num}" / condition
    train_input = prepare_condition_input(train_split, cond_dir / "train.conllu", condition)
    valid_input = prepare_condition_input(valid_split, cond_dir / "valid.conllu", condition)
    
    model_path = cond_dir / f"model_seed{seed}.pt"
    log_file = cond_dir / f"stanza_fold{fold_num}_{condition}_seed{seed}.log"
    
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Stanza training command
    cmd = [
        str(VENV),
        "-c",
        f"""
import sys
sys.path.insert(0, r'{ROOT / "src"}')
import time
import torch
import stanza
from stanza.models.parser.main import main as parser_main

# Record start time and GPU memory
start_time = time.time()
start_mem = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0

# Minimal config for fold-1 trial
args = [
    '--train_file', r'{train_input}',
    '--eval_file', r'{valid_input}',
    '--output_file', r'{model_path}',
    '--hidden_dim', '200',
    '--dropout', '0.33',
    '--max_steps_before_stop', '1000',
    '--eval_interval', '100',
    '--max_steps', '10000',  # Limited for trial
    '--batch_size', '5000',
    '--seed', '{seed}',
    '--mode', 'train',
    '--no_pretrain',
    '--no_bert_model',
]

try:
    # Run parser training
    parser_main(args)
    
    end_time = time.time()
    end_mem = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0
    
    elapsed = end_time - start_time
    max_mem = (end_mem - start_mem) / 1e9  # GB
    
    print(f"TRIAL_COMPLETE: elapsed_sec={{elapsed:.1f}}, max_mem_gb={{max_mem:.2f}}")
    
except Exception as e:
    print(f"TRIAL_ERROR: {{str(e)}}")
    sys.exit(1)
"""
    ]
    
    print(f"Starting Stanza fold-{fold_num} {condition} seed {seed}...")
    print(f"Log: {log_file}")
    
    with open(log_file, 'w') as log:
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        log.write(result.stdout)
        log.write(result.stderr)
    
    # Parse output
    with open(log_file) as f:
        content = f.read()
    
    # Extract timing
    if "TRIAL_COMPLETE" in content:
        for line in content.split('\n'):
            if "TRIAL_COMPLETE" in line:
                print(f"✓ {line.strip()}")
                return True
    elif "TRIAL_ERROR" in content:
        print(f"✗ Error in trial")
        for line in content.split('\n')[-20:]:
            print(f"  {line}")
        return False
    else:
        print(f"⚠ Unexpected output")
        for line in content.split('\n')[-10:]:
            print(f"  {line}")
        return False

if __name__ == "__main__":
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    
    fold = 1
    condition = "form_only"
    seed = 42
    
    success = run_stanza_trial(fold, condition, seed)
    sys.exit(0 if success else 1)
