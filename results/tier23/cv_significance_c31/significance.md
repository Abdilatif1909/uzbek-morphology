# Tier 2/3 CV: Stanza va UDPipe 1 juftlangan ahamiyatlilik testlari (C31)

- Birlik: V4 besh fold validation gaplari, juftlangan; PUNCT bilan tokenlar.
- Stanza: cfg03, har gap uchun seed 42-46 to'g'ri tokenlar yig'indisi. UDPipe 1: cv_v2 tanlangan
  cfg (form_only cfg07, gold_upos cfg07, gold_upos_feats cfg08), qiymat x5. Maxraj 5 x tokens,
  shuning uchun farq seed o'rtachasi shkalasida (foiz punkt).
- RQ2 interaksiyasi: d_i = (S_feats - S_upos) - (U_feats - U_upos).
- 95% CI: gap darajasida paired percentile bootstrap; p: ikki tomonlama paired randomization
  (+1 tuzatish). Har usul 10 000 takror, seed 42.
- Holm: 12 ta p (6 taqqoslash x LAS/UAS) bitta oila. PUNCTsiz farqlar faqat tavsifiy.
- Konfiguratsiyalar shu CV bo'yicha tanlangan; bu tanlovdan keyingi CV tahlili. Test to'plamlari ochilmadi.
- Gaplar: 483, tokenlar (bir takror): 5442.

| # | Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI (pp) | p | Holm p |
|---:|---|---|---:|---:|---:|---|---:|---:|
| 1 | Stanza: gold_upos - form_only | LAS | 53.65 | 43.54 | +10.11 | [+9.18, +11.07] | 9.999e-05 | 0.00119988 |
| 1 | Stanza: gold_upos - form_only | UAS | 70.83 | 65.92 | +4.90 | [+3.97, +5.85] | 9.999e-05 | 0.00119988 |
| 2 | Stanza: gold_upos_feats - gold_upos | LAS | 56.41 | 53.65 | +2.76 | [+2.02, +3.50] | 9.999e-05 | 0.00119988 |
| 2 | Stanza: gold_upos_feats - gold_upos | UAS | 71.81 | 70.83 | +0.98 | [+0.32, +1.64] | 0.00319968 | 0.0127987 |
| 3 | form_only: Stanza - UDPipe | LAS | 43.54 | 41.35 | +2.19 | [+0.82, +3.54] | 0.00239976 | 0.0119988 |
| 3 | form_only: Stanza - UDPipe | UAS | 65.92 | 60.79 | +5.14 | [+3.71, +6.52] | 9.999e-05 | 0.00119988 |
| 4 | gold_upos: Stanza - UDPipe | LAS | 53.65 | 51.05 | +2.60 | [+1.24, +3.99] | 0.00029997 | 0.00179982 |
| 4 | gold_upos: Stanza - UDPipe | UAS | 70.83 | 67.42 | +3.41 | [+2.13, +4.71] | 9.999e-05 | 0.00119988 |
| 5 | gold_upos_feats: Stanza - UDPipe | LAS | 56.41 | 54.91 | +1.50 | [+0.10, +2.91] | 0.0342966 | 0.10289 |
| 5 | gold_upos_feats: Stanza - UDPipe | UAS | 71.81 | 68.63 | +3.18 | [+1.88, +4.45] | 9.999e-05 | 0.00119988 |
| 6 | (Stanza feats-upos) - (UDPipe feats-upos) | LAS | - | - | -1.10 | [-2.65, +0.43] | 0.165883 | 0.331767 |
| 6 | (Stanza feats-upos) - (UDPipe feats-upos) | UAS | - | - | -0.23 | [-1.68, +1.23] | 0.755824 | 0.755824 |

## PUNCTsiz farqlar (tavsifiy, test qilinmagan)

| # | Taqqoslash | Metrika | Farq (pp) |
|---:|---|---|---:|
| 1 | Stanza: gold_upos - form_only | LAS without PUNCT | +12.01 |
| 1 | Stanza: gold_upos - form_only | UAS without PUNCT | +5.45 |
| 2 | Stanza: gold_upos_feats - gold_upos | LAS without PUNCT | +3.49 |
| 2 | Stanza: gold_upos_feats - gold_upos | UAS without PUNCT | +1.24 |
| 3 | form_only: Stanza - UDPipe | LAS without PUNCT | +2.82 |
| 3 | form_only: Stanza - UDPipe | UAS without PUNCT | +6.57 |
| 4 | gold_upos: Stanza - UDPipe | LAS without PUNCT | +3.25 |
| 4 | gold_upos: Stanza - UDPipe | UAS without PUNCT | +4.27 |
| 5 | gold_upos_feats: Stanza - UDPipe | LAS without PUNCT | +1.87 |
| 5 | gold_upos_feats: Stanza - UDPipe | UAS without PUNCT | +3.97 |
| 6 | (Stanza feats-upos) - (UDPipe feats-upos) | LAS without PUNCT | -1.38 |
| 6 | (Stanza feats-upos) - (UDPipe feats-upos) | UAS without PUNCT | -0.29 |
