import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tier1_posthoc import _feats_without, _holm_adjust
from v4_data import SentenceRecord, TokenRecord


class Tier1PosthocTests(unittest.TestCase):
    def test_holm_step_down_adjustment_is_monotone(self):
        self.assertEqual(_holm_adjust([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_feature_ablation_removes_only_selected_key(self):
        token = TokenRecord(
            id=1,
            form="so'z",
            model_form="so'z",
            gold_upos="NOUN",
            gold_feats=("Case=Nom", "Number=Sing", "Person[psor]=3"),
            head=0,
            deprel="root",
        )
        sentence = SentenceRecord(
            sent_id="sample",
            dataset="uzudt",
            split="train",
            tokens=(token,),
            flagged=False,
        )

        ablated = _feats_without(sentence, "Number")

        self.assertEqual(
            ablated.tokens[0].gold_feats,
            ("Case=Nom", "Person[psor]=3"),
        )
        self.assertEqual(
            sentence.tokens[0].gold_feats,
            ("Case=Nom", "Number=Sing", "Person[psor]=3"),
        )


if __name__ == "__main__":
    unittest.main()
