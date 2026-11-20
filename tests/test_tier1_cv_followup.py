import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tier1_cv_followup import _filter_sentence_feats, _metrics_from_counts
from v4_data import SentenceRecord, TokenRecord


class Tier1CVFollowupTests(unittest.TestCase):
    def test_factorized_input_keeps_only_requested_feats(self):
        token = TokenRecord(
            id=1,
            form="kelgan",
            model_form="kelgan",
            gold_upos="VERB",
            gold_feats=("Case=Nom", "Number=Sing", "VerbForm=Part"),
            head=0,
            deprel="root",
        )
        sentence = SentenceRecord(
            sent_id="sample",
            dataset="uzudt",
            split="fold1_train",
            tokens=(token,),
            flagged=False,
        )

        filtered = _filter_sentence_feats(sentence, ("Case", "VerbForm"))

        self.assertEqual(
            filtered.tokens[0].gold_feats,
            ("Case=Nom", "VerbForm=Part"),
        )
        self.assertEqual(
            sentence.tokens[0].gold_feats,
            ("Case=Nom", "Number=Sing", "VerbForm=Part"),
        )

    def test_pooled_metrics_use_token_counts(self):
        result = _metrics_from_counts({
            "sentences": 2,
            "tokens": 4,
            "uas_correct": 3,
            "las_correct": 2,
        })

        self.assertEqual(result["uas"], 0.75)
        self.assertEqual(result["las"], 0.5)


if __name__ == "__main__":
    unittest.main()
