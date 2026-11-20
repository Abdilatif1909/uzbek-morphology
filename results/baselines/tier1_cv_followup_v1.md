# Tier 1 CV follow-up

Barcha hisoblar faqat UzUDT 5-fold validation'da bajarildi. Yangi final test baholashi yo'q.

## DEPREL bo'yicha LAS hissasi

Oldingi jadval `gold_upos_feats - form_only` edi: u POS va FEATS umumiy farqini ko'rsatgan, morphology hissasini alohida ajratmagan.

### FORM -> gold UPOS (POS hissasi)

| DEPREL | Gap | Token | Pastki sharoit LAS | Yuqori sharoit LAS | Farq (pp) |
|---|---:|---:|---:|---:|---:|
| amod | 206 | 310 | 25.16% | 46.13% | 20.97 |
| advcl | 213 | 317 | 21.14% | 37.85% | 16.72 |
| obl | 310 | 506 | 10.47% | 26.48% | 16.01 |
| nummod | 77 | 94 | 65.96% | 76.60% | 10.64 |
| advmod | 139 | 168 | 22.02% | 31.55% | 9.52 |
| case | 65 | 69 | 0.00% | 7.25% | 7.25 |
| cc | 74 | 80 | 22.50% | 27.50% | 5.00 |
| discourse | 35 | 42 | 0.00% | 4.76% | 4.76 |
| root | 483 | 483 | 77.85% | 81.57% | 3.73 |
| mark | 26 | 27 | 0.00% | 3.70% | 3.70 |

### gold UPOS -> gold UPOS+FEATS (morfologiya hissasi)

| DEPREL | Gap | Token | Pastki sharoit LAS | Yuqori sharoit LAS | Farq (pp) |
|---|---:|---:|---:|---:|---:|
| det | 105 | 124 | 37.90% | 76.61% | 38.71 |
| xcomp | 104 | 111 | 0.00% | 29.73% | 29.73 |
| acl | 89 | 102 | 0.00% | 24.51% | 24.51 |
| obj | 226 | 296 | 0.00% | 22.30% | 22.30 |
| nmod | 235 | 372 | 1.88% | 15.86% | 13.98 |
| nsubj | 414 | 509 | 4.72% | 17.88% | 13.16 |
| ccomp | 61 | 68 | 0.00% | 11.76% | 11.76 |
| compound | 202 | 287 | 0.00% | 5.92% | 5.92 |
| advmod | 139 | 168 | 31.55% | 33.33% | 1.79 |
| advcl | 213 | 317 | 37.85% | 37.85% | 0.00 |

## Exploratory: FEATS faktorlangan kirish

Oldindan muzlatilmagan va baseline emas. Faqat gold UPOS bilan birga tanlangan FEATS kalitlari berildi; full FEATS satri bilan CV pooled UAS/LAS taqqoslandi.

| Sharoit | Gap | Token | UAS | LAS | UAS - full (pp) | LAS - full (pp) |
|---|---:|---:|---:|---:|---:|---:|
| gold_upos_feats (to'liq FEATS) | 483 | 5442 | 49.50% | 32.51% | 0.00 | 0.00 |
| gold UPOS + Case | 483 | 5442 | 49.83% | 31.42% | 0.33 | -1.08 |
| gold UPOS + Case + VerbForm | 483 | 5442 | 49.71% | 32.47% | 0.20 | -0.04 |

Full condition to'liq FEATS satri kalitidan foydalanadi. Qisman sharoitlar faqat ko'rsatilgan key'larni saqlaydi.
