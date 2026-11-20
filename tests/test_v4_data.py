import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from v4_data import (
    FLAGGED_SENTENCE_IDS,
    SentenceRecord,
    V4DataLoader,
    normalize_model_form,
    uzudt_test_variants,
)


class V4DataTests(unittest.TestCase):
    def test_model_form_normalization_order(self):
        self.assertEqual("o\u02bbzbek", normalize_model_form("O'zbek"))
        self.assertEqual("ma\u02bcqul", normalize_model_form("ma'qul"))
        self.assertEqual("\u00e9", normalize_model_form("e\u0301"))

    def test_train_and_folds_match_manifest(self):
        loader = V4DataLoader()
        train = loader.load_train()
        self.assertEqual(len(train), 483)
        self.assertFalse(any(sentence.flagged for sentence in train))
        for number in range(1, 6):
            fold = loader.load_fold(number)
            self.assertEqual(len(fold.train) + len(fold.validation), 483)
            self.assertFalse(
                {sentence.sent_id for sentence in fold.train}
                & {sentence.sent_id for sentence in fold.validation}
            )

    def test_test_access_requires_deliberate_call(self):
        loader = V4DataLoader()
        with patch.object(loader, "_load_file", side_effect=AssertionError("read test")):
            with self.assertRaises(PermissionError):
                loader.load_uzudt_test()
            with self.assertRaises(PermissionError):
                loader.load_ut_test()

    def test_flagged_test_views(self):
        sent_ids = ["s110", "s131"] + [
            f"fixture-{index}" for index in range(195)
        ]
        sentences = tuple(
            SentenceRecord(sent_id=sent_id, dataset="uzudt", split="test",
                           tokens=(), flagged=sent_id in FLAGGED_SENTENCE_IDS)
            for sent_id in sent_ids
        )
        views = uzudt_test_variants(sentences)
        self.assertEqual(sentences, views["all"])
        self.assertEqual(195, len(views["without_flagged"]))
        self.assertFalse(any(sentence.flagged for sentence in views["without_flagged"]))


if __name__ == "__main__":
    unittest.main()
