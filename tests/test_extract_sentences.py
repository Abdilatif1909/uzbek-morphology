import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_sentences import TOKEN, canonical, leakage, ngrams, split_sentences, writing_system


class ExtractionTests(unittest.TestCase):
    def test_segmentation_abbreviation(self):
        self.assertEqual(["Dr. Ali keldi.", "U ketdi!"],
                         split_sentences("Dr. Ali keldi. U ketdi!", ["dr."]))

    def test_tokenization_and_script(self):
        self.assertEqual(["oʻgʻil", "maʼqul", "."], TOKEN.findall("oʻgʻil maʼqul."))
        self.assertEqual("mixed", writing_system("Salom мир"))
        self.assertEqual("cyrillic", writing_system("салом"))

    def test_leakage(self):
        text = "bu maʼqul gap."
        grams = ngrams(canonical(text), 3)
        entry = {"raw": "bu ma'qul gap.", "norm": text, "grams": grams,
                 "treebank": "t", "file": "f", "sent_id": "1"}
        index = {g: {0} for g in grams}
        matches = leakage("bu ma'qul gap.", text, [entry], index,
                          {"ngram_size": 3, "jaccard_threshold": 0.85})
        self.assertTrue(matches[0]["exact"])
        self.assertTrue(matches[0]["normalized_equal"])
        self.assertEqual(1.0, matches[0]["jaccard"])


if __name__ == "__main__":
    unittest.main()
