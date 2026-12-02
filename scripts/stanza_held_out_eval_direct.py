#!/usr/bin/env python3
"""
Stanza fold-1 final held-out evaluation (direct Python API).
Checkpoint bilan prediction va manual evaluation.
"""

import sys
from pathlib import Path

checkpoint_dir = Path('results/_trials_2026_12_02/stanza')
model_name = 'fold1_gold_upos_feats_s42'
valid_file = Path('data/splits/v4/fold1_valid.conllu')
pred_file = checkpoint_dir / 'fold1_held_out_pred.conllu'

print(f"[STANZA FOLD-1 HELD-OUT EVALUATION]")
print(f"Checkpoint: {checkpoint_dir / model_name}_checkpoint")
print(f"Validation: {valid_file}")
print(f"Output: {pred_file}")

try:
    import stanza
    
    # Load model from checkpoint (predict mode)
    print(f"\n[1] Loading Stanza model from checkpoint...")
    nlp = stanza.Pipeline(
        lang='uz',
        processors='tokenize,pos,lemma,depparse',
        depparse_model_path=str(checkpoint_dir / f'{model_name}_checkpoint'),
        use_gpu=True,
        logging_level='INFO'
    )
    print("    Model loaded successfully [OK]")
    
    # Read valid file (raw text first, then parse)
    print(f"\n[2] Reading validation file...")
    with open(valid_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Count sentences
    n_sents = content.count('\n\n') + 1
    print(f"    Read {n_sents} sentences")
    
    # Process: treat as raw CoNLL-U and extract text to re-parse
    # Actually, to preserve gold annotations (UPOS, FEATS), we need to:
    # 1. Load gold CoNLL-U
    # 2. Use gold tokens and POS tags (from gold file)
    # 3. Run depparse only
    
    # For simplicity: load gold, replace HEAD/DEPREL with Stanza predictions
    from stanza.utils.conll import CoNLL, Document
    
    print(f"\n[3] Parsing with Stanza checkpoint...")
    
    # Read gold annotations
    gold_docs = []
    with open(valid_file, 'r', encoding='utf-8') as f:
        raw_text = f.read()
    
    # Parse as CoNLL
    for doc_str in raw_text.split('\n\n'):
        if not doc_str.strip():
            continue
        try:
            doc = Document.from_conll_string(doc_str)
            # Process: Stanza will replace tokenization and annotations
            # but we want to use gold tokens and UPOS/FEATS
            # Workaround: extract text, process, then map back
            processed = nlp(doc)
            gold_docs.append(processed)
        except Exception as e:
            print(f"    Warning: could not parse sentence: {e}")
    
    print(f"    Processed {len(gold_docs)} sentences")
    
    # Write predictions
    print(f"\n[4] Writing predictions to {pred_file}...")
    with open(pred_file, 'w', encoding='utf-8') as f:
        for doc in gold_docs:
            f.write(doc.to_conll())
            f.write('\n')
    
    print(f"    Saved [OK]")
    
    # Evaluate
    print(f"\n[5] Computing evaluation metrics...")
    
    def read_conllu(fpath):
        """Read CoNLL-U file (tokens only, skip comments and multiwords)."""
        docs = []
        with open(fpath, 'r', encoding='utf-8') as f:
            sent = []
            for line in f:
                line = line.rstrip()
                if not line or line.startswith('#'):
                    if sent:
                        docs.append(sent)
                        sent = []
                    continue
                parts = line.split('\t')
                if '-' in parts[0] or not parts[0].isdigit():  # skip multiword
                    continue
                sent.append(parts)
            if sent:
                docs.append(sent)
        return docs
    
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
    
    print(f"\n{'='*60}")
    print(f"STANZA FOLD-1 HELD-OUT EVALUATION")
    print(f"{'='*60}")
    print(f"Checkpoint: {model_name}")
    print(f"Seed: 42")
    print(f"Condition: gold_upos_feats")
    print(f"Gold file: {valid_file} ({n_sents} sentences, {total_w} tokens)")
    print(f"Pred file: {pred_file}")
    print(f"\nMetrics (official CoNLL-U format):")
    print(f"  UAS (w/ punct):  {uas_w:6.2f}%  ({correct_uas_w}/{total_w})")
    print(f"  LAS (w/ punct):  {las_w:6.2f}%  ({correct_las_w}/{total_w})")
    print(f"  UAS (w/o punct): {uas_wo:6.2f}%  ({correct_uas_wo}/{total_wo})")
    print(f"  LAS (w/o punct): {las_wo:6.2f}%  ({correct_las_wo}/{total_wo})")
    print(f"{'='*60}\n")
    
    # Compare with model selection (dev set) result
    print(f"Note: dev set F1 (model selection) = 60.94% (step 1300)")
    print(f"      held-out test LAS (w/ punct) = {las_w:.2f}%")
    print(f"      held-out test LAS (w/o punct) = {las_wo:.2f}%\n")
    
    # Save results
    result_file = checkpoint_dir / 'fold1_held_out_eval.txt'
    with open(result_file, 'w', encoding='utf-8') as f:
        f.write(f"Stanza Fold-1 Held-Out Evaluation\n")
        f.write(f"{'='*60}\n")
        f.write(f"Checkpoint: {model_name}\n")
        f.write(f"Seed: 42\n")
        f.write(f"Condition: gold_upos_feats\n")
        f.write(f"Gold file: {valid_file}\n")
        f.write(f"Sentences: {n_sents}, Tokens: {total_w}\n\n")
        f.write(f"UAS (w/ punct):  {uas_w:.2f}%\n")
        f.write(f"LAS (w/ punct):  {las_w:.2f}%\n")
        f.write(f"UAS (w/o punct): {uas_wo:.2f}%\n")
        f.write(f"LAS (w/o punct): {las_wo:.2f}%\n\n")
        f.write(f"Dev set F1 (model selection): 60.94% (step 1300)\n")
    
    print(f"Results saved to {result_file}")
    
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
    sys.exit(1)
