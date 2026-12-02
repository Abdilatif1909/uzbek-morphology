# Tier 1 CV validation: tier1-v4-b6490ec03be4-seed42-repro121401

Policy SHA-256: `b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`.
Noto'g'ri daraxtlar: 0 (kutilgan 0).

| Baseline | Condition | Fold | Train | Valid | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| trivial_left_chain | condition_independent | 1 | 386 | 97 | 5.99% | 1.30% | 5.93% | 0.00% |
| trivial_right_chain | condition_independent | 1 | 386 | 97 | 51.05% | 16.98% | 52.21% | 9.21% |
| stat_form_only | form_only | 1 | 386 | 97 | 51.25% | 26.77% | 52.46% | 21.56% |
| stat_gold_upos | gold_upos | 1 | 386 | 97 | 52.65% | 28.47% | 53.72% | 23.20% |
| stat_gold_upos_feats | gold_upos_feats | 1 | 386 | 97 | 52.35% | 33.97% | 53.34% | 30.14% |
| trivial_left_chain | condition_independent | 2 | 386 | 97 | 6.16% | 2.02% | 5.21% | 0.00% |
| trivial_right_chain | condition_independent | 2 | 386 | 97 | 51.43% | 15.46% | 53.77% | 8.46% |
| stat_form_only | form_only | 2 | 386 | 97 | 51.15% | 28.70% | 53.42% | 25.14% |
| stat_gold_upos | gold_upos | 2 | 386 | 97 | 50.69% | 28.52% | 53.07% | 25.14% |
| stat_gold_upos_feats | gold_upos_feats | 2 | 386 | 97 | 48.30% | 32.29% | 50.06% | 29.90% |
| trivial_left_chain | condition_independent | 3 | 386 | 97 | 7.41% | 1.52% | 7.58% | 0.12% |
| trivial_right_chain | condition_independent | 3 | 386 | 97 | 49.48% | 16.33% | 51.02% | 9.03% |
| stat_form_only | form_only | 3 | 386 | 97 | 49.48% | 28.58% | 51.02% | 24.55% |
| stat_gold_upos | gold_upos | 3 | 386 | 97 | 48.81% | 26.31% | 50.54% | 22.02% |
| stat_gold_upos_feats | gold_upos_feats | 3 | 386 | 97 | 48.81% | 32.67% | 50.54% | 30.08% |
| trivial_left_chain | condition_independent | 4 | 387 | 96 | 6.02% | 1.09% | 6.29% | 0.00% |
| trivial_right_chain | condition_independent | 4 | 387 | 96 | 48.18% | 15.15% | 50.99% | 8.85% |
| stat_form_only | form_only | 4 | 387 | 96 | 48.45% | 26.55% | 51.34% | 23.40% |
| stat_gold_upos | gold_upos | 4 | 387 | 96 | 48.72% | 27.65% | 51.46% | 24.56% |
| stat_gold_upos_feats | gold_upos_feats | 4 | 387 | 96 | 47.99% | 32.39% | 50.52% | 30.62% |
| trivial_left_chain | condition_independent | 5 | 387 | 96 | 6.22% | 1.83% | 5.61% | 0.10% |
| trivial_right_chain | condition_independent | 5 | 387 | 96 | 51.04% | 14.94% | 53.43% | 8.21% |
| stat_form_only | form_only | 5 | 387 | 96 | 50.95% | 25.56% | 53.33% | 21.52% |
| stat_gold_upos | gold_upos | 5 | 387 | 96 | 50.12% | 27.05% | 52.81% | 23.91% |
| stat_gold_upos_feats | gold_upos_feats | 5 | 387 | 96 | 50.21% | 31.45% | 52.91% | 29.42% |

## Fold o'rtachasi va sample SD

| Baseline | Ko'rsatkich | O'rtacha | Sample SD |
|---|---|---:|---:|
| trivial_left_chain | official_punctuation_included_uas | 6.36% | 0.59% |
| trivial_left_chain | official_punctuation_included_las | 1.55% | 0.38% |
| trivial_left_chain | without_punct_uas | 6.12% | 0.91% |
| trivial_left_chain | without_punct_las | 0.04% | 0.06% |
| trivial_right_chain | official_punctuation_included_uas | 50.23% | 1.37% |
| trivial_right_chain | official_punctuation_included_las | 15.77% | 0.86% |
| trivial_right_chain | without_punct_uas | 52.28% | 1.30% |
| trivial_right_chain | without_punct_las | 8.75% | 0.41% |
| stat_form_only | official_punctuation_included_uas | 50.26% | 1.24% |
| stat_form_only | official_punctuation_included_las | 27.23% | 1.37% |
| stat_form_only | without_punct_uas | 52.31% | 1.10% |
| stat_form_only | without_punct_las | 23.23% | 1.67% |
| stat_gold_upos | official_punctuation_included_uas | 50.20% | 1.61% |
| stat_gold_upos | official_punctuation_included_las | 27.60% | 0.95% |
| stat_gold_upos | without_punct_uas | 52.32% | 1.29% |
| stat_gold_upos | without_punct_las | 23.77% | 1.22% |
| stat_gold_upos_feats | official_punctuation_included_uas | 49.53% | 1.79% |
| stat_gold_upos_feats | official_punctuation_included_las | 32.55% | 0.91% |
| stat_gold_upos_feats | without_punct_uas | 51.48% | 1.53% |
| stat_gold_upos_feats | without_punct_las | 30.03% | 0.43% |
