#!/usr/bin/env python3
"""
Stanza fold-1 held-out evaluation: checkpoint -> predictions -> metrics.
Stanza 1.15.1 API: doc.sentences[0].tokens[i].head, .deprel
"""

import sys
from pathlib import Path

checkpoint_dir = Path('results/_trials_2026_12_02/stanza')
model_name = 'fold1_gold_upos_feats_s42'
valid_file = Path('data/splits/v4/fold1_valid.conllu')
pred_file = checkpoint_dir / 'fold1_held_out_pred_v2.conllu'

print(f"[STANZA FOLD-1 HELD-OUT EVALUATION]")
print(f"Checkpoint: {checkpoint_dir / model_name}_checkpoint")
print(f"Valid file: {valid_file}")
print(f"Pred file: {pred_file}\n")

# Step 1: Load CoNLL-U file
print(f"[STEP 1] Loading CoNLL-U file...")
with open(valid_file, 'r', encoding='utf-8') as f:
    lines = f.readlines()

sentences = []
current_sent = []
current_meta = []

for line in lines:
    if line.startswith('#'):
        current_meta.append(line)
    elif line.strip() == '':
        if current_sent:
            sentences.append({'meta': current_meta, 'tokens': current_sent})
            current_sent = []
            current_meta = []
    else:
        parts = line.rstrip('\n').split('\t')
        if '-' not in parts[0]:  # skip multiword tokens
            current_sent.append(parts)

if current_sent:
    sentences.append({'meta': current_meta, 'tokens': current_sent})

print(f"Parsed {len(sentences)} sentences")

# Step 2: Run Stanza predictions
print(f"\n[STEP 2] Running Stanza predictions...")

try:
    import stanza
    
    # Load model on GPU first
    nlp = stanza.Pipeline(
        lang='uz',
        processors='tokenize,pos,lemma,depparse',
        depparse_model_path=str(checkpoint_dir / f'{model_name}_checkpoint'),
        use_gpu=True,
        logging_level='WARNING'
    )
    device = "GPU"
    
except Exception as e:
    print(f"GPU load failed: {e}, trying CPU...")
    try:
        nlp = stanza.Pipeline(
            lang='uz',
            processors='tokenize,pos,lemma,depparse',
            depparse_model_path=str(checkpoint_dir / f'{model_name}_checkpoint'),
            use_gpu=False,
            logging_level='WARNING'
        )
        device = "CPU"
    except Exception as e2:
        print(f"CPU load also failed: {e2}")
        sys.exit(1)

print(f"Model loaded on {device}")

predictions = []
error_count = 0

for sent_idx, sent_dict in enumerate(sentences):
    tokens = sent_dict['tokens']
    
    # Reconstruct sentence text from FORM column (index 1)
    forms = [t[1] for t in tokens]
    text = ' '.join(forms)
    
    try:
        doc = nlp(text)
        
        if doc.sentences and len(doc.sentences) > 0:
            sent_obj = doc.sentences[0]
            stanza_words = sent_obj.words  # USE words, NOT tokens
            
            # Map predictions: stanza_words[i] -> tokens[i]
            # Replace HEAD (index 6) and DEPREL (index 7)
            for i, stanza_word in enumerate(stanza_words):
                if i < len(tokens):
                    tokens[i][6] = str(stanza_word.head)      # HEAD
                    tokens[i][7] = stanza_word.deprel         # DEPREL
            
            predictions.append(sent_dict)
        else:
            error_count += 1
            predictions.append(sent_dict)
            
    except Exception as e:
        error_count += 1
        predictions.append(sent_dict)

print(f"Predicted {len(predictions)} sentences ({error_count} errors)")

# Step 3: Write CoNLL-U predictions
print(f"\n[STEP 3] Writing predictions...")
with open(pred_file, 'w', encoding='utf-8') as f:
    for sent in predictions:
        for meta_line in sent['meta']:
            f.write(meta_line)
        for token in sent['tokens']:
            f.write('\t'.join(token) + '\n')
        f.write('\n')

print(f"Predictions written to {pred_file}")

# Step 4: Manual evaluation
print(f"\n[STEP 4] Running manual evaluation...")

def read_conllu(filepath):
    """Read CoNLL-U file and return list of sentences."""
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    sentences = []
    current_sent = []
    for line in lines:
        if line.strip() == '':
            if current_sent:
                sentences.append(current_sent)
                current_sent = []
        elif not line.startswith('#') and '\t' in line:
            parts = line.rstrip('\n').split('\t')
            if '-' not in parts[0]:  # skip multiword tokens
                current_sent.append(parts)
    if current_sent:
        sentences.append(current_sent)
    return sentences

gold_sents = read_conllu(valid_file)
pred_sents = read_conllu(pred_file)

# Compute metrics
total_w = 0
correct_uas_w = 0
correct_las_w = 0
total_wo = 0
correct_uas_wo = 0
correct_las_wo = 0

for gold_sent, pred_sent in zip(gold_sents, pred_sents):
    for gold_tok, pred_tok in zip(gold_sent, pred_sent):
        upos = gold_tok[3]
        gold_head = int(gold_tok[6])
        gold_deprel = gold_tok[7]
        try:
            pred_head = int(pred_tok[6])
        except (ValueError, IndexError):
            pred_head = -1
        pred_deprel = pred_tok[7] if len(pred_tok) > 7 else '_'
        
        total_w += 1
        if gold_head == pred_head:
            correct_uas_w += 1
            if gold_deprel == pred_deprel:
                correct_las_w += 1
        
        if upos != 'PUNCT':
            total_wo += 1
            if gold_head == pred_head:
                correct_uas_wo += 1
                if gold_deprel == pred_deprel:
                    correct_las_wo += 1

# Compute percentages
uas_w = 100.0 * correct_uas_w / total_w if total_w > 0 else 0
las_w = 100.0 * correct_las_w / total_w if total_w > 0 else 0
uas_wo = 100.0 * correct_uas_wo / total_wo if total_wo > 0 else 0
las_wo = 100.0 * correct_las_wo / total_wo if total_wo > 0 else 0

# Print results
print("\n" + "="*70)
print("STANZA FOLD-1 HELD-OUT EVALUATION RESULTS")
print("="*70)
print(f"Checkpoint: {model_name}")
print(f"Seed: 42")
print(f"Condition: gold_upos_feats")
print(f"Gold file: {valid_file}")
print(f"Pred file: {pred_file}")
print(f"Device: {device}")
print(f"\nMetrics (manual CoNLL-U evaluation):")
print(f"  UAS (w/ punct):  {uas_w:6.2f}%  ({int(correct_uas_w)}/{total_w} tokens)")
print(f"  LAS (w/ punct):  {las_w:6.2f}%  ({int(correct_las_w)}/{total_w} tokens)")
print(f"  UAS (w/o punct): {uas_wo:6.2f}%  ({int(correct_uas_wo)}/{total_wo} tokens)")
print(f"  LAS (w/o punct): {las_wo:6.2f}%  ({int(correct_las_wo)}/{total_wo} tokens)")
print("="*70)
