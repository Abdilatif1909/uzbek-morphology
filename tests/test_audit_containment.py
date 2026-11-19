import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from audit_containment import candidate_blocks, containment


class ContainmentTests(unittest.TestCase):
    def test_whole_sentence_and_minimum(self):
        short = ("bir", "ikki", "uch", "tort")
        long = ("oldin", *short, "keyin", *short)
        self.assertEqual(containment(short, long),
                         [{"direction": "left_in_right", "positions_1_based": [2, 7]}])
        self.assertEqual(containment(short[:3], long), [])
        self.assertEqual(containment(("x", *short, "y"), ("z", *short, "w")), [])
        self.assertEqual(len(containment(short, short)), 2)

    def test_blocks_allow_one_skipped_id_but_not_two(self):
        matches = [
            {"left": "s129", "right": "s441", "left_number": 129, "right_number": 441},
            {"left": "s130", "right": "s442", "left_number": 130, "right_number": 442},
            {"left": "s132", "right": "s443", "left_number": 132, "right_number": 443},
            {"left": "s135", "right": "s444", "left_number": 135, "right_number": 444},
        ]
        strict = candidate_blocks(matches, False)
        gapped = candidate_blocks(matches, True)
        self.assertEqual([x["pair_count"] for x in strict], [2])
        self.assertEqual([x["pair_count"] for x in gapped], [3])

    def test_reverse_blocks(self):
        matches = [
            {"left": "s1", "right": "s9", "left_number": 1, "right_number": 9},
            {"left": "s2", "right": "s8", "left_number": 2, "right_number": 8},
        ]
        self.assertEqual(candidate_blocks(matches, False), [])
        self.assertEqual(candidate_blocks(matches, False, reverse=True)[0]["pair_count"], 2)


if __name__ == "__main__":
    unittest.main()
