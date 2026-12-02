#!/usr/bin/env python3
import stanza
from pathlib import Path
import sys

checkpoint_dir = Path('results/_trials_2026_12_02/stanza')
model_name = 'fold1_gold_upos_feats_s42'
valid_file = Path('data/splits/v4/fold1_valid.conllu')

print(f"Loading model from checkpoint: {checkpoint_dir / model_name}_checkpoint")

try:
    # Load from checkpoint
    nlp = stanza.Pipeline(
        lang='uz',
        processors='tokenize,pos,lemma,depparse',
        depparse_model_path=str(checkpoint_dir / f'{model_name}_checkpoint'),
        use_gpu=True,
        logging_level='DEBUG'
    )
    print("Model loaded successfully")
    
    # Read and process validation sentences
    from stanza.utils.conll import CoNLL
    
    with open(valid_file) as f:
        raw_text = f.read()
    
    docs = CoNLL.parse_incr(raw_text)
    
    # Process each document and collect predictions
    all_preds = []
    for i, doc in enumerate(docs, 1):
        print(f"Processing doc {i}...")
        processed = nlp(doc)
        all_preds.append(processed)
    
    print(f"Processed {len(all_preds)} documents")
    
    # Save predictions to CoNLL-U format
    out_file = checkpoint_dir / 'fold1_valid_pred.conllu'
    with open(out_file, 'w', encoding='utf-8') as f:
        for doc in all_preds:
            f.write(doc.to_conll())
            f.write('\n')
    
    print(f"Predictions saved to {out_file}")
    
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()

