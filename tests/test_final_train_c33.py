import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import final_train_c33 as final


class JobsTest(unittest.TestCase):
    def test_plan_is_19_models_without_test_paths(self):
        jobs = final.jobs()
        ids = [final.fit_id(*job) for job in jobs]
        self.assertEqual(len(ids), 19)
        self.assertEqual(len(set(ids)), 19)
        self.assertEqual(ids[:4], ["udpipe-form_only-cfg07", "udpipe-gold_upos-cfg07",
                                   "udpipe-gold_upos_feats-cfg08", "udpipe-predicted_morphology-cfg11"])
        stanza = [job for job in jobs if job[0] == "stanza"]
        self.assertEqual({job[3] for job in stanza}, {42, 43, 44, 45, 46})
        self.assertEqual({job[2] for job in stanza}, {3})
        self.assertNotIn("test", " ".join(ids))
        self.assertFalse(final.IDENTITY["test_access"])


if __name__ == "__main__":
    unittest.main()
