#!/usr/bin/env python3
"""
Stanza fold-1 final held-out evaluation.
Checkpoint bilan fold-1 valid qismini parse qil → CoNLL-U yozish.
Rasmiy evaluator'da baholash.
"""

import subprocess
import sys
from pathlib import Path
import shutil

checkpoint_dir = Path('results/_trials_2026_12_02/stanza')
model_name = 'fold1_gold_upos_feats_s42'
valid_file = Path('data/splits/v4/fold1_valid.conllu')

print(f"[1] Stanza checkpoint: {checkpoint_dir / model_name}_checkpoint")
print(f"[2] Validation input: {valid_file}")

# Predict using official Stanza evaluate mode
# Stanza: python -m stanza.models.parser --mode predict --gold_file <gold> --save_file <pred>
print(f"\n[STEP 1] Predicting with Stanza (folder: {checkpoint_dir})...")
print(f"Command: python -m stanza.models.parser --mode predict \\")
print(f"  --gold_file {valid_file} \\")
print(f"  --load_dir {checkpoint_dir} --load_name {model_name} \\")
print(f"  --lang uz --cuda")

ret = subprocess.run([
    sys.executable, '-m', 'stanza.models.parser',
    '--mode', 'predict',
    '--gold_file', str(valid_file),
    '--load_dir', str(checkpoint_dir),
    '--load_name', model_name,
    '--lang', 'uz',
    '--cuda'
], capture_output=True, text=True, timeout=300)

print(ret.stdout)
if ret.returncode != 0:
    print(f"ERROR stderr: {ret.stderr}", file=sys.stderr)
    sys.exit(1)

# Output predictions (expected: stdout or --save_file argument)
pred_file = checkpoint_dir / f'{model_name}_pred.conllu'
print(f"\n[2] Looking for predictions in {pred_file}...")
if pred_file.exists():
    print(f"   Found ({pred_file.stat().st_size / 1024:.1f} KB)")
else:
    # Stanza may output to stdout or save with different name
    # Try to find output
    candidates = list(checkpoint_dir.glob(f'{model_name}*.conllu'))
    print(f"   Not found. Candidates: {candidates}")

print("\n[STEP 2] Running evaluation...")
# Run evaluation using CoNLL 2018 script or manual metric
eval_py = Path('scripts/conll18_eval.py')
if eval_py.exists():
    print(f"Using {eval_py}")
    ret = subprocess.run([
        sys.executable, str(eval_py),
        '-v', str(valid_file),
        '-p', str(pred_file)
    ], capture_output=True, text=True, timeout=60)
    print(ret.stdout)
else:
    print("CoNLL 2018 evaluator not found. Computing UAS/LAS manually...")
    
    # Manual evaluation (tinish belgilari bilan/ularsiz)
    def read_conllu(fpath):
        """Read CoNLL-U file."""
        docs = []
        with open(fpath, encoding='utf-8') as f:
            sent = []
            for line in f:
                line = line.rstrip()
                if not line or line.startswith('#'):
                    if sent and not line:
                        docs.append(sent)
                        sent = []
                    continue
                if '-' in line.split('\t')[0]:  # skip multiword
                    continue
                sent.append(line.split('\t'))
            if sent:
                docs.append(sent)
        return docs
    
    if not pred_file.exists():
        print(f"ERROR: Predictions {pred_file} not found!")
        sys.exit(1)
    
    gold_sents = read_conllu(valid_file)
    pred_sents = read_conllu(pred_file)
    
    correct_uas_w = correct_las_w = total_w = 0
    correct_uas_wo = correct_las_wo = total_wo = 0
    
    for g_sent, p_sent in zip(gold_sents, pred_sents):
        for g_tok, p_tok in zip(g_sent, p_sent):
            g_head = g_tok[6]
            g_deprel = g_tok[7]
            p_head = p_tok[6] if len(p_tok) > 6 else '_'
            p_deprel = p_tok[7] if len(p_tok) > 7 else '_'
            g_upos = g_tok[3]
            
            total_w += 1
            if g_head == p_head:
                correct_uas_w += 1
            if g_head == p_head and g_deprel == p_deprel:
                correct_las_w += 1
            
            if g_upos != 'PUNCT':
                total_wo += 1
                if g_head == p_head:
                    correct_uas_wo += 1
                if g_head == p_head and g_deprel == p_deprel:
                    correct_las_wo += 1
    
    uas_w = 100 * correct_uas_w / total_w if total_w else 0
    las_w = 100 * correct_las_w / total_w if total_w else 0
    uas_wo = 100 * correct_uas_wo / total_wo if total_wo else 0
    las_wo = 100 * correct_las_wo / total_wo if total_wo else 0
    
    print(f"\n=== STANZA FOLD-1 HELD-OUT EVALUATION ===")
    print(f"Gold file: {valid_file}")
    print(f"Pred file: {pred_file}")
    print(f"\nUAS (w/ punct):  {uas_w:.2f}%  ({correct_uas_w}/{total_w})")
    print(f"LAS (w/ punct):  {las_w:.2f}%  ({correct_las_w}/{total_w})")
    print(f"UAS (w/o punct): {uas_wo:.2f}%  ({correct_uas_wo}/{total_wo})")
    print(f"LAS (w/o punct): {las_wo:.2f}%  ({correct_las_wo}/{total_wo})")
    
    # Save results
    result_file = checkpoint_dir / 'fold1_held_out_eval.txt'
    with open(result_file, 'w', encoding='utf-8') as f:
        f.write(f"Stanza Fold-1 Held-Out Evaluation\n")
        f.write(f"Checkpoint: {model_name}\n")
        f.write(f"Seed: 42\n")
        f.write(f"Condition: gold_upos_feats\n")
        f.write(f"Validation set: {valid_file}\n\n")
        f.write(f"UAS (w/ punct):  {uas_w:.2f}%\n")
        f.write(f"LAS (w/ punct):  {las_w:.2f}%\n")
        f.write(f"UAS (w/o punct): {uas_wo:.2f}%\n")
        f.write(f"LAS (w/o punct): {las_wo:.2f}%\n")
    
    print(f"\nResults saved to {result_file}")
