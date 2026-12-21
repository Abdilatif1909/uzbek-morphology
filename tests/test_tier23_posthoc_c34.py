import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_posthoc_c34 as c34


class PosthocC34Test(unittest.TestCase):
    def test_feature_pairs(self):
        self.assertEqual(c34.feature_pairs("_"), [])
        self.assertEqual(c34.feature_pairs("Case=Nom|Number=Sing"), [("Case", "Nom"), ("Number", "Sing")])

    def test_group_rows_counts_and_rates(self):
        gold = [("a", [{"upos": "NOUN", "feats": "Case=Nom"}, {"upos": "VERB", "feats": "_"}]),
                ("b", [{"upos": "NOUN", "feats": "Case=Dat"}])]
        correct = {}
        for parser, n in (("stanza", 5), ("udpipe", 1)):
            correct[(parser, "gold_upos")] = [[n, 0], [0]]
            correct[(parser, "gold_upos_feats")] = [[n, n], [n]]
        with mock.patch.object(c34, "RESAMPLES", 20):
            rows = c34.group_rows("x", gold, correct, lambda t: ["seen" if t["feats"] != "Case=Dat" else "unseen"],
                                  "signature")
        by = {r["group"]: r for r in rows}
        self.assertEqual((by["seen"]["tokens"], by["seen"]["sentences"]), (2, 1))
        self.assertEqual((by["unseen"]["tokens"], by["unseen"]["sentences"]), (1, 1))
        for parser in ("stanza", "udpipe"):
            self.assertAlmostEqual(by["seen"][f"{parser}_gold_upos_las"], 0.5)
            self.assertAlmostEqual(by["seen"][f"{parser}_gold_upos_feats_las"], 1.0)
            self.assertAlmostEqual(by["unseen"][f"{parser}_feats_minus_upos"], 1.0)


if __name__ == "__main__":
    unittest.main()
