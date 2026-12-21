import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_cv_significance as sig
from evaluation import SentenceCounts, paired_bootstrap_ci, paired_randomization_test

SEEDS = 5


def rows(counts, tokens):
    return [SentenceCounts(sent_id=f"s{i}", tokens=t, uas_correct=u, las_correct=l,
                           nonpunct_tokens=t, nonpunct_uas_correct=u, nonpunct_las_correct=l)
            for i, ((u, l), t) in enumerate(zip(counts, tokens))]


class InteractionTest(unittest.TestCase):
    def setUp(self):
        rng = random.Random(7)
        self.tokens = [rng.randint(3, 20) for _ in range(40)]
        stanza_tokens = [SEEDS * t for t in self.tokens]

        def stanza():
            # 5 seed yig'indisi: har gapda 0..5*t to'g'ri token
            out = []
            for t in stanza_tokens:
                las = rng.randint(0, t)
                out.append((rng.randint(las, t), las))
            return rows(out, stanza_tokens)

        def udpipe():
            out = []
            for t in self.tokens:
                las = rng.randint(0, t)
                out.append((rng.randint(las, t), las))
            return sig.scale(rows(out, self.tokens), SEEDS)

        self.s_feats, self.s_upos = stanza(), stanza()
        self.u_feats, self.u_upos = udpipe(), udpipe()

    def test_sentence_difference_equals_interaction(self):
        a, b = sig.interaction_pair(self.s_feats, self.s_upos, self.u_feats, self.u_upos)
        for i, (x, y) in enumerate(zip(a, b)):
            for metric in ("las_correct", "uas_correct"):
                expected = ((getattr(self.s_feats[i], metric) - getattr(self.s_upos[i], metric))
                            - (getattr(self.u_feats[i], metric) - getattr(self.u_upos[i], metric)))
                self.assertEqual(getattr(x, metric) - getattr(y, metric), expected)
            self.assertEqual(x.tokens, SEEDS * self.tokens[i])
            self.assertEqual(x.tokens, y.tokens)

    def test_point_estimate_is_difference_of_seed_mean_gains(self):
        a, b = sig.interaction_pair(self.s_feats, self.s_upos, self.u_feats, self.u_upos)
        result = paired_randomization_test(a, b, metric="las", n_resamples=200, seed=42)
        stanza_gain = sig.rate(self.s_feats, "las", "all") - sig.rate(self.s_upos, "las", "all")
        udpipe_gain = sig.rate(self.u_feats, "las", "all") - sig.rate(self.u_upos, "las", "all")
        self.assertAlmostEqual(result["system_a_minus_b"], stanza_gain - udpipe_gain, places=12)

    def test_same_test_as_direct_sentence_differences(self):
        """a - b = d_i bo'lgani uchun p va CI d_i dan to'g'ridan-to'g'ri tuzilgan juftlik bilan teng."""
        a, b = sig.interaction_pair(self.s_feats, self.s_upos, self.u_feats, self.u_upos)
        offset = 1000
        direct_a, direct_b = [], []
        for x, y in zip(a, b):
            d = x.las_correct - y.las_correct
            direct_a.append(SentenceCounts(x.sent_id, x.tokens, 0, offset + d, x.tokens, 0, 0))
            direct_b.append(SentenceCounts(x.sent_id, x.tokens, 0, offset, x.tokens, 0, 0))
        for function in (paired_randomization_test, paired_bootstrap_ci):
            self.assertEqual(function(a, b, metric="las", n_resamples=300, seed=42),
                             function(direct_a, direct_b, metric="las", n_resamples=300, seed=42))

    def test_mismatched_sentences_rejected(self):
        shuffled = list(reversed(self.u_upos))
        with self.assertRaises(ValueError):
            sig.interaction_pair(self.s_feats, self.s_upos, self.u_feats, shuffled)


class ScaleAndSumTest(unittest.TestCase):
    def test_scale_multiplies_every_count(self):
        row = rows([(3, 2)], [4])[0]
        scaled = sig.scale([row], 5)[0]
        self.assertEqual((scaled.tokens, scaled.uas_correct, scaled.las_correct,
                          scaled.nonpunct_tokens), (20, 15, 10, 20))
        self.assertEqual(sig.rate([scaled], "las", "all"), sig.rate([row], "las", "all"))

    def test_sum_seeds_and_order_check(self):
        seed_a, seed_b = rows([(3, 2), (1, 1)], [4, 2]), rows([(4, 3), (2, 0)], [4, 2])
        summed = sig.sum_seeds([seed_a, seed_b])
        self.assertEqual([(r.tokens, r.las_correct, r.uas_correct) for r in summed], [(8, 5, 7), (4, 1, 3)])
        with self.assertRaises(ValueError):
            sig.sum_seeds([seed_a, list(reversed(seed_b))])


if __name__ == "__main__":
    unittest.main()
