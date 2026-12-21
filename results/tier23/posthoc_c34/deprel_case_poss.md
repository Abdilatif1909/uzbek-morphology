# C34 post-hoc: Case/Poss/Number bo'yicha DEPREL taqsimoti va UT chalkashliklari

**Post-hoc, tadqiqiy (C34). Talqin yo'q.**

- Gold: `final_train.conllu` (UzUDT, 435 gap) va `ut_test.conllu` (UT, 500 gap); SHA-256 tekshirildi.
- DEPREL: asosiy qism (`:` gacha). Bir token bir nechta toifada sanaladi (masalan, Case va Number).
- Chalkashlik: gold asosiy DEPREL ≠ bashorat asosiy DEPREL (HEAD'dan qat'i nazar; C32 ta'rifi).
  Stanza: 5 seed yig'indisi (maxraj 5 × token).

## 1. Gold DEPREL taqsimoti (modelsiz)

### Case=Nom (UzUDT train: 1002, UT: 1550)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| nsubj | 323 | 32.2 | 486 | 31.4 |
| compound | 142 | 14.2 | 298 | 19.2 |
| nmod | 125 | 12.5 | 270 | 17.4 |
| obl | 99 | 9.9 | 165 | 10.6 |
| conj | 44 | 4.4 | 103 | 6.6 |
| obj | 48 | 4.8 | 63 | 4.1 |
| flat | 4 | 0.4 | 80 | 5.2 |
| amod | 50 | 5.0 | 18 | 1.2 |
| root | 29 | 2.9 | 28 | 1.8 |
| det | 50 | 5.0 | 1 | 0.1 |
| acl | 25 | 2.5 | 3 | 0.2 |
| vocative | 12 | 1.2 | 5 | 0.3 |
| xcomp | 4 | 0.4 | 13 | 0.8 |
| appos | 6 | 0.6 | 4 | 0.3 |
| ccomp | 7 | 0.7 | 2 | 0.1 |
| parataxis | 6 | 0.6 | 3 | 0.2 |
| nummod | 7 | 0.7 | 0 | 0.0 |
| case | 5 | 0.5 | 1 | 0.1 |
| dep | 6 | 0.6 | 0 | 0.0 |
| advcl | 5 | 0.5 | 0 | 0.0 |
| iobj | 0 | 0.0 | 4 | 0.3 |
| csubj | 2 | 0.2 | 1 | 0.1 |
| discourse | 3 | 0.3 | 0 | 0.0 |
| cop | 0 | 0.0 | 2 | 0.1 |

### Case=Acc (UzUDT train: 164, UT: 208)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| obj | 148 | 90.2 | 155 | 74.5 |
| conj | 5 | 3.0 | 11 | 5.3 |
| ccomp | 1 | 0.6 | 12 | 5.8 |
| xcomp | 1 | 0.6 | 8 | 3.8 |
| compound | 2 | 1.2 | 4 | 1.9 |
| obl | 0 | 0.0 | 6 | 2.9 |
| cop | 0 | 0.0 | 4 | 1.9 |
| dep | 4 | 2.4 | 0 | 0.0 |
| flat | 0 | 0.0 | 4 | 1.9 |
| nsubj | 2 | 1.2 | 1 | 0.5 |
| appos | 0 | 0.0 | 2 | 1.0 |
| csubj | 1 | 0.6 | 0 | 0.0 |
| nmod | 0 | 0.0 | 1 | 0.5 |

### Case=Dat (UzUDT train: 138, UT: 274)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| obl | 107 | 77.5 | 101 | 36.9 |
| iobj | 2 | 1.4 | 62 | 22.6 |
| compound | 4 | 2.9 | 38 | 13.9 |
| obj | 0 | 0.0 | 22 | 8.0 |
| nmod | 11 | 8.0 | 9 | 3.3 |
| xcomp | 2 | 1.4 | 16 | 5.8 |
| conj | 5 | 3.6 | 6 | 2.2 |
| ccomp | 0 | 0.0 | 6 | 2.2 |
| acl | 1 | 0.7 | 3 | 1.1 |
| advcl | 2 | 1.4 | 2 | 0.7 |
| flat | 0 | 0.0 | 3 | 1.1 |
| appos | 0 | 0.0 | 2 | 0.7 |
| cop | 0 | 0.0 | 2 | 0.7 |
| orphan | 2 | 1.4 | 0 | 0.0 |
| advmod | 0 | 0.0 | 1 | 0.4 |
| aux | 0 | 0.0 | 1 | 0.4 |
| nsubj | 1 | 0.7 | 0 | 0.0 |
| root | 1 | 0.7 | 0 | 0.0 |

### Case=Loc (UzUDT train: 79, UT: 273)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| obl | 45 | 57.0 | 191 | 70.0 |
| nmod | 19 | 24.1 | 25 | 9.2 |
| case | 5 | 6.3 | 20 | 7.3 |
| conj | 0 | 0.0 | 10 | 3.7 |
| compound | 1 | 1.3 | 8 | 2.9 |
| advmod | 4 | 5.1 | 2 | 0.7 |
| root | 0 | 0.0 | 5 | 1.8 |
| xcomp | 0 | 0.0 | 4 | 1.5 |
| advcl | 2 | 2.5 | 1 | 0.4 |
| amod | 0 | 0.0 | 3 | 1.1 |
| ccomp | 0 | 0.0 | 2 | 0.7 |
| appos | 1 | 1.3 | 0 | 0.0 |
| flat | 0 | 0.0 | 1 | 0.4 |
| nsubj | 0 | 0.0 | 1 | 0.4 |
| nummod | 1 | 1.3 | 0 | 0.0 |
| parataxis | 1 | 1.3 | 0 | 0.0 |

### Case=Abl (UzUDT train: 58, UT: 106)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| obl | 39 | 67.2 | 62 | 58.5 |
| nmod | 10 | 17.2 | 12 | 11.3 |
| advcl | 4 | 6.9 | 7 | 6.6 |
| case | 0 | 0.0 | 6 | 5.7 |
| obj | 0 | 0.0 | 5 | 4.7 |
| compound | 1 | 1.7 | 3 | 2.8 |
| conj | 1 | 1.7 | 3 | 2.8 |
| amod | 1 | 1.7 | 2 | 1.9 |
| advmod | 1 | 1.7 | 1 | 0.9 |
| acl | 0 | 0.0 | 1 | 0.9 |
| ccomp | 0 | 0.0 | 1 | 0.9 |
| flat | 0 | 0.0 | 1 | 0.9 |
| iobj | 0 | 0.0 | 1 | 0.9 |
| nsubj | 1 | 1.7 | 0 | 0.0 |
| xcomp | 0 | 0.0 | 1 | 0.9 |

### Case=Gen (UzUDT train: 91, UT: 223)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| nmod | 72 | 79.1 | 200 | 89.7 |
| obl | 10 | 11.0 | 2 | 0.9 |
| flat | 0 | 0.0 | 9 | 4.0 |
| conj | 5 | 5.5 | 3 | 1.3 |
| nsubj | 4 | 4.4 | 3 | 1.3 |
| compound | 0 | 0.0 | 5 | 2.2 |
| appos | 0 | 0.0 | 1 | 0.4 |

### Poss=Yes (UzUDT train: 1, UT: 230)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| nmod | 0 | 0.0 | 204 | 88.7 |
| compound | 0 | 0.0 | 8 | 3.5 |
| flat | 0 | 0.0 | 8 | 3.5 |
| nsubj | 1 | 100.0 | 4 | 1.7 |
| conj | 0 | 0.0 | 3 | 1.3 |
| obl | 0 | 0.0 | 2 | 0.9 |
| appos | 0 | 0.0 | 1 | 0.4 |

### Number=Plur (UzUDT train: 225, UT: 497)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| nsubj | 75 | 33.3 | 141 | 28.4 |
| nmod | 41 | 18.2 | 92 | 18.5 |
| obl | 26 | 11.6 | 90 | 18.1 |
| obj | 39 | 17.3 | 54 | 10.9 |
| conj | 13 | 5.8 | 31 | 6.2 |
| root | 9 | 4.0 | 27 | 5.4 |
| compound | 1 | 0.4 | 29 | 5.8 |
| iobj | 2 | 0.9 | 16 | 3.2 |
| advcl | 4 | 1.8 | 5 | 1.0 |
| amod | 5 | 2.2 | 1 | 0.2 |
| cop | 0 | 0.0 | 4 | 0.8 |
| vocative | 2 | 0.9 | 1 | 0.2 |
| appos | 1 | 0.4 | 1 | 0.2 |
| ccomp | 2 | 0.9 | 0 | 0.0 |
| csubj | 0 | 0.0 | 2 | 0.4 |
| parataxis | 0 | 0.0 | 2 | 0.4 |
| acl | 1 | 0.4 | 0 | 0.0 |
| case | 0 | 0.0 | 1 | 0.2 |
| dep | 1 | 0.4 | 0 | 0.0 |
| mark | 1 | 0.4 | 0 | 0.0 |
| orphan | 1 | 0.4 | 0 | 0.0 |
| xcomp | 1 | 0.4 | 0 | 0.0 |

### Number=Sing (UzUDT train: 376, UT: 2200)

| DEPREL | UzUDT train soni | % | UT soni | % |
|---|---:|---:|---:|---:|
| nsubj | 84 | 22.3 | 368 | 16.7 |
| obl | 20 | 5.3 | 429 | 19.5 |
| nmod | 16 | 4.3 | 427 | 19.4 |
| compound | 1 | 0.3 | 341 | 15.5 |
| root | 161 | 42.8 | 71 | 3.2 |
| obj | 21 | 5.6 | 188 | 8.5 |
| conj | 3 | 0.8 | 115 | 5.2 |
| flat | 0 | 0.0 | 98 | 4.5 |
| iobj | 0 | 0.0 | 50 | 2.3 |
| cop | 21 | 5.6 | 7 | 0.3 |
| case | 0 | 0.0 | 26 | 1.2 |
| ccomp | 19 | 5.1 | 5 | 0.2 |
| amod | 0 | 0.0 | 22 | 1.0 |
| xcomp | 1 | 0.3 | 17 | 0.8 |
| parataxis | 6 | 1.6 | 8 | 0.4 |
| advcl | 7 | 1.9 | 6 | 0.3 |
| aux | 10 | 2.7 | 3 | 0.1 |
| appos | 1 | 0.3 | 7 | 0.3 |
| acl | 1 | 0.3 | 5 | 0.2 |
| vocative | 0 | 0.0 | 4 | 0.2 |
| det | 2 | 0.5 | 1 | 0.0 |
| csubj | 1 | 0.3 | 1 | 0.0 |
| discourse | 1 | 0.3 | 1 | 0.0 |

## 2. UT test: eng ko'p 5 ta DEPREL chalkashligi

### Case kaliti bor tokenlar — udpipe_gold_upos (token×takror: 2634, noto'g'ri yorliq: 1810)

| Gold | Bashorat | Soni | % (token×takror) |
|---|---|---:|---:|
| obl | nsubj | 119 | 4.5 |
| nmod | nsubj | 107 | 4.1 |
| nsubj | nmod | 98 | 3.7 |
| nsubj | obl | 98 | 3.7 |
| compound | obl | 93 | 3.5 |

### Case kaliti bor tokenlar — udpipe_gold_upos_feats (token×takror: 2634, noto'g'ri yorliq: 1847)

| Gold | Bashorat | Soni | % (token×takror) |
|---|---|---:|---:|
| nmod | obl | 213 | 8.1 |
| compound | obl | 192 | 7.3 |
| nsubj | obl | 167 | 6.3 |
| obj | obl | 128 | 4.9 |
| nsubj | nmod | 100 | 3.8 |

### Case kaliti bor tokenlar — stanza_gold_upos_feats (token×takror: 13170, noto'g'ri yorliq: 7177)

| Gold | Bashorat | Soni | % (token×takror) |
|---|---|---:|---:|
| compound | nsubj | 600 | 4.6 |
| nmod | nsubj | 499 | 3.8 |
| obl | nsubj | 395 | 3.0 |
| compound | obl | 324 | 2.5 |
| nmod | obl | 294 | 2.2 |

### Poss kaliti bor tokenlar — udpipe_gold_upos (token×takror: 230, noto'g'ri yorliq: 133)

| Gold | Bashorat | Soni | % (token×takror) |
|---|---|---:|---:|
| nmod | nsubj | 44 | 19.1 |
| nmod | amod | 21 | 9.1 |
| nmod | compound | 17 | 7.4 |
| nmod | obl | 14 | 6.1 |
| nmod | det | 6 | 2.6 |

### Poss kaliti bor tokenlar — udpipe_gold_upos_feats (token×takror: 230, noto'g'ri yorliq: 164)

| Gold | Bashorat | Soni | % (token×takror) |
|---|---|---:|---:|
| nmod | obl | 110 | 47.8 |
| nmod | nsubj | 24 | 10.4 |
| compound | obl | 6 | 2.6 |
| flat | obl | 5 | 2.2 |
| flat | nmod | 3 | 1.3 |

### Poss kaliti bor tokenlar — stanza_gold_upos_feats (token×takror: 1150, noto'g'ri yorliq: 336)

| Gold | Bashorat | Soni | % (token×takror) |
|---|---|---:|---:|
| nmod | obl | 67 | 5.8 |
| nmod | amod | 40 | 3.5 |
| nmod | obj | 38 | 3.3 |
| flat | nmod | 36 | 3.1 |
| nmod | conj | 27 | 2.3 |

