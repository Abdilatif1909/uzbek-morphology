# Tier 1 juftlangan post-hoc tahlil

Natijalar saqlangan bashoratlardan hisoblandi; test fayllari qayta ochilmadi. RQ2 va FEATS ablation faqat 5-fold validation'da bajarildi.

Bootstrap va randomization gap darajasida, 10 000 resample, seed 42. Bir Holm oilasiga 24 ta p-qiymat kiritildi. Farq `A - B`; asosiy ko'rsatkich tinish belgilarini o'z ichiga oladi.

| To'plam | A - B | Ko'rsatkich | Farq (pp) | 95% CI (pp) | p | Holm p | Gap |
|---|---|---|---:|---:|---:|---:|---:|
| CV validation | trivial_right_chain - stat_form_only | UAS | -0.02 | [-0.17, 0.15] | 1 | 1 | 483 |
| CV validation | trivial_right_chain - stat_form_only | LAS | -11.47 | [-12.38, -10.57] | 9.999e-05 | 0.00239976 | 483 |
| CV validation | stat_form_only - stat_gold_upos | UAS | 0.09 | [-0.64, 0.83] | 0.854115 | 1 | 483 |
| CV validation | stat_form_only - stat_gold_upos | LAS | -0.39 | [-1.48, 0.72] | 0.515548 | 1 | 483 |
| CV validation | stat_gold_upos - stat_gold_upos_feats | UAS | 0.66 | [-0.02, 1.27] | 0.0455954 | 0.638336 | 483 |
| CV validation | stat_gold_upos - stat_gold_upos_feats | LAS | -4.92 | [-5.74, -4.14] | 9.999e-05 | 0.00239976 | 483 |
| UzUDT test (197) | trivial_right_chain - stat_form_only | UAS | -0.57 | [-1.22, -0.05] | 0.0936906 | 0.843216 | 197 |
| UzUDT test (197) | trivial_right_chain - stat_form_only | LAS | -10.18 | [-11.58, -8.83] | 9.999e-05 | 0.00239976 | 197 |
| UzUDT test (197) | stat_form_only - stat_gold_upos | UAS | 1.85 | [-0.00, 3.74] | 0.0577942 | 0.751325 | 197 |
| UzUDT test (197) | stat_form_only - stat_gold_upos | LAS | -1.99 | [-4.08, 0.05] | 0.0672933 | 0.783522 | 197 |
| UzUDT test (197) | stat_gold_upos - stat_gold_upos_feats | UAS | 0.66 | [-0.14, 1.46] | 0.142486 | 0.854915 | 197 |
| UzUDT test (197) | stat_gold_upos - stat_gold_upos_feats | LAS | -5.45 | [-6.62, -4.30] | 9.999e-05 | 0.00239976 | 197 |
| UzUDT test (195) | trivial_right_chain - stat_form_only | UAS | -0.57 | [-1.21, -0.05] | 0.0977902 | 0.843216 | 195 |
| UzUDT test (195) | trivial_right_chain - stat_form_only | LAS | -10.24 | [-11.62, -8.87] | 9.999e-05 | 0.00239976 | 195 |
| UzUDT test (195) | stat_form_only - stat_gold_upos | UAS | 1.81 | [-0.05, 3.63] | 0.0674933 | 0.783522 | 195 |
| UzUDT test (195) | stat_form_only - stat_gold_upos | LAS | -2.00 | [-4.11, 0.05] | 0.0652935 | 0.783522 | 195 |
| UzUDT test (195) | stat_gold_upos - stat_gold_upos_feats | UAS | 0.71 | [-0.05, 1.51] | 0.106589 | 0.843216 | 195 |
| UzUDT test (195) | stat_gold_upos - stat_gold_upos_feats | LAS | -5.43 | [-6.61, -4.26] | 9.999e-05 | 0.00239976 | 195 |
| UT test (500) | trivial_right_chain - stat_form_only | UAS | -0.02 | [-0.05, 0.00] | 1 | 1 | 500 |
| UT test (500) | trivial_right_chain - stat_form_only | LAS | -5.73 | [-6.32, -5.16] | 9.999e-05 | 0.00239976 | 500 |
| UT test (500) | stat_form_only - stat_gold_upos | UAS | 1.06 | [0.44, 1.70] | 0.00139986 | 0.0223978 | 500 |
| UT test (500) | stat_form_only - stat_gold_upos | LAS | -5.38 | [-6.29, -4.46] | 9.999e-05 | 0.00239976 | 500 |
| UT test (500) | stat_gold_upos - stat_gold_upos_feats | UAS | 0.51 | [0.15, 0.88] | 0.00719928 | 0.107989 | 500 |
| UT test (500) | stat_gold_upos - stat_gold_upos_feats | LAS | -0.12 | [-0.69, 0.46] | 0.733827 | 1 | 500 |

## CV'da DEPREL bo'yicha LAS

DEPREL asosiy yorlig'i bo'yicha guruhlandi; subtype CoNLL 2018 rasmiy LAS ta'rifiga muvofiq hisobga olinmadi. Quyida gold UPOS+FEATS va FORM orasidagi LAS o'sishi eng katta 10 yorliq keltirilgan.

| DEPREL | Token | FORM LAS | Gold UPOS LAS | Gold UPOS+FEATS LAS | FEATS - FORM (pp) |
|---|---:|---:|---:|---:|---:|
| det | 124 | 54.84% | 37.90% | 76.61% | 21.77 |
| amod | 310 | 25.16% | 46.13% | 43.55% | 18.39 |
| xcomp | 111 | 12.61% | 0.00% | 29.73% | 17.12 |
| advcl | 317 | 21.14% | 37.85% | 37.85% | 16.72 |
| nsubj | 509 | 6.09% | 4.72% | 17.88% | 11.79 |
| advmod | 168 | 22.02% | 31.55% | 33.33% | 11.31 |
| obj | 296 | 12.16% | 0.00% | 22.30% | 10.14 |
| obl | 506 | 10.47% | 26.48% | 20.36% | 9.88 |
| acl | 102 | 16.67% | 0.00% | 24.51% | 7.84 |
| nummod | 94 | 65.96% | 76.60% | 71.28% | 5.32 |

## FEATS key ablation: CV

Har bir key fold-train va fold-validation'dan bir vaqtda chiqarilgan; natija LAS hissasi (`to'liq - olib tashlangan`) bo'yicha kamayish tartibida.

| Olib tashlangan key | Token | UAS | LAS | To'liq - ablation UAS (pp) | To'liq - ablation LAS (pp) |
|---|---:|---:|---:|---:|---:|
| Case | 5442 | 49.98% | 29.84% | -0.48 | 2.66 |
| VerbForm | 5442 | 49.50% | 31.84% | 0.00 | 0.66 |
| PronType | 5442 | 49.41% | 32.43% | 0.09 | 0.07 |
| Aspect | 5442 | 49.52% | 32.51% | -0.02 | 0.00 |
| Evident | 5442 | 49.50% | 32.51% | 0.00 | 0.00 |
| ExtPos | 5442 | 49.52% | 32.51% | -0.02 | 0.00 |
| Voice | 5442 | 49.41% | 32.51% | 0.09 | 0.00 |
| Mood | 5442 | 49.50% | 32.52% | 0.00 | -0.02 |
| NumType | 5442 | 49.50% | 32.52% | 0.00 | -0.02 |
| Number[psor] | 5442 | 49.47% | 32.52% | 0.04 | -0.02 |
| Tense | 5442 | 49.49% | 32.52% | 0.02 | -0.02 |
| Person[psor] | 5442 | 49.49% | 32.54% | 0.02 | -0.04 |
| Poss | 5442 | 49.50% | 32.54% | 0.00 | -0.04 |
| Reflex | 5442 | 49.52% | 32.54% | -0.02 | -0.04 |
| Polarity | 5442 | 49.41% | 32.56% | 0.09 | -0.06 |
| Person | 5442 | 49.63% | 32.78% | -0.13 | -0.28 |
| Number | 5442 | 49.76% | 32.98% | -0.26 | -0.48 |
