#!/usr/bin/env python3
"""Extract Stanza fold-1 predictions and evaluate."""

import json
from pathlib import Path
from stanza.models.depparse import DataLoader
from stanza.models.depparse.trainer import Trainer
import stanza

project_root = Path(__file__).parent.parent
save_dir = project_root / "results" / "_trials_2026_12_02" / "stanza"
eval_file = project_root / "data" / "splits" / "v4" / "fold1_valid.conllu"

model_path = save_dir / "fold1_gold_upos_feats_s42_checkpoint" / "fold1_gold_upos_feats_s42.pt"
pred_path = save_dir / "fold1_gold_upos_feats_s42_pred.conllu"

print(f"[Stanza predictions] model: {model_path}")
print(f"[eval_file] {eval_file}")
print(f"[pred_path] {pred_path}")

try:
    # Load model and generate predictions
    trainer = Trainer(model_path, eval_file=str(eval_file), save_name=str(pred_path.stem), save_dir=str(pred_path.parent))
    # Get predictions
    # trainer.predict()
    print("TODO: Load model and predict")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
