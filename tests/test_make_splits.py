import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from conllu import parse_incr

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import make_splits


def record(sid, text):
    return {"id": sid, "text": text, "raw_text": text, "tokens": len(text.split()),
            "forms": tuple(make_splits.canonical(t) for t in text.split()), "block": ""}


class SplitTests(unittest.TestCase):
    def test_connected_duplicates_stay_together(self):
        records = [record(str(i), str(i)) for i in range(7)]
        matches = [
            {"left": "0", "right": "1"},
            {"left": "1", "right": "2"},
        ]
        with patch.object(make_splits, "grouping_pairs", return_value=matches):
            folds, groups = make_splits.make_folds(records, seed=42, count=3)
            again, _ = make_splits.make_folds(records, seed=42, count=3)
        self.assertEqual(groups, 5)
        self.assertEqual(folds, again)
        self.assertTrue(any({"0", "1", "2"} <= {r["id"] for r in f} for f in folds))
        self.assertEqual(sorted(r["id"] for f in folds for r in f), [str(i) for i in range(7)])

    def test_grouping_uses_containment_or_lower_jaccard_threshold(self):
        records = [
            record("a", "bir ikki uch tort"),
            record("b", "bir ikki uch tort besh olti yetti sakkiz toqqiz on"),
            record("c", "alpha bravo charlie delta"),
            record("d", "alpha bravo charlie echo"),
        ]
        matches = make_splits.grouping_pairs(records, records, same=True)
        by_pair = {(x["left"], x["right"]): x for x in matches}
        self.assertTrue(by_pair[("a", "b")]["containment"])
        self.assertLess(by_pair[("a", "b")]["jaccard"], 0.6)
        self.assertFalse(by_pair[("c", "d")]["containment"])
        self.assertGreaterEqual(by_pair[("c", "d")]["jaccard"], 0.6)
        self.assertLess(by_pair[("c", "d")]["jaccard"], 0.85)
        folds, count = make_splits.make_folds(records, count=2)
        self.assertEqual(count, 2)
        self.assertTrue(any({"a", "b"} <= {r["id"] for r in fold} for fold in folds))
        self.assertTrue(any({"c", "d"} <= {r["id"] for r in fold} for fold in folds))

    def test_normalization_and_near_overlap_are_reported(self):
        left = [record("a", "O'zbekistondagi uzoq jumla.")]
        right = [record("b", "Oʻzbekistondagi uzoq jumla.")]
        matches = make_splits.pairs(left, right)
        self.assertEqual(len(matches), 1)
        self.assertFalse(matches[0]["raw_exact"])
        self.assertEqual(matches[0]["jaccard"], 1.0)

    def test_invalid_folds_and_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            make_splits.make_folds([record("a", "a")], count=2)
        with self.assertRaises(ValueError):
            make_splits.make_folds([record("a", "a"), record("a", "b")], count=2)

    def test_raw_line_endings_do_not_change_sentence_records(self):
        content = "# sent_id = s1\n# text = salom\n1\tsalom\t_\t_\t_\t_\t0\troot\t_\t_\n\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            normalized = root / "normalized.conllu"
            lf = root / "lf.conllu"
            crlf = root / "crlf.conllu"
            normalized.write_bytes(content.encode("utf-8"))
            lf.write_bytes(content.encode("utf-8"))
            crlf.write_bytes(content.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(make_splits.read_records(lf, normalized),
                             make_splits.read_records(crlf, normalized))

    @unittest.skipUnless(
        all((make_splits.ROOT / "data" / "normalized" / "r2.19" / tb / name).exists()
            and (make_splits.ROOT / "data" / "raw" / tb / name).exists()
            for tb, name, _ in make_splits.SOURCES.values()),
        "Pinned local r2.19 treebanks are unavailable",
    )
    def test_release_outputs_and_determinism(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first"
            second = Path(directory) / "second"
            with contextlib.redirect_stdout(io.StringIO()):
                make_splits.run(first)
                make_splits.run(second)
            self.assertEqual(sorted(p.name for p in first.iterdir()),
                             sorted(p.name for p in second.iterdir()))
            for path in first.iterdir():
                self.assertEqual(path.read_bytes(), (second / path.name).read_bytes())
            manifest = json.loads((first / "manifest.json").read_text(encoding="utf-8"))
            files = manifest["files"]
            for name, metadata in files.items():
                path = first / name
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), metadata["sha256"])
                with path.open(encoding="utf-8") as handle:
                    sentences = list(parse_incr(handle))
                self.assertEqual(len(sentences), metadata["sentences"])
                self.assertEqual(sum(sum(isinstance(token["id"], int) for token in sentence)
                                     for sentence in sentences), metadata["tokens"])
                self.assertEqual([s.metadata["sent_id"] for s in sentences], metadata["sent_ids"])
            self.assertEqual([files[n]["sentences"] for n in
                              ("uzudt_train.conllu", "uzudt_test.conllu", "ut_test.conllu")],
                             [483, 197, 500])
            self.assertEqual(manifest["version"], "v4")
            self.assertEqual(manifest["excluded_from_primary_test"],
                             ["s117", "s129", "s130", "s132"])
            self.assertIn("s439", files["uzudt_train.conllu"]["sent_ids"])
            self.assertIn("s441", files["uzudt_train.conllu"]["sent_ids"])
            self.assertIn("s442", files["uzudt_train.conllu"]["sent_ids"])
            self.assertIn("s443", files["uzudt_train.conllu"]["sent_ids"])
            self.assertNotIn("s132", files["uzudt_test.conllu"]["sent_ids"])
            self.assertNotIn("s130", files["uzudt_test.conllu"]["sent_ids"])
            self.assertNotIn("s129", files["uzudt_test.conllu"]["sent_ids"])
            self.assertNotIn("s117", files["uzudt_test.conllu"]["sent_ids"])
            self.assertIn("s110", files["uzudt_test.conllu"]["sent_ids"])
            self.assertIn("s131", files["uzudt_test.conllu"]["sent_ids"])
            flags = manifest["review_flags"]
            self.assertEqual({(p["left"], p["right"]) for p in flags["test_vs_train"]},
                             {("s110", "s438")})
            self.assertEqual(flags["cross_fold_train"], [])
            validations = [files[f"fold{i}_valid.conllu"]["sent_ids"] for i in range(1, 6)]
            self.assertEqual(sorted(sid for fold in validations for sid in fold),
                             sorted(files["uzudt_train.conllu"]["sent_ids"]))
            self.assertTrue(all(f["cross_fold_matches"] == 0 for f in manifest["fold_summary"]))
            self.assertTrue(any({"s563", "s566"} <= set(fold) for fold in validations))
            self.assertEqual(manifest["fold_grouping_threshold"], 0.6)
            self.assertEqual(manifest["fold_grouping_containment_min_tokens"], 4)
            self.assertEqual(manifest["overlaps"]["train_vs_ut"], [])
            self.assertEqual(manifest["overlaps"]["test_vs_ut"], [])
            self.assertEqual(manifest["overlaps"]["train_vs_test"], [])


if __name__ == "__main__":
    unittest.main()
