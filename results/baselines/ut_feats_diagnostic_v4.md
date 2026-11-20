# UT FEATS mosligi diagnostikasi

Bu faqat tavsifiy sanash; model baholash yoki tuning bajarilmadi. UT test fayliga ataylab kirildi.

| Manba | Gap | Token | FEATS key | Key=value |
|---|---:|---:|---:|---:|
| UzUDT train | 483 | 5442 | 17 | 54 |
| UT test | 500 | 5930 | 17 | 47 |

## FEATS key to'plamlari

| Guruh | Soni | Qiymatlar |
|---|---:|---|
| common | 14 | Aspect, Case, ExtPos, Mood, NumType, Number, Person, Polarity, Poss, PronType, Reflex, Tense, VerbForm, Voice |
| only_uzudt_train | 3 | Evident, Number[psor], Person[psor] |
| only_ut | 3 | Abbr, Degree, Foreign |

## FEATS key=value to'plamlari

| Guruh | Soni | Qiymatlar |
|---|---:|---|
| common | 40 | Aspect=Prog, Case=Abl, Case=Acc, Case=Dat, Case=Gen, Case=Loc, Case=Nom, Mood=Cnd, Mood=Imp, Mood=Ind, Mood=Int, Mood=Opt, Mood=Pot, NumType=Card, NumType=Ord, Number=Plur, Number=Sing, Person=1, Person=2, Person=3, Polarity=Neg, Poss=Yes, PronType=Dem, PronType=Ind, PronType=Int, PronType=Neg, PronType=Prs, PronType=Rcp, PronType=Rel, PronType=Tot, Reflex=Yes, Tense=Fut, Tense=Past, Tense=Pres, VerbForm=Conv, VerbForm=Fin, VerbForm=Inf, VerbForm=Part, VerbForm=Vnoun, Voice=Pass |
| only_uzudt_train | 14 | Aspect=Hab, Aspect=Imp, Aspect=Perf, Evident=Fh, ExtPos=ADP, Mood=Des, Number[psor]=Plur, Number[psor]=Plur,Sing, Number[psor]=Sing, Person[psor]=1, Person[psor]=2, Person[psor]=3, Polarity=Pos, Voice=Act |
| only_ut | 7 | Abbr=Yes, Degree=Cmp, ExtPos=ADJ, Foreign=Yes, NumType=Frac, NumType=Range, NumType=Sets |

## UT tokenlaridagi ko'rilmagan morfologik bundle

To'liq `(UPOS, canonical FEATS)` imzosi UzUDT train'da yo'q tokenlar: 1229 / 5930 (20.73%).
