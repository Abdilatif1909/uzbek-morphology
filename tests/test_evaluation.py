import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evaluation import (
    OFFICIAL_EVALUATOR_PATH,
    SentenceCounts,
    evaluate_files,
    paired_bootstrap_ci,
    paired_randomization_test,
    write_report,
)


GOLD = (
    "# sent_id = sample-1\n"
    "# text = Men keldim .\n"
    "1\tMen\tmen\tPRON\t_\t_\t2\tnsubj\t_\t_\n"
    "2\tkeldim\tkelmoq\tVERB\t_\t_\t0\troot\t_\t_\n"
    "3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n\n"
)

SYSTEM = (
    "# sent_id = sample-1\n"
    "# text = Men keldim .\n"
    "1\tMen\tmen\tPRON\t_\t_\t2\tobj\t_\t_\n"
    "2\tkeldim\tkelmoq\tVERB\t_\t_\t0\troot\t_\t_\n"
    "3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n\n"
)


class EvaluationTests(unittest.TestCase):
    def _evaluate_sample(self, directory):
        gold_path = Path(directory) / "gold.conllu"
        system_path = Path(directory) / "system.conllu"
        gold_path.write_text(GOLD, encoding="utf-8")
        system_path.write_text(SYSTEM, encoding="utf-8")
        return (
            gold_path,
            system_path,
            evaluate_files(gold_path, system_path, run_id="unit-sample"),
        )

    def test_known_scores_breakdowns_and_official_cli_match(self):
        with tempfile.TemporaryDirectory() as directory:
            gold_path, system_path, report = self._evaluate_sample(directory)
            primary = report["primary_official_punct_included"]
            secondary = report["secondary_without_punct"]
            self.assertEqual(primary["UAS"]["f1"], 1.0)
            self.assertAlmostEqual(primary["LAS"]["f1"], 2 / 3)
            self.assertEqual(secondary["UAS"]["score"], 1.0)
            self.assertEqual(secondary["LAS"]["score"], 0.5)
            self.assertEqual(report["corpus"]["punct_tokens"], 1)
            self.assertEqual(
                report["breakdowns"]["deprel_base"]["all_tokens"]["nsubj"]["las"]["score"],
                0.0,
            )
            self.assertEqual(
                report["breakdowns"]["sentence_length_tokens"]
                ["all_tokens"]["1-5"]["tokens"],
                3,
            )

            completed = subprocess.run(
                [sys.executable, str(OFFICIAL_EVALUATOR_PATH), "--verbose",
                 str(gold_path), str(system_path)],
                check=True, capture_output=True, text=True, encoding="utf-8",
            )
            official_scores = {}
            for line in completed.stdout.splitlines():
                fields = [field.strip() for field in line.split("|")]
                if fields and fields[0] in ("UAS", "LAS"):
                    official_scores[fields[0]] = fields[3]
            self.assertEqual(f"{100 * primary['UAS']['f1']:.2f}", official_scores["UAS"])
            self.assertEqual(f"{100 * primary['LAS']['f1']:.2f}", official_scores["LAS"])
            json_path, markdown_path = write_report(
                report, Path(directory) / "reports", "unit-sample")
            saved = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["run_id"], "unit-sample")
            self.assertIn("PUNCTsiz", markdown_path.read_text(encoding="utf-8"))
            with self.assertRaises(FileExistsError):
                write_report(report, Path(directory) / "reports", "unit-sample")

    def test_gold_tokenization_mismatch_is_rejected(self):
        changed = SYSTEM.replace("Men\tmen", "Me\tme")
        with tempfile.TemporaryDirectory() as directory:
            gold_path = Path(directory) / "gold.conllu"
            system_path = Path(directory) / "system.conllu"
            gold_path.write_text(GOLD, encoding="utf-8")
            system_path.write_text(changed, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "FORM mismatch"):
                evaluate_files(gold_path, system_path)

    def test_paired_statistics_are_seeded_and_gap_level(self):
        scores_a = [
            SentenceCounts("s1", 2, 2, 2, 1, 1, 1),
            SentenceCounts("s2", 1, 1, 1, 1, 1, 1),
        ]
        scores_b = [
            SentenceCounts("s1", 2, 0, 0, 1, 0, 0),
            SentenceCounts("s2", 1, 0, 0, 1, 0, 0),
        ]
        interval = paired_bootstrap_ci(
            scores_a, scores_b, metric="uas", n_resamples=100, seed=42)
        self.assertEqual(interval["system_a_minus_b"], 1.0)
        self.assertEqual(interval["ci_low"], 1.0)
        self.assertEqual(interval["ci_high"], 1.0)
        self.assertEqual(interval, paired_bootstrap_ci(
            scores_a, scores_b, metric="uas", n_resamples=100, seed=42))

        test = paired_randomization_test(
            scores_a, scores_b, metric="uas", n_resamples=100, seed=42)
        self.assertEqual(test, paired_randomization_test(
            scores_a, scores_b, metric="uas", n_resamples=100, seed=42))
        self.assertGreaterEqual(test["p_value_two_sided"], 0)
        self.assertLessEqual(test["p_value_two_sided"], 1)


if __name__ == "__main__":
    unittest.main()
