import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from conllu import parse
from tier23_common import (
    inspect_predictions,
    merge_predictions,
    normalize_form,
    prepare_condition_file,
    run_evaluation,
    validate_predictions,
)
from tier23_cv import _config_selection_key, _parameter_grid, _pooled_metrics


GOLD = (
    "# sent_id = s1\n"
    "# text = Men keldim.\n"
    "1\tMen\tmen\tPRON\t_\tCase=Nom\t2\tnsubj\t_\t_\n"
    "2\tkeldim\tkel\tVERB\t_\tVerbForm=Fin\t0\troot\t_\tSpaceAfter=No\n"
    "3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n\n"
)

SYSTEM = (
    "# sent_id = s1\n"
    "1\tmen\t_\t_\t_\t_\t2\tdep\t_\t_\n"
    "2\tkeldim\t_\t_\t_\t_\t0\troot\t_\t_\n"
    "3\t.\t_\t_\t_\t_\t2\tpunct\t_\t_\n\n"
)


class Tier23CommonTests(unittest.TestCase):
    def test_normalization_and_condition_filtering(self):
        self.assertEqual(normalize_form("MEN"), "men")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "gold.conllu"
            output = Path(directory) / "form_only.conllu"
            source.write_text(GOLD, encoding="utf-8")
            prepare_condition_file(source, output, "form_only")
            sentence = parse(output.read_text(encoding="utf-8"))[0]

        self.assertEqual(sentence[0]["form"], "men")
        self.assertEqual(sentence[0]["upos"], "_")
        self.assertIsNone(sentence[0]["feats"])

    def test_prediction_merge_restores_original_form_and_validates_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gold_path = root / "gold.conllu"
            native_path = root / "native.conllu"
            merged_path = root / "merged.conllu"
            gold_path.write_text(GOLD, encoding="utf-8")
            native_path.write_text(SYSTEM, encoding="utf-8")

            merge_predictions(gold_path, native_path, merged_path)
            merged_sentence = parse(
                merged_path.read_text(encoding="utf-8"))[0]
            invalid = validate_predictions(gold_path, merged_path)

        self.assertEqual(merged_sentence[0]["form"], "Men")
        self.assertEqual(merged_sentence[0]["deprel"], "dep")
        self.assertEqual(merged_sentence[1]["head"], 0)
        self.assertEqual(invalid, [])

    def test_root_label_mismatches_are_counted_without_changing_predictions(self):
        mismatched = SYSTEM.replace("2\tdep\t_", "2\troot\t_").replace(
            "0\troot\t_", "0\tdep\t_")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gold, native, merged = (root / name for name in
                                    ("gold.conllu", "native.conllu", "merged.conllu"))
            gold.write_text(GOLD, encoding="utf-8")
            native.write_text(mismatched, encoding="utf-8")
            report = run_evaluation(gold, native, merged, run_id="c29-synthetic")
            sentence = parse(merged.read_text(encoding="utf-8"))[0]
            self.assertEqual(inspect_predictions(gold, merged), ([], 2))
            self.assertEqual(report["root_label_mismatch_tokens"], 2)
            self.assertEqual(report["invalid_tree_count"], 0)
            self.assertAlmostEqual(report["primary_official_punct_included"]["LAS"]["f1"], 1 / 3)
            self.assertEqual((sentence[0]["head"], sentence[0]["deprel"]), (2, "root"))
            self.assertEqual((sentence[1]["head"], sentence[1]["deprel"]), (0, "dep"))

    def test_structural_errors_are_not_softened(self):
        cases = {
            "multiple roots": SYSTEM.replace("2\tdep\t_", "0\tdep\t_"),
            "cycle": SYSTEM.replace("0\troot\t_", "1\troot\t_").replace(
                "2\tpunct\t_", "0\tpunct\t_"),
            "outside": SYSTEM.replace("2\tdep\t_", "4\tdep\t_"),
            "token count": SYSTEM.replace("3\t.\t_\t_\t_\t_\t2\tpunct\t_\t_\n", ""),
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gold = root / "gold.conllu"
            gold.write_text(GOLD, encoding="utf-8")
            for name, content in cases.items():
                with self.subTest(name=name):
                    system = root / f"{name}.conllu"
                    system.write_text(content, encoding="utf-8")
                    if name == "outside":
                        with self.assertRaisesRegex(ValueError, "HEAD outside"):
                            inspect_predictions(gold, system)
                    else:
                        invalid, _ = inspect_predictions(gold, system)
                        self.assertTrue(invalid, name)

    def test_structural_error_is_reported_by_run_evaluation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gold, native, merged = (root / name for name in
                                    ("gold.conllu", "native.conllu", "merged.conllu"))
            gold.write_text(GOLD, encoding="utf-8")
            native.write_text(SYSTEM.replace("2	dep	_", "0	dep	_"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expected one root, found 2"):
                run_evaluation(gold, native, merged, run_id="c29-two-roots")

    def test_tier1_validator_still_rejects_root_label_mismatch(self):
        from evaluation import _read_sentences
        from tier1_baselines import Prediction, validate_tree
        with tempfile.TemporaryDirectory() as directory:
            gold = Path(directory) / "gold.conllu"
            gold.write_text(GOLD, encoding="utf-8")
            sentence = _read_sentences(gold)[0]
        errors = validate_tree(sentence, Prediction("s1", (2, 0, 2), ("root", "dep", "punct")))
        self.assertIn("non-root token 1 has root DEPREL", errors)
        self.assertIn("root relation missing at token 2", errors)

    def test_udpipe_grid_and_pooled_metrics(self):
        grid = _parameter_grid()
        pooled = _pooled_metrics([
            {
                "sentences": 2,
                "tokens": 3,
                "punct_tokens": 1,
                "uas_correct": 2,
                "las_correct": 1,
                "nonpunct_tokens": 2,
                "nonpunct_uas_correct": 2,
                "nonpunct_las_correct": 1,
                "invalid_tree_count": 0,
            },
            {
                "sentences": 1,
                "tokens": 2,
                "punct_tokens": 0,
                "uas_correct": 1,
                "las_correct": 1,
                "nonpunct_tokens": 2,
                "nonpunct_uas_correct": 1,
                "nonpunct_las_correct": 1,
                "invalid_tree_count": 0,
            },
        ])

        self.assertEqual(len(grid), 12)
        self.assertEqual(pooled["tokens"], 5)
        self.assertEqual(pooled["official_punctuation_included"]["uas"], 0.6)
        self.assertLess(
            _config_selection_key({
                "structured_interval": 0,
                "learning_rate": 0.03,
                "l2": 0.55,
            }),
            _config_selection_key({
                "structured_interval": 8,
                "learning_rate": 0.01,
                "l2": 0.25,
            }),
        )


if __name__ == "__main__":
    unittest.main()
