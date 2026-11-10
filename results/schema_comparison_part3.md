# Schema comparison part 3 (skript chiqishi)

## 1. s132 / s443: bayroqlarning ma'nosi
`tree_shape_by_position_equal` (schema_comparison2.py) kodi: `shape = [(t['head'], t['deprel'], t['upos']) for t in tokens]` va `shape_a == shape_b`. Ya'ni HEAD, DEPREL va UPOS uchalasi ham solishtiriladi, faqat HEAD emas.
| metrika | qiymat |
|---|---|
| A file | uz_uzudt-ud-test.conllu |
| B file | uz_uzudt-ud-train.conllu |
| HEAD faqat tengmi | True |
| DEPREL farq soni | 2 |
| DEPREL farq pozitsiyalari | 1, 5 |
| UPOS farq pozitsiyalari | - |
| shape (HEAD+DEPREL+UPOS) tengmi | False |

| # | A form | A HEAD | A DEPREL | B form | B HEAD | B DEPREL |
|---|---|---|---|---|---|---|
| 1 | yaqinlashib | 2 | advcl | yaqinlashib | 2 | obl |
| 2 | qarasa | 6 | advcl | qarasa | 6 | advcl |
| 3 | , | 2 | punct | , | 2 | punct |
| 4 | bir | 6 | nummod | bir | 6 | nummod |
| 5 | yonayotgan | 6 | amod | yonayotgan | 6 | acl |
| 6 | gulxan | 0 | root | gulxan | 0 | root |
| 7 | ekan | 6 | cop | ekan | 6 | cop |
| 8 | . | 6 | punct | . | 6 | punct |

## 2. Fe'l qurilmalari: UzUDT
### 2a. compound:svc
Jami: 8
| dep UPOS | dep VerbForm | head UPOS | head VerbForm | joylashuv | soni |
|---|---|---|---|---|---|
| VERB | Conv | VERB | Vnoun | dep<head (oldin) | 2 |
| VERB | Conv | VERB | Fin | dep<head (oldin) | 2 |
| VERB | Part | VERB | Fin | dep<head (oldin) | 1 |
| ADJ | yo'q | VERB | Conv | dep<head (oldin) | 1 |
| VERB | Conv | VERB | Part | dep<head (oldin) | 1 |
| VERB | Conv | VERB | Conv | dep<head (oldin) | 1 |

### 2b. VerbForm=Conv root tokenlar
Jami: 5 (birinchi 20 ta misol)
| sent_id | gap | root | bolalari (DEPREL) |
|---|---|---|---|
| s2 | Shu paytgacha bizda shevalar böyicha tadqiqotlarda ularning adabiy tildan farqi qancha köp körsatilsa, shuncha ijobiy baholanib kelinmoqda. | baholanib | körsatilsa(advcl), ijobiy(advmod), kelinmoqda(advcl) |
| s68 | mamkap guli yumulib qolgan boʻlsa , oltin rangli barglarini o'rab olar ekan - da , yaylov yashil rangga qaytar ekan . | qaytar | yaylov(nsubj), rangga(obl), ekan(aux) |
| s564 | bola endi uni ketmonga dasta qilmoqchi bo'libdi . | qilmoqchi | bola(nsubj), endi(obl), uni(obj), ketmonga(obl), dasta(compound), bo'libdi(xcomp), .(punct) |
| s577 | savatda suv tashisang . | tashisang | savatda(obl), suv(obj), .(punct) |
| s605 | gohi chogʻlarda , bo'yidan katta sozlarni qoʻliga olib , turib tarang torlarni tortar , turib bo'sh torlarni taranglashtirardi . | turib | tortar(conj) |

### 2c. VerbForm=Conv: HEAD VerbForm, DEPREL va joylashuv (top 30)
Jami: 328
| head VerbForm | DEPREL | joylashuv | soni |
|---|---|---|---|
| yo'q | advcl | dep<head (oldin) | 110 |
| Fin | advcl | dep<head (oldin) | 90 |
| Conv | advcl | dep<head (oldin) | 27 |
| Part | advcl | dep<head (oldin) | 16 |
| yo'q | advcl | dep>head (keyin) | 11 |
| yo'q | xcomp | dep<head (oldin) | 8 |
| Fin | xcomp | dep<head (oldin) | 6 |
| Fin | advcl | dep>head (keyin) | 6 |
| ROOT | root | ROOT | 5 |
| Vnoun | advcl | dep<head (oldin) | 4 |
| Conv | advcl | dep>head (keyin) | 3 |
| Fin | compound | dep<head (oldin) | 3 |
| yo'q | nmod | dep<head (oldin) | 3 |
| yo'q | compound | dep<head (oldin) | 3 |
| Part | compound:lvc | dep<head (oldin) | 3 |
| Vnoun | compound:svc | dep<head (oldin) | 2 |
| yo'q | obl | dep<head (oldin) | 2 |
| Conv | xcomp | dep<head (oldin) | 2 |
| yo'q | case | dep>head (keyin) | 2 |
| Conv | conj | dep>head (keyin) | 2 |
| yo'q | compound:lvc | dep<head (oldin) | 2 |
| Fin | compound:svc | dep<head (oldin) | 2 |
| yo'q | mark | dep>head (keyin) | 2 |
| Part | dep | dep<head (oldin) | 1 |
| Conv | dep | dep<head (oldin) | 1 |
| Conv | compound | dep<head (oldin) | 1 |
| Vnoun | compound | dep<head (oldin) | 1 |
| yo'q | acl | dep<head (oldin) | 1 |
| Part | compound:svc | dep<head (oldin) | 1 |
| yo'q | dep | dep<head (oldin) | 1 |

### 2d. Surface -ib tokenlar: head lemma bo'yicha top 15
-ib bilan tugagan tokenlar jami: 394
| head lemma | jami | head=Conv | head=Fin | head=boshqa | dep oldin | dep keyin |
|---|---|---|---|---|---|---|
| qol | 37 | 0 | 18 | 19 | 37 | 0 |
| ket | 33 | 0 | 13 | 20 | 33 | 0 |
| kel | 22 | 5 | 1 | 16 | 22 | 0 |
| ol | 21 | 5 | 10 | 6 | 20 | 1 |
| ber | 20 | 0 | 14 | 6 | 20 | 0 |
| de | 18 | 0 | 5 | 13 | 9 | 9 |
| tur | 17 | 2 | 3 | 12 | 17 | 0 |
| qoʻy | 11 | 0 | 1 | 10 | 11 | 0 |
| chiq | 10 | 0 | 4 | 6 | 10 | 0 |
| qo'y | 10 | 0 | 0 | 10 | 10 | 0 |
| ROOT | 9 | 0 | 0 | 9 | 0 | 0 |
| bor | 8 | 3 | 0 | 5 | 7 | 1 |
| yur | 7 | 1 | 2 | 4 | 7 | 0 |
| bo'l | 7 | 1 | 3 | 3 | 7 | 0 |
| qara | 6 | 3 | 2 | 1 | 6 | 0 |

## 3. Ko'rinmas va kirill belgilar: UzUDT
| kod | form ichida (token) | text ichida (gap) | form misollari sent_id | text misollari sent_id |
|---|---|---|---|---|
| U+00AD | 0 | 0 | - | - |
| U+200B | 0 | 0 | - | - |
| U+200C | 0 | 0 | - | - |
| U+200D | 0 | 0 | - | - |
| U+FEFF | 0 | 0 | - | - |
| U+00A0 | 0 | 0 | - | - |
| U+00B4 | 0 | 0 | - | - |

| metrika | qiymat |
|---|---|
| kirill harfli tokenlar | 0 |
| kirill harfli gaplar | 0 |
| kirill + lotin harfli gaplar | 0 |

| sent_id | form | gap |
|---|---|---|

## 4. Lag bo'yicha lemma Jaccard: UzUDT
### treebank
Tasodifiy juftliklar (seed=42): 2000, o'rtacha: 0.0182, SE: 0.000915, chegara (o'rtacha + 2*SE): 0.02. Birinchi yaqinlashgan k: 25.
Qoida: o'rtacha Jaccard <= tasodifiy o'rtacha + 2*SE bo'lsa, 'tasodifiyga yaqin' = da.
| k | juftliklar | o'rtacha Jaccard | tasodifiy o'rtacha | tasodifiyga yaqin |
|---|---|---|---|---|
| 1 | 682 | 0.0629 | 0.0182 | yo'q |
| 2 | 680 | 0.0551 | 0.0182 | yo'q |
| 3 | 678 | 0.0458 | 0.0182 | yo'q |
| 4 | 676 | 0.0415 | 0.0182 | yo'q |
| 5 | 674 | 0.0399 | 0.0182 | yo'q |
| 6 | 672 | 0.036 | 0.0182 | yo'q |
| 7 | 670 | 0.0351 | 0.0182 | yo'q |
| 8 | 668 | 0.0336 | 0.0182 | yo'q |
| 9 | 666 | 0.0362 | 0.0182 | yo'q |
| 10 | 664 | 0.0324 | 0.0182 | yo'q |
| 11 | 662 | 0.0317 | 0.0182 | yo'q |
| 12 | 660 | 0.0287 | 0.0182 | yo'q |
| 13 | 658 | 0.0283 | 0.0182 | yo'q |
| 14 | 656 | 0.0245 | 0.0182 | yo'q |
| 15 | 654 | 0.0277 | 0.0182 | yo'q |
| 16 | 652 | 0.0242 | 0.0182 | yo'q |
| 17 | 650 | 0.0239 | 0.0182 | yo'q |
| 18 | 648 | 0.0258 | 0.0182 | yo'q |
| 19 | 646 | 0.0232 | 0.0182 | yo'q |
| 20 | 644 | 0.0237 | 0.0182 | yo'q |
| 21 | 642 | 0.0214 | 0.0182 | yo'q |
| 22 | 640 | 0.0238 | 0.0182 | yo'q |
| 23 | 638 | 0.0232 | 0.0182 | yo'q |
| 24 | 636 | 0.0215 | 0.0182 | yo'q |
| 25 | 634 | 0.0196 | 0.0182 | da |
| 26 | 632 | 0.0203 | 0.0182 | yo'q |
| 27 | 630 | 0.0222 | 0.0182 | yo'q |
| 28 | 628 | 0.0198 | 0.0182 | da |
| 29 | 626 | 0.0198 | 0.0182 | da |
| 30 | 624 | 0.022 | 0.0182 | yo'q |

### uz_uzudt-ud-test.conllu
Tasodifiy juftliklar (seed=42): 2000, o'rtacha: 0.0172, SE: 0.000902, chegara (o'rtacha + 2*SE): 0.019. Birinchi yaqinlashgan k: 16.
Qoida: o'rtacha Jaccard <= tasodifiy o'rtacha + 2*SE bo'lsa, 'tasodifiyga yaqin' = da.
| k | juftliklar | o'rtacha Jaccard | tasodifiy o'rtacha | tasodifiyga yaqin |
|---|---|---|---|---|
| 1 | 200 | 0.0716 | 0.0172 | yo'q |
| 2 | 199 | 0.0603 | 0.0172 | yo'q |
| 3 | 198 | 0.05 | 0.0172 | yo'q |
| 4 | 197 | 0.0453 | 0.0172 | yo'q |
| 5 | 196 | 0.0407 | 0.0172 | yo'q |
| 6 | 195 | 0.028 | 0.0172 | yo'q |
| 7 | 194 | 0.0323 | 0.0172 | yo'q |
| 8 | 193 | 0.0299 | 0.0172 | yo'q |
| 9 | 192 | 0.0419 | 0.0172 | yo'q |
| 10 | 191 | 0.0329 | 0.0172 | yo'q |
| 11 | 190 | 0.0289 | 0.0172 | yo'q |
| 12 | 189 | 0.0275 | 0.0172 | yo'q |
| 13 | 188 | 0.029 | 0.0172 | yo'q |
| 14 | 187 | 0.0216 | 0.0172 | yo'q |
| 15 | 186 | 0.0254 | 0.0172 | yo'q |
| 16 | 185 | 0.0185 | 0.0172 | da |
| 17 | 184 | 0.0225 | 0.0172 | yo'q |
| 18 | 183 | 0.0238 | 0.0172 | yo'q |
| 19 | 182 | 0.0172 | 0.0172 | da |
| 20 | 181 | 0.0188 | 0.0172 | da |
| 21 | 180 | 0.019 | 0.0172 | da |
| 22 | 179 | 0.0197 | 0.0172 | yo'q |
| 23 | 178 | 0.0192 | 0.0172 | yo'q |
| 24 | 177 | 0.0165 | 0.0172 | da |
| 25 | 176 | 0.0157 | 0.0172 | da |
| 26 | 175 | 0.0154 | 0.0172 | da |
| 27 | 174 | 0.0215 | 0.0172 | yo'q |
| 28 | 173 | 0.0194 | 0.0172 | yo'q |
| 29 | 172 | 0.0185 | 0.0172 | da |
| 30 | 171 | 0.0184 | 0.0172 | da |

### uz_uzudt-ud-train.conllu
Tasodifiy juftliklar (seed=42): 2000, o'rtacha: 0.0195, SE: 0.000905, chegara (o'rtacha + 2*SE): 0.0213. Birinchi yaqinlashgan k: 25.
Qoida: o'rtacha Jaccard <= tasodifiy o'rtacha + 2*SE bo'lsa, 'tasodifiyga yaqin' = da.
| k | juftliklar | o'rtacha Jaccard | tasodifiy o'rtacha | tasodifiyga yaqin |
|---|---|---|---|---|
| 1 | 482 | 0.0594 | 0.0195 | yo'q |
| 2 | 481 | 0.053 | 0.0195 | yo'q |
| 3 | 480 | 0.0441 | 0.0195 | yo'q |
| 4 | 479 | 0.0399 | 0.0195 | yo'q |
| 5 | 478 | 0.0396 | 0.0195 | yo'q |
| 6 | 477 | 0.0392 | 0.0195 | yo'q |
| 7 | 476 | 0.0362 | 0.0195 | yo'q |
| 8 | 475 | 0.0351 | 0.0195 | yo'q |
| 9 | 474 | 0.0339 | 0.0195 | yo'q |
| 10 | 473 | 0.0322 | 0.0195 | yo'q |
| 11 | 472 | 0.0328 | 0.0195 | yo'q |
| 12 | 471 | 0.0291 | 0.0195 | yo'q |
| 13 | 470 | 0.028 | 0.0195 | yo'q |
| 14 | 469 | 0.0256 | 0.0195 | yo'q |
| 15 | 468 | 0.0286 | 0.0195 | yo'q |
| 16 | 467 | 0.0264 | 0.0195 | yo'q |
| 17 | 466 | 0.0245 | 0.0195 | yo'q |
| 18 | 465 | 0.0265 | 0.0195 | yo'q |
| 19 | 464 | 0.0255 | 0.0195 | yo'q |
| 20 | 463 | 0.0257 | 0.0195 | yo'q |
| 21 | 462 | 0.0224 | 0.0195 | yo'q |
| 22 | 461 | 0.0254 | 0.0195 | yo'q |
| 23 | 460 | 0.0248 | 0.0195 | yo'q |
| 24 | 459 | 0.0235 | 0.0195 | yo'q |
| 25 | 458 | 0.0211 | 0.0195 | da |
| 26 | 457 | 0.0222 | 0.0195 | yo'q |
| 27 | 456 | 0.0225 | 0.0195 | yo'q |
| 28 | 455 | 0.0199 | 0.0195 | da |
| 29 | 454 | 0.0203 | 0.0195 | da |
| 30 | 453 | 0.0233 | 0.0195 | yo'q |

## 2. Fe'l qurilmalari: UT
### 2a. compound:svc
Jami: 138
| dep UPOS | dep VerbForm | head UPOS | head VerbForm | joylashuv | soni |
|---|---|---|---|---|---|
| VERB | Fin | VERB | Conv | dep>head (keyin) | 41 |
| VERB | Conv | VERB | Fin | dep<head (oldin) | 33 |
| VERB | Part | VERB | Conv | dep>head (keyin) | 11 |
| VERB | Conv | VERB | Part | dep<head (oldin) | 10 |
| NOUN | yo'q | VERB | Fin | dep<head (oldin) | 9 |
| VERB | Vnoun | VERB | Conv | dep>head (keyin) | 5 |
| NOUN | yo'q | VERB | Part | dep<head (oldin) | 4 |
| VERB | Conv | VERB | Conv | dep>head (keyin) | 3 |
| VERB | Fin | VERB | Part | dep>head (keyin) | 3 |
| VERB | Conv | VERB | yo'q | dep<head (oldin) | 3 |
| VERB | Inf | VERB | Conv | dep>head (keyin) | 2 |
| VERB | Fin | VERB | yo'q | dep>head (keyin) | 2 |
| VERB | Inf | VERB | Part | dep>head (keyin) | 1 |
| NOUN | yo'q | VERB | Inf | dep<head (oldin) | 1 |
| VERB | Conv | VERB | Inf | dep<head (oldin) | 1 |
| VERB | Vnoun | VERB | Vnoun | dep>head (keyin) | 1 |
| VERB | Fin | VERB | Vnoun | dep>head (keyin) | 1 |
| NUM | yo'q | VERB | Fin | dep<head (oldin) | 1 |
| VERB | Conv | VERB | Vnoun | dep<head (oldin) | 1 |
| VERB | yo'q | VERB | Fin | dep<head (oldin) | 1 |
| VERB | Part | VERB | Fin | dep>head (keyin) | 1 |
| VERB | yo'q | VERB | yo'q | dep>head (keyin) | 1 |
| VERB | yo'q | VERB | Conv | dep>head (keyin) | 1 |
| VERB | yo'q | VERB | Fin | dep>head (keyin) | 1 |

### 2b. VerbForm=Conv root tokenlar
Jami: 55 (birinchi 20 ta misol)
| sent_id | gap | root | bolalari (DEPREL) |
|---|---|---|---|
| 5 | Tadbirkor keyingi yillarda Yaponiyadan 100 xil noyob gul navlaridan olib kelib, mahalliy iqlim sharoitimizga moslashtirdi. | olib | Tadbirkor(nsubj), yillarda(obl), Yaponiyadan(obl), navlaridan(obj), kelib(compound), moslashtirdi(conj), .(punct) |
| 18 | Pekin shahrida Oʻzbekiston va Xitoy aviatsiya hukumatlari oʻrtasida muzokaralar boʻlib oʻtdi. | boʻlib | shahrida(obl), hukumatlari(obl), muzokaralar(nsubj), oʻtdi(compound:svc), .(punct) |
| 22 | Istiqlol yillarida paxta maydonlari qisqarib, boshqa ekinlar uchun ajratilgan maydon tobora kengaymoqda. | qisqarib | yillarida(obl), maydonlari(nsubj), kengaymoqda(conj), .(punct) |
| 27 | Bugungi kunda ommaviy axborot vositalarisiz insonlar hayotini tasavvur qilib boʻlmaydi va ularda axborot va soʻz erkinligi taʼminlanmoqda. | qilib | kunda(obl), vositalarisiz(obl), hayotini(obj), tasavvur(compound:lvc), boʻlmaydi(compound), taʼminlanmoqda(conj), .(punct) |
| 29 | Samarqandda viloyat epidemiyaga qarshi kurashish favqulodda komissiyasining navbatdagi yigʻilishi boʻlib oʻtdi. | boʻlib | Samarqandda(obl), yigʻilishi(nsubj), oʻtdi(compound:svc), .(punct) |
| 60 | Anjumanda Respublika Maʼnaviyat va maʼrifat markazi rahbari Minhojiddin Mirzo onlayn ravishda ishtirok etib, tadbirni kirish soʻzi bilan ochib berdi. | etib | Anjumanda(obl), rahbari(nsubj), onlayn(advmod), ishtirok(compound:lvc), berdi(conj), .(punct) |
| 65 | Tuman tibbiyot birlashmasida mazkur tashabbus boʻyicha donorlik aksiyasi boʻlib oʻtmoqda. | boʻlib | birlashmasida(obl), aksiyasi(nsubj), oʻtmoqda(compound:svc), .(punct) |
| 71 | Hukumatga nisbatan ishonchsizlik votumi haqidagi qarorni 50 nafar deputat qoʻllab-quvvatladi, bir nafar parlamentariy betaraf qoldi. | qoʻllab | qarorni(obj), deputat(nsubj), -(punct), quvvatladi(compound), qoldi(conj), .(punct) |
| 79 | Tashrif doirasida Pamela Spratlen Samarqand davlat universitetiga borib, rektor Olimjon Xolmuhammedov bilan uchrashdi. | borib | Tashrif(obl), Pamela(nsubj), universitetiga(obl), uchrashdi(conj), .(punct) |
| 80 | Tashrif davomida elchi Samarqand tarixiga bagʻishlangan “Afrosiyob” muzeyini ham borib koʻrdi. | borib | Tashrif(obl), elchi(nsubj), muzeyini(obj), ham(advmod), koʻrdi(compound:svc), .(punct) |
| 96 | Neymar oʻng oyogʻidagi mushaklarini shikastlab olgan, Mbappening oʻng yelkasi jarohatlangan. | shikastlab | Neymar(nsubj), mushaklarini(obj), olgan(compound:svc), jarohatlangan(parataxis), .(punct) |
| 111 | AQShga smartfonlar yetkazib berish boʻyicha 4-raqamli kompaniya hisoblanuvchi ZTE jarima sifatida 892 mln dollar toʻlab beradi. | toʻlab | ZTE(nsubj), jarima(obl), dollar(obl), beradi(compound:svc), .(punct) |
| 125 | U yetib kelayotgan fayllarni boshlangʻich hajmining 10 foizigacha kichraytirib beradi. | kichraytirib | U(nsubj), fayllarni(obj), foizigacha(obl), beradi(compound:svc), .(punct) |
| 138 | Ushbu jamgʻarma mablagʻlarni sakkizta kasalxonaga boʻlib bergan. | boʻlib | jamgʻarma(nsubj), mablagʻlarni(obj), kasalxonaga(iobj), bergan(compound:svc), .(punct) |
| 139 | 11-may kuni Frankfurt shahridan charter reys orqali 168 nafar yurtdoshimiz ham olib kelindi. | olib | kuni(obl), shahridan(obl), reys(obl), yurtdoshimiz(nsubj), ham(advmod), kelindi(compound:svc), .(punct) |
| 144 | Haydovchilar bunga ishonib, koʻchaga chiqib ketishyapti. | ishonib | Haydovchilar(nsubj), bunga(obj), chiqib(conj), .(punct) |
| 150 | Shu kuni unga turmush oʻrtogʻi Nodira Haydarova va oʻgʻli Sharofiddin Daminov bilan uchrashuv tashkil qilib berilgan. | qilib | kuni(obl), unga(iobj), uchrashuv(obj), tashkil(compound:lvc), berilgan(compound:svc), .(punct) |
| 153 | Agentlikdan aytishlaricha, Abe asosiy vazirlarni saqlab qoladi va radikal oʻzgarishlardan voz kechishi mumkin. | saqlab | aytishlaricha(parataxis), Abe(nsubj), vazirlarni(obj), qoladi(compound:svc), kechishi(conj), .(punct) |
| 166 | Prezidentlik saylovining birinchi turi butun Chexiya boʻylab 12–13–yanvar kunlari boʻlib oʻtdi. | boʻlib | turi(nsubj), Chexiya(obl), kunlari(obl), oʻtdi(compound:svc), .(punct) |
| 168 | Ular oʻzlari bilan koʻplab tarixiy artefaktlarni olib qaytgan boʻlib, ular Misr institutiga saqlash uchun topshirilgan. | olib | Ular(nsubj), oʻzlari(obl), artefaktlarni(obj), qaytgan(compound:svc), boʻlib(compound:svc), topshirilgan(conj), .(punct) |

### 2c. VerbForm=Conv: HEAD VerbForm, DEPREL va joylashuv (top 30)
Jami: 192
| head VerbForm | DEPREL | joylashuv | soni |
|---|---|---|---|
| ROOT | root | ROOT | 55 |
| Fin | compound:svc | dep<head (oldin) | 33 |
| Fin | advcl | dep<head (oldin) | 33 |
| Part | compound:svc | dep<head (oldin) | 10 |
| yo'q | acl | dep<head (oldin) | 9 |
| yo'q | advcl | dep<head (oldin) | 6 |
| yo'q | case | dep>head (keyin) | 5 |
| Conv | advcl | dep<head (oldin) | 5 |
| Part | advcl | dep<head (oldin) | 4 |
| Fin | ccomp | dep<head (oldin) | 3 |
| Conv | conj | dep>head (keyin) | 3 |
| Conv | compound:svc | dep>head (keyin) | 3 |
| yo'q | compound:svc | dep<head (oldin) | 3 |
| Conv | compound | dep>head (keyin) | 2 |
| yo'q | ccomp | dep<head (oldin) | 2 |
| yo'q | compound | dep>head (keyin) | 2 |
| yo'q | parataxis | dep>head (keyin) | 2 |
| Conv | compound | dep<head (oldin) | 1 |
| yo'q | mark | dep>head (keyin) | 1 |
| Inf | compound:svc | dep<head (oldin) | 1 |
| Fin | mark | dep<head (oldin) | 1 |
| Part | compound | dep<head (oldin) | 1 |
| Fin | compound:lvc | dep<head (oldin) | 1 |
| Fin | advcl | dep>head (keyin) | 1 |
| Fin | conj | dep>head (keyin) | 1 |
| Vnoun | compound:svc | dep<head (oldin) | 1 |
| yo'q | compound:lvc | dep>head (keyin) | 1 |
| yo'q | csubj | dep<head (oldin) | 1 |
| Conv | compound:redup | dep<head (oldin) | 1 |

### 2d. Surface -ib tokenlar: head lemma bo'yicha top 15
-ib bilan tugagan tokenlar jami: 142
| head lemma | jami | head=Conv | head=Fin | head=boshqa | dep oldin | dep keyin |
|---|---|---|---|---|---|---|
| ROOT | 46 | 0 | 0 | 46 | 0 | 0 |
| ol | 6 | 3 | 2 | 1 | 3 | 3 |
| yubor | 6 | 0 | 5 | 1 | 6 | 0 |
| ket | 6 | 0 | 3 | 3 | 6 | 0 |
| bor | 4 | 0 | 4 | 0 | 4 | 0 |
| oʻt | 3 | 0 | 3 | 0 | 3 | 0 |
| ber | 3 | 0 | 3 | 0 | 3 | 0 |
| kel | 3 | 0 | 1 | 2 | 3 | 0 |
| qil | 3 | 0 | 3 | 0 | 3 | 0 |
| chiq | 3 | 2 | 1 | 0 | 2 | 1 |
| qol | 3 | 0 | 2 | 1 | 3 | 0 |
| boʻl | 3 | 0 | 3 | 0 | 3 | 0 |
| tur | 3 | 0 | 3 | 0 | 3 | 0 |
| qoʻy | 2 | 0 | 2 | 0 | 2 | 0 |
| yugur | 2 | 0 | 2 | 0 | 2 | 0 |

## 3. Ko'rinmas va kirill belgilar: UT
| kod | form ichida (token) | text ichida (gap) | form misollari sent_id | text misollari sent_id |
|---|---|---|---|---|
| U+00AD | 2 | 2 | 367, 390 | 367, 390 |
| U+200B | 0 | 0 | - | - |
| U+200C | 0 | 0 | - | - |
| U+200D | 0 | 0 | - | - |
| U+FEFF | 0 | 0 | - | - |
| U+00A0 | 0 | 0 | - | - |
| U+00B4 | 0 | 0 | - | - |

| metrika | qiymat |
|---|---|
| kirill harfli tokenlar | 0 |
| kirill harfli gaplar | 0 |
| kirill + lotin harfli gaplar | 0 |

| sent_id | form | gap |
|---|---|---|

## 4. Lag bo'yicha lemma Jaccard: UT
### treebank
Tasodifiy juftliklar (seed=42): 2000, o'rtacha: 0.014, SE: 0.00076, chegara (o'rtacha + 2*SE): 0.0155. Birinchi yaqinlashgan k: 13.
Qoida: o'rtacha Jaccard <= tasodifiy o'rtacha + 2*SE bo'lsa, 'tasodifiyga yaqin' = da.
| k | juftliklar | o'rtacha Jaccard | tasodifiy o'rtacha | tasodifiyga yaqin |
|---|---|---|---|---|
| 1 | 499 | 0.0244 | 0.014 | yo'q |
| 2 | 498 | 0.0197 | 0.014 | yo'q |
| 3 | 497 | 0.0168 | 0.014 | yo'q |
| 4 | 496 | 0.0206 | 0.014 | yo'q |
| 5 | 495 | 0.0191 | 0.014 | yo'q |
| 6 | 494 | 0.0181 | 0.014 | yo'q |
| 7 | 493 | 0.0194 | 0.014 | yo'q |
| 8 | 492 | 0.0173 | 0.014 | yo'q |
| 9 | 491 | 0.0163 | 0.014 | yo'q |
| 10 | 490 | 0.0196 | 0.014 | yo'q |
| 11 | 489 | 0.0175 | 0.014 | yo'q |
| 12 | 488 | 0.0184 | 0.014 | yo'q |
| 13 | 487 | 0.015 | 0.014 | da |
| 14 | 486 | 0.0182 | 0.014 | yo'q |
| 15 | 485 | 0.0163 | 0.014 | yo'q |
| 16 | 484 | 0.0194 | 0.014 | yo'q |
| 17 | 483 | 0.0183 | 0.014 | yo'q |
| 18 | 482 | 0.0198 | 0.014 | yo'q |
| 19 | 481 | 0.018 | 0.014 | yo'q |
| 20 | 480 | 0.0169 | 0.014 | yo'q |
| 21 | 479 | 0.0187 | 0.014 | yo'q |
| 22 | 478 | 0.0163 | 0.014 | yo'q |
| 23 | 477 | 0.0163 | 0.014 | yo'q |
| 24 | 476 | 0.0182 | 0.014 | yo'q |
| 25 | 475 | 0.0153 | 0.014 | da |
| 26 | 474 | 0.0169 | 0.014 | yo'q |
| 27 | 473 | 0.0164 | 0.014 | yo'q |
| 28 | 472 | 0.0163 | 0.014 | yo'q |
| 29 | 471 | 0.0165 | 0.014 | yo'q |
| 30 | 470 | 0.0184 | 0.014 | yo'q |

### uz_ut-ud-test.conllu
Tasodifiy juftliklar (seed=42): 2000, o'rtacha: 0.014, SE: 0.00076, chegara (o'rtacha + 2*SE): 0.0155. Birinchi yaqinlashgan k: 13.
Qoida: o'rtacha Jaccard <= tasodifiy o'rtacha + 2*SE bo'lsa, 'tasodifiyga yaqin' = da.
| k | juftliklar | o'rtacha Jaccard | tasodifiy o'rtacha | tasodifiyga yaqin |
|---|---|---|---|---|
| 1 | 499 | 0.0244 | 0.014 | yo'q |
| 2 | 498 | 0.0197 | 0.014 | yo'q |
| 3 | 497 | 0.0168 | 0.014 | yo'q |
| 4 | 496 | 0.0206 | 0.014 | yo'q |
| 5 | 495 | 0.0191 | 0.014 | yo'q |
| 6 | 494 | 0.0181 | 0.014 | yo'q |
| 7 | 493 | 0.0194 | 0.014 | yo'q |
| 8 | 492 | 0.0173 | 0.014 | yo'q |
| 9 | 491 | 0.0163 | 0.014 | yo'q |
| 10 | 490 | 0.0196 | 0.014 | yo'q |
| 11 | 489 | 0.0175 | 0.014 | yo'q |
| 12 | 488 | 0.0184 | 0.014 | yo'q |
| 13 | 487 | 0.015 | 0.014 | da |
| 14 | 486 | 0.0182 | 0.014 | yo'q |
| 15 | 485 | 0.0163 | 0.014 | yo'q |
| 16 | 484 | 0.0194 | 0.014 | yo'q |
| 17 | 483 | 0.0183 | 0.014 | yo'q |
| 18 | 482 | 0.0198 | 0.014 | yo'q |
| 19 | 481 | 0.018 | 0.014 | yo'q |
| 20 | 480 | 0.0169 | 0.014 | yo'q |
| 21 | 479 | 0.0187 | 0.014 | yo'q |
| 22 | 478 | 0.0163 | 0.014 | yo'q |
| 23 | 477 | 0.0163 | 0.014 | yo'q |
| 24 | 476 | 0.0182 | 0.014 | yo'q |
| 25 | 475 | 0.0153 | 0.014 | da |
| 26 | 474 | 0.0169 | 0.014 | yo'q |
| 27 | 473 | 0.0164 | 0.014 | yo'q |
| 28 | 472 | 0.0163 | 0.014 | yo'q |
| 29 | 471 | 0.0165 | 0.014 | yo'q |
| 30 | 470 | 0.0184 | 0.014 | yo'q |

## 5. UT: gap tartibi bo'yicha 50 talik bloklar
Bosh harf ulushi: PUNCT bo'lmagan tokenlarda form[0] katta harf. O'rtacha uzunlik: gapdagi barcha tokenlar (punktuatsiya ham) soni.
| blok | gaplar | bosh harfli ulush | o'rtacha uzunlik | PROPN ulushi |
|---|---|---|---|---|
| 1 | 1-50 | 0.1851 | 13.58 | 0.0913 |
| 2 | 51-100 | 0.1838 | 13.18 | 0.0895 |
| 3 | 101-150 | 0.1831 | 11.5 | 0.0765 |
| 4 | 151-200 | 0.1493 | 13.78 | 0.0595 |
| 5 | 201-250 | 0.1358 | 12.26 | 0.0408 |
| 6 | 251-300 | 0.1376 | 11.38 | 0.0439 |
| 7 | 301-350 | 0.1447 | 11.1 | 0.0486 |
| 8 | 351-400 | 0.1326 | 11.12 | 0.0234 |
| 9 | 401-450 | 0.1224 | 10.24 | 0.0039 |
| 10 | 451-500 | 0.1341 | 10.46 | 0.0191 |
