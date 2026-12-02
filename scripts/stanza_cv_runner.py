#!/usr/bin/env python3
"""
Stanza CV resumable runner (5-fold, search phase).
Logs manifest, tracks completed fits, resumes from last checkpoint.
Prepares condition files: train/dev with gold HEAD/DEPREL (required for parsing o'rnatish).
"""

import subprocess
import sys
import os
import json
import time
from pathlib import Path
from datetime import datetime

# Add src to path for tier23_common import
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from tier23_common import prepare_condition_file

# Directories
checkpoint_base = Path('results/_trials_2026_12_02/stanza')
input_base = checkpoint_base / 'train_inputs'
manifest_file = checkpoint_base / 'stanza_cv_manifest.json'
log_file = checkpoint_base / 'stanza_cv_run.log'

# Seed and configuration constraints
search_seeds = [42, 43]  # Policy: 2 seeds for search (exceeds 12-hour threshold)
conditions = ['form_only', 'gold_upos', 'gold_upos_feats', 'predicted_morphology']
folds = [1, 2, 3, 4, 5]

# Stanza grid (from policy)
stanza_configs = [
    {'hidden_dim': 200, 'dropout': 0.33, 'max_steps_before_stop': 1000},
    {'hidden_dim': 200, 'dropout': 0.33, 'max_steps_before_stop': 2000},
    {'hidden_dim': 200, 'dropout': 0.5, 'max_steps_before_stop': 1000},
    {'hidden_dim': 200, 'dropout': 0.5, 'max_steps_before_stop': 2000},
    {'hidden_dim': 400, 'dropout': 0.33, 'max_steps_before_stop': 1000},
    {'hidden_dim': 400, 'dropout': 0.33, 'max_steps_before_stop': 2000},
    {'hidden_dim': 400, 'dropout': 0.5, 'max_steps_before_stop': 1000},
    {'hidden_dim': 400, 'dropout': 0.5, 'max_steps_before_stop': 2000},
]

def load_manifest():
    """Load completed fits from manifest."""
    if manifest_file.exists():
        with open(manifest_file) as f:
            return json.load(f)
    return {'started_at': datetime.now().isoformat(), 'fits': {}, 'completed_count': 0}

def save_manifest(manifest):
    """Save manifest."""
    manifest['last_updated'] = datetime.now().isoformat()
    with open(manifest_file, 'w') as f:
        json.dump(manifest, f, indent=2)

def log_message(msg):
    """Log to console and file."""
    timestamp = datetime.now().isoformat()
    full_msg = f"[{timestamp}] {msg}"
    print(full_msg)
    with open(log_file, 'a') as f:
        f.write(full_msg + '\n')

def stanza_train_command(config_id, fold, condition, seed):
    """
    Generate Stanza training command.
    Prepares condition-specific train file (HEAD/DEPREL cleared per condition).
    """
    cfg = stanza_configs[config_id]
    
    # Prepare train file: preserve gold HEAD/DEPREL (required for parsing o'rnatish)
    source_train = f'data/splits/v4/fold{fold}_train.conllu'
    prepared_train = input_base / f'fold{fold}_{condition}_train.conllu'
    
    # Only prepare once per fold+condition; reuse if exists
    if not prepared_train.exists():
        log_message(f"  Preparing train input: {condition} -> {prepared_train}")
        prepare_condition_file(source_train, prepared_train, condition)
    
    # Prepare valid file: preserve gold HEAD/DEPREL (for model selection)
    source_valid = f'data/splits/v4/fold{fold}_valid.conllu'
    prepared_valid = input_base / f'fold{fold}_{condition}_valid.conllu'
    
    if not prepared_valid.exists():
        log_message(f"  Preparing valid input: {condition} -> {prepared_valid}")
        prepare_condition_file(source_valid, prepared_valid, condition)
    
    save_name = f'cv_fold{fold}_{condition}_s{seed}_cfg{config_id}'
    
    cmd = [
        sys.executable, '-m', 'stanza.models.parser',
        '--mode', 'train',
        '--train_file', str(prepared_train),
        '--eval_file', str(prepared_valid),
        '--lang', 'uz',
        '--save_dir', str(checkpoint_base),
        '--save_name', save_name,
        '--hidden_dim', str(cfg['hidden_dim']),
        '--dropout', str(cfg['dropout']),
        '--max_steps_before_stop', str(cfg['max_steps_before_stop']),
        '--eval_interval', '100',
        '--max_steps', '50000',
        '--batch_size', '5000',
        '--seed', str(seed),
        '--no_pretrain',
        '--no_bert_model',
        '--cuda'
    ]
    
    return cmd, save_name

# Initialize
log_message(f"[STANZA CV RUNNER]")
log_message(f"Checkpoint base: {checkpoint_base}")
log_message(f"Input base: {input_base}")
log_message(f"Manifest: {manifest_file}")
log_message(f"Log: {log_file}")
log_message(f"Policy: search seeds [42, 43], {len(stanza_configs)} configs, {len(conditions)} conditions, {len(folds)} folds")
log_message(f"Total runtime estimate: ~{len(stanza_configs) * len(conditions) * len(folds) * len(search_seeds) * 20 / 60:.1f} hours (single worker, 20 min/fit)")

# Create directories
checkpoint_base.mkdir(parents=True, exist_ok=True)
input_base.mkdir(parents=True, exist_ok=True)

manifest = load_manifest()
log_message(f"Manifest loaded: {manifest['completed_count']} completed fits")

# Generate run list
total_fits = len(stanza_configs) * len(conditions) * len(folds) * len(search_seeds)
run_list = []

for cfg_id in range(len(stanza_configs)):
    for condition in conditions:
        for fold in folds:
            for seed in search_seeds:
                fit_id = f"cfg{cfg_id}_fold{fold}_{condition}_s{seed}"
                if fit_id not in manifest['fits']:
                    run_list.append((cfg_id, fold, condition, seed, fit_id))

log_message(f"Total fits in grid: {total_fits}")
log_message(f"Completed: {manifest['completed_count']}")
log_message(f"Remaining: {len(run_list)}")

if not run_list:
    log_message("All fits completed!")
    sys.exit(0)

log_message(f"\n[STARTING CV RUN]")
log_message(f"First remaining fit: {run_list[0][4]}")
log_message(f"Total runtime estimate: ~{len(run_list) * 20 / 60:.1f} hours")

# Run fits sequentially
for i, (cfg_id, fold, condition, seed, fit_id) in enumerate(run_list, 1):
    log_message(f"\n[FIT {i}/{len(run_list)}] {fit_id}")
    
    cmd, save_name = stanza_train_command(cfg_id, fold, condition, seed)
    
    log_message(f"Command: {' '.join(cmd)}")
    
    start_time = time.time()
    
    # Activate venv-stanza before running
    # (Note: subprocess inherits PATH, but venv activate sets it)
    env = os.environ.copy()
    env['VIRTUAL_ENV'] = str(Path('venv-stanza').resolve())
    env['PATH'] = str(Path('venv-stanza/Scripts').resolve()) + ';' + env.get('PATH', '')
    
    try:
        # Capture both stdout and stderr for logging
        # Note: We use capture_output=False to let subprocess write directly to log
        # Actually, to ensure log flush, we'll capture and write ourselves
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600,
            env=env,
            cwd=Path.cwd()  # Ensure working directory
        )
        elapsed = time.time() - start_time
        
        # Log any output from subprocess
        if result.stdout:
            log_message(f"  stdout (last 500 chars): {result.stdout[-500:]}")
        
        if result.returncode == 0:
            log_message(f"  Status: SUCCESS (elapsed {elapsed/60:.1f} min)")
            manifest['fits'][fit_id] = {
                'status': 'completed',
                'elapsed_min': elapsed / 60,
                'timestamp': datetime.now().isoformat()
            }
            manifest['completed_count'] += 1
        else:
            log_message(f"  Status: FAILED (exit code {result.returncode})")
            log_message(f"  stderr (last 500 chars): {result.stderr[-500:] if result.stderr else 'none'}")
            manifest['fits'][fit_id] = {
                'status': 'failed',
                'error': result.stderr[:200] if result.stderr else 'unknown'
            }
        
        save_manifest(manifest)
        
    except subprocess.TimeoutExpired:
        log_message(f"  Status: TIMEOUT (1 hour)")
        manifest['fits'][fit_id] = {'status': 'timeout'}
        save_manifest(manifest)
        break
    except Exception as e:
        log_message(f"  Status: ERROR ({e})")
        manifest['fits'][fit_id] = {'status': 'error', 'error': str(e)}
        save_manifest(manifest)
        break

log_message(f"\n[RUN COMPLETE]")
log_message(f"Completed: {manifest['completed_count']}/{total_fits}")
log_message(f"To resume, re-run this script.")
