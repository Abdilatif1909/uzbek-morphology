# UDPipe cv_v2 natijalari

- Tugagan fitlar: 240/240.
- Yakuniy failed fitlar: 0.
- Tanlash: PUNCT bilan pooled LAS; SD: besh fold uchun namunaviy SD (ddof=1).
- Yakuniy UzUDT va UT test fayllari ochilmadi.

| Sharoit | cfg | Pooled UAS/LAS | PUNCTsiz pooled UAS/LAS | Fold UAS mean +/- SD | Fold LAS mean +/- SD | PUNCTsiz UAS mean +/- SD | PUNCTsiz LAS mean +/- SD | cv_v1 cfg/LAS | LAS farqi (pp) | Mean LAS bo'yicha cfg |
|---|---|---|---|---|---|---|---|---|---:|---|
| form_only | cfg07 | 60.79/41.35 | 56.71/32.20 | 60.89 +/- 1.91 | 41.48 +/- 2.45 | 56.82 +/- 2.01 | 32.34 +/- 2.54 | cfg07/41.49 | -0.15 | cfg07 |
| gold_upos | cfg07 | 67.42/51.05 | 64.46/43.78 | 67.52 +/- 2.47 | 51.20 +/- 3.06 | 64.55 +/- 2.56 | 43.94 +/- 2.98 | cfg08/51.40 | -0.35 | cfg07 |
| gold_upos_feats | cfg08 | 68.63/54.91 | 65.99/48.65 | 68.67 +/- 1.38 | 54.95 +/- 0.85 | 66.03 +/- 1.73 | 48.70 +/- 0.90 | cfg12/56.32 | -1.41 | cfg08 |
| predicted_morphology | cfg11 | 65.20/48.79 | 62.19/41.46 | 65.30 +/- 2.91 | 48.90 +/- 2.55 | 62.28 +/- 3.43 | 41.56 +/- 2.45 | cfg04/50.15 | -1.36 | cfg11 |
