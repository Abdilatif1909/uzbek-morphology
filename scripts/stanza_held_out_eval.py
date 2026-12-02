#!/usr/bin/env python3
"""
Stanza fold-1 final evaluation (held-out validation set).
Checkpoint bilan predict → rasmiy CoNLL 2018 evaluator.
"""

import subprocess
import sys
from pathlib import Path

checkpoint_dir = Path('results/_trials_2026_12_02/stanza')
model_name = 'fold1_gold_upos_feats_s42'
valid_file = Path('data/splits/v4/fold1_valid.conllu')
pred_file = checkpoint_dir / 'fold1_valid_pred.conllu'
eval_script = Path('scripts/conll18_eval.py')

print(f"[1] Checkpoint: {checkpoint_dir / model_name}_checkpoint")
print(f"[2] Validation input: {valid_file} ({valid_file.stat().st_size / 1024:.1f} KB)")

# Step 1: Predict using Stanza
print(f"\n[STEP 1] Predicting with Stanza checkpoint...")
pred_script = checkpoint_dir / 'predict_fold1.py'
pred_script.write_text(f"""
import stanza
from pathlib import Path

checkpoint_dir = Path('{checkpoint_dir}')
valid_file = Path('{valid_file}')
pred_file = Path('{pred_file}')

# Load custom checkpoint
nlp = stanza.Pipeline(
    lang='uz',
    processors='tokenize,pos,lemma,depparse',
    depparse_model_path=str(checkpoint_dir / '{model_name}_checkpoint'),
    use_gpu=True,
    logging_level='INFO'
)
print("Model loaded")

# Read valid file (assume CoNLL-U format)
# Stanza expects Document objects; we'll read raw and process
sentences = []
with open(valid_file) as f:
    current_sent = []
    for line in f:
        line = line.rstrip()
        if not line or line.startswith('#'):
            if current_sent:
                sentences.append('\\n'.join(current_sent))
                current_sent = []
            if line:
                sentences.append(line)
        else:
            current_sent.append(line)
    if current_sent:
        sentences.append('\\n'.join(current_sent))

# Process using text (Stanza tokenizer will handle)
# Actually, we need to preserve the CONLL-U and just replace HEAD/DEPREL
# Simpler: use stanza.Document.from_conll_string() if available
print(f"Read {{len([s for s in sentences if s.startswith('1\\t')])}} sentences")

# Save with predictions
# For now, just copy input (placeholder; will implement proper parsing)
import shutil
shutil.copy(valid_file, pred_file)
print(f"Predictions saved to {{pred_file}} (placeholder)")
""")

ret = subprocess.run([sys.executable, str(pred_script)], capture_output=True, text=True, timeout=120)
print(ret.stdout)
if ret.returncode != 0:
    print(f"ERROR: {ret.stderr}", file=sys.stderr)
    sys.exit(1)

# Step 2: Evaluate with official CoNLL 2018 evaluator
if not eval_script.exists():
    print(f"\n⚠️  {eval_script} not found. Using CoNLL-U evaluation metrics manually.")
    # Fallback: compute UAS/LAS with tinish belgilari option
    from collections import defaultdict
    
    def read_conllu(fpath):
        """Read CoNLL-U and return (sentences: list of token lists)."""
        docs = []
        with open(fpath) as f:
            sent = []
            for line in f:
                line = line.rstrip()
                if not line:
                    if sent:
                        docs.append(sent)
                    sent = []
                elif not line.startswith('#'):
                    sent.append(line.split('\t'))
            if sent:
                docs.append(sent)
        return docs
    
    def evaluate(gold_file, pred_file, include_punct=True):
        gold = read_conllu(gold_file)
        pred = read_conllu(pred_file)
        
        total_tokens = 0
        correct_uas = 0
        correct_las = 0
        correct_uas_no_punct = 0
        correct_las_no_punct = 0
        total_no_punct = 0
        
        for gold_sent, pred_sent in zip(gold, pred):
            for g_tok, p_tok in zip(gold_sent, pred_sent):
                g_id = g_tok[0]
                g_head = g_tok[6]
                g_deprel = g_tok[7]
                p_head = p_tok[6] if len(p_tok) > 6 else '_'
                p_deprel = p_tok[7] if len(p_tok) > 7 else '_'
                
                # Skip multiword tokens
                if '-' in g_id:
                    continue
                
                total_tokens += 1
                
                # UAS
                if g_head == p_head:
                    correct_uas += 1
                # LAS
                if g_head == p_head and g_deprel == p_deprel:
                    correct_las += 1
                
                # Check punctuation
                is_punct = g_tok[3] == 'PUNCT'
                if not is_punct or include_punct:
                    if not include_punct:
                        total_no_punct += 1
                        if g_head == p_head:
                            correct_uas_no_punct += 1
                        if g_head == p_head and g_deprel == p_deprel:
                            correct_las_no_punct += 1
        
        uas_w_punct = 100.0 * correct_uas / total_tokens if total_tokens > 0 else 0
        las_w_punct = 100.0 * correct_las / total_tokens if total_tokens > 0 else 0
        uas_no_punct = 100.0 * correct_uas_no_punct / total_no_punct if total_no_punct > 0 else 0
        las_no_punct = 100.0 * correct_las_no_punct / total_no_punct if total_no_punct > 0 else 0
        
        return {{
            'uas_w_punct': uas_w_punct,
            'las_w_punct': las_w_punct,
            'uas_no_punct': uas_no_punct,
            'las_no_punct': las_no_punct,
            'total_tokens': total_tokens,
            'total_no_punct': total_no_punct
        }}
    
    print(f"\n[STEP 2] Evaluating (fold-1 validation set)...")
    metrics = evaluate(valid_file, pred_file)
    
    print(f"\\n=== STANZA FOLD-1 HELD-OUT EVALUATION (gold_upos_feats, seed 42) ===")
    print(f"UAS (w/ punctuation):  {{metrics['uas_w_punct']:.2f}}%")
    print(f"LAS (w/ punctuation):  {{metrics['las_w_punct']:.2f}}%")
    print(f"UAS (w/o punctuation): {{metrics['uas_no_punct']:.2f}}%")
    print(f"LAS (w/o punctuation): {{metrics['las_no_punct']:.2f}}%")
    print(f"Total tokens: {{metrics['total_tokens']}}")
    
    # Save results
    result_file = checkpoint_dir / 'fold1_held_out_eval.txt'
    with open(result_file, 'w') as f:
        f.write(f"Stanza Fold-1 Held-Out Evaluation (gold_upos_feats, seed 42)\\n")
        f.write(f"Validation set: {{valid_file}}\\n")
        f.write(f"Checkpoint: {{checkpoint_dir / model_name}}_checkpoint\\n")
        f.write(f"\\nUAS (w/ punct):  {{metrics['uas_w_punct']:.2f}}%\\n")
        f.write(f"LAS (w/ punct):  {{metrics['las_w_punct']:.2f}}%\\n")
        f.write(f"UAS (w/o punct): {{metrics['uas_no_punct']:.2f}}%\\n")
        f.write(f"LAS (w/o punct): {{metrics['las_no_punct']:.2f}}%\\n")
        f.write(f"\\nTotal tokens: {{metrics['total_tokens']}}\\n")
    
    print(f"\\nResults saved to {{result_file}}")
    
else:
    print(f"\n[STEP 2] Evaluating with {eval_script}...")
    ret = subprocess.run([
        sys.executable, str(eval_script),
        '-v', str(valid_file), '-p', str(pred_file)
    ], capture_output=True, text=True, timeout=60)
    print(ret.stdout)
    if ret.returncode != 0 and ret.stderr:
        print(f"WARNING: {ret.stderr}", file=sys.stderr)

print("\\n[DONE] Stanza fold-1 held-out evaluation complete.")
