# C32 qo'shimchasi: yorliq chalkashlik matritsalari (CV)

- V4 besh fold validation, mavjud bashoratlar; yangi o'qitish yo'q. Test to'plamlari ochilmadi.
- Qator: gold asosiy yorliq; ustun: bashorat asosiy yorlig'i (subtype'siz). Head hisobga olinmaydi.
- `boshqa`: ko'rsatilgan yorliqlardan boshqa har qanday bashorat yorlig'i.
- Stanza cfg03: seed 42-46 yig'indisi; UDPipe 1 cv_v2 (form_only cfg07, gold_upos cfg07,
  gold_upos_feats cfg08) x5. Sanoqlar 5 run shkalasida; qavs ichida qator foizi.

## obl_obj_nsubj: Stanza, form_only

| Gold \ bashorat | obl | obj | nsubj | boshqa | Jami |
|---|---:|---:|---:|---:|---:|
| obl | 1144 (45.2%) | 128 (5.1%) | 261 (10.3%) | 997 (39.4%) | 2530 |
| obj | 181 (12.2%) | 700 (47.3%) | 85 (5.7%) | 514 (34.7%) | 1480 |
| nsubj | 297 (11.7%) | 121 (4.8%) | 1104 (43.4%) | 1023 (40.2%) | 2545 |

## obl_obj_nsubj: Stanza, gold_upos

| Gold \ bashorat | obl | obj | nsubj | boshqa | Jami |
|---|---:|---:|---:|---:|---:|
| obl | 1489 (58.9%) | 123 (4.9%) | 240 (9.5%) | 678 (26.8%) | 2530 |
| obj | 173 (11.7%) | 873 (59.0%) | 93 (6.3%) | 341 (23.0%) | 1480 |
| nsubj | 289 (11.4%) | 144 (5.7%) | 1485 (58.3%) | 627 (24.6%) | 2545 |

## obl_obj_nsubj: Stanza, gold_upos_feats

| Gold \ bashorat | obl | obj | nsubj | boshqa | Jami |
|---|---:|---:|---:|---:|---:|
| obl | 1620 (64.0%) | 114 (4.5%) | 174 (6.9%) | 622 (24.6%) | 2530 |
| obj | 128 (8.6%) | 1007 (68.0%) | 67 (4.5%) | 278 (18.8%) | 1480 |
| nsubj | 233 (9.2%) | 129 (5.1%) | 1601 (62.9%) | 582 (22.9%) | 2545 |

## obl_obj_nsubj: UDPipe 1, form_only

| Gold \ bashorat | obl | obj | nsubj | boshqa | Jami |
|---|---:|---:|---:|---:|---:|
| obl | 915 (36.2%) | 415 (16.4%) | 250 (9.9%) | 950 (37.5%) | 2530 |
| obj | 315 (21.3%) | 530 (35.8%) | 105 (7.1%) | 530 (35.8%) | 1480 |
| nsubj | 290 (11.4%) | 240 (9.4%) | 1225 (48.1%) | 790 (31.0%) | 2545 |

## obl_obj_nsubj: UDPipe 1, gold_upos

| Gold \ bashorat | obl | obj | nsubj | boshqa | Jami |
|---|---:|---:|---:|---:|---:|
| obl | 1080 (42.7%) | 475 (18.8%) | 255 (10.1%) | 720 (28.5%) | 2530 |
| obj | 370 (25.0%) | 640 (43.2%) | 125 (8.4%) | 345 (23.3%) | 1480 |
| nsubj | 340 (13.4%) | 285 (11.2%) | 1400 (55.0%) | 520 (20.4%) | 2545 |

## obl_obj_nsubj: UDPipe 1, gold_upos_feats

| Gold \ bashorat | obl | obj | nsubj | boshqa | Jami |
|---|---:|---:|---:|---:|---:|
| obl | 1445 (57.1%) | 220 (8.7%) | 230 (9.1%) | 635 (25.1%) | 2530 |
| obj | 260 (17.6%) | 860 (58.1%) | 115 (7.8%) | 245 (16.6%) | 1480 |
| nsubj | 275 (10.8%) | 115 (4.5%) | 1595 (62.7%) | 560 (22.0%) | 2545 |

## advcl_xcomp: Stanza, form_only

| Gold \ bashorat | advcl | xcomp | boshqa | Jami |
|---|---:|---:|---:|---:|
| advcl | 746 (47.1%) | 158 (10.0%) | 681 (43.0%) | 1585 |
| xcomp | 141 (25.4%) | 194 (35.0%) | 220 (39.6%) | 555 |

## advcl_xcomp: Stanza, gold_upos

| Gold \ bashorat | advcl | xcomp | boshqa | Jami |
|---|---:|---:|---:|---:|
| advcl | 933 (58.9%) | 211 (13.3%) | 441 (27.8%) | 1585 |
| xcomp | 179 (32.3%) | 213 (38.4%) | 163 (29.4%) | 555 |

## advcl_xcomp: Stanza, gold_upos_feats

| Gold \ bashorat | advcl | xcomp | boshqa | Jami |
|---|---:|---:|---:|---:|
| advcl | 1053 (66.4%) | 108 (6.8%) | 424 (26.8%) | 1585 |
| xcomp | 111 (20.0%) | 275 (49.5%) | 169 (30.5%) | 555 |

## advcl_xcomp: UDPipe 1, form_only

| Gold \ bashorat | advcl | xcomp | boshqa | Jami |
|---|---:|---:|---:|---:|
| advcl | 675 (42.6%) | 90 (5.7%) | 820 (51.7%) | 1585 |
| xcomp | 125 (22.5%) | 155 (27.9%) | 275 (49.5%) | 555 |

## advcl_xcomp: UDPipe 1, gold_upos

| Gold \ bashorat | advcl | xcomp | boshqa | Jami |
|---|---:|---:|---:|---:|
| advcl | 1020 (64.4%) | 190 (12.0%) | 375 (23.7%) | 1585 |
| xcomp | 195 (35.1%) | 240 (43.2%) | 120 (21.6%) | 555 |

## advcl_xcomp: UDPipe 1, gold_upos_feats

| Gold \ bashorat | advcl | xcomp | boshqa | Jami |
|---|---:|---:|---:|---:|
| advcl | 1215 (76.7%) | 50 (3.2%) | 320 (20.2%) | 1585 |
| xcomp | 145 (26.1%) | 285 (51.4%) | 125 (22.5%) | 555 |
