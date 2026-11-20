import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ut_deprel_diagnostic import build_diagnostic, _count_base_deprels


def sentence(*relations):
    return SimpleNamespace(
        tokens=tuple(SimpleNamespace(deprel=relation) for relation in relations))


class UTDeprelDiagnosticTests(unittest.TestCase):
    def test_subtypes_are_counted_as_base_deprels(self):
        counts = _count_base_deprels([
            sentence("obl:tmod", "obl:arg", "nsubj"),
        ])

        self.assertEqual(counts, {"obl": 2, "nsubj": 1})

    def test_groups_and_unseen_ut_token_fraction(self):
        train = [sentence("nsubj", "obl:tmod", "obl:arg")]
        ut = [sentence("nsubj", "obl:arg", "dep", "dep:orphan")]

        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            for name in (
                    "manifest.json", "uzudt_train.conllu", "ut_test.conllu"):
                (data_dir / name).write_text(name, encoding="utf-8")
            result = build_diagnostic(
                train, ut, data_dir / "manifest.json")

        self.assertEqual(result["label_counts"]["common"], 2)
        self.assertEqual(result["label_counts"]["ut_only"], 1)
        self.assertEqual(result["token_counts"]["ut_unseen_base_deprel"], 2)
        self.assertEqual(
            result["token_counts"]["ut_unseen_base_deprel_percent"], 50.0)
        self.assertEqual(
            [row["deprel"] for row in result["groups"]["uzudt_train_only"]],
            [],
        )


if __name__ == "__main__":
    unittest.main()
