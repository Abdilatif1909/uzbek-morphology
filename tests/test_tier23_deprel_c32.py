import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_deprel_c32 as deprel
from evaluation import _read_sentences

GOLD = """# sent_id = a
1\tMen\tmen\tPRON\t_\t_\t3\tnsubj\t_\t_
2\tkitob\tkitob\tNOUN\t_\t_\t3\tobj\t_\t_
3\to'qidim\to'qi\tVERB\t_\t_\t0\troot\t_\t_
4\t.\t.\tPUNCT\t_\t_\t3\tpunct\t_\t_

# sent_id = b
1\tKatta\tkatta\tADJ\t_\t_\t2\tamod\t_\t_
2\tuy\tuy\tNOUN\t_\t_\t0\troot\t_\t_

"""

# a: nsubj -> obl (label xato, head to'g'ri); obj:sub subtype bilan to'g'ri; punct head xato
# b: amod head xato, yorliq to'g'ri
SYSTEM = """# sent_id = a
1\tMen\tmen\tPRON\t_\t_\t3\tobl\t_\t_
2\tkitob\tkitob\tNOUN\t_\t_\t3\tobj:sub\t_\t_
3\to'qidim\to'qi\tVERB\t_\t_\t0\troot\t_\t_
4\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_

# sent_id = b
1\tKatta\tkatta\tADJ\t_\t_\t0\tamod\t_\t_
2\tuy\tuy\tNOUN\t_\t_\t1\troot\t_\t_

"""


def breakdown(rows):
    return {label: {"tokens": t, "uas": {"correct": u}, "las": {"correct": l}}
            for label, (t, u, l) in rows.items()}


class ScorePredictionTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.gold_path = Path(directory.name) / "gold.conllu"
        self.system_path = Path(directory.name) / "system.conllu"
        self.gold_path.write_text(GOLD, encoding="utf-8")
        self.system_path.write_text(SYSTEM, encoding="utf-8")
        self.gold = _read_sentences(self.gold_path)
        self.expected = {"nsubj": (1, 1, 0), "obj": (1, 1, 1), "root": (2, 1, 1),
                         "punct": (1, 0, 0), "amod": (1, 0, 0)}

    def test_counts_and_confusion(self):
        rows, confusion = deprel.score_prediction(self.gold, self.system_path,
                                                  breakdown(self.expected))
        self.assertEqual(rows[0]["nsubj"], [1, 1, 0])
        self.assertEqual(rows[0]["obj"], [1, 1, 1])
        self.assertEqual(rows[1]["amod"], [1, 0, 0])
        self.assertEqual(confusion, Counter({("nsubj", "obl"): 1}))

    def test_breakdown_mismatch_rejected(self):
        wrong = dict(self.expected, obj=(1, 1, 0))
        with self.assertRaises(ValueError):
            deprel.score_prediction(self.gold, self.system_path, breakdown(wrong))

    def test_label_scores_and_totals(self):
        rows, _ = deprel.score_prediction(self.gold, self.system_path, breakdown(self.expected))
        scores = deprel.label_scores(rows, "root", ["a", "b"])
        self.assertEqual([(s.tokens, s.uas_correct, s.las_correct) for s in scores], [(1, 1, 1), (1, 0, 0)])
        self.assertEqual(deprel.totals(rows, "root"), [2, 1, 1])
        self.assertEqual(deprel.totals(rows, "case"), [0, 0, 0])


class ConfusionTopTest(unittest.TestCase):
    def test_ranked_by_absolute_change(self):
        confusions = {
            "gold_upos": Counter({("obl", "obj"): 10, ("nsubj", "obj"): 4, ("amod", "nmod"): 2}),
            "gold_upos_feats": Counter({("obl", "obj"): 3, ("nsubj", "obj"): 12, ("det", "amod"): 1}),
        }
        top = deprel.confusion_top(confusions, limit=3)
        self.assertEqual([(r["gold"], r["predicted"], r["change"]) for r in top],
                         [("nsubj", "obj", 8), ("obl", "obj", -7), ("amod", "nmod", -2)])

    def test_base_label(self):
        self.assertEqual(deprel.base("obl:tmod"), "obl")
        self.assertEqual(deprel.base("root"), "root")


if __name__ == "__main__":
    unittest.main()
