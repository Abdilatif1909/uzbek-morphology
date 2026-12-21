import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_stanza_cv_final as final


class TrainLogStartTest(unittest.TestCase):
    def _log(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return Path(handle.name)

    def test_fresh_log(self):
        path = self._log("checkpoint: True\nINFO: Finished STEP 20/50000, loss = 21.7\n"
                         "INFO: Finished STEP 40/50000, loss = 20.1\n")
        self.assertEqual(final.train_log_start(path), (False, 20))

    def test_resumed_log_is_detected(self):
        path = self._log("INFO: Continuing from checkpoint x.pt  Model was previously trained for 460 steps\n"
                         "INFO: Finished STEP 480/50000, loss = 17.0\n")
        self.assertEqual(final.train_log_start(path), (True, 480))


class SeedStatsTest(unittest.TestCase):
    def test_sample_sd(self):
        stats = final.seed_stats([0.1, 0.2, 0.3])
        self.assertAlmostEqual(stats["mean"], 0.2)
        self.assertAlmostEqual(stats["sd"], 0.1)
        self.assertEqual(stats["n"], 3)


if __name__ == "__main__":
    unittest.main()
