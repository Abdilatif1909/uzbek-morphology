"""Lightweight end-to-end checks for normalization, grouping and metrics."""
import io
import json
import sys
import unittest
from pathlib import Path

from conllu import parse_incr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import analyze_case_domain
import make_splits
from normalize_apostrophes import normalize


class SmokeTest(unittest.TestCase):
    def test_small_chain(self):
        raw_text = "O'zbekcha - qisqa gap."
        normalized, events = normalize(raw_text)
        self.assertEqual(normalized, "Oʻzbekcha - qisqa gap.")
        self.assertTrue(events)
        block = (
            "# sent_id = tiny-1\n"
            f"# text = {normalized}\n"
            "1\tOʻzbekcha\t_\t_\t_\t_\t0\troot\t_\t_\n"
            "2\t-\t_\t_\tPUNCT\t_\t1\tpunct\t_\t_\n"
            "3\tqisqa\t_\t_\t_\t_\t1\tamod\t_\t_\n"
            "4\tgap\t_\t_\t_\t_\t1\tobj\t_\t_\n"
            "5\t.\t_\t_\tPUNCT\t_\t1\tpunct\t_\t_\n\n"
        )
        sentence = list(parse_incr(io.StringIO(block)))[0]
        self.assertEqual(sentence.metadata["text"], normalized)
        tokens = analyze_case_domain.text_tokens(sentence.metadata["text"])
        self.assertEqual(tokens, ["Oʻzbekcha", "-", "qisqa", "gap", "."])
        record = {
            "id": "tiny-1",
            "text": normalized,
            "raw_text": raw_text,
            "tokens": 5,
            "forms": tuple(token["form"] for token in sentence),
            "block": block,
        }
        other = {**record, "id": "tiny-2", "text": "Boshqa gap.",
                 "raw_text": "Boshqa gap.", "forms": ("boshqa", "gap", ".")}
        folds, groups = make_splits.make_folds([record, other], seed=42, count=2)
        self.assertEqual(groups, 2)
        self.assertEqual(sorted(sid["id"] for fold in folds for sid in fold),
                         ["tiny-1", "tiny-2"])

    def test_v4_decisions_are_present(self):
        manifest = json.loads(
            (ROOT / "data" / "splits" / "v4" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["files"]["uzudt_train.conllu"]["sentences"], 483)
        self.assertEqual(manifest["files"]["uzudt_test.conllu"]["sentences"], 197)
        self.assertIn("s110", manifest["files"]["uzudt_test.conllu"]["sent_ids"])
        self.assertIn("s131", manifest["files"]["uzudt_test.conllu"]["sent_ids"])

    def test_documents_use_latin_script(self):
        forbidden_ranges = tuple(range(0x0400, 0x0500)) + tuple(range(0x1800, 0x18B0))
        paths = list((ROOT / "docs").glob("*.md"))
        paths.extend([ROOT / "README_RUN.md", ROOT / ".github" / "copilot-instructions.md"])
        for path in paths:
            if not path.exists():
                continue
            offenders = sorted({
                f"U+{ord(char):04X}" for char in path.read_text(encoding="utf-8")
                if ord(char) in forbidden_ranges
            })
            self.assertEqual(offenders, [], f"{path}: {offenders}")


if __name__ == "__main__":
    unittest.main()
