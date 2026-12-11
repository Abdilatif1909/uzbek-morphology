# UDPipe cv_v2: juftlangan CV tahlili

Tanlangan konfiguratsiyalar, besh validation fold va PUNCT bilan tokenlar.
Farq: keyingi sharoit minus oldingi sharoit, foiz punktda.
95% CI: gap darajasida paired percentile bootstrap; p: ikki tomonlama paired randomization.
Har bir usul: 10 000 takror, seed 42. Holm: sakkizta p qiymatning bitta oilasi.
Konfiguratsiyalar shu CV bo'yicha tanlangani sababli bu tanlovdan keyingi tadqiqiy tahlildir.

| Taqqoslash | Metrika | Farq (pp) | 95% CI (pp) | p | Holm p |
|---|---|---:|---|---:|---:|
| form_only -> gold_upos | UAS | +6.63 | [+4.95, +8.27] | 9.999e-05 | 0.00079992 |
| form_only -> gold_upos | LAS | +9.70 | [+8.28, +11.11] | 9.999e-05 | 0.00079992 |
| gold_upos -> gold_upos_feats | UAS | +1.21 | [+0.00, +2.46] | 0.0578942 | 0.0578942 |
| gold_upos -> gold_upos_feats | LAS | +3.86 | [+2.47, +5.24] | 9.999e-05 | 0.00079992 |
| form_only -> predicted_morphology | UAS | +4.41 | [+2.83, +5.96] | 9.999e-05 | 0.00079992 |
| form_only -> predicted_morphology | LAS | +7.44 | [+5.99, +8.89] | 9.999e-05 | 0.00079992 |
| predicted_morphology -> gold_upos_feats | UAS | +3.44 | [+2.00, +4.90] | 9.999e-05 | 0.00079992 |
| predicted_morphology -> gold_upos_feats | LAS | +6.12 | [+4.69, +7.62] | 9.999e-05 | 0.00079992 |

## Gold UPOS -> gold UPOS+FEATS: DEPREL LAS

Gold asosiy DEPREL yorlig'i; subtype chiqarilgan, PUNCT kiritilgan.
Eng katta musbat farqdan kamayish tartibida; kam sonli guruhlar ehtiyotkor talqin qilinadi.

| DEPREL | Token | Gold UPOS LAS | Gold UPOS+FEATS LAS | Farq (pp) |
|---|---:|---:|---:|---:|
| obl | 506 | 30.43 | 44.07 | +13.64 |
| acl | 102 | 36.27 | 48.04 | +11.76 |
| ccomp | 68 | 41.18 | 52.94 | +11.76 |
| nmod | 372 | 27.96 | 38.17 | +10.22 |
| advcl | 317 | 41.32 | 51.42 | +10.09 |
| xcomp | 111 | 43.24 | 51.35 | +8.11 |
| obj | 296 | 35.81 | 42.23 | +6.42 |
| compound | 287 | 32.40 | 37.63 | +5.23 |
| vocative | 20 | 20.00 | 25.00 | +5.00 |
| nsubj | 509 | 36.15 | 41.06 | +4.91 |
