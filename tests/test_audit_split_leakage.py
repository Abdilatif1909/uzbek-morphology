import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from audit_split_leakage import compare, difference_type


class LeakageAuditTests(unittest.TestCase):
    def test_difference_types(self):
        self.assertEqual(difference_type("- ular yuribdi .", "ular yuribdi ."), "punctuation_only")
        self.assertEqual(difference_type("biz yuramiz", "ular biz yuramiz debdi"),
                         "text_added_or_removed")
        self.assertEqual(difference_type("xalq", "xalqi"), "word_or_other_text_difference")

    def test_all_qualifying_pairs_and_tie_break(self):
        left = [{"id": "test", "text": "bir xil gap"}]
        right = [{"id": "s2", "text": "bir xil gap"}, {"id": "s1", "text": "bir xil gap"}]
        nearest, pairs = compare(left, right, 0.6)
        self.assertEqual(nearest[0]["right"], "s1")
        self.assertEqual(len(pairs), 2)


if __name__ == "__main__":
    unittest.main()
