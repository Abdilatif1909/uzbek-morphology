# C33 yakuniy test natijalari

- Rejim: `final_test`; manbalar: uzudt → `uzudt_test.conllu` (197 gap), ut → `ut_test.conllu` (500 gap)
- Model manifesti SHA-256: `1848d7e2c00f0e1075ef3f4ece22d88eba42dc34cb319fb667f9f5e6862dd6e5`
- Asosiy metrika: rasmiy CoNLL 2018 LAS (PUNCT bilan). Stanza: seed 42–46 o'rtachasi ± SD;
  juftlangan testlarda har gap uchun 5 seed yig'indisi, UDPipe ×5 (C31 dagidek).
- 95% CI: paired bootstrap; p: paired randomization; 10 000 takror, seed 42.

## uzudt_197: model natijalari

| Parser | Sharoit | LAS | UAS | LAS PUNCTsiz | UAS PUNCTsiz | invalid | root mismatch |
|---|---|---:|---:|---:|---:|---:|---:|
| stanza | form_only | 41.91 ± 0.44 | 64.42 ± 0.62 | 33.98 ± 0.45 | 62.21 ± 0.69 | 0 | 0 |
| stanza | gold_upos | 52.86 ± 0.77 | 71.01 ± 0.47 | 46.77 ± 0.74 | 69.54 ± 0.50 | 0 | 0 |
| stanza | gold_upos_feats | 55.11 ± 0.54 | 70.57 ± 0.92 | 49.76 ± 0.85 | 69.14 ± 1.33 | 0 | 0 |
| udpipe | form_only | 36.41 | 59.47 | 27.14 | 56.00 | 0 | 0 |
| udpipe | gold_upos | 46.92 | 65.34 | 39.85 | 62.95 | 0 | 0 |
| udpipe | gold_upos_feats | 50.00 | 66.81 | 44.24 | 65.32 | 0 | 0 |
| udpipe | predicted_morphology | 44.65 | 63.40 | 37.71 | 61.22 | 0 | 0 |

## uzudt_195: model natijalari

| Parser | Sharoit | LAS | UAS | LAS PUNCTsiz | UAS PUNCTsiz | invalid | root mismatch |
|---|---|---:|---:|---:|---:|---:|---:|
| stanza | form_only | 41.87 ± 0.44 | 64.36 ± 0.62 | 33.94 ± 0.45 | 62.16 ± 0.70 | 0 | 0 |
| stanza | gold_upos | 52.88 ± 0.78 | 70.99 ± 0.48 | 46.81 ± 0.75 | 69.53 ± 0.50 | 0 | 0 |
| stanza | gold_upos_feats | 55.13 ± 0.54 | 70.53 ± 0.91 | 49.81 ± 0.85 | 69.13 ± 1.33 | 0 | 0 |
| udpipe | form_only | 36.33 | 59.33 | 27.06 | 55.85 | 0 | 0 |
| udpipe | gold_upos | 47.00 | 65.24 | 39.96 | 62.84 | 0 | 0 |
| udpipe | gold_upos_feats | 50.05 | 66.71 | 44.32 | 65.23 | 0 | 0 |
| udpipe | predicted_morphology | 44.62 | 63.29 | 37.69 | 61.11 | 0 | 0 |

## ut_500: model natijalari

| Parser | Sharoit | LAS | UAS | LAS PUNCTsiz | UAS PUNCTsiz | invalid | root mismatch |
|---|---|---:|---:|---:|---:|---:|---:|
| stanza | form_only | 29.85 ± 0.41 | 52.44 ± 0.65 | 25.14 ± 0.53 | 51.36 ± 0.80 | 0 | 0 |
| stanza | gold_upos | 43.70 ± 0.41 | 61.50 ± 0.50 | 40.73 ± 0.43 | 61.54 ± 0.51 | 0 | 0 |
| stanza | gold_upos_feats | 44.75 ± 0.84 | 59.88 ± 0.44 | 42.25 ± 0.95 | 59.94 ± 0.50 | 0 | 0 |
| udpipe | form_only | 23.49 | 44.84 | 18.21 | 43.04 | 0 | 0 |
| udpipe | gold_upos | 38.65 | 56.21 | 35.33 | 55.86 | 0 | 0 |
| udpipe | gold_upos_feats | 35.04 | 51.06 | 31.30 | 50.04 | 0 | 0 |
| udpipe | predicted_morphology | 34.65 | 52.92 | 30.85 | 52.21 | 0 | 0 |

## ut_500_cased: model natijalari

| Parser | Sharoit | LAS | UAS | LAS PUNCTsiz | UAS PUNCTsiz | invalid | root mismatch |
|---|---|---:|---:|---:|---:|---:|---:|
| stanza | form_only | 29.79 ± 0.42 | 52.42 ± 0.58 | 25.08 ± 0.55 | 51.34 ± 0.69 | 0 | 0 |
| stanza | gold_upos | 43.75 ± 0.41 | 61.48 ± 0.42 | 40.79 ± 0.44 | 61.53 ± 0.43 | 0 | 0 |
| stanza | gold_upos_feats | 44.88 ± 0.89 | 59.98 ± 0.52 | 42.40 ± 1.01 | 60.06 ± 0.58 | 0 | 0 |
| udpipe | form_only | 23.49 | 44.84 | 18.21 | 43.04 | 0 | 0 |
| udpipe | gold_upos | 38.65 | 56.21 | 35.33 | 55.86 | 0 | 0 |
| udpipe | gold_upos_feats | 35.04 | 51.06 | 31.30 | 50.04 | 0 | 0 |
| udpipe | predicted_morphology | 34.03 | 52.56 | 30.12 | 51.79 | 0 | 0 |

## uzudt_197: juftlangan testlar (Holm, 12 p)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI | p | Holm p |
|---|---|---:|---:|---:|---|---:|---:|
| Stanza: gold_upos - form_only | LAS | 52.86 | 41.91 | +10.95 | [+9.26, +12.62] | 9.999e-05 | 0.00119988 |
| Stanza: gold_upos - form_only | UAS | 71.01 | 64.42 | +6.59 | [+4.96, +8.31] | 9.999e-05 | 0.00119988 |
| Stanza: gold_upos_feats - gold_upos | LAS | 55.11 | 52.86 | +2.25 | [+1.14, +3.33] | 0.00019998 | 0.00119988 |
| Stanza: gold_upos_feats - gold_upos | UAS | 70.57 | 71.01 | -0.45 | [-1.53, +0.62] | 0.430757 | 0.861514 |
| form_only: Stanza - UDPipe | LAS | 41.91 | 36.41 | +5.50 | [+3.43, +7.53] | 9.999e-05 | 0.00119988 |
| form_only: Stanza - UDPipe | UAS | 64.42 | 59.47 | +4.95 | [+2.88, +7.04] | 9.999e-05 | 0.00119988 |
| gold_upos: Stanza - UDPipe | LAS | 52.86 | 46.92 | +5.94 | [+4.07, +7.95] | 9.999e-05 | 0.00119988 |
| gold_upos: Stanza - UDPipe | UAS | 71.01 | 65.34 | +5.67 | [+3.74, +7.69] | 9.999e-05 | 0.00119988 |
| gold_upos_feats: Stanza - UDPipe | LAS | 55.11 | 50.00 | +5.11 | [+3.42, +6.81] | 9.999e-05 | 0.00119988 |
| gold_upos_feats: Stanza - UDPipe | UAS | 70.57 | 66.81 | +3.76 | [+1.82, +5.66] | 0.00059994 | 0.00239976 |
| (Stanza feats-upos) - (UDPipe feats-upos) | LAS | - | - | -0.82 | [-3.02, +1.28] | 0.453455 | 0.861514 |
| (Stanza feats-upos) - (UDPipe feats-upos) | UAS | - | - | -1.91 | [-4.20, +0.32] | 0.0986901 | 0.29607 |

## ut_500: juftlangan testlar (Holm, 12 p)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI | p | Holm p |
|---|---|---:|---:|---:|---|---:|---:|
| Stanza: gold_upos - form_only | LAS | 43.70 | 29.85 | +13.85 | [+12.86, +14.84] | 9.999e-05 | 0.00119988 |
| Stanza: gold_upos - form_only | UAS | 61.50 | 52.44 | +9.06 | [+8.10, +10.01] | 9.999e-05 | 0.00119988 |
| Stanza: gold_upos_feats - gold_upos | LAS | 44.75 | 43.70 | +1.05 | [+0.41, +1.70] | 0.00249975 | 0.00249975 |
| Stanza: gold_upos_feats - gold_upos | UAS | 59.88 | 61.50 | -1.62 | [-2.25, -0.98] | 9.999e-05 | 0.00119988 |
| form_only: Stanza - UDPipe | LAS | 29.85 | 23.49 | +6.36 | [+5.33, +7.40] | 9.999e-05 | 0.00119988 |
| form_only: Stanza - UDPipe | UAS | 52.44 | 44.84 | +7.60 | [+6.23, +8.99] | 9.999e-05 | 0.00119988 |
| gold_upos: Stanza - UDPipe | LAS | 43.70 | 38.65 | +5.05 | [+3.81, +6.27] | 9.999e-05 | 0.00119988 |
| gold_upos: Stanza - UDPipe | UAS | 61.50 | 56.21 | +5.29 | [+4.10, +6.50] | 9.999e-05 | 0.00119988 |
| gold_upos_feats: Stanza - UDPipe | LAS | 44.75 | 35.04 | +9.71 | [+8.54, +10.86] | 9.999e-05 | 0.00119988 |
| gold_upos_feats: Stanza - UDPipe | UAS | 59.88 | 51.06 | +8.81 | [+7.56, +10.06] | 9.999e-05 | 0.00119988 |
| (Stanza feats-upos) - (UDPipe feats-upos) | LAS | - | - | +4.66 | [+3.33, +6.01] | 9.999e-05 | 0.00119988 |
| (Stanza feats-upos) - (UDPipe feats-upos) | UAS | - | - | +3.52 | [+2.13, +4.90] | 9.999e-05 | 0.00119988 |

## uzudt_195: sensitivity (tavsifiy, Holm'dan tashqarida)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| Stanza: gold_upos - form_only | LAS | 52.88 | 41.87 | +11.01 | [+9.35, +12.72] |
| Stanza: gold_upos - form_only | UAS | 70.99 | 64.36 | +6.63 | [+4.96, +8.32] |
| Stanza: gold_upos_feats - gold_upos | LAS | 55.13 | 52.88 | +2.26 | [+1.17, +3.36] |
| Stanza: gold_upos_feats - gold_upos | UAS | 70.53 | 70.99 | -0.46 | [-1.52, +0.63] |
| form_only: Stanza - UDPipe | LAS | 41.87 | 36.33 | +5.53 | [+3.49, +7.58] |
| form_only: Stanza - UDPipe | UAS | 64.36 | 59.33 | +5.03 | [+2.99, +7.10] |
| gold_upos: Stanza - UDPipe | LAS | 52.88 | 47.00 | +5.88 | [+3.94, +7.83] |
| gold_upos: Stanza - UDPipe | UAS | 70.99 | 65.24 | +5.75 | [+3.80, +7.73] |
| gold_upos_feats: Stanza - UDPipe | LAS | 55.13 | 50.05 | +5.09 | [+3.46, +6.75] |
| gold_upos_feats: Stanza - UDPipe | UAS | 70.53 | 66.71 | +3.82 | [+1.97, +5.71] |
| (Stanza feats-upos) - (UDPipe feats-upos) | LAS | - | - | -0.79 | [-2.96, +1.33] |
| (Stanza feats-upos) - (UDPipe feats-upos) | UAS | - | - | -1.93 | [-4.20, +0.29] |

## uzudt_197: UDPipe predicted_morphology (tavsifiy)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| UDPipe: predicted_morphology - form_only | LAS | 44.65 | 36.41 | +8.24 | [+5.58, +10.72] |
| UDPipe: predicted_morphology - form_only | UAS | 63.40 | 59.47 | +3.93 | [+1.18, +6.60] |
| UDPipe: gold_upos_feats - predicted_morphology | LAS | 50.00 | 44.65 | +5.35 | [+3.13, +7.70] |
| UDPipe: gold_upos_feats - predicted_morphology | UAS | 66.81 | 63.40 | +3.41 | [+0.70, +6.23] |

## uzudt_195: UDPipe predicted_morphology (tavsifiy)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| UDPipe: predicted_morphology - form_only | LAS | 44.62 | 36.33 | +8.29 | [+5.72, +10.76] |
| UDPipe: predicted_morphology - form_only | UAS | 63.29 | 59.33 | +3.95 | [+1.21, +6.66] |
| UDPipe: gold_upos_feats - predicted_morphology | LAS | 50.05 | 44.62 | +5.43 | [+3.17, +7.76] |
| UDPipe: gold_upos_feats - predicted_morphology | UAS | 66.71 | 63.29 | +3.43 | [+0.73, +6.31] |

## ut_500: UDPipe predicted_morphology (tavsifiy)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| UDPipe: predicted_morphology - form_only | LAS | 34.65 | 23.49 | +11.16 | [+10.00, +12.35] |
| UDPipe: predicted_morphology - form_only | UAS | 52.92 | 44.84 | +8.08 | [+6.69, +9.44] |
| UDPipe: gold_upos_feats - predicted_morphology | LAS | 35.04 | 34.65 | +0.39 | [-0.91, +1.72] |
| UDPipe: gold_upos_feats - predicted_morphology | UAS | 51.06 | 52.92 | -1.85 | [-3.28, -0.41] |

## UT registr: lower − cased (tavsifiy)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| Stanza form_only: lower - cased | LAS | 29.85 | 29.79 | +0.06 | [-0.06, +0.18] |
| Stanza form_only: lower - cased | UAS | 52.44 | 52.42 | +0.02 | [-0.10, +0.13] |
| Stanza gold_upos: lower - cased | LAS | 43.70 | 43.75 | -0.05 | [-0.15, +0.05] |
| Stanza gold_upos: lower - cased | UAS | 61.50 | 61.48 | +0.02 | [-0.09, +0.13] |
| Stanza gold_upos_feats: lower - cased | LAS | 44.75 | 44.88 | -0.13 | [-0.21, -0.05] |
| Stanza gold_upos_feats: lower - cased | UAS | 59.88 | 59.98 | -0.11 | [-0.19, -0.03] |
| UDPipe form_only: lower - cased | LAS | 23.49 | 23.49 | +0.00 | [+0.00, +0.00] |
| UDPipe form_only: lower - cased | UAS | 44.84 | 44.84 | +0.00 | [+0.00, +0.00] |
| UDPipe gold_upos: lower - cased | LAS | 38.65 | 38.65 | +0.00 | [+0.00, +0.00] |
| UDPipe gold_upos: lower - cased | UAS | 56.21 | 56.21 | +0.00 | [+0.00, +0.00] |
| UDPipe gold_upos_feats: lower - cased | LAS | 35.04 | 35.04 | +0.00 | [+0.00, +0.00] |
| UDPipe gold_upos_feats: lower - cased | UAS | 51.06 | 51.06 | +0.00 | [+0.00, +0.00] |
| UDPipe predicted_morphology: lower - cased | LAS | 34.65 | 34.03 | +0.62 | [+0.20, +1.05] |
| UDPipe predicted_morphology: lower - cased | UAS | 52.92 | 52.56 | +0.35 | [-0.10, +0.81] |

## uzudt_197: Tier 1 bilan tavsifiy farq (p yo'q)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| form_only: Stanza - Tier 1 | LAS | 41.91 | 26.61 | +15.30 | [+12.52, +18.07] |
| form_only: UDPipe - Tier 1 | LAS | 36.41 | 26.61 | +9.80 | [+7.14, +12.45] |
| form_only: Stanza - Tier 1 | UAS | 64.42 | 51.56 | +12.86 | [+10.31, +15.42] |
| form_only: UDPipe - Tier 1 | UAS | 59.47 | 51.56 | +7.91 | [+5.03, +10.74] |
| gold_upos: Stanza - Tier 1 | LAS | 52.86 | 28.60 | +24.26 | [+21.80, +26.71] |
| gold_upos: UDPipe - Tier 1 | LAS | 46.92 | 28.60 | +18.32 | [+15.62, +20.96] |
| gold_upos: Stanza - Tier 1 | UAS | 71.01 | 49.72 | +21.30 | [+18.68, +23.84] |
| gold_upos: UDPipe - Tier 1 | UAS | 65.34 | 49.72 | +15.62 | [+12.63, +18.53] |
| gold_upos_feats: Stanza - Tier 1 | LAS | 55.11 | 34.04 | +21.07 | [+18.43, +23.63] |
| gold_upos_feats: UDPipe - Tier 1 | LAS | 50.00 | 34.04 | +15.96 | [+13.25, +18.61] |
| gold_upos_feats: Stanza - Tier 1 | UAS | 70.57 | 49.05 | +21.52 | [+18.91, +24.02] |
| gold_upos_feats: UDPipe - Tier 1 | UAS | 66.81 | 49.05 | +17.76 | [+15.00, +20.52] |

## uzudt_195: Tier 1 bilan tavsifiy farq (p yo'q)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| form_only: Stanza - Tier 1 | LAS | 41.87 | 26.57 | +15.30 | [+12.59, +18.05] |
| form_only: UDPipe - Tier 1 | LAS | 36.33 | 26.57 | +9.76 | [+7.15, +12.42] |
| form_only: Stanza - Tier 1 | UAS | 64.36 | 51.43 | +12.93 | [+10.42, +15.46] |
| form_only: UDPipe - Tier 1 | UAS | 59.33 | 51.43 | +7.90 | [+5.14, +10.71] |
| gold_upos: Stanza - Tier 1 | LAS | 52.88 | 28.57 | +24.30 | [+21.89, +26.72] |
| gold_upos: UDPipe - Tier 1 | LAS | 47.00 | 28.57 | +18.43 | [+15.74, +21.06] |
| gold_upos: Stanza - Tier 1 | UAS | 70.99 | 49.62 | +21.37 | [+18.78, +23.87] |
| gold_upos: UDPipe - Tier 1 | UAS | 65.24 | 49.62 | +15.62 | [+12.73, +18.50] |
| gold_upos_feats: Stanza - Tier 1 | LAS | 55.13 | 34.00 | +21.13 | [+18.53, +23.69] |
| gold_upos_feats: UDPipe - Tier 1 | LAS | 50.05 | 34.00 | +16.05 | [+13.34, +18.71] |
| gold_upos_feats: Stanza - Tier 1 | UAS | 70.53 | 48.90 | +21.63 | [+19.11, +24.11] |
| gold_upos_feats: UDPipe - Tier 1 | UAS | 66.71 | 48.90 | +17.81 | [+15.02, +20.49] |

## ut_500: Tier 1 bilan tavsifiy farq (p yo'q)

| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |
|---|---|---:|---:|---:|---|
| form_only: Stanza - Tier 1 | LAS | 29.85 | 17.67 | +12.18 | [+11.14, +13.21] |
| form_only: UDPipe - Tier 1 | LAS | 23.49 | 17.67 | +5.82 | [+4.74, +6.91] |
| form_only: Stanza - Tier 1 | UAS | 52.44 | 43.81 | +8.63 | [+7.45, +9.81] |
| form_only: UDPipe - Tier 1 | UAS | 44.84 | 43.81 | +1.03 | [-0.48, +2.54] |
| gold_upos: Stanza - Tier 1 | LAS | 43.70 | 23.05 | +20.65 | [+19.29, +22.00] |
| gold_upos: UDPipe - Tier 1 | LAS | 38.65 | 23.05 | +15.60 | [+14.17, +17.05] |
| gold_upos: Stanza - Tier 1 | UAS | 61.50 | 42.75 | +18.75 | [+17.34, +20.15] |
| gold_upos: UDPipe - Tier 1 | UAS | 56.21 | 42.75 | +13.46 | [+11.89, +15.02] |
| gold_upos_feats: Stanza - Tier 1 | LAS | 44.75 | 23.17 | +21.58 | [+20.27, +22.88] |
| gold_upos_feats: UDPipe - Tier 1 | LAS | 35.04 | 23.17 | +11.87 | [+10.51, +13.21] |
| gold_upos_feats: Stanza - Tier 1 | UAS | 59.88 | 42.24 | +17.63 | [+16.23, +19.05] |
| gold_upos_feats: UDPipe - Tier 1 | UAS | 51.06 | 42.24 | +8.82 | [+7.18, +10.46] |

