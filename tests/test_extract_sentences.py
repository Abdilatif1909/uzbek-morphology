import sys
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_sentences import TOKEN, canonical, extract, leakage, ngrams, randomized_documents, split_sentences, writing_system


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

    def test_document_limit_and_output_isolation(self):
        config = {"shard_name": "sample.parquet", "shard_sha256": "hash",
                  "revision": "revision", "ngram_size": 3, "batch_size": 2,
                  "abbreviations": [], "min_tokens": 1, "max_tokens": 80,
                  "max_noise_fraction": 0.1, "jaccard_threshold": 0.85,
                  "sample_limit": 3, "max_sentences_per_document": 2, "document_batch_size": 2, "seed": 0}
        docs = [
            {"id": "a", "text": "Birinchi gap. Ikkinchi gap. Uchinchi gap. салом дунё.",
             "source": "Wikipedia", "format_origin": "Digital", "domain": None, "register": None},
            {"id": "b", "text": "Toʻrtinchi gap.", "source": "Wikipedia",
             "format_origin": "Digital", "domain": None, "register": None},
        ]

        class Batch:
            def to_pylist(self):
                return docs

        class Parquet:
            num_row_groups = 1
            schema_arrow = type("Schema", (), {"names": list(docs[0])})()

            def iter_batches(self, **kwargs):
                return [Batch()]

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "v2"
            with patch("extract_sentences.digest", return_value="hash"), \
                 patch("extract_sentences.load_gold", return_value=([], {})), \
                 patch("extract_sentences.pq.ParquetFile", return_value=Parquet()):
                extract(Path("sample.parquet"), config, out)
                records = [json.loads(line) for line in
                           (out / "sentences_sample.jsonl").read_text(encoding="utf-8").splitlines()]
                report = json.loads((out / "extraction_report.json").read_text(encoding="utf-8"))
                self.assertEqual({"a": 2, "b": 1},
                                 {doc: sum(r["doc_id"] == doc for r in records) for doc in ("a", "b")})
                self.assertTrue(all(record["document_sentence_count"] in (1, 4) for record in records))
                self.assertEqual(1, report["counts"]["rejected_document_limit"])
                self.assertEqual({"1": 1, "2": 1}, report["accepted_sentences_per_document_distribution"])
                self.assertEqual(1, report["counts"]["separated_cyrillic"])
                with self.assertRaises(FileExistsError):
                    extract(Path("sample.parquet"), config, out)
                second = Path(directory) / "repeat"
                extract(Path("sample.parquet"), config, second)
                self.assertEqual((out / "sentences_sample.jsonl").read_bytes(),
                                 (second / "sentences_sample.jsonl").read_bytes())

    def test_seeded_document_permutation_covers_eligible_rows(self):
        docs = [{"id": str(i), "source": "Wikipedia", "format_origin": "Digital",
                 "text": "Test.", "domain": None, "register": None} for i in range(12)]
        docs.append({"id": "other", "source": "Other", "format_origin": "Digital",
                     "text": "Test.", "domain": None, "register": None})

        class Batch:
            def to_pylist(self):
                return docs

        class Parquet:
            num_row_groups = 1

            def iter_batches(self, **kwargs):
                return [Batch()]

        def order(seed):
            items = list(randomized_documents(Parquet(), {
                "seed": seed, "batch_size": 32, "document_batch_size": 4}))
            self.assertEqual((12, None), items[0])
            return [doc["id"] for _, doc in items[1:]]

        first = order(42)
        self.assertEqual(first, order(42))
        self.assertNotEqual(first, order(43))
        self.assertEqual(set(str(i) for i in range(12)), set(first))

    def test_invalid_document_limit(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                extract(Path("sample.parquet"), {"max_sentences_per_document": value}, Path("unused"))


if __name__ == "__main__":
    unittest.main()
