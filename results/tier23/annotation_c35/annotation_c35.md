# C35: gold annotatsiyaning tavsifiy sanog'i

**Faqat gold annotatsiya. Model, bashorat va p qiymat yo'q; C33/C34 natijalari o'zgarmaydi. Test natijalari ko'rilgandan keyin bajarilgan. Talqin yo'q.**

- uzudt_train_483: `uzudt_train.conllu`, SHA-256 `476479be0fb9…` (V4 manifest bilan tekshirildi).
- ut_test_500: `ut_test.conllu`, SHA-256 `478183ef09ce…` (V4 manifest bilan tekshirildi).
- Imzo tekshiruvi: `final_train.conllu` (435 gap), SHA-256 `4cd2a5520366…`.
- DEPREL: "asosiy" — `:` gacha; "to'liq" — subtype bilan. Bir token bir nechta jadvalda sanalishi mumkin.

## uzudt_train_483 (483 gap, 5442 token)

### 1. Poss=Yes × Case (Poss=Yes tokenlari: 1)

| Case | Token |
|---|---:|
| Gen | 0 |
| boshqa: Nom | 1 |
| boshqa (jami) | 1 |
| Case yo'q | 0 |

### 2. Case=Gen tokenlarida Poss=Yes (Case=Gen tokenlari: 101)

| Poss | Token |
|---|---:|
| Poss=Yes bor | 0 |
| Poss=Yes yo'q | 101 |

### 3. [psor] belgilari (kamida bittasi bor tokenlar: 318)

**Person[psor]**: 318 token; qiymatlar: 3: 306, 1: 8, 2: 4.

| Asosiy DEPREL | Token |
|---|---:|
| obl | 87 |
| obj | 64 |
| nsubj | 59 |
| nmod | 43 |
| conj | 20 |
| amod | 10 |
| compound | 6 |
| root | 5 |
| appos | 4 |
| parataxis | 4 |
| ccomp | 3 |
| acl | 2 |
| case | 2 |
| csubj | 2 |
| xcomp | 2 |
| advcl | 1 |
| advmod | 1 |
| dep | 1 |
| det | 1 |
| vocative | 1 |

**Number[psor]**: 310 token; qiymatlar: Plur,Sing: 272, Sing: 34, Plur: 4.

| Asosiy DEPREL | Token |
|---|---:|
| obl | 86 |
| obj | 59 |
| nsubj | 58 |
| nmod | 42 |
| conj | 20 |
| amod | 10 |
| compound | 6 |
| root | 5 |
| appos | 4 |
| parataxis | 4 |
| ccomp | 3 |
| acl | 2 |
| case | 2 |
| csubj | 2 |
| xcomp | 2 |
| advcl | 1 |
| advmod | 1 |
| dep | 1 |
| det | 1 |
| vocative | 1 |

### 4. Poss=Yes tokenlari

| UPOS | Token |
|---|---:|
| NOUN | 1 |

| To'liq DEPREL | Token |
|---|---:|
| nsubj | 1 |

Misollar (fayl tartibida birinchi 10 tasi; mavjudi 1):

| sent_id | FORM | FEATS | DEPREL | Head FORM |
|---|---|---|---|---|
| s467 | tushim | `Case=Nom\|Number=Sing\|Poss=Yes` | nsubj | ekan |

## ut_test_500 (500 gap, 5930 token)

### 1. Poss=Yes × Case (Poss=Yes tokenlari: 230)

| Case | Token |
|---|---:|
| Gen | 213 |
| boshqa: Nom | 11 |
| boshqa (jami) | 11 |
| Case yo'q | 6 |

### 2. Case=Gen tokenlarida Poss=Yes (Case=Gen tokenlari: 223)

| Poss | Token |
|---|---:|
| Poss=Yes bor | 213 |
| Poss=Yes yo'q | 10 |

### 3. [psor] belgilari (kamida bittasi bor tokenlar: 0)

**Person[psor]**: 0 token; qiymatlar: —.

**Number[psor]**: 0 token; qiymatlar: —.

### 4. Poss=Yes tokenlari

| UPOS | Token |
|---|---:|
| NOUN | 160 |
| PROPN | 38 |
| PRON | 32 |

| To'liq DEPREL | Token |
|---|---:|
| nmod:poss | 139 |
| nmod | 65 |
| compound | 8 |
| flat | 8 |
| nsubj | 4 |
| conj | 3 |
| obl | 2 |
| appos | 1 |

Misollar (fayl tartibida birinchi 10 tasi; mavjudi 10):

| sent_id | FORM | FEATS | DEPREL | Head FORM |
|---|---|---|---|---|
| 1 | yil | `Case=Gen\|Number=Sing\|Poss=Yes` | nmod | boshidan |
| 2 | davlatlar | `Case=Nom\|Number=Plur\|Poss=Yes` | compound | tashkiloti |
| 2 | sammiti | `Poss=Yes` | obl | kelgan |
| 2 | davlat | `Poss=Yes` | nmod | rafiqalari |
| 2 | rahbarlarining | `Case=Gen\|Number=Plur\|Poss=Yes` | compound | davlat |
| 3 | Respublikasi | `Case=Nom\|Number=Plur\|Poss=Yes` | compound | Qirgʻiziston |
| 5 | gul | `Poss=Yes` | compound | navlaridan |
| 6 | Rossiya | `Case=Nom\|Number=Sing\|Poss=Yes` | nmod | fuqarosi |
| 7 | kompaniyasi | `Poss=Yes` | nmod:poss | mansabdorlariga |
| 8 | odamlarning | `Case=Gen\|Number=Plur\|Poss=Yes` | nmod:poss | hayotiga |

## UT Poss=Yes tokenlarining (UPOS, FEATS) imzosi final_train'da

- Farqli imzolar: 20; final_train'da bori: 1.
- Tokenlar: final_train'da bor imzo — 3, yo'q imzo — 227.

| UPOS | FEATS | Token | final_train'da |
|---|---|---:|---|
| NOUN | `Case=Gen\|Number=Sing\|Poss=Yes` | 106 | yo'q |
| NOUN | `Case=Gen\|Number=Plur\|Poss=Yes` | 39 | yo'q |
| PROPN | `Case=Gen\|Number=Sing\|Poss=Yes` | 34 | yo'q |
| PRON | `Case=Gen\|Number=Sing\|Person=3\|Poss=Yes\|PronType=Prs` | 16 | yo'q |
| NOUN | `Case=Nom\|Number=Plur\|Poss=Yes` | 5 | yo'q |
| NOUN | `Poss=Yes` | 4 | yo'q |
| PRON | `Case=Gen\|Number=Plur\|Person=3\|Poss=Yes\|PronType=Prs` | 4 | yo'q |
| NOUN | `Case=Nom\|Number=Sing\|Poss=Yes` | 3 | ha |
| PRON | `Case=Gen\|Number=Plur\|Person=1\|Poss=Yes\|PronType=Prs` | 3 | yo'q |
| PRON | `Case=Gen\|Number=Sing\|Person=1\|Poss=Yes\|PronType=Prs` | 3 | yo'q |
| PROPN | `Case=Nom\|Number=Sing\|Poss=Yes` | 3 | yo'q |
| PRON | `Case=Gen\|Poss=Yes\|PronType=Dem` | 2 | yo'q |
| NOUN | `Abbr=Yes\|Case=Gen\|Number=Sing\|Poss=Yes` | 1 | yo'q |
| NOUN | `Case=Gen\|Poss=Yes` | 1 | yo'q |
| NOUN | `Number=Plur\|Poss=Yes` | 1 | yo'q |
| PRON | `Case=Gen\|Number=Plur\|Poss=Yes\|PronType=Tot` | 1 | yo'q |
| PRON | `Case=Gen\|Number=Sing\|Poss=Yes\|PronType=Dem` | 1 | yo'q |
| PRON | `Case=Gen\|Number=Sing\|Poss=Yes\|PronType=Ind` | 1 | yo'q |
| PRON | `Number=Sing\|Person=3\|Poss=Yes\|PronType=Prs` | 1 | yo'q |
| PROPN | `Case=Gen\|Number=Plur\|Poss=Yes` | 1 | yo'q |
