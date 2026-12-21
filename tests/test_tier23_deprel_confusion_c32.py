import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_deprel_confusion_c32 as confusion


class MatrixTest(unittest.TestCase):
    def test_diagonal_other_and_row_totals(self):
        errors = Counter({("obl", "obj"): 3, ("obl", "nmod"): 2, ("obj", "obl"): 1,
                          ("nsubj", "obl"): 4, ("amod", "obl"): 9})
        tokens = {"obl": 20, "obj": 10, "nsubj": 8}
        rows = confusion.matrix(errors, tokens, ("obl", "obj", "nsubj"))
        self.assertEqual(rows["obl"], {"obl": 15, "obj": 3, "nsubj": 0, "boshqa": 2})
        self.assertEqual(rows["obj"], {"obl": 1, "obj": 9, "nsubj": 0, "boshqa": 0})
        self.assertEqual(rows["nsubj"], {"obl": 4, "obj": 0, "nsubj": 4, "boshqa": 0})
        for label, row in rows.items():
            self.assertEqual(sum(row.values()), tokens[label])

    def test_inconsistent_counts_rejected(self):
        with self.assertRaises(ValueError):
            confusion.matrix(Counter({("obl", "obj"): 5}), {"obl": 3, "obj": 1}, ("obl", "obj"))


if __name__ == "__main__":
    unittest.main()
