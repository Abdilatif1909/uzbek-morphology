import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from normalize_apostrophes import normalize


class NormalizeTests(unittest.TestCase):
    def test_examples(self):
        pairs = [
            ("bo'lsin", "boʻlsin"), ("ma'qul", "maʼqul"),
            ("feʻli", "feʼli"), ("taʻsirchan", "taʼsirchan"),
            ("oʼrganishga", "oʻrganishga"), ("qo‘mondanlik", "qoʻmondanlik"),
            ("ulug'", "ulugʻ"), ("O'zbekiston", "Oʻzbekiston"),
            ("so'rabdi'", "soʻrabdi'"), ("tazim`", "tazim`"),
        ]
        for source, expected in pairs:
            with self.subTest(source=source):
                result, _ = normalize(source)
                self.assertEqual(expected, result)
                self.assertEqual(result, normalize(result)[0])

    def test_flagged_edges(self):
        for source in ("so'rabdi'", "tazim`", "'abc", "x´"):
            with self.subTest(source=source):
                _, events = normalize(source)
                self.assertTrue(any(event["rule"] == "R2" for event in events))

    def test_non_latin_not_changed(self):
        result, events = normalize("а'б")
        self.assertEqual("а'б", result)
        self.assertEqual("R2", events[0]["rule"])


if __name__ == "__main__":
    unittest.main()
