#!/usr/bin/env python3
"""
Test prepare_condition_file (train/dev) vs prepare_predict_input (predict).
Ensure train/dev preserve HEAD/DEPREL; predict clears them.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from tier23_common import prepare_condition_file, prepare_predict_input, _read_conllu


def test_prepare_condition_file_preserves_head_deprel():
    """Train/dev files should preserve gold HEAD/DEPREL."""
    source = Path('data/splits/v4/fold1_train.conllu')
    output = Path('/tmp/test_train.conllu')
    
    # Clean up
    output.unlink(missing_ok=True)
    
    prepare_condition_file(source, output, 'gold_upos_feats')
    
    # Check: HEAD and DEPREL should be integers/strings, not None
    sentences = _read_conllu(output)
    for sentence in sentences:
        for token in sentence:
            if isinstance(token.get("id"), int):
                # HEAD should be an integer (not None)
                head = token.get("head")
                assert isinstance(head, int), f"Token {token['id']}: HEAD should be int, got {type(head).__name__} = {head}"
                # DEPREL should be a non-empty string (not None)
                deprel = token.get("deprel")
                assert isinstance(deprel, str) and deprel != '_', f"Token {token['id']}: DEPREL should be string, got {deprel}"
    
    output.unlink()
    print("[OK] prepare_condition_file preserves HEAD/DEPREL")


def test_prepare_predict_input_clears_head_deprel():
    """Predict input files should clear HEAD/DEPREL (set to None, which serializes as '_')."""
    source = Path('data/splits/v4/fold1_valid.conllu')
    output = Path('/tmp/test_predict.conllu')
    
    # Clean up
    output.unlink(missing_ok=True)
    
    prepare_predict_input(source, output, 'gold_upos_feats')
    
    # Check: HEAD and DEPREL should be None (serialized as '_')
    sentences = _read_conllu(output)
    for sentence in sentences:
        for token in sentence:
            if isinstance(token.get("id"), int):
                # HEAD should be None
                head = token.get("head")
                assert head is None, f"Token {token['id']}: HEAD should be None, got {head}"
                # DEPREL should be '_' (None in conllu-python serializes as '_')
                deprel = token.get("deprel")
                assert deprel == '_' or deprel is None, f"Token {token['id']}: DEPREL should be '_' or None, got {deprel}"
    
    output.unlink()
    print("[OK] prepare_predict_input clears HEAD/DEPREL")


if __name__ == '__main__':
    test_prepare_condition_file_preserves_head_deprel()
    test_prepare_predict_input_clears_head_deprel()
    print("\n[OK] All tests passed")
