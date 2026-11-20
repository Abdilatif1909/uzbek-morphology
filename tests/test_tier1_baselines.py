import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tier1_baselines import (
    Prediction,
    StatisticalBaseline,
    TrivialChain,
    is_punctuation_form,
    render_conllu,
    run_validation,
    validate_tree,
)
from evaluation import evaluate_files
from v4_data import FoldData, SentenceRecord, TokenRecord


def token(token_id, form, upos, head, deprel, feats=()):
    return TokenRecord(
        id=token_id,
        form=form,
        model_form=form.lower(),
        gold_upos=upos,
        gold_feats=feats,
        head=head,
        deprel=deprel,
    )


def sentence(sent_id, tokens, split="train"):
    return SentenceRecord(sent_id, "uzudt", split, tuple(tokens), False)


class Tier1BaselineTests(unittest.TestCase):
    def setUp(self):
        self.train = (
            sentence("train-1", (
                token(1, "Men", "PRON", 2, "nsubj"),
                token(2, "keldim", "VERB", 0, "root"),
                token(3, "bugun", "ADV", 2, "advmod"),
                token(4, ".", "PUNCT", 2, "punct"),
            )),
        )

    def test_punctuation_uses_unicode_p_and_s_categories(self):
        self.assertTrue(is_punctuation_form("..."))
        self.assertTrue(is_punctuation_form("+"))
        self.assertTrue(is_punctuation_form("\U0001f4a1"))
        self.assertFalse(is_punctuation_form("so'z."))
        self.assertFalse(is_punctuation_form(""))

    def test_chains_skip_punctuation_and_attach_it_to_root(self):
        example = sentence("test", (
            token(1, ".", "PUNCT", 2, "punct"),
            token(2, "bir", "NUM", 0, "root"),
            token(3, ",", "PUNCT", 2, "punct"),
            token(4, "ikki", "NUM", 2, "conj"),
            token(5, "!", "PUNCT", 4, "punct"),
        ))
        left = TrivialChain(self.train, "left").predict(example)
        right = TrivialChain(self.train, "right").predict(example)
        self.assertEqual((2, 0, 2, 2, 2), left.heads)
        self.assertEqual((4, 4, 4, 0, 4), right.heads)
        self.assertFalse(validate_tree(example, left))
        self.assertFalse(validate_tree(example, right))

    def test_all_punctuation_uses_first_token_as_only_root(self):
        example = sentence("punct-only", (
            token(1, ".", "PUNCT", 0, "root"),
            token(2, "!", "PUNCT", 1, "punct"),
        ))
        prediction = TrivialChain(self.train, "right").predict(example)
        self.assertEqual((0, 1), prediction.heads)
        self.assertEqual(("root", "advmod"), prediction.deprels)
        self.assertFalse(validate_tree(example, prediction))

    def test_statistical_root_backoff_and_tree_growth(self):
        model = StatisticalBaseline(self.train, "gold_upos")
        example = sentence("test", (
            token(1, "noma'lum", "NOUN", 2, "obj"),
            token(2, "qildi", "AUX", 0, "root"),
            token(3, "!", "PUNCT", 2, "punct"),
        ), split="validation")
        prediction = model.predict(example)
        self.assertEqual(0, prediction.heads[1])
        self.assertEqual("root", prediction.deprels[1])
        self.assertEqual(2, prediction.heads[2])
        self.assertFalse(validate_tree(example, prediction))

    def test_invalid_cycle_is_detected(self):
        example = sentence("cycle", (
            token(1, "a", "NOUN", 2, "dep"),
            token(2, "b", "NOUN", 1, "dep"),
        ))
        invalid = Prediction("cycle", (2, 1), ("dep", "dep"))
        self.assertTrue(validate_tree(example, invalid))

    def test_conllu_writer_preserves_forms_and_gold_columns(self):
        source_text = (
            "# sent_id = sample\n"
            "# text = Bir gap .\n"
            "1\tBir\tbir\tNUM\t_\t_\t2\tnummod\t_\t_\n"
            "2\tgap\tgap\tNOUN\t_\t_\t0\troot\t_\t_\n"
            "3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n\n"
        )
        example = sentence("sample", (
            token(1, "Bir", "NUM", 2, "nummod"),
            token(2, "gap", "NOUN", 0, "root"),
            token(3, ".", "PUNCT", 2, "punct"),
        ), split="validation")
        prediction = Prediction("sample", (2, 0, 2), ("dep", "root", "punct"))
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.conllu"
            predicted = Path(directory) / "predicted.conllu"
            gold_copy = Path(directory) / "gold.conllu"
            source.write_text(source_text, encoding="utf-8")
            render_conllu(source, (example,), (prediction,), predicted)
            render_conllu(source, (example,), None, gold_copy)
            predicted_rows = [
                line.split("\t") for line in predicted.read_text(encoding="utf-8").splitlines()
                if line and not line.startswith("#")
            ]
            gold_rows = [
                line.split("\t") for line in gold_copy.read_text(encoding="utf-8").splitlines()
                if line and not line.startswith("#")
            ]
            self.assertEqual(["Bir", "gap", "."], [row[1] for row in predicted_rows])
            self.assertEqual(["2/nummod", "0/root", "2/punct"],
                             [row[6] + "/" + row[7] for row in gold_rows])
            self.assertEqual(["2/dep", "0/root", "2/punct"],
                             [row[6] + "/" + row[7] for row in predicted_rows])
            self.assertTrue(predicted.read_bytes().endswith(b"\n\n"))
            self.assertEqual(
                1.0,
                evaluate_files(gold_copy, predicted)
                ["primary_official_punct_included"]["UAS"]["f1"],
            )

    def test_validation_runs_each_baseline_with_fold_train(self):
        train = self.train
        valid = sentence("valid", (
            token(1, "Men", "PRON", 2, "nsubj"),
            token(2, "keldim", "VERB", 0, "root"),
            token(3, ".", "PUNCT", 2, "punct"),
        ), split="validation")
        source_text = (
            "# sent_id = valid\n"
            "# text = Men keldim .\n"
            "1\tMen\tmen\tPRON\t_\t_\t2\tnsubj\t_\t_\n"
            "2\tkeldim\tkelmoq\tVERB\t_\t_\t0\troot\t_\t_\n"
            "3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n\n"
        )
        fake_evaluation = {
            "primary_official_punct_included": {
                "UAS": {"f1": 1.0}, "LAS": {"f1": 1.0}},
            "secondary_without_punct": {
                "UAS": {"score": 1.0}, "LAS": {"score": 1.0}},
            "corpus": {"sentences": 1, "tokens": 3},
        }

        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory)
            for fold_number in range(1, 6):
                (root / f"fold{fold_number}_valid.conllu").write_text(
                    source_text, encoding="utf-8")

            class Loader:
                split_dir = root

                def load_fold(self, number):
                    return FoldData(number, train, (valid,))

            with patch("tier1_baselines.evaluate_files",
                       return_value=fake_evaluation):
                report = run_validation(
                    "unit-validation", output_dir=root / "reports",
                    loader=Loader())

        self.assertEqual([1, 2, 3, 4, 5], report["folds_completed"])
        self.assertEqual(0, report["invalid_tree_count"])
        self.assertEqual(25, len(report["runs"]))
        self.assertTrue(all(run["metrics"] is not None for run in report["runs"]))


if __name__ == "__main__":
    unittest.main()
