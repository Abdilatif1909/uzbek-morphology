# Schema comparison part 2 (skript chiqishi)

## 1. Takroriy gap s132 / s443
A = s132 (uz_uzudt-ud-test.conllu), B = s443 (uz_uzudt-ud-train.conllu)
| text_equal | token_rows_equal | tree_shape_by_position_equal | dep_triples_multiset_equal | tokens_s132 | tokens_s443 |
|---|---|---|---|---|---|
| True | False | False | False | 8 | 8 |

Yonma-yon token jadvali (A | B):
| # | A id | A form | A lemma | A UPOS | A FEATS | A HEAD | A DEPREL | B id | B form | B lemma | B UPOS | B FEATS | B HEAD | B DEPREL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | yaqinlashib | yaqinlash | NOUN | _ | 2 | advcl | 1 | yaqinlashib | yaqinlash | NOUN | _ | 2 | obl |
| 2 | 2 | qarasa | qara | VERB | Mood=Cnd\|Number=Plur\|Person=3\|VerbForm=Conv | 6 | advcl | 2 | qarasa | qara | VERB | Mood=Cnd\|Number=Plur\|Person=3\|VerbForm=Conv | 6 | advcl |
| 3 | 3 | , | , | PUNCT | _ | 2 | punct | 3 | , | , | PUNCT | _ | 2 | punct |
| 4 | 4 | bir | bir | NUM | _ | 6 | nummod | 4 | bir | bir | NUM | _ | 6 | nummod |
| 5 | 5 | yonayotgan | yon | NOUN | Case=Nom | 6 | amod | 5 | yonayotgan | yon | NOUN | Case=Nom | 6 | acl |
| 6 | 6 | gulxan | gulxan | NOUN | Case=Nom | 0 | root | 6 | gulxan | gulxan | NOUN | Case=Nom | 0 | root |
| 7 | 7 | ekan | ekan | AUX | _ | 6 | cop | 7 | ekan | ekan | AUX | _ | 6 | cop |
| 8 | 8 | . | . | PUNCT | _ | 6 | punct | 8 | . | . | PUNCT | _ | 6 | punct |

## 2. XPOS = `_` tokenlar
### UzUDT
| metrika | qiymat |
|---|---|
| gaplar soni | 14 |
| tokenlar soni | 73 |
| hammasi _ | 4 |
| qisman | 10 |
| sent_id | fayl | _ tokenlar | jami tokenlar | hammasi _ | formlar |
|---|---|---|---|---|---|
| s1 | uz_uzudt-ud-test.conllu | 4 | 4 | True | Shevalarni, saqlash, shevasi, . |
| s2 | uz_uzudt-ud-test.conllu | 19 | 19 | True | Shu, paytgacha, bizda, shevalar, böyicha, tadqiqotlarda, ularning, adabiy, tildan, farqi, qancha, köp, körsatilsa, ,, shuncha, ijobiy, baholanib, kelinmoqda, . |
| s3 | uz_uzudt-ud-test.conllu | 16 | 16 | True | Aslida, bunday, tadqiqotlarda, biror, sheva, yoki, lahjaning, adabiy, tildan, farqidan, oldin, umumiyligini, körsatib, berish, kerak, . |
| s46 | uz_uzudt-ud-test.conllu | 16 | 16 | True | muammolarga, boʻlgan, qarashimiz, va, hal, qilish, usulimiz, oʻxshash, bo'lmaganligidan, ,, koʻp, hallarda, natijasi, oʻxshash, boʻlmaydi, . |
| s54 | uz_uzudt-ud-test.conllu | 4 | 16 | False | taklimakan, choʻli, pomir, togʻlari |
| s55 | uz_uzudt-ud-test.conllu | 2 | 8 | False | 620, ming |
| s106 | uz_uzudt-ud-test.conllu | 1 | 10 | False | bilan |
| s133 | uz_uzudt-ud-test.conllu | 2 | 8 | False | oʻtirgan, ekan |
| s196 | uz_uzudt-ud-test.conllu | 1 | 15 | False | bilan |
| s309 | uz_uzudt-ud-train.conllu | 1 | 20 | False | . |
| s508 | uz_uzudt-ud-train.conllu | 2 | 13 | False | uzoq, zamonlardan |
| s509 | uz_uzudt-ud-train.conllu | 2 | 21 | False | kesar, ekan |
| s520 | uz_uzudt-ud-train.conllu | 1 | 6 | False | hech |
| s550 | uz_uzudt-ud-train.conllu | 2 | 19 | False | qushlariga, qushqach |

### UT
| metrika | qiymat |
|---|---|
| gaplar soni | 500 |
| tokenlar soni | 5930 |
| hammasi _ | 500 |
| qisman | 0 |
| sent_id | fayl | _ tokenlar | jami tokenlar | hammasi _ | formlar |
|---|---|---|---|---|---|
| 1 | uz_ut-ud-test.conllu | 11 | 11 | True | Oʻzbekistonda, yil, boshidan, beri, soliq, tushumlari, qanday, oʻzgargani, tahlil, qilindi, . |
| 2 | uz_ut-ud-test.conllu | 16 | 16 | True | Turkiy, davlatlar, tashkiloti, sammiti, doirasida, Samarqandga, kelgan, davlat, rahbarlarining, rafiqalari, uchun, maxsus, koʻrgazma, tashkil, etildi, . |
| 3 | uz_ut-ud-test.conllu | 22 | 22 | True | Qirgʻiziston, Respublikasi, prezidenti, Sadir, Japarov, 10, -, noyabr, kuni, Turkiy, davlatlar, tashkiloti, Davlat, rahbarlari, kengashi, yigʻilishida, ishtirok, etish, uchun, Oʻzbekistonga, keldi, . |
| 4 | uz_ut-ud-test.conllu | 26 | 26 | True | Ichki, ishlar, vazirligi, ,, “, UzAuto, Motors, ”, AJ, tomonidan, yuqorida, keltirilgan, chora, -, tadbirlar, ijrosi, bajarilishi, hamda, natijasi, boʻyicha, Agentlikka, axborot, kiritib, borilishiga, kelishildi, . |
| 5 | uz_ut-ud-test.conllu | 17 | 17 | True | Tadbirkor, keyingi, yillarda, Yaponiyadan, 100, xil, noyob, gul, navlaridan, olib, kelib, ,, mahalliy, iqlim, sharoitimizga, moslashtirdi, . |
| 6 | uz_ut-ud-test.conllu | 16 | 16 | True | Hisob, -, kitoblarga, koʻra, ,, kamida, 10, mln, Rossiya, fuqarosi, qisqa, muddatli, Shengen, vizasiga, ega, . |
| 7 | uz_ut-ud-test.conllu | 26 | 26 | True | Chilonzor, tumanida, 58, tup, daraxtni, kesib, tashlab, ,, tabiatga, qariyb, 800, mln, soʻmlik, zarar, yetkazgani, uchun, Dream, House, Stroy, kompaniyasi, mansabdorlariga, nisbatan, jinoyat, ishi, ochildi, . |
| 8 | uz_ut-ud-test.conllu | 13 | 13 | True | Soʻnggi, ikki, yil, ichidagi, voqealar, dunyodagi, milliardlab, odamlarning, hayotiga, halokatli, taʼsir, koʻrsatdi, . |
| 9 | uz_ut-ud-test.conllu | 15 | 15 | True | Favqulodda, vaziyatlar, vazirligi, yana, bir, bor, barcha, ota, -, onalardan, farzandlarini, nazoratsiz, qoldirmaslikni, soʻradi, . |
| 10 | uz_ut-ud-test.conllu | 16 | 16 | True | Ispaniya, kutilmaganda, Oʻrtayer, dengizidan, Italiyaga, kirib, kelayotgan, muhojirlarni, oʻziga, qabul, qilish, toʻgʻrisidagi, taklif, bilan, chiqqan, . |
| 11 | uz_ut-ud-test.conllu | 9 | 9 | True | Alloh, taolo, yaqinlashayotgan, Ramazon, hayitini, barchalarimizga, muborak, qilsin, ! |
| 12 | uz_ut-ud-test.conllu | 21 | 21 | True | Vladimir, Zelenskiy, 10, -, noyabr, kuni, Ukraina, Qurolli, kuchlari, Ukraina, janubidagi, 40, dan, ortiq, aholi, punktlarini, ozod, qilganini, maʼlum, qildi, . |
| 13 | uz_ut-ud-test.conllu | 15 | 15 | True | Mamlakatlarimiz, oʻrtasidagi, koʻp, tomonlama, munosabatlarni, rivojlantirish, uchun, birgalikda, salmoqli, ishlar, qilinganini, eʼtirof, etish, lozim, . |
| 14 | uz_ut-ud-test.conllu | 8 | 8 | True | Ammo, Ukraina, Rossiya, Xersonni, jangsiz, topshirishiga, ishonmayapti, . |
| 15 | uz_ut-ud-test.conllu | 16 | 16 | True | Bugun, qardoshim, Rajab, Toyyib, Erdoʻgʻon, Oʻzbekistonning, oliy, darajali, Imom, Al, -, Buxoriy, ordeni, bilan, taqdirlandi, . |
| 16 | uz_ut-ud-test.conllu | 17 | 17 | True | Keyingi, ikki, raundda, Hasanboy, toʻliq, ustunlik, qildi, va, soʻnggi, uch, daqiqalikda, raqibini, nokdaun, holatiga, tushirishga, erishdi, . |
| 17 | uz_ut-ud-test.conllu | 9 | 9 | True | Uyqusizlik, koʻpincha, depressiya, alomatlarini, kuchaytiradi, va, uxlashni, qiyinlashtiradi, . |
| 18 | uz_ut-ud-test.conllu | 12 | 12 | True | Pekin, shahrida, Oʻzbekiston, va, Xitoy, aviatsiya, hukumatlari, oʻrtasida, muzokaralar, boʻlib, oʻtdi, . |
| 19 | uz_ut-ud-test.conllu | 11 | 11 | True | Korxona, jamoasi, yalpi, mahsulotning, kamida, 80, foizini, eksportga, chiqarishni, moʻljallamoqda, . |
| 20 | uz_ut-ud-test.conllu | 22 | 22 | True | Islom, Karimov, fermerlarning, qishloq, xoʻjaligidan, qanday, foyda, koʻrayotgani, ,, yurtimizdagi, yangilanishlar, qishloq, ahli, hayoti, va, tafakkurida, qanday, aks, etayotgani, bilan, qiziqdi, . |
| 21 | uz_ut-ud-test.conllu | 10 | 10 | True | Shu, paytga, qadar, tumanimiz, boʻyicha, 100, kilometrlik, zovurlar, tozalandi, . |
| 22 | uz_ut-ud-test.conllu | 14 | 14 | True | Istiqlol, yillarida, paxta, maydonlari, qisqarib, ,, boshqa, ekinlar, uchun, ajratilgan, maydon, tobora, kengaymoqda, . |
| 23 | uz_ut-ud-test.conllu | 12 | 12 | True | Bu, xalqimiz, ,, ayniqsa, qishloq, aholisining, turmush, darajasini, oshirishga, xizmat, qilmoqda, . |
| 24 | uz_ut-ud-test.conllu | 9 | 9 | True | Keyingi, 25, yil, umrini, ogʻir, rejimli, koloniyada, oʻtkazadi, . |
| 25 | uz_ut-ud-test.conllu | 18 | 18 | True | 46, yoshli, mutaxassis, bunga, qadar, “, Mahalla, ”, xayriya, fondining, Toshkent, shahar, boʻlimiga, boshliq, vazifasida, ishlab, kelayotgandi, . |
| 26 | uz_ut-ud-test.conllu | 13 | 13 | True | “, Ijtimoiy, fikr, ”, markazining, har, bir, soha, boʻyicha, asosiy, vazifalari, belgilandi, . |
| 27 | uz_ut-ud-test.conllu | 18 | 18 | True | Bugungi, kunda, ommaviy, axborot, vositalarisiz, insonlar, hayotini, tasavvur, qilib, boʻlmaydi, va, ularda, axborot, va, soʻz, erkinligi, taʼminlanmoqda, . |
| 28 | uz_ut-ud-test.conllu | 6 | 6 | True | Tuman, rahbarlari, tadbirkorlarga, qasd, qilganmi, ? |
| 29 | uz_ut-ud-test.conllu | 12 | 12 | True | Samarqandda, viloyat, epidemiyaga, qarshi, kurashish, favqulodda, komissiyasining, navbatdagi, yigʻilishi, boʻlib, oʻtdi, . |
| 30 | uz_ut-ud-test.conllu | 7 | 7 | True | Ular, koronavirusga, chalingan, bemorlarni, qabul, qilmaydi, . |
| 31 | uz_ut-ud-test.conllu | 14 | 14 | True | Ulardan, 21, nafari, koronavirus, bilan, ,, 90, nafari, pnevmoniya, bilan, ogʻrigan, bemorlar, edi, . |
| 32 | uz_ut-ud-test.conllu | 9 | 9 | True | Hongkongda, parlament, saylovlari, 4, yilda, bir, marta, oʻtkaziladi, . |
| 33 | uz_ut-ud-test.conllu | 14 | 14 | True | Endi, Abdulla, Tangriyev, bronza, medali, uchun, kechadigan, bahsda, braziliyalik, Rafael, Silvaga, qarshi, kurashadi, . |
| 34 | uz_ut-ud-test.conllu | 16 | 16 | True | KXDR, raisi, Kim, Chen, In, mamlakatda, velosipedchilar, uchun, maxsus, yoʻllar, tarmogʻini, barpo, etishga, koʻrsatma, bergan, . |
| 35 | uz_ut-ud-test.conllu | 12 | 12 | True | Yordamchi, murabbiy, oldingi, bahsni, yaxshilab, tahlil, qildi, va, oʻz, koʻrsatmalarini, aytdi, . |
| 36 | uz_ut-ud-test.conllu | 12 | 12 | True | Qolgan, turlardan, soʻng, futbolchilar, bilan, yangi, shartnomalar, borasida, muzokaralar, olib, boramiz, . |
| 37 | uz_ut-ud-test.conllu | 8 | 8 | True | Kolumbiyada, maktab, avtobusi, 200, metr, balandlikdan, quladi, . |
| 38 | uz_ut-ud-test.conllu | 15 | 15 | True | U, AQSHga, Ukraina, suvereniteti, va, hududiy, yaxlitligini, himoya, qilishda, yordam, bergani, uchun, minnatdorlik, bildirgan, . |
| 39 | uz_ut-ud-test.conllu | 12 | 12 | True | Putin, oʻz, maʼmuriyatiga, poytaxtning, koʻchirilishi, boʻyicha, zarur, tadbirlarni, amalga, oshirishni, buyurgan, . |
| 40 | uz_ut-ud-test.conllu | 18 | 18 | True | Davlatimiz, rahbari, “, Navoiy, ”, erkin, iqtisodiy, zonasidagi, korxonalar, ,, qurilishi, davom, etayotgan, loyihalar, bilan, ham, tanishdi, . |
| 41 | uz_ut-ud-test.conllu | 15 | 15 | True | Barcha, avtosalonlar, avtomobillarni, xaridorlarga, berishni, qayta, tikladi, va, odatiy, tartibda, oʻz, faoliyatini, davom, ettirmoqda, . |
| 42 | uz_ut-ud-test.conllu | 12 | 12 | True | Yigʻilganlar, harbiy, sanʼatkorlar, bilan, joʻr, boʻlib, vatanparvarlikka, yoʻgʻrilgan, qoʻshiqlarni, birga, kuylashdi, . |
| 43 | uz_ut-ud-test.conllu | 6 | 6 | True | Elektron, chiptalarda, belgilangan, chegirmalar, rasmiylashtirilmaydi, . |
| 44 | uz_ut-ud-test.conllu | 10 | 10 | True | Bugun, Toshkentda, MDH, Tashqi, ishlar, vazirlari, kengashining, majlisi, boshlanadi, . |
| 45 | uz_ut-ud-test.conllu | 12 | 12 | True | Jumladan, ,, Toshkentda, terrorizmga, qarshi, kurashga, qaratilgan, qator, hujjatlar, tasdiqlanishi, kutilmoqda, . |
| 46 | uz_ut-ud-test.conllu | 11 | 11 | True | Mamlakatning, 22, yoshli, fuqarosi, Maksim, Arishevni, qidirish, ishlari, davom, etmoqda, . |
| 47 | uz_ut-ud-test.conllu | 12 | 12 | True | U, portlash, paytida, metroda, boʻlgan, hamda, voqeadan, soʻng, aloqaga, chiqmay, qoʻygan, . |
| 48 | uz_ut-ud-test.conllu | 13 | 13 | True | Bu, haqda, Trabzon, shahridagi, namoyishda, Turkiya, prezidenti, Rajab, Toyyib, Erdoʻgʻan, aytib, oʻtdi, . |
| 49 | uz_ut-ud-test.conllu | 12 | 12 | True | Voqea, Chenchjou, shahar, okrugidagi, Susyan, tumanida, taxminan, soat, 17.50da, yuz, bergan, . |
| 50 | uz_ut-ud-test.conllu | 9 | 9 | True | Yana, bir, ayol, shifoxonaga, borish, yoʻlida, olamdan, oʻtgan, . |
| 51 | uz_ut-ud-test.conllu | 6 | 6 | True | Oʻzbekiston, terma, jamoasining, imkoniyati, qanday, ? |
| 52 | uz_ut-ud-test.conllu | 14 | 14 | True | Qirgʻizistonning, Jalolobod, viloyatida, joylashgan, “, Toqtogul, ”, suv, omborida, suv, sathi, kamayib, bormoqda, . |
| 53 | uz_ut-ud-test.conllu | 11 | 11 | True | Hokim, velosipedda, kechki, ovqatdan, qaytayotgan, paytda, kirakash, unga, eʼtiroz, bildirgan, . |
| 54 | uz_ut-ud-test.conllu | 18 | 18 | True | Janubiy, Koreya, hukumati, mamlakat, prezidentiga, tuhfa, qilingan, delikates, qoʻziqorinlarga, javob, tariqasida, Shimoliy, Koreyaga, 200, tonna, mandarin, joʻnatdi, . |
| 55 | uz_ut-ud-test.conllu | 8 | 8 | True | Toshkentda, dzyudo, boʻyicha, Gran-pri, musobaqasi, boʻlib, oʻtmoqda, . |
| 56 | uz_ut-ud-test.conllu | 15 | 15 | True | Shundan, soʻng, Oʻzbekiston, Respublikasi, davlat, madhiyasi, yangradi, va, turnir, rasman, ochiq, deb, eʼlon, qilindi, . |
| 57 | uz_ut-ud-test.conllu | 16 | 16 | True | Saudiya, Arabistoni, podshohligi, oʻzi, yetakchiligidagi, koalitsiya, samolyotlarini, havoda, zapravka, qilishda, Amerika, harbiylari, yordamidan, voz, kechdi, . |
| 58 | uz_ut-ud-test.conllu | 14 | 14 | True | Tadbirni, Respublika, sport, tibbiyoti, ilmiy, -, amaliy, markazi, rahbari, Abdushukur, Sodiqov, ochib, berdi, . |
| 59 | uz_ut-ud-test.conllu | 15 | 15 | True | Mangkhut, toʻfoni, shahar, taraqqiyot, rekordlarini, oʻrnatishni, boshlagandan, beri, kuzatilgan, eng, kuchli, tabiiy, ofat, boʻldi, . |
| 60 | uz_ut-ud-test.conllu | 21 | 21 | True | Anjumanda, Respublika, Maʼnaviyat, va, maʼrifat, markazi, rahbari, Minhojiddin, Mirzo, onlayn, ravishda, ishtirok, etib, ,, tadbirni, kirish, soʻzi, bilan, ochib, berdi, . |
| 61 | uz_ut-ud-test.conllu | 12 | 12 | True | Ammo, ushbu, mahallada, ham, ayrim, hal, etilishi, lozim, boʻlgan, masalalar, mavjud, . |
| 62 | uz_ut-ud-test.conllu | 13 | 13 | True | Bu, holat, aholining, qoʻshni, mahalla, yoki, uzoq, masofadagi, bogʻchalarga, qatnashiga, sabab, boʻlmoqda, . |
| 63 | uz_ut-ud-test.conllu | 15 | 15 | True | Mazkur, oʻquv, -, mashgʻulot, seminari, milliy, sportimiz, kurashning, Yevropa, qitʼasida, yanada, ommalashuviga, xizmat, qiladi, . |
| 64 | uz_ut-ud-test.conllu | 8 | 8 | True | 3, ta, tumanni, bogʻlovchi, koʻprik, bunyod, etildi, . |
| 65 | uz_ut-ud-test.conllu | 11 | 11 | True | Tuman, tibbiyot, birlashmasida, mazkur, tashabbus, boʻyicha, donorlik, aksiyasi, boʻlib, oʻtmoqda, . |
| 66 | uz_ut-ud-test.conllu | 10 | 10 | True | Chunki, davlat, sugʻurta, tashkilotlariga, boʻlgan, ishonch, hamon, yuqoriligicha, qolmoqda, . |
| 67 | uz_ut-ud-test.conllu | 15 | 15 | True | Sanoati, rivojlangan, davlatlarda, sugʻurtaning, Yalpi, ichki, mahsulotdagi, ulushi, 8, -, 10, foizni, tashkil, qiladi, . |
| 68 | uz_ut-ud-test.conllu | 11 | 11 | True | Dunyoning, barcha, davlatlarida, sugʻurta, faoliyati, davlat, tomonidan, qattiq, nazorat, qilinadi, . |
| 69 | uz_ut-ud-test.conllu | 12 | 12 | True | Ulugʻ, mutafakkir, bobomiz, maʼnaviyat, quyoshi, sifatida, millatimiz, qalbida, hamisha, barhayot, yashaydi, . |
| 70 | uz_ut-ud-test.conllu | 12 | 12 | True | Hozirda, bunday, kishilarga, 85, ta, faoliyat, turi, bilan, shugʻullanishga, ruxsat, berilgan, . |
| 71 | uz_ut-ud-test.conllu | 19 | 19 | True | Hukumatga, nisbatan, ishonchsizlik, votumi, haqidagi, qarorni, 50, nafar, deputat, qoʻllab, -, quvvatladi, ,, bir, nafar, parlamentariy, betaraf, qoldi, . |
| 72 | uz_ut-ud-test.conllu | 12 | 12 | True | Ular, esa, televizorga, Wi-Fi, yoki, Bluetooth, simsiz, ulanishi, yordamida, bogʻlanishi, mumkin, . |
| 73 | uz_ut-ud-test.conllu | 12 | 12 | True | Eng, yangi, LGALPHA, 9, protsessori, bozordagi, yetakchi, OLEDTV, televizorlariga, quvvat, qoʻshadi, . |
| 74 | uz_ut-ud-test.conllu | 18 | 18 | True | 2020, -, yil, davomida, milliy, valyutaning, AQSh, dollariga, nisbatan, almashuv, kursi, yil, boshiga, nisbatan, 10,1, foizga, qadrsizlangan, . |
| 75 | uz_ut-ud-test.conllu | 14 | 14 | True | Viratning, rafiqasi, homiladorligi, haqidagi, posti, 2020, -, yilning, eng, mashhur, tvitlaridan, biri, boʻlgan, . |
| 76 | uz_ut-ud-test.conllu | 12 | 12 | True | Rayan, deb, ism, qoʻyilgan, chaqaloqqa, ochilgan, Instagram, sahifasida, 7000, kuzatuvchisi, bor, . |
| 77 | uz_ut-ud-test.conllu | 16 | 16 | True | Pensionerlar, pensiyaning, butun, miqdori, yoki, uning, bir, qismi, plastik, kartaga, oʻtkazilishidan, bosh, tortish, huquqiga, egami, ? |
| 78 | uz_ut-ud-test.conllu | 9 | 9 | True | Bu, haqda, Rossiya, prezidenti, matbuot, xizmati, xabar, berdi, . |
| 79 | uz_ut-ud-test.conllu | 15 | 15 | True | Tashrif, doirasida, Pamela, Spratlen, Samarqand, davlat, universitetiga, borib, ,, rektor, Olimjon, Xolmuhammedov, bilan, uchrashdi, . |
| 80 | uz_ut-ud-test.conllu | 14 | 14 | True | Tashrif, davomida, elchi, Samarqand, tarixiga, bagʻishlangan, “, Afrosiyob, ”, muzeyini, ham, borib, koʻrdi, . |
| 81 | uz_ut-ud-test.conllu | 14 | 14 | True | 97, mahalla, fuqarolar, yigʻinida, otalar, choyxonasi, ,, shaxmat, -, shashka, klubi, tashkil, etildi, . |
| 82 | uz_ut-ud-test.conllu | 5 | 5 | True | Germaniyaga, qarshi, yomon, oʻynamagandik, . |
| 83 | uz_ut-ud-test.conllu | 17 | 17 | True | Oʻzbekiston, xalq, artisti, Mirhosil, Toʻychi, Oripov, 12, -, iyun, ,, juma, kuni, 91, yoshida, vafot, etdi, . |
| 84 | uz_ut-ud-test.conllu | 6 | 6 | True | Video, mashina, oynasidan, telefonga, olingan, . |
| 85 | uz_ut-ud-test.conllu | 9 | 9 | True | Tabiiy, ofat, yuz, bergan, hududlarda, qutqaruv, operatsiyasi, oʻtkazilmoqda, . |
| 86 | uz_ut-ud-test.conllu | 12 | 12 | True | Ularni, aeroportdagi, rentgen, apparatlari, aniqlashi, mushkul, va, xavfsizlik, xizmatlarida, shubha, uygʻotmaydi, . |
| 87 | uz_ut-ud-test.conllu | 11 | 11 | True | Air, France, samolyoti, Parij, -, Tunis, yoʻnalishi, boʻylab, uchayotgan, boʻlgan, . |
| 88 | uz_ut-ud-test.conllu | 14 | 14 | True | Ushbu, koʻrsatkich, bilan, u, AQSH, qimmatli, qogʻozlari, egalari, roʻyxatida, 19, -, oʻrinda, bormoqda, . |
| 89 | uz_ut-ud-test.conllu | 19 | 19 | True | Turli, sabablarga, koʻra, sodir, boʻlgan, yongʻinlarda, 5, nafar, fuqaro, tan, jarohatlari, olgan, va, 1, nafar, fuqaro, halok, boʻlgan, . |
| 90 | uz_ut-ud-test.conllu | 13 | 13 | True | Oʻzbekiston, muftiysi, Usmonxon, Alimov, hazratlari, ham, bugun, bizning, oramizda, fayz, bagʻishlab, oʻtiribdilar, . |
| 91 | uz_ut-ud-test.conllu | 18 | 18 | True | IShID, ekstremistik, guruhi, jahonning, bir, qator, mamlakatlari, va, xalqaro, tashkilotlar, tomonidan, “, terrorchilik, tashkiloti, ”, deb, topilgan, . |
| 92 | uz_ut-ud-test.conllu | 21 | 21 | True | Perulik, sudya, Mario, Gerra, Bonifasio, mamlakat, sobiq, prezidenti, Alexandro, Toledo, va, uning, turmush, oʻrtogʻi, Eliane, Karpni, hibsga, olishga, order, berdi, . |
| 93 | uz_ut-ud-test.conllu | 6 | 6 | True | Kompaniya, qarorga, boʻysunishdan, bosh, tortgan, . |
| 94 | uz_ut-ud-test.conllu | 12 | 12 | True | Kelgusi, mavsum, uchun, Oʻzbekiston, klublariga, 1, +, 2, shaklida, yoʻllanma, ajratilgan, . |
| 95 | uz_ut-ud-test.conllu | 10 | 10 | True | OKMK, ham, Oʻzbekiston, kubogi, sohibi, sifatida, oʻtish, oʻyinlarida, qatnashadi, . |
| 96 | uz_ut-ud-test.conllu | 12 | 12 | True | Neymar, oʻng, oyogʻidagi, mushaklarini, shikastlab, olgan, ,, Mbappening, oʻng, yelkasi, jarohatlangan, . |
| 97 | uz_ut-ud-test.conllu | 13 | 13 | True | Ammo, birgina, klubning, qarshi, ovoz, berishi, taklifning, rad, etilishi, uchun, yetarli, boʻlmaydi, . |
| 98 | uz_ut-ud-test.conllu | 12 | 12 | True | Savdo, -, iqtisodiy, munosabatlarning, barqarorligini, taʼminlash, barchamizning, ustuvor, vazifalarimizdan, biri, hisoblanadi, . |
| 99 | uz_ut-ud-test.conllu | 17 | 17 | True | “, Kamolot, ”, yoshlar, ijtimoiy, harakati, tomonidan, ham, ayni, yoʻnalishda, bir, qator, xayrli, ishlar, amalga, oshirilmoqda, . |
| 100 | uz_ut-ud-test.conllu | 20 | 20 | True | Oʻzbekiston, terma, jamoasi, aʼzolaridan, Sharofiddin, Lutfullayev, ,, Jonibek, Muqimov, ,, Olim, Xudoyqulov, va, Botir, Xoʻjayev, bronza, medal, bilan, taqdirlandi, . |
| 101 | uz_ut-ud-test.conllu | 12 | 12 | True | Mazkur, bahsda, iqtidorli, hujumchimiz, Jasur, Yaxshiboyev, kiyevliklar, darvozasiga, uchta, toʻp, kiritdi, . |
| 102 | uz_ut-ud-test.conllu | 12 | 12 | True | Tashrif, doirasida, jami, 8, milliard, dollarlik, savdo, va, investitsiya, shartnomalari, imzolandi, . |
| 103 | uz_ut-ud-test.conllu | 5 | 5 | True | Jinoyatchilar, tasodifan, qoʻlga, olindi, . |
| 104 | uz_ut-ud-test.conllu | 6 | 6 | True | Direktorlar, oʻqituvchilar, bilan, majlislar, tashkillashtirmoqda, . |
| 105 | uz_ut-ud-test.conllu | 12 | 12 | True | Sanʼat, asarini, -, spektaklni, ,, kinoni, tarbiya, vositasiga, aylantirib, qoʻyishga, qarshiman, . |
| 106 | uz_ut-ud-test.conllu | 10 | 10 | True | Valijon, Umarov, teatr, uchun, qilgan, mehnatlari, evaziga, nima, koʻrdi, ? |
| 107 | uz_ut-ud-test.conllu | 14 | 14 | True | Bizda, haqiqiy, ijodiy, qudratga, ega, boʻlgan, ,, bu, qoliplarga, kirmay, ishlaydigan, rejissyorlar, chetlatiladi, . |
| 108 | uz_ut-ud-test.conllu | 15 | 15 | True | Belorussiya, ,, Mongoliya, ,, Hindiston, ,, Eron, ,, Pokiston, va, Afgʻoniston, kuzatuvchi, maqomiga, ega, . |
| 109 | uz_ut-ud-test.conllu | 15 | 15 | True | 12, yoshli, Varya, Kuznetsova, prezidentdan, Ukraina, prezidenti, Poroshenko, va, Turkiya, rahbari, Erdoʻgʻan, haqida, soʻragan, . |
| 110 | uz_ut-ud-test.conllu | 11 | 11 | True | Odam, choʻkishni, ixtiyor, qilgan, boʻlsa, ,, uni, qutqarishning, imkoni, yoʻq, . |
| 111 | uz_ut-ud-test.conllu | 19 | 19 | True | AQShga, smartfonlar, yetkazib, berish, boʻyicha, 4, -, raqamli, kompaniya, hisoblanuvchi, ZTE, jarima, sifatida, 892, mln, dollar, toʻlab, beradi, . |
| 112 | uz_ut-ud-test.conllu | 13 | 13 | True | Boshida, kallik, alomatlari, paydo, boʻlgani, muhim, muammo, ekanligini, hamma, ham, tan, ololmaydi, . |
| 113 | uz_ut-ud-test.conllu | 12 | 12 | True | Bu, holatga, shifokorlar, asab, va, stress, holatlari, alomati, deb, tashxis, qoʻyishdi, . |
| 114 | uz_ut-ud-test.conllu | 14 | 14 | True | Avvalroq, ,, Toshkent, moliya, institutida, masofaviy, taʼlim, platformasi, ishga, tushirilgani, haqida, xabar, berilgandi, . |
| 115 | uz_ut-ud-test.conllu | 7 | 7 | True | Hozirda, u, Turkiyaning, hukmron, partiyasi, hisoblanadi, . |
| 116 | uz_ut-ud-test.conllu | 6 | 6 | True | Saljuq, Erdoʻgʻanning, qizi, Sumayyaga, uylandi, . |
| 117 | uz_ut-ud-test.conllu | 8 | 8 | True | Baykar, kompaniyasi, vakillari, uning, dafn, marosimida, qatnashgan, . |
| 118 | uz_ut-ud-test.conllu | 14 | 14 | True | Ammo, urush, boshlanganidan, beri, kompaniya, Ukraina, bilan, hamkorlik, qilish, uchun, katta, kuch, sarfladi, . |
| 119 | uz_ut-ud-test.conllu | 14 | 14 | True | Biz, strategik, hamkorlik, qilgan, davlatlar, qatori, mamlakatimiz, taraqqiyotiga, ham, hissa, qoʻshishga, harakat, qilmoqdamiz, . |
| 120 | uz_ut-ud-test.conllu | 9 | 9 | True | Shu, sababli, ,, dronlardan, faqat, razvedka, maqsadida, foydalanilmoqda, . |
| 121 | uz_ut-ud-test.conllu | 16 | 16 | True | Togʻli, Qorabogʻdagi, urushda, ular, hal, qiluvchi, rol, oʻynadi, ,, chunki, Ozarboyjon, havoda, ustunlikka, ega, edi, . |
| 122 | uz_ut-ud-test.conllu | 7 | 7 | True | Ammo, hamkorlik, bu, bilan, toʻxtab, qolmaydi, . |
| 123 | uz_ut-ud-test.conllu | 16 | 16 | True | Taʼlimning, birinchi, yili, talabalar, oʻzbek, tilini, oʻrganadi, va, kasb, -, hunar, taʼlimi, dasturida, yoʻnalish, oladi, . |
| 124 | uz_ut-ud-test.conllu | 8 | 8 | True | Fotosuratlar, National, Geographic, jurnali, saytida, eʼlon, qilindi, . |
| 125 | uz_ut-ud-test.conllu | 11 | 11 | True | U, yetib, kelayotgan, fayllarni, boshlangʻich, hajmining, 10, foizigacha, kichraytirib, beradi, . |
| 126 | uz_ut-ud-test.conllu | 9 | 9 | True | Postga, bildirilgan, izohlarda, ham, turli, fikrlarni, oʻqish, mumkin, . |
| 127 | uz_ut-ud-test.conllu | 11 | 11 | True | Rim, sudi, italiyalik, foydalanuvchilar, uchun, Rossiyaning, Mail.ru, portalini, yopib, qoʻydi, . |
| 128 | uz_ut-ud-test.conllu | 13 | 13 | True | Ushbu, savdo, markazlari, Mira, prospekti, ,, Dekabrchilar, koʻchasi, va, Novoyasenevskiy, prospektida, joylashgan, . |
| 129 | uz_ut-ud-test.conllu | 12 | 12 | True | Velosipedda, yuqori, tezlikda, togʻdan, tushishga, bir, oydan, ortiq, vaqt, tayyorgarlik, koʻrildi, . |
| 130 | uz_ut-ud-test.conllu | 8 | 8 | True | Parizoda, toʻngʻich, qizi, Eʼzozaning, tugʻilgan, kunini, nishonladi, . |
| 131 | uz_ut-ud-test.conllu | 7 | 7 | True | Nahotki, u, insoniy, munosabatlardan, ustun, boʻlsa, ? |
| 132 | uz_ut-ud-test.conllu | 8 | 8 | True | Nima, uchun, kimningdir, hisobiga, mashhurlikka, erishilishi, kerak, ? |
| 133 | uz_ut-ud-test.conllu | 14 | 14 | True | Modernizatsiya, –, zamonaviylashish, ,, ochiqlik, ,, islohotchilik, va, zamonga, hamohang, yashash, maʼnolarini, bildiradi, . |
| 134 | uz_ut-ud-test.conllu | 9 | 9 | True | Ushbu, kitob, aynan, shu, maqsadlarning, roʻyobini, koʻzlab, yozilgan, . |
| 135 | uz_ut-ud-test.conllu | 18 | 18 | True | Birlashmaga, bosh, direktorning, 5, nafar, oʻrinbosari, ,, shu, jumladan, ,, bir, nafar, birinchi, oʻrinbosari, boʻlishiga, ruxsat, berilsin, . |
| 136 | uz_ut-ud-test.conllu | 11 | 11 | True | Tender, savdolari, 2020, -, yilning, birinchi, choragida, eʼlon, qilinishi, mumkin, . |
| 137 | uz_ut-ud-test.conllu | 8 | 8 | True | Respublikaning, baʼzi, tumanlariga, doʻl, yogʻishi, ham, mumkin, . |
| 138 | uz_ut-ud-test.conllu | 8 | 8 | True | Ushbu, jamgʻarma, mablagʻlarni, sakkizta, kasalxonaga, boʻlib, bergan, . |
| 139 | uz_ut-ud-test.conllu | 16 | 16 | True | 11, -, may, kuni, Frankfurt, shahridan, charter, reys, orqali, 168, nafar, yurtdoshimiz, ham, olib, kelindi, . |
| 140 | uz_ut-ud-test.conllu | 17 | 17 | True | Mazkur, holat, yuzasidan, Oʻzbekiston, Respublikasi, JKning, 169, -, moddasi, 2, -, qismi, bilan, jinoyat, ishi, qoʻzgʻatilgan, . |
| 141 | uz_ut-ud-test.conllu | 13 | 13 | True | Raqamli, texnologiyalarning, naqadar, muhimligini, bugungi, pandemiya, sharoiti, ham, yana, bir, bor, isbotladi, . |
| 142 | uz_ut-ud-test.conllu | 11 | 11 | True | Yillar, davomida, masofadan, koʻrsatilmagan, xizmatlar, sanoqli, kunlarda, onlayn, shaklga, oʻtkazildi, . |
| 143 | uz_ut-ud-test.conllu | 11 | 11 | True | Yigʻilishda, mutasaddilar, sohadagi, chora, -, tadbirlar, ijrosi, yuzasidan, hisobot, berdi, . |
| 144 | uz_ut-ud-test.conllu | 8 | 8 | True | Haydovchilar, bunga, ishonib, ,, koʻchaga, chiqib, ketishyapti, . |
| 145 | uz_ut-ud-test.conllu | 8 | 8 | True | Ushbu, hadisda, roʻzador, saharlik, qilishga, targʻib, qilinadi, . |
| 146 | uz_ut-ud-test.conllu | 18 | 18 | True | Qarorga, muvofiq, ,, avval, berilgan, kema, haydovchisi, guvohnomalari, 2020, -, yil, 31, -, dekabrga, qadar, haqiqiy, hisoblanadi, . |
| 147 | uz_ut-ud-test.conllu | 8 | 8 | True | Inson, hayotiga, suiqasd, qilish, eng, ogʻir, jinoyatdir, . |
| 148 | uz_ut-ud-test.conllu | 10 | 10 | True | Toshkent, shahar, IIBB, bedarak, yoʻqolgan, shaxsning, qidiruvida, koʻmak, soʻramoqda, . |
| 149 | uz_ut-ud-test.conllu | 16 | 16 | True | Xitoyning, AQSHdagi, elchixonasi, Pekin, Rossiya, yoki, Ukrainaga, harbiy, yordam, bermaganini, yana, bir, bor, maʼlum, qildi, . |
| 150 | uz_ut-ud-test.conllu | 17 | 17 | True | Shu, kuni, unga, turmush, oʻrtogʻi, Nodira, Haydarova, va, oʻgʻli, Sharofiddin, Daminov, bilan, uchrashuv, tashkil, qilib, berilgan, . |
| 151 | uz_ut-ud-test.conllu | 18 | 18 | True | Oʻzbekiston, Prezidenti, Shavkat, Mirziyoyev, 24, -, iyul, kuni, Turkmaniston, Prezidenti, Gurbanguli, Berdimuhamedov, bilan, telefon, orqali, muloqot, qildi, . |
| 152 | uz_ut-ud-test.conllu | 11 | 11 | True | Dastlab, noqonuniy, qurollangan, jangarilar, guruhi, aniqlangan, hudud, havodan, razvedka, qilindi, . |
| 153 | uz_ut-ud-test.conllu | 15 | 15 | True | Agentlikdan, aytishlaricha, ,, Abe, asosiy, vazirlarni, saqlab, qoladi, va, radikal, oʻzgarishlardan, voz, kechishi, mumkin, . |
| 154 | uz_ut-ud-test.conllu | 16 | 16 | True | Agar, deputatlar, bir, qarorga, kela, olmasalar, ,, unda, ularga, nomzodlardan, biriga, ovoz, berish, imkoniyati, beriladi, . |
| 155 | uz_ut-ud-test.conllu | 16 | 16 | True | “, Yashil, makon, ”, dasturi, doirasida, bahor, mavsumida, 125, million, tup, koʻchat, ekish, reja, qilingan, . |
| 156 | uz_ut-ud-test.conllu | 10 | 10 | True | Moskva, birjasi, oʻzbek, soʻmi, bilan, savdoni, yoʻlga, qoʻyishi, mumkin, . |
| 157 | uz_ut-ud-test.conllu | 15 | 15 | True | Eronda, non, narxining, koʻtarilishi, norozilik, namoyishlariga, sabab, boʻldi, va, natijada, baʼzi, doʻkonlar, yoqib, yuborildi, . |
| 158 | uz_ut-ud-test.conllu | 8 | 8 | True | Bu, haqiqatga, toʻgʻri, kelmaydigan, ,, notoʻgʻri, maʼlumot, . |
| 159 | uz_ut-ud-test.conllu | 16 | 16 | True | Oʻtgan, yilda, tovar, ayirboshlash, 44, foizga, ,, joriy, yil, yetti, oyida, yana, 12, foizga, oshdi, . |
| 160 | uz_ut-ud-test.conllu | 15 | 15 | True | Dam, olish, kunlari, va, bayram, kunlaridagi, ishlar, uchun, kamida, ikki, hissa, miqdorida, haq, toʻlanadi, . |
| 161 | uz_ut-ud-test.conllu | 10 | 10 | True | Inspektorlar, u, yerda, bir, necha, kun, ishlashga, umid, qilmoqda, . |
| 162 | uz_ut-ud-test.conllu | 18 | 18 | True | Biz, u, tomonga, oʻtish, uchun, minimal, shart, -, sharoitlarga, ega, ekanligimizga, ishonamiz, ,, ammo, xavf, juda, yuqori, . |
| 163 | uz_ut-ud-test.conllu | 10 | 10 | True | Mazkur, virus, alomatlari, bilan, yuzlab, odamlar, shifokorlarga, murojaat, qilishmoqda, . |
| 164 | uz_ut-ud-test.conllu | 16 | 16 | True | Asosiysi, ,, bu, jarayonda, xorijda, katta, obroʻ, -, nufuzga, ega, oʻzbekistonliklarning, shaxsiy, tajribasi, inobatga, olinadi, . |
| 165 | uz_ut-ud-test.conllu | 7 | 7 | True | Oʻzbekistonda, Buyuk, Kelajak, ekspert, kengashi, tuzilmoqda, . |
| 166 | uz_ut-ud-test.conllu | 16 | 16 | True | Prezidentlik, saylovining, birinchi, turi, butun, Chexiya, boʻylab, 12, –, 13, –, yanvar, kunlari, boʻlib, oʻtdi, . |
| 167 | uz_ut-ud-test.conllu | 8 | 8 | True | Jang, toʻliqligicha, Bahodir, Jalolovning, ustunligi, ostida, kechdi, . |
| 168 | uz_ut-ud-test.conllu | 17 | 17 | True | Ular, oʻzlari, bilan, koʻplab, tarixiy, artefaktlarni, olib, qaytgan, boʻlib, ,, ular, Misr, institutiga, saqlash, uchun, topshirilgan, . |
| 169 | uz_ut-ud-test.conllu | 14 | 14 | True | Isroil, bilan, murosaga, borgani, uchun, Yosir, Arofat, ham, oʻz, yurtida, tanqid, ostiga, olingan, . |
| 170 | uz_ut-ud-test.conllu | 8 | 8 | True | Sud, jarayonlari, qariyb, 12, oy, davom, etgan, . |
| 171 | uz_ut-ud-test.conllu | 14 | 14 | True | Qizlar, jonlantirish, boʻlimida, medikamentoz, uyqu, holatida, ,, ikkovi, ham, apparatlarsiz, mustaqil, nafas, olmoqda, . |
| 172 | uz_ut-ud-test.conllu | 13 | 13 | True | Aviahalokat, oqibatida, 15, nafar, odam, ,, xususan, ,, samolyot, komandiri, halok, boʻldi, . |
| 173 | uz_ut-ud-test.conllu | 11 | 11 | True | Moskvaning, barcha, yoʻlovchi, yuradigan, koʻchalari, va, hududlari, Wi-Fi, bilan, jihozlanadi, . |
| 174 | uz_ut-ud-test.conllu | 15 | 15 | True | Yomgʻirlar, ,, asosan, ,, qisqa, muddatli, boʻlib, ,, momaqaldiroq, boʻladi, va, shiddatli, shamol, esadi, . |
| 175 | uz_ut-ud-test.conllu | 12 | 12 | True | Ularning, axborot, texnologiyalari, va, kommunikatsiyalarini, oʼrganishga, qiziqishi, ham, buning, yaqqol, dalilidir, . |
| 176 | uz_ut-ud-test.conllu | 21 | 21 | True | Isroil, bosh, vaziri, Binyamin, Netanyaxu, va, sogʻliqni, saqlash, vaziri, Yuliy, Edelshteyn, 19, -, dekabrda, Isroilda, birinchi, boʻlib, koronavirusga, qarshi, emlanishdi, . |
| 177 | uz_ut-ud-test.conllu | 19 | 19 | True | Iroqda, yuz, bergan, qum, boʻronlari, oqibatida, 5, mingdan, ortiq, odam, shifokorlarga, murojaat, qildi, ,, bir, kishi, vafot, etdi, . |
| 178 | uz_ut-ud-test.conllu | 11 | 11 | True | Ammo, toliblar, bu, yerni, olish, uchun, oʻz, kuchini, safarbar, qilmoqda, . |
| 179 | uz_ut-ud-test.conllu | 12 | 12 | True | AQSh, yordamida, mintaqada, yoʻllar, va, poytaxtdan, signal, oladigan, radio, minorasi, qurilgan, . |
| 180 | uz_ut-ud-test.conllu | 18 | 18 | True | Agar, “, Tolibon, ”, qoʻmondonlari, hujum, uyushtirishsa, ,, ular, ,, albatta, ,, bizning, qattiq, qarshiligimizga, duch, kelishadi, . |
| 181 | uz_ut-ud-test.conllu | 9 | 9 | True | Shaharning, Toshkent, viloyati, sanoat, hajmidagi, ulushi, 28, foiz, . |
| 182 | uz_ut-ud-test.conllu | 16 | 16 | True | Bu, yil, 15, ta, loyiha, amalga, oshirilib, ,, yana, 51, milliard, soʻmlik, quvvat, tashkil, etiladi, . |
| 183 | uz_ut-ud-test.conllu | 14 | 14 | True | Yugurish, nafaqat, vazn, tashlashga, ,, balki, tana, va, qalb, uygʻunligiga, erishishga, yordam, beradi, . |
| 184 | uz_ut-ud-test.conllu | 18 | 18 | True | Hordiq, chiqarishning, eng, yaxshi, usullaridan, biri, —, bu, sevimli, musiqani, yoqib, ,, goʻzal, manzaralardan, bahramand, boʻlib, yugurish, . |
| 185 | uz_ut-ud-test.conllu | 11 | 11 | True | Oliy, sud, ushbu, hukmni, oʻzgarishsiz, qoldirdi, va, hukm, kuchga, kirdi, . |
| 186 | uz_ut-ud-test.conllu | 14 | 14 | True | 9, -, mart, kuni, ekspeditsiya, vakillari, tomonidan, yana, 4, dona, mis, tanga, topilgan, . |
| 187 | uz_ut-ud-test.conllu | 11 | 11 | True | Bu, haqda, Tehron, universitetining, geofizika, institutidagi, seysmologik, markaz, xabar, berdi, . |
| 188 | uz_ut-ud-test.conllu | 19 | 19 | True | Germaniyaning, Bavariya, federal, yerida, ikkita, yoʻlovchi, poyezdi, toʻqnashib, ketishi, oqibatida, bir, nechta, vagonlar, temir, yoʻl, izidan, chiqib, ketgan, . |
| 189 | uz_ut-ud-test.conllu | 18 | 18 | True | Shimoliy, Koreya, oʻzi, uchun, zarur, boʻlgan, xorijiy, valyutada, daromad, ,, Janubiy, Koreya, esa, arzon, ishchi, kuchi, olgan, . |
| 190 | uz_ut-ud-test.conllu | 12 | 12 | True | Barcha, istovchilar, qandli, diabet, boʻyicha, zarur, maslahat, va, tashxis, yordamini, olishdi, . |
| 191 | uz_ut-ud-test.conllu | 10 | 10 | True | Avtobuslar, harakatlanish, uchun, yagona, jamoat, transport, turi, boʻlib, qoladi, . |
| 192 | uz_ut-ud-test.conllu | 12 | 12 | True | Elektr, energiyasi, uzilishi, birgina, Argentinaning, oʻzida, 48, million, kishiga, taʼsir, koʻrsatgan, . |
| 193 | uz_ut-ud-test.conllu | 15 | 15 | True | Ammo, Suriyadagi, oʻn, yillik, urush, tufayli, gaz, quvurlari, va, nasos, stansiyalari, oʻz, faoliyatini, toʻxtatgan, . |
| 194 | uz_ut-ud-test.conllu | 10 | 10 | True | Buyuk, Britaniya, meteorologiya, xizmati, yangi, harorat, rekordini, qayd, etdi, . |
| 195 | uz_ut-ud-test.conllu | 11 | 11 | True | Nizom, 2023, -, yil, 1, -, yanvarga, qadar, amal, qiladi, . |
| 196 | uz_ut-ud-test.conllu | 21 | 21 | True | Mazkur, qoʻmitaga, rahbarlik, qilish, kishidan, katta, bilim, ,, hayotiy, tajriba, ,, mulohazakorlik, ,, qatʼiyat, ,, tashabbuskorlik, va, shijoatni, talab, qiladi, . |
| 197 | uz_ut-ud-test.conllu | 13 | 13 | True | Bugungi, kunda, mazkur, 12, ta, aholi, punkti, barqaror, elektr, energiyasi, bilan, taʼminlandi, . |
| 198 | uz_ut-ud-test.conllu | 18 | 18 | True | Oʻzbekistonga, aholini, emlash, uchun, olib, kelinadigan, “, Sputnik, V, ”, vaksinasining, yarmini, vatandoshimiz, tadbirkor, Alisher, Usmonov, moliyalashtirdi, . |
| 199 | uz_ut-ud-test.conllu | 19 | 19 | True | Rejissor, Rustam, Meliyev, tomonidan, suratga, olingan, “, Maqsad, ”, filmining, premyerasidan, avval, OAVlari, uchun, matbuot, anjumani, boʻlib, oʻtadi, . |
| 200 | uz_ut-ud-test.conllu | 8 | 8 | True | Hukumatning, ayrim, qarorlariga, oʻzgartirish, va, qoʻshimchalar, kiritildi, . |
| 201 | uz_ut-ud-test.conllu | 12 | 12 | True | Avvaliga, oʻzbek, jamoasi, Oliy, xokkey, ligasida, (, OXL, ), debyut, qiladi, . |
| 202 | uz_ut-ud-test.conllu | 17 | 17 | True | Ziyoratchilarimiz, uchun, Makka, va, Madina, shaharlarida, yaratilgan, shart, -, sharoitlar, va, boshqa, qulayliklar, haqida, koʻp, gapirildi, . |
| 203 | uz_ut-ud-test.conllu | 13 | 13 | True | Keyinroq, bu, ayol, komaga, tushgani, va, shifokorlarning, xulosasi, xato, ekani, maʼlum, boʻlgan, . |
| 204 | uz_ut-ud-test.conllu | 18 | 18 | True | 50, mingdan, ziyod, inson, qatnashgan, keng, koʻlamli, tadqiqot, shunday, xulosa, bilan, yakunlangan, ,, deb, xabar, berdi, BBC, . |
| 205 | uz_ut-ud-test.conllu | 13 | 13 | True | Toshkent, viloyatida, sodir, boʻlgan, mudhish, avtohalokat, natijasida, bir, necha, shaxslar, vafot, etdi, . |
| 206 | uz_ut-ud-test.conllu | 17 | 17 | True | Ayni, chogʻda, olim, mazkur, maʼlumotlar, rasmiy, emasligi, ,, sababi, davlat, miqyosida, bunday, statistika, yuritilmasligini, aytib, oʻtgan, . |
| 207 | uz_ut-ud-test.conllu | 14 | 14 | True | Milliy, olimpiya, qoʻmitasida, Oʻzbekiston, shaxmat, federatsiyasining, navbatdan, tashqari, hisobot, -, saylov, konferensiyasi, oʻtkazildi, . |
| 208 | uz_ut-ud-test.conllu | 9 | 9 | True | Bugun, oʻzimni, Amerika, karnavallarida, qatnashayotgandek, his, qildim, ochigʻi, . |
| 209 | uz_ut-ud-test.conllu | 11 | 11 | True | Mirzaobod, tumanida, Sirdaryo, viloyati, iqtisodiyotini, rivojlantirishga, doir, loyihalar, taqdimoti, oʻtkazildi, . |
| 210 | uz_ut-ud-test.conllu | 17 | 17 | True | Yakunda, bokschilar, 6, ta, oltin, ,, 4, ta, kumush, va, 3, ta, bronza, medallarini, qoʻlga, kiritishgan, . |
| 211 | uz_ut-ud-test.conllu | 20 | 20 | True | Suriyaning, Aleppo, shahrida, jangarilarning, oʻqqa, tutilishi, oqibatida, 28, nafar, tinch, aholi, halok, boʻldi, ,, yana, 56, kishi, jarohat, oldi, . |
| 212 | uz_ut-ud-test.conllu | 10 | 10 | True | Internet, tarmogʻida, yangi, video, aksariyat, haydovchilarning, eʼtiborini, tortgani, aniq, . |
| 213 | uz_ut-ud-test.conllu | 10 | 10 | True | Markaziy, Kengash, binosida, muntazam, tarzda, dezinfeksiya, tadbirlari, amalga, oshirilmoqda, . |
| 214 | uz_ut-ud-test.conllu | 12 | 12 | True | Samarqand, viloyatida, oʻtkazilgan, ommaviy, qabullar, doirasida, sud, majlislari, ham, tashkil, qilindi, . |
| 215 | uz_ut-ud-test.conllu | 11 | 11 | True | Bunga, esa, tojik, chegarachilari, ham, qirgʻiz, chegarachilariga, qarata, oʻq, uzgan, . |
| 216 | uz_ut-ud-test.conllu | 9 | 9 | True | Unda, ekspertlar, guruhi, tanlovning, 13, nafar, gʻoliblarini, aniqlaydi, . |
| 217 | uz_ut-ud-test.conllu | 29 | 29 | True | Tadbirda, deputatlar, ,, senatorlar, ,, vazirlik, ,, idora, ,, taʼlim, muassasalari, rahbarlari, ,, diniy, tashkilotlar, ,, OAV, va, fuqarolik, jamiyatining, boshqa, institutlari, ,, diplomatik, korpus, vakillari, ishtirok, etdi, . |
| 218 | uz_ut-ud-test.conllu | 11 | 11 | True | Maydon, markazida, toʻpni, egallab, olgan, vakillarimiz, kombinatsiyalar, evaziga, hisobni, ochdi, . |
| 219 | uz_ut-ud-test.conllu | 10 | 10 | True | “, Omikron, ”, ning, xususiyatlari, haqida, yaxshi, maʼlumotlar, mavjud, . |
| 220 | uz_ut-ud-test.conllu | 7 | 7 | True | Film, ahmoqona, tortishuv, haqida, hikoya, qiladi, . |
| 221 | uz_ut-ud-test.conllu | 13 | 13 | True | Ushbu, nizomga, haydovchilarning, alkogolli, ichimliklar, taʼsiridan, mast, holatda, ekanligini, aniqlash, tartibi, kiritildi, . |
| 222 | uz_ut-ud-test.conllu | 5 | 5 | True | Togʻli, hududlarda, yogʻingarchilik, kutilmaydi, . |
| 223 | uz_ut-ud-test.conllu | 13 | 13 | True | Aslida, insof, halollik, ,, toʻgʻrilik, ,, adolatlilik, kabi, xislatlarning, asosini, tashkil, etadi, . |
| 224 | uz_ut-ud-test.conllu | 9 | 9 | True | Forum, beshta, sessiya, doirasida, oʻz, ishini, davom, ettiradi, . |
| 225 | uz_ut-ud-test.conllu | 13 | 13 | True | “, Huquqiy, axborot, ”, kanali, uning, mazmun, -, mohiyatiga, qisqacha, izoh, berdi, . |
| 226 | uz_ut-ud-test.conllu | 19 | 19 | True | Muzokaralar, chogʻida, afgʻon, xalqining, oʻz, taqdirini, oʻzi, hal, qilishi, va, oʻz, kelajagini, qurish, huquqi, yana, bir, bor, taʼkidlandi, . |
| 227 | uz_ut-ud-test.conllu | 10 | 10 | True | “, Apple, ”, ilgari, smartfonlar, ishlab, chiqarishda, titandan, foydalanmagan, . |
| 228 | uz_ut-ud-test.conllu | 20 | 20 | True | Akademik, litseylarga, kirish, imtihonlari, joriy, yilning, 26, -, 28, -, avgust, kunlari, Davlat, test, markazi, tomonidan, maxsus, pavilyonlarda, oʻtkaziladi, . |
| 229 | uz_ut-ud-test.conllu | 12 | 12 | True | Buxoro, va, Xorazm, viloyatlarida, yer, sotish, bilan, bogʻliq, firibgarlik, holatlari, aniqlandi, . |
| 230 | uz_ut-ud-test.conllu | 7 | 7 | True | Bogʻ, markazida, 15, metrli, archa, oʻrnatilmoqda, . |
| 231 | uz_ut-ud-test.conllu | 16 | 16 | True | Masalan, ,, talabalar, va, kollej, oʻquvchilari, guvohnomalarini, koʻrsatsa, ,, ularga, 25, foizlik, chegirma, taqdim, etiladi, . |
| 232 | uz_ut-ud-test.conllu | 8 | 8 | True | Epidemiya, davrida, vaziyat, har, tomonlama, oʻrganib, chiqildi, . |
| 233 | uz_ut-ud-test.conllu | 15 | 15 | True | Yangi, birja, tovarining, boshlangʻich, narxi, mahsulotning, 100, kilogrammi, uchun, 600, ming, soʻmni, tashkil, etadi, . |
| 234 | uz_ut-ud-test.conllu | 9 | 9 | True | Yangi, Zelandiyada, bir, kunda, toʻrtta, zilzila, yuz, berdi, . |
| 235 | uz_ut-ud-test.conllu | 8 | 8 | True | Bu, tadbirkorlikka, amaliy, koʻmak, berish, imkonini, beradi, . |
| 236 | uz_ut-ud-test.conllu | 10 | 10 | True | Zangiota, tumanida, davlat, xizmatlari, markazi, yangi, binosi, foydalanishga, topshirildi, . |
| 237 | uz_ut-ud-test.conllu | 9 | 9 | True | Sohada, bozor, mexanizmlarini, tatbiq, etish, ham, zamon, talabi, . |
| 238 | uz_ut-ud-test.conllu | 11 | 11 | True | Suv, tejovchi, texnologiyalarni, keng, joriy, qilish, sohadagi, eng, asosiy, vazifadir, . |
| 239 | uz_ut-ud-test.conllu | 9 | 9 | True | Yigʻilishda, muhokama, qilingan, masalalar, boʻyicha, mutasaddilar, hisobot, berdi, . |
| 240 | uz_ut-ud-test.conllu | 21 | 21 | True | Har, yili, mamlakatimiz, qariyb, 3,5, mln, tonna, paxta, xom, ashyosi, va, 1, -, 1,2, mln, tonna, paxta, tolasi, ishlab, chiqaradi, . |
| 241 | uz_ut-ud-test.conllu | 13 | 13 | True | Tadbir, doirasida, yozuvchi, ,, shoir, va, rassomlar, bilan, ijodiy, suhbatlar, boʻlib, oʻtadi, . |
| 242 | uz_ut-ud-test.conllu | 9 | 9 | True | Tabiiyki, ,, ushbu, manzara, hech, kimga, yoqqani, yoʻq, . |
| 243 | uz_ut-ud-test.conllu | 7 | 7 | True | Soʻz, ,, til, benihoya, buyuk, qudratdir, . |
| 244 | uz_ut-ud-test.conllu | 10 | 10 | True | Sohibqiron, tigʻi, yetmagan, joylarni, Navoiy, shu, tilda, zabt, etgan, . |
| 245 | uz_ut-ud-test.conllu | 9 | 9 | True | Bu, bolalarga, anʼanaviy, bogʻchalardagidek, sharoitda, tarbiyalanish, imkonini, beradi, . |
| 246 | uz_ut-ud-test.conllu | 15 | 15 | True | Xalqaro, xayriya, marafonida, tajribali, sportchilar, bilan, bir, qatorda, yangi, yuguruvchilar, ham, ishtirok, etishi, mumkin, . |
| 247 | uz_ut-ud-test.conllu | 10 | 10 | True | Mazkur, ansamblga, Tojikiston, xalq, artisti, A., Abdurashidov, asos, solgan, . |
| 248 | uz_ut-ud-test.conllu | 11 | 11 | True | Belarus, Respublikasi, Prezidenti, Aleksandr, Lukashenkoning, mamlakatimizga, rasmiy, tashrifi, davom, etmoqda, . |
| 249 | uz_ut-ud-test.conllu | 14 | 14 | True | Hozirgi, kunda, Mehribonlik, uyida, 131, nafar, 4, -, 16, yoshgacha, boʻlgan, bolalar, tarbiyalanmoqda, . |
| 250 | uz_ut-ud-test.conllu | 8 | 8 | True | Loyihalarning, umumiy, portfeli, 7, milliard, dollarga, yetmoqda, . |
| 251 | uz_ut-ud-test.conllu | 16 | 16 | True | Doimiy, gʻala, -, gʻovur, ,, toʻlib, -, toshgan, peshtaxtalar, ,, mahsulotlarning, oʻziga, xos, qorishiq, isi, … |
| 252 | uz_ut-ud-test.conllu | 17 | 17 | True | Rejissyorning, peshonasi, tirishayotganini, koʻrgan, bozorqoʻm, koʻmakka, keldi, ,, ammo, odatiga, koʻra, yalangʻoch, bepisandlik, bilan, gʻudranib, qoʻydi, : |
| 253 | uz_ut-ud-test.conllu | 13 | 13 | True | Koʻz, oldi, qorongʻilashib, ketayotgan, Davronning, yuragi, hapriqib, ,, koʻksiga, sigʻmay, qolayotgandek, edi, . |
| 254 | uz_ut-ud-test.conllu | 16 | 16 | True | Voqealarning, keyingi, rivoji, anchayin, chalkash, ,, ularning, talqini, ham, shunga, yarasha, bir-biridan, keskin, farq, qiladi, . |
| 255 | uz_ut-ud-test.conllu | 16 | 16 | True | Roʻyxatning, jiddiy, kamchiliklari, haqida, gapirar, ekanmiz, ,, avtorning, mehnatga, notoʻgʻri, munosabatini, alohida, qayd, qilmasdan, oʻtolmaymiz, ! |
| 256 | uz_ut-ud-test.conllu | 26 | 26 | True | Nosirov, qabulxonada, hurmat, yuzasidan, oʻrnidan, turgan, yordamchisi, —, yigirma, ikki, yoshlardagi, baland, boʻyli, ,, xushqomat, ,, juda, nozik, qizga, salom, berib, ,, kabinetiga, kirib, ketdi, . |
| 257 | uz_ut-ud-test.conllu | 9 | 9 | True | Qalandarov, soyada, oʻsganligidan, tashqari, ,, erkaroq, rais, koʻrinadi, . |
| 258 | uz_ut-ud-test.conllu | 7 | 7 | True | Dunyoda, tish, sugʻurtirishdan, yomon, azob, yoʻq, . |
| 259 | uz_ut-ud-test.conllu | 12 | 12 | True | Oʻzingga, qiyin, boʻladi, :, uchta, bolang, bor, ,, qoʻlingda, hunaring, yoʻq, … |
| 260 | uz_ut-ud-test.conllu | 9 | 9 | True | Nega, maʼlum, qilmadingiz, ,, ayangizning, koʻzlagan, qizlari, bormi, ? |
| 261 | uz_ut-ud-test.conllu | 9 | 9 | True | Suxsurov, baland, ,, Yusuf, undan, pastroq, xurrak, tortmoqda, . |
| 262 | uz_ut-ud-test.conllu | 7 | 7 | True | Salom, ,, Hamrobuvi, xola, ,, yaxshimisiz, ? |
| 263 | uz_ut-ud-test.conllu | 13 | 13 | True | Kimsan, Qoraboyev, qoʻgʻirchoqdekkina, qizchasi, Lolani, yetaklab, ,, xotini, bilan, ajrashgani, sudga, ketayotibdi, . |
| 264 | uz_ut-ud-test.conllu | 7 | 7 | True | Shuncha, ziyrakliging, bilan, nahot, shuni, payqamasang, ! |
| 265 | uz_ut-ud-test.conllu | 11 | 11 | True | Axir, ,, Inobat, xursand, boʻlib, emas, ,, yigʻlab, ketayotibdi-ku, !, .. |
| 266 | uz_ut-ud-test.conllu | 13 | 13 | True | Unga, na, yonidagi, odamlarning, yolvorishi, kor, qilar, edi, ,, na, kontrolyorning, poʻpisasi, . |
| 267 | uz_ut-ud-test.conllu | 14 | 14 | True | Abdulhakimning, qiziga, usta, Mavlonning, oʻgʻli, bir, hovuch, mayiz, berganini, oʻz, koʻzim, bilan, koʻrganman, . |
| 268 | uz_ut-ud-test.conllu | 9 | 9 | True | Boʻyga, yetib, qolgan, qizlarini, maktabga, yuborgan, otalarga, hayronman, … |
| 269 | uz_ut-ud-test.conllu | 11 | 11 | True | Men, sizga, aytsam, ,, mulla, Norqoʻzi, ,, gap, paranjida, emas, . |
| 270 | uz_ut-ud-test.conllu | 8 | 8 | True | Ammo, men, kelguncha, seni, yolgʻiz, tashlab, ketmasin, . |
| 271 | uz_ut-ud-test.conllu | 14 | 14 | True | Birpasda, tom, ,, devor, ustlari, ,, ichki, -, tashqi, hovlining, yuzi, odamga, toʻldi, . |
| 272 | uz_ut-ud-test.conllu | 9 | 9 | True | —, Ha, ,, bu, kishining, xotini, mayiz, yemagan, ! |
| 273 | uz_ut-ud-test.conllu | 9 | 9 | True | Jiyanim, meni, tanishtirgandan, keyin, mehmonni, mehmonxonaga, olib, bordim, . |
| 274 | uz_ut-ud-test.conllu | 11 | 11 | True | Machitning, ichini, ,, atrofini, qaradim, ,, odamlardan, soʻroqladim, –, yoʻq, . |
| 275 | uz_ut-ud-test.conllu | 13 | 13 | True | Oʻgʻlimning, oʻzi, hushyor, bola, ,, gʻalati, -, gʻalati, paytlarni, topgan, boʻlsa, kerak, . |
| 276 | uz_ut-ud-test.conllu | 19 | 19 | True | Hamma, toʻzidi, :, xotinlardan, biri, uning, sallasini, oldi, ,, biri, chakmoniga, qoʻl, uzatdi, ,, biri, mahsisini, tortgani, chogʻlandi, … |
| 277 | uz_ut-ud-test.conllu | 8 | 8 | True | Yuzta, qoʻy, ,, davlatimning, yarmini, bersam, borasanmi, ? |
| 278 | uz_ut-ud-test.conllu | 8 | 8 | True | Unsin, dodxodan, darrov, yuzini, berkitganicha, chiqib, ketdi, . |
| 279 | uz_ut-ud-test.conllu | 12 | 12 | True | Shamol, hamon, guvillar, ,, yaydoq, daraxtlarning, shoxida, chiyillar, ,, gʻuvillar, edi, . |
| 280 | uz_ut-ud-test.conllu | 17 | 17 | True | Doktorxona, deganda, Sotiboldining, koʻz, oldiga, izvosh, va, oq, podshoning, surati, solingan, 25, soʻmlik, pul, kelar, edi, . |
| 281 | uz_ut-ud-test.conllu | 7 | 7 | True | Toshbaqa, bilan, tuxum, koʻzdan, gʻoyib, boʻldi, . |
| 282 | uz_ut-ud-test.conllu | 6 | 6 | True | Bu, tovush, hammayoqni, larzaga, keltirdi, . |
| 283 | uz_ut-ud-test.conllu | 14 | 14 | True | Xon, talay, vaqtdan, keyin, hushiga, kelib, koʻzini, ochdi, va, oʻzini, oʻz, hujrasida, koʻrdi, . |
| 284 | uz_ut-ud-test.conllu | 14 | 14 | True | Munozara, va, muzokaralardan, keyin, zvenoga, boshliq, qilib, yetmish, bir, yashar, Toʻxtabuvi, Sarimsoqova, saylandi, . |
| 285 | uz_ut-ud-test.conllu | 13 | 13 | True | Turobjon, ikki, kosa, ichdi, ,, xotini, esa, hanuz, bir, kosani, yarimlatolmas, edi, . |
| 286 | uz_ut-ud-test.conllu | 7 | 7 | True | Anchadan, keyin, darchadan, xira, shuʼla, tushdi, . |
| 287 | uz_ut-ud-test.conllu | 7 | 7 | True | Tom, orqasida, xoʻroz, qanot, qoqib, qichqirdi, . |
| 288 | uz_ut-ud-test.conllu | 10 | 10 | True | Kampir, tong, qorongʻisida, xamir, qilgani, turib, hoʻkizidan, xabar, oldi, . |
| 289 | uz_ut-ud-test.conllu | 12 | 12 | True | Ertasiga, ellikboshi, Qobil, boboni, boshlab, qaynatasi, Egamberdi, paxtafurushning, oldiga, olib, bordi, . |
| 290 | uz_ut-ud-test.conllu | 8 | 8 | True | Qutbiddinovga, ovchi, oshnasi, ikkita, tustovuq, inʼom, qildi, . |
| 291 | uz_ut-ud-test.conllu | 9 | 9 | True | Lekin, men, ham, maqola, yozishga, yoʻqman, ,, birodar, . |
| 292 | uz_ut-ud-test.conllu | 13 | 13 | True | Hamidaning, boshi, ogʻirlashib, ketdi, ;, ikki, marta, sekin, ,, ogʻzini, ochmasdan, esnadi, . |
| 293 | uz_ut-ud-test.conllu | 10 | 10 | True | Xizmatchi, daftar, -, qalam, keltirib, ,, sanʼatkorning, oldiga, qoʻydi, . |
| 294 | uz_ut-ud-test.conllu | 14 | 14 | True | Miltiqlar, taxt, ,, otlar, tayyor, ,, lekin, kimningdir, qush, olib, kelishini, kutishar, edi, . |
| 295 | uz_ut-ud-test.conllu | 9 | 9 | True | Oʻn, besh, kunlik, sinovdan, keyin, traktorchi, nomini, oldim, . |
| 296 | uz_ut-ud-test.conllu | 11 | 11 | True | Maʼrifatxonga, juda, ixlosmand, ekan, ,, bu, taklifni, darrov, qabul, qildi, . |
| 297 | uz_ut-ud-test.conllu | 10 | 10 | True | Toʻrga, Asqar, ota, bilan, oʻrta, yoshlardagi, ikki, xotinni, oʻtqazishdi, . |
| 298 | uz_ut-ud-test.conllu | 9 | 9 | True | Shoshmang, ,, opajon, ,, men, sizga, tushuntirib, beray, . |
| 299 | uz_ut-ud-test.conllu | 11 | 11 | True | Bular, qumtepadan, tushib, ,, talay, yoʻl, yurguncha, ham, jim, borishdi, . |
| 300 | uz_ut-ud-test.conllu | 12 | 12 | True | Qirgʻoqqa, yaqin, yerda, toʻrt, qoziq, ustida, kattakon, bir, qayiq, turar, edi, . |
| 301 | uz_ut-ud-test.conllu | 15 | 15 | True | Asqar, ota, borib, sagʻananing, bosh, tomoniga, choʻkka, tushdi, va, baland, ovoz, bilan, Qurʼon, oʻqidi, . |
| 302 | uz_ut-ud-test.conllu | 11 | 11 | True | Zuhraning, koʻzlari, yumuq, ,, qalin, kipriklari, orasidan, yosh, sizar, edi, . |
| 303 | uz_ut-ud-test.conllu | 12 | 12 | True | —, Yolgʻizlikning, oʻzi, bir, tutqunlik, emasmi, ?, —, dedi, Samijon, kulib, . |
| 304 | uz_ut-ud-test.conllu | 12 | 12 | True | Bir, kuni, qattiq, yomgʻir, yogʻib, ,, qishdan, qolgan, qorni, eritib, yubordi, . |
| 305 | uz_ut-ud-test.conllu | 7 | 7 | True | Hikmat, buva, xatni, nevarasidan, berib, yubordi, . |
| 306 | uz_ut-ud-test.conllu | 10 | 10 | True | Buni, mahallada, Karim, otadan, boshqa, hech, kim, bilmay, qoldi, . |
| 307 | uz_ut-ud-test.conllu | 11 | 11 | True | Oradan, koʻp, oʻtmay, choyxoʻrlardan, biri, qiziq, bir, gap, topib, keldi, . |
| 308 | uz_ut-ud-test.conllu | 13 | 13 | True | Koʻk, yuzida, suzib, yurgan, bulut, parchalari, oftobni, bir, zumda, yuz, koʻyga, solyapti, . |
| 309 | uz_ut-ud-test.conllu | 9 | 9 | True | Hamshira, Mastura, bilan, uning, eriga, xabar, bergani, ketdi, . |
| 310 | uz_ut-ud-test.conllu | 10 | 10 | True | Paxta, bayramini, yor, -, joʻralar, bilan, Guliston, rayonida, oʻtkazdik, . |
| 311 | uz_ut-ud-test.conllu | 12 | 12 | True | Akramjonni, bir, nav, quchoqlagan, boʻldim, ,, juvonga, esa, qoʻlimning, uchini, berdim, . |
| 312 | uz_ut-ud-test.conllu | 11 | 11 | True | Shoirlarimiz, ,, sanʼatchilarimiz, mana, shundoq, yoʻqlab, kelishsa, ,, qandoq, yaxshi, ! |
| 313 | uz_ut-ud-test.conllu | 7 | 7 | True | Hammasini, rais, temir, sandiqqa, solib, qoʻygan, . |
| 314 | uz_ut-ud-test.conllu | 10 | 10 | True | Tegirmon, buning, qoʻliga, oʻtgandan, beri, yaxshi, daromad, beradigan, boʻldi, . |
| 315 | uz_ut-ud-test.conllu | 21 | 21 | True | Bir, shoir, bilan, bir, rejissyor, kolxoz, hayotidan, kartina, yaratmoqchi, boʻlishadi, ,, kolxozga, kelib, bir, yarim, oymi, ,, ikki, oymi, turishadi, . |
| 316 | uz_ut-ud-test.conllu | 10 | 10 | True | Boʻlajak, kinokomediya, haqidagi, xushchaqchaq, suhbat, yarim, kechagacha, davom, etdi, . |
| 317 | uz_ut-ud-test.conllu | 14 | 14 | True | Qargʻalarning, qagʻillashi, Gʻanijonga, sovuqni, va, yoʻl, boʻyida, oʻtirib, qoʻlini, koʻtargan, haligi, kishini, eslatdi, . |
| 318 | uz_ut-ud-test.conllu | 6 | 6 | True | Hamroyev, qoʻyin, daftariga, nimalarnidir, yozdi, . |
| 319 | uz_ut-ud-test.conllu | 7 | 7 | True | Maktabda, shunaqa, narsalarni, oʻrgatmasa, nimani, oʻrgatadi, ? |
| 320 | uz_ut-ud-test.conllu | 10 | 10 | True | Orziqul, Hojini, koridorning, oxiridagi, eshikka, —, oʻzining, boʻlmasiga, boshladi, . |
| 321 | uz_ut-ud-test.conllu | 11 | 11 | True | Sharofatxonning, otasi, Samandar, aka, ilgaridan, ot, chiqargʻon, bir, savdogar, edi, . |
| 322 | uz_ut-ud-test.conllu | 10 | 10 | True | Bir, kun, eshonnikida, katta, va, qizgʻin, bir, zikr, boʻldi, . |
| 323 | uz_ut-ud-test.conllu | 14 | 14 | True | Qumribush, kutilmagan, bu, gapdan, oqardi, ,, koʻkardi, ,, suvratdek, qotib, devorga, suyalib, qoldi, … |
| 324 | uz_ut-ud-test.conllu | 10 | 10 | True | Yigitlar, javob, bermadilar, va, qorongʻiliq, quchogʻigʻa, kirib, yoʻq, boʻldilar, … |
| 325 | uz_ut-ud-test.conllu | 11 | 11 | True | Har, yil, bir, keladigan, bahor, sevinchi, yana, koʻngillarni, qitiqlay, boshladi, . |
| 326 | uz_ut-ud-test.conllu | 8 | 8 | True | Yana, tabiatning, dildiragan, tanlariga, iliq, qon, yugurdi, … |
| 327 | uz_ut-ud-test.conllu | 13 | 13 | True | Tollarning, koʻm, -, koʻk, sochpopuklari, qizlarning, mayda, oʻrilgan, kokillariday, selkillab, tushmoqqa, boshladi, . |
| 328 | uz_ut-ud-test.conllu | 9 | 9 | True | Zebining, bu, kalta, savolidan, Salti, koʻp, narsani, angladi, . |
| 329 | uz_ut-ud-test.conllu | 10 | 10 | True | Chunki, Razzoq, soʻfining, mijozini, ularning, ikkalasi, ham, yaxshi, bilardi, . |
| 330 | uz_ut-ud-test.conllu | 5 | 5 | True | Erkinlikning, lazzatini, kim, totiydi, ? |
| 331 | uz_ut-ud-test.conllu | 8 | 8 | True | Soʻfining, shomgʻa, aytgan, azoni, Oʻlmasboyni, qoʻzgʻotib, yubordi, . |
| 332 | uz_ut-ud-test.conllu | 10 | 10 | True | Dengiz, shu, qadar, buyukligi, bilan, hamma, vaqt, qirgʻoqlardan, yengiladi, . |
| 333 | uz_ut-ud-test.conllu | 9 | 9 | True | Kichkina, masjidning, keng, sahni, odam, bilan, liq, toʻlgan, . |
| 334 | uz_ut-ud-test.conllu | 10 | 10 | True | Bu, halovatsiz, it, qaysi, arslonning, kitobini, tanqid, qilyaptiykin, ?, ! |
| 335 | uz_ut-ud-test.conllu | 21 | 21 | True | Dadam, arab, ,, lotin, ,, kirill, imlolarida, bemalol, oʻqib, -, yoza, olsa-da, ,, dunyoviy, ilmlarga, ,, siyosatga, oʻta, befarq, edi, . |
| 336 | uz_ut-ud-test.conllu | 11 | 11 | True | Ilk, bolalik, chogʻlarim, oilamizning, toʻkin, -, sochin, davriga, toʻgʻri, keldi, . |
| 337 | uz_ut-ud-test.conllu | 12 | 12 | True | Ikkinchi, jahon, urushi, uqubatlaridan, endigina, qutulgan, xonadonlarning, koʻpchiligi, juda, qashshoq, edi, . |
| 338 | uz_ut-ud-test.conllu | 15 | 15 | True | Oʻzi, keksaroq, boʻlsa, ham, hali, baquvvat, ,, girdigʻum, gavdasiga, chogʻ, ketmon, obdon, yarashib, turibdi, . |
| 339 | uz_ut-ud-test.conllu | 10 | 10 | True | Qoracha, yuzida, odamga, lop, etib, koʻrinadigan, narsa, shu, koʻzoynak, . |
| 340 | uz_ut-ud-test.conllu | 12 | 12 | True | Aka, -, ukalar, tarbiya, koʻrgan, odamlarga, xos, odob, bilan, jim, boʻlishdi, . |
| 341 | uz_ut-ud-test.conllu | 10 | 10 | True | Trubkadan, kelayotgan, ovoz, ,, shubhasiz, ,, Hokim, Toʻrayevichniki, edi, . |
| 342 | uz_ut-ud-test.conllu | 9 | 9 | True | Kechagi, tashvishli, ,, soʻlgʻin, holat, yana, qaytib, keldi, . |
| 343 | uz_ut-ud-test.conllu | 9 | 9 | True | Bizning, viloyatimizga, kelishdan, oldinroq, xotini, qazo, qilgan, ekan, . |
| 344 | uz_ut-ud-test.conllu | 9 | 9 | True | Taomlar, bari, shirin, ,, mazali, ,, ammo, oz, . |
| 345 | uz_ut-ud-test.conllu | 16 | 16 | True | Asfalt, yoʻlkalarning, ikki, yonida, gulzorlar, ,, yashil, oʻrindiqlar, ,, qisqasi, ,, bemorlar, uchun, soʻlim, sayrgoh, . |
| 346 | uz_ut-ud-test.conllu | 13 | 13 | True | Oʻrda, sahnida, davlatpanohning, oq, chodirlari, shukuhu, asʼasa, ila, charaqlab, kunga, yuz, tutdi, . |
| 347 | uz_ut-ud-test.conllu | 19 | 19 | True | Qirq, kun, deganda, Jayxunning, Xorazm, sohillarida, Amir, Temur, lashkarlarining, toʻzon, bulutlari, va, “, suron, ”, sadolari, osmonni, tutdi, . |
| 348 | uz_ut-ud-test.conllu | 11 | 11 | True | Men, oʻz, oʻyimdan, xijolatmanu, ,, lekin, domlani, hamon, zimdan, kuzataman, … |
| 349 | uz_ut-ud-test.conllu | 11 | 11 | True | Gʻoz, pati, bilan, dohiyona, kitoblar, bitilgan, zamonlar, uning, uchun, ertak, . |
| 350 | uz_ut-ud-test.conllu | 11 | 11 | True | Oʻzini, jahongir, hisoblagan, yovqur, hukmdor, Nodirshoh, yana, menga, koʻz, tikdi, . |
| 351 | uz_ut-ud-test.conllu | 17 | 17 | True | Maqbara, muhtasham, ,, hamisha, gavjum, ,, toʻda, -, toʻda, boʻlib, dunyoning, har, chekkasidan, kelib, ziyorat, qilishadi, . |
| 352 | uz_ut-ud-test.conllu | 8 | 8 | True | Hali, tarixning, eng, fojiali, tongi, otmagan, edi, . |
| 353 | uz_ut-ud-test.conllu | 9 | 9 | True | Margʻilon, bozorining, beshik, rastasi, shinam, choyxona, boʻlar, edi, . |
| 354 | uz_ut-ud-test.conllu | 10 | 10 | True | Chang, bosgan, yaproqlar, yoqimli, shitirlab, ,, tuproq, hidi, anqidi, . |
| 355 | uz_ut-ud-test.conllu | 20 | 20 | True | Burni, doim, qip, -, qizil, ,, sochlari, jangalak, -, patak, ,, bilmagan, hunari, yoʻq, ,, qoʻli, gul, odam, edi, . |
| 356 | uz_ut-ud-test.conllu | 15 | 15 | True | Qaymoq, bozorining, burilishida, mahkamaning, boshida, Ilhom, samovarchining, kattakoy, choyxonasi, boʻlib, ,, unda, grammofon, chalinadi, . |
| 357 | uz_ut-ud-test.conllu | 20 | 20 | True | Bozorda, sanqib, yurgan, biz, daydi, bolalar, uchun, quvonchli, ermaklardan, biri, bozor, ,, mahalla, ,, koʻcha, -, koʻy, jinnilari, edi, . |
| 358 | uz_ut-ud-test.conllu | 13 | 13 | True | Boshimda, chust, doʻppi, ,, belimda, shohi, qiyiq, ,, oyogʻimda, nimposhna, xrom, etik, . |
| 359 | uz_ut-ud-test.conllu | 7 | 7 | True | Pashsha, uchmagan, tilsiz, koʻchadan, ketib, bormoqdaman, . |
| 360 | uz_ut-ud-test.conllu | 14 | 14 | True | Machit, juma, kunidan, boshqa, haftaning, olti, kunida, koʻchib, ketgan, hovliday, boʻsh, boʻlar, edi, . |
| 361 | uz_ut-ud-test.conllu | 9 | 9 | True | Savr, oylarining, uzluksiz, yomgʻirlari, koʻkatlarni, qulogʻidan, tortib, chiqargan, . |
| 362 | uz_ut-ud-test.conllu | 11 | 11 | True | Beshikdagi, bolasi, ham, chetiga, bayt, yozilgan, chinni, kosada, osh, ichadi, . |
| 363 | uz_ut-ud-test.conllu | 17 | 17 | True | Yoʻq, ,, ellikboshimiz, Rahmonxoʻjaga, xoʻrozni, olib, borib, bergan, edim, ,, ishni, bosdi, -, bosdi, qilib, yubordi, . |
| 364 | uz_ut-ud-test.conllu | 13 | 13 | True | Baʼzan, hali, tong, yorishmasdan, qushlar, makon, tutgan, baland, tepalik, sari, yoʻl, olardim, . |
| 365 | uz_ut-ud-test.conllu | 8 | 8 | True | Tabibning, moʻjizakor, talqoniga, men, ham, tan, berdim, . |
| 366 | uz_ut-ud-test.conllu | 9 | 9 | True | Quyosh, xuddi, yonayotgan, shar, kabi, ufqqa, ogʻib, borardi, . |
| 367 | uz_ut-ud-test.conllu | 9 | 9 | True | Qishloq, chetidagi, masjid, tomondan, azon, ovozi, yang­rab, turardi, . |
| 368 | uz_ut-ud-test.conllu | 9 | 9 | True | Kechki, payt, telefonda, vaziyatni, ilmiy, rahbarimga, yaxshilib, tushuntirdim, . |
| 369 | uz_ut-ud-test.conllu | 9 | 9 | True | Chehrasida, fayz, ,, silliq, yuzlarida, nafis, kulgichi, bor, . |
| 370 | uz_ut-ud-test.conllu | 11 | 11 | True | Bir, kun, unga, dil, daftarimni, ochishim, uchun, qulay, imkoniyat, boʻldi, . |
| 371 | uz_ut-ud-test.conllu | 9 | 9 | True | Yoʻq, ,, muhabbat, moʻjiza, emas, ,, buyuk, qoʻrquvdir, . |
| 372 | uz_ut-ud-test.conllu | 9 | 9 | True | Onasining, koʻm, -, koʻk, koʻzlari, mehrdan, porlab, turardi, . |
| 373 | uz_ut-ud-test.conllu | 18 | 18 | True | Bahor, fasli, ,, tuproqning, shirin, hidi, olamni, tutgan, ,, yerda, chuchmoma, ,, qoqigul, ,, otquloq, ,, yalpiz, … |
| 374 | uz_ut-ud-test.conllu | 11 | 11 | True | Men, bilan, Oysha, onamga, ,, akam, esa, koʻproq, otamga, oʻxshardi, . |
| 375 | uz_ut-ud-test.conllu | 17 | 17 | True | Chunki, oʻsha, paytlarda, men, uchun, eng, yorugʻ, ,, eng, tiniq, ,, eng, tinch, joy, Buxoro, edi, … |
| 376 | uz_ut-ud-test.conllu | 9 | 9 | True | Oʻsha, paytlar, yetti, -, sakkiz, yoshli, bolakay, edim, . |
| 377 | uz_ut-ud-test.conllu | 11 | 11 | True | Adabiyot, menga, kuchli, boʻlishni, oʻrgatgani, uchun, men, undan, doim, qarzdorman, . |
| 378 | uz_ut-ud-test.conllu | 12 | 12 | True | Bir, kuni, xoʻjayin, Jek, Londonning, kitobini, ovoz, chiqarib, oʻqiyotganimni, koʻrib, qoldi, . |
| 379 | uz_ut-ud-test.conllu | 11 | 11 | True | Tilni, yaxshi, bilganim, uchun, meni, bir, ovropalik, savdogar, ishga, oldi, . |
| 380 | uz_ut-ud-test.conllu | 9 | 9 | True | Otam, bu, payt, Oyshalarning, Istanbuldagi, uyiga, koʻchib, bordi, . |
| 381 | uz_ut-ud-test.conllu | 17 | 17 | True | Bir, mahallar, uning, bagʻri, qaynoq, ,, quyoshi, jazirama, ,, suvi, kumush, ,, oʻzi, gʻoyat, saxiy, edi, . |
| 382 | uz_ut-ud-test.conllu | 13 | 13 | True | Tomga, tirab, qoʻyilgan, eski, shoti, ham, seni, soʻrasa, ,, men, nima, qilay, ? |
| 383 | uz_ut-ud-test.conllu | 9 | 9 | True | Yomgʻir, oldidan, bir, nafasga, hamma, yoq, jimib, qoladi, . |
| 384 | uz_ut-ud-test.conllu | 8 | 8 | True | Turkiylarning, otlari, uchqur, ,, oʻzlari, dovyurak, edilar, . |
| 385 | uz_ut-ud-test.conllu | 13 | 13 | True | Agar, bular, birlashib, olishsa, ,, Chin, xoqonligining, kuli, koʻkka, sovurilishi, muqarrar, edi, . |
| 386 | uz_ut-ud-test.conllu | 8 | 8 | True | Tabgʻach, shu, tariqa, ota, qavmini, qullikka, soldi, … |
| 387 | uz_ut-ud-test.conllu | 9 | 9 | True | Maktabni, bitirgach, ham, uning, uchoqlarga, boʻlgan, qiziqishi, soʻnmadi, . |
| 388 | uz_ut-ud-test.conllu | 6 | 6 | True | Ota, uni, novvoyga, shogirdlikka, berdi, . |
| 389 | uz_ut-ud-test.conllu | 12 | 12 | True | Ular, ,, albatta, ,, yuksaklarda, parvoz, qilishayotgani, uchun, oʻzlarini, baxtiyor, sezadilar, . |
| 390 | uz_ut-ud-test.conllu | 9 | 9 | True | Dala, shiyponida, qorovuldan, bosh­qa, hech, kim, yoʻq, ekan, . |
| 391 | uz_ut-ud-test.conllu | 10 | 10 | True | Olislardan, keladigan, qudratli, shamol, esa, tevarakni, kulrangga, oʻzgartirib, yuboradi, . |
| 392 | uz_ut-ud-test.conllu | 7 | 7 | True | Daraxt, shoxidagi, qush, polaponlari, qoʻrqib, chiyillashadi, . |
| 393 | uz_ut-ud-test.conllu | 12 | 12 | True | Yomgʻir, ostida, daraxt, shoxiga, chiqib, olib, ,, osmonga, qarab, qichqirgim, keladi, . |
| 394 | uz_ut-ud-test.conllu | 8 | 8 | True | Tol, yoniga, borsangiz, ,, daryoday, shovullashini, eshitasiz, . |
| 395 | uz_ut-ud-test.conllu | 9 | 9 | True | Dashti, Qipchoqdan, kelgan, qiz, menga, oʻsha, asalni, eslatadi, . |
| 396 | uz_ut-ud-test.conllu | 13 | 13 | True | Sandal, atrofida, qariyalar, ertak, boshlashadi, ,, shulardan, biri, –, Nuh, alayhissalom, haqida, . |
| 397 | uz_ut-ud-test.conllu | 8 | 8 | True | Tushimga, oppoq, soqolli, bir, chol, kirgan, edi, . |
| 398 | uz_ut-ud-test.conllu | 15 | 15 | True | Ubay, aka, bizning, qoʻshnimiz, ,, baquvvat, ,, yelkalari, keng, ,, ovozi, qattiq, kishi, edi, . |
| 399 | uz_ut-ud-test.conllu | 8 | 8 | True | Oʻsha, shiddatiyu, jasorati, bilan, nimagadir, onamdan, hayiqardi, . |
| 400 | uz_ut-ud-test.conllu | 8 | 8 | True | Yoʻl, boʻyidagi, ariqda, toza, suvlar, sharqirab, oqardi, . |
| 401 | uz_ut-ud-test.conllu | 6 | 6 | True | Odamlar, pishirgan, taomlaridan, boshqalarga, ilinishardi, . |
| 402 | uz_ut-ud-test.conllu | 7 | 7 | True | Bepoyon, dalalar, aro, chopib, oʻynaganlarimiz, esimda, . |
| 403 | uz_ut-ud-test.conllu | 12 | 12 | True | Yuragimga, kirib, kelgan, u, nomaʼlum, tuygʻularni, Tangrim, ne, uchun, bino, qildi, ? |
| 404 | uz_ut-ud-test.conllu | 15 | 15 | True | Bobom, –, mosh, -, guruch, soqolli, ,, yuzi, ajinlarga, toʻla, ,, barvasta, qariya, edi, . |
| 405 | uz_ut-ud-test.conllu | 11 | 11 | True | Qayerlardadir, men, koʻrmagan, -, bilmagan, voqealar, roʻy, berayotganini, sezib, turardim, . |
| 406 | uz_ut-ud-test.conllu | 9 | 9 | True | Oʻchoqda, tinmay, oʻt, yonadi, ,, gohida, sandal, quriladi, . |
| 407 | uz_ut-ud-test.conllu | 13 | 13 | True | Chumoli, kurmak, donini, yer, tubidagi, uyasiga, tashib, ketayotgani, kuz, erta, kelishining, alomati, . |
| 408 | uz_ut-ud-test.conllu | 9 | 9 | True | Dalaning, yovgʻon, shoʻrvasi, qorayib, ketgan, katta, qozonlarda, pishadi, . |
| 409 | uz_ut-ud-test.conllu | 10 | 10 | True | Gohida, belanchakka, tol, shoxlaridagi, qurt, -, qumursqalar, tushib, qoladi, . |
| 410 | uz_ut-ud-test.conllu | 14 | 14 | True | Shabada, gʻoʻza, bargi, ,, yulingan, kurmak, va, pechakning, biroz, achqimtir, isini, atrofga, taratadi, . |
| 411 | uz_ut-ud-test.conllu | 14 | 14 | True | Masalan, ,, Rasul, degan, bir, bolaning, daftarida, yaxshi, otliq, yomon, otliqni, quvib, ketmoqda, . |
| 412 | uz_ut-ud-test.conllu | 6 | 6 | True | Odam, boʻlish, qanaqa, ,, oʻzi, ? |
| 413 | uz_ut-ud-test.conllu | 11 | 11 | True | Toshlardan, qurol, ,, daraxt, shoxidan, yoy, yasashni, kashf, qilib, olishgan, . |
| 414 | uz_ut-ud-test.conllu | 9 | 9 | True | Gʻoʻza, qator, oralarida, muhabbat, tarannumi, yangraganiga, hayron, qolasiz, . |
| 415 | uz_ut-ud-test.conllu | 12 | 12 | True | …, Kuzda, mevalar, xilma, -, xil, ,, benihoya, shirin, boʻlib, yetiladi, . |
| 416 | uz_ut-ud-test.conllu | 8 | 8 | True | Paxta, mavsumi, tugaganida, qishloq, yengil, nafas, oladi, . |
| 417 | uz_ut-ud-test.conllu | 9 | 9 | True | Hamma, bola, -, chaqasi, bilan, gʻoʻzapoya, toʻplashga, chiqdi, . |
| 418 | uz_ut-ud-test.conllu | 13 | 13 | True | Qish, sovuqlarida, odamlar, ogʻzidan, hovur, chiqa, -, chiqa, toʻy, -, tomosha, qilishadi, . |
| 419 | uz_ut-ud-test.conllu | 9 | 9 | True | Axir, ,, u, ham, siz, singari, tirik, jon, . |
| 420 | uz_ut-ud-test.conllu | 22 | 22 | True | Qishloq, xotinlarining, mehnatda, qavargan, qoʻllari, ,, qizargan, ol, yonoqlari, ,, kampirlarning, bujur, kaftlarini, tamsil, etadigan, mumsik, va, oʻksik, buta, timsolga, aylandi, . |
| 421 | uz_ut-ud-test.conllu | 7 | 7 | True | Qiyofa, har, yetti, avlodda, bir, qaytadi, . |
| 422 | uz_ut-ud-test.conllu | 9 | 9 | True | Bolalarim, ,, hayotim, boʻyi, sizlarni, deb, zahmat, chekdim, . |
| 423 | uz_ut-ud-test.conllu | 12 | 12 | True | Shundan, soʻng, monax, gʻalati, shu, ishga, butun, borligʻi, bilan, kirishib, ketdi, . |
| 424 | uz_ut-ud-test.conllu | 9 | 9 | True | Barcha, ulkan, kashfiyotlar, oddiy, hodisalar, zamirida, yotishini, bilardi, . |
| 425 | uz_ut-ud-test.conllu | 6 | 6 | True | Momaqaldiroq, qanday, hosil, boʻlishini, koʻrganmisiz, ? |
| 426 | uz_ut-ud-test.conllu | 13 | 13 | True | Fan, choʻqqilari, sari, intilar, ekanman, ,, tegramda, yana, odamlar, va, voqealar, jonlanardi, . |
| 427 | uz_ut-ud-test.conllu | 6 | 6 | True | Vujudning, bir, butunligiga, putur, yetdi, ! |
| 428 | uz_ut-ud-test.conllu | 12 | 12 | True | Kuz, unga, hayot, tamom, boʻlganini, ,, ajal, elchisi, yoʻlda, ekanini, bildiradi, . |
| 429 | uz_ut-ud-test.conllu | 8 | 8 | True | Halitdan, oʻzingizni, chet, eldaman, deb, his, qilmang, ! |
| 430 | uz_ut-ud-test.conllu | 10 | 10 | True | Sen, mening, yuragimga, mador, ,, qalbimga, quvvat, boʻlib, turaqol, . |
| 431 | uz_ut-ud-test.conllu | 13 | 13 | True | Uzundan, -, uzoq, halqalar, zanjiri, meni, ajdodlar, qoldirgan, izlar, sari, yetaklab, boraverdi, . |
| 432 | uz_ut-ud-test.conllu | 13 | 13 | True | Gen, soʻqmoqlari, aro, kezar, ekanman, ,, hayrat, va, shodlikdan, qichqirar, darajada, edim, . |
| 433 | uz_ut-ud-test.conllu | 5 | 5 | True | Olimlar, yolgʻizlikka, mahkum, boʻlarmikinlar, ? |
| 434 | uz_ut-ud-test.conllu | 9 | 9 | True | Esingizdami, ,, bir, tola, sochingizni, olib, ketgan, edim, . |
| 435 | uz_ut-ud-test.conllu | 9 | 9 | True | Axir, ,, oʻshanda, xalq, meni, bagʻriga, bosgan, ekan-ku, ? |
| 436 | uz_ut-ud-test.conllu | 9 | 9 | True | Oʻzim, chet, tilini, tushunmayman, ,, qizim, esa, biladi, . |
| 437 | uz_ut-ud-test.conllu | 9 | 9 | True | Bu, ajoyib, sanʼatga, odam, aqli, shoshmasdan, iloji, yoʻq, . |
| 438 | uz_ut-ud-test.conllu | 8 | 8 | True | U, musaffo, davrlarimning, xotirasi, ongimda, uygʻonib, ketdi, . |
| 439 | uz_ut-ud-test.conllu | 8 | 8 | True | Bu, yerda, ham, gap, hayot, haqida, ketmayaptimi, ? |
| 440 | uz_ut-ud-test.conllu | 11 | 11 | True | Bizlar, hayotda, tosh, kelsa, kemirib, ,, suv, kelsa, simirib, yashadik, . |
| 441 | uz_ut-ud-test.conllu | 11 | 11 | True | Men, tushunolmay, turgan, timsollar, koʻzimning, oʻngida, qiymatli, xazinalarga, aylana, boshladi, . |
| 442 | uz_ut-ud-test.conllu | 7 | 7 | True | Nega, el, orasidan, isteʼdodlar, hamisha, chiqavermaydi, ? |
| 443 | uz_ut-ud-test.conllu | 12 | 12 | True | Uzoq, safarga, ketgan, kishilar, qaytib, kelishsa, ,, yurt, tuprogʻini, koʻzga, surishadi, . |
| 444 | uz_ut-ud-test.conllu | 10 | 10 | True | Katta, megapolislarning, odamlari, beton, orasida, bitta, chechakniyam, oʻstira, olmaydi, . |
| 445 | uz_ut-ud-test.conllu | 15 | 15 | True | Bor, -, yoʻgʻi, bir, rayhon, oʻstirish, uchun, biolog, chaqirishga, majbur, ,, chunki, tabiatdan, bexabar, . |
| 446 | uz_ut-ud-test.conllu | 6 | 6 | True | Nihoyatda, boʻliq, bir, zamin, tayyorladingiz, . |
| 447 | uz_ut-ud-test.conllu | 12 | 12 | True | Endi, unga, neki, ekilsa, ,, gurkirab, egiz, -, egiz, hosillar, beradi, . |
| 448 | uz_ut-ud-test.conllu | 11 | 11 | True | Olamda, behikmat, yaratilgan, birorta, oʻsimlik, ,, daraxt, yoki, jonzot, yoʻq, . |
| 449 | uz_ut-ud-test.conllu | 11 | 11 | True | Sulolalar, ,, nasllar, oʻz, borliqlarini, mana, shunday, tarzda, abadiyatga, muhrlamoqdalar, . |
| 450 | uz_ut-ud-test.conllu | 12 | 12 | True | Daryo, boʻylab, kelayotgan, bir, yigitcha, ular, orasidan, oltin, yombi, topib, oldi, . |
| 451 | uz_ut-ud-test.conllu | 7 | 7 | True | Moʻjaz, koʻl, oldidagi, eski, dalahovliga, joylashdik, . |
| 452 | uz_ut-ud-test.conllu | 14 | 14 | True | Koʻl, qorovuli, ozgʻin, ,, yuzi, choʻtir, -, choʻtir, ,, barmoqlari, qiyshiq, kishi, ekan, . |
| 453 | uz_ut-ud-test.conllu | 6 | 6 | True | Baqalar, nagʻmasi, yanada, avjiga, chiqdi, . |
| 454 | uz_ut-ud-test.conllu | 9 | 9 | True | Butun, tabiatni, zavqu, shavqqa, toʻldirib, yuborgan, edi, bahor, . |
| 455 | uz_ut-ud-test.conllu | 9 | 9 | True | Haligi, kishi, oʻsha, joylarni, shoshilmasdan, aylanib, yurganga, oʻxshaydi, . |
| 456 | uz_ut-ud-test.conllu | 8 | 8 | True | Bolalarni, hech, qayoqqa, yuborgim, kelmaganining, sababi, shu, . |
| 457 | uz_ut-ud-test.conllu | 9 | 9 | True | Oriyati, bor, odam, erdan, chiqqan, xotinga, oshiq, boʻladimi, ? |
| 458 | uz_ut-ud-test.conllu | 7 | 7 | True | Hayot, hikmatlari, turmushning, oʻzi, kabi, oddiy, . |
| 459 | uz_ut-ud-test.conllu | 14 | 14 | True | Son, -, sanoqsiz, baxtli, oilalar, bor, ,, ularning, baxti, ne, ekani, koʻzga, tashlanavermaydi, . |
| 460 | uz_ut-ud-test.conllu | 15 | 15 | True | Yusuf, avvaliga, nima, gapligini, anglamadi, ,, keyin, oyoqlari, beixtiyor, uni, bola, koʻrsatgan, tarafga, surgadi, . |
| 461 | uz_ut-ud-test.conllu | 10 | 10 | True | Bularni, koʻrib, Zulayho, na, suyunishini, ,, na, kuyinishini, bilarmish, . |
| 462 | uz_ut-ud-test.conllu | 9 | 9 | True | Majnunning, boshiga, ishq, savdosi, tushganida, dashtga, ketvorgan, edi, . |
| 463 | uz_ut-ud-test.conllu | 7 | 7 | True | Bir, kuni, choʻponlardan, kimdir, uni, koʻribdi, . |
| 464 | uz_ut-ud-test.conllu | 11 | 11 | True | Ha, ,, shamol, kimsasiz, maskanlardagi, oq, qorlarning, toʻzonini, supurib, oʻynaydi, . |
| 465 | uz_ut-ud-test.conllu | 11 | 11 | True | Hayotda, baʼzan, shunday, ishlar, boʻladiki, ,, yechishga, bandasining, aqli, yetavermaydi, … |
| 466 | uz_ut-ud-test.conllu | 6 | 6 | True | Bolalar, tandir, oldidan, ketmas, edilar, . |
| 467 | uz_ut-ud-test.conllu | 9 | 9 | True | Ari, qanotini, koʻtarib, ketayotgan, chumolining, mitti, koʻziga, tikilardi, . |
| 468 | uz_ut-ud-test.conllu | 8 | 8 | True | Qoq, tepada, bir, kalxat, qanot, qoqmay, aylanardi, . |
| 469 | uz_ut-ud-test.conllu | 13 | 13 | True | Xayol, hozir, qadrdon, ota, uyimni, ,, nimalargadir, urinib, yurgan, onaizorimni, yaqqol, gavdalantiradi, . |
| 470 | uz_ut-ud-test.conllu | 14 | 14 | True | Oltmish, olti, soʻngagim, ,, yetmish, yetti, tomirim, orasidagi, mushtoq, qalbim, faqat, seni, qoʻmsaydi, ! |
| 471 | uz_ut-ud-test.conllu | 10 | 10 | True | Qishloq, katta, emas, ,, ammo, har, hovlisidagi, manzara, oʻxshash, . |
| 472 | uz_ut-ud-test.conllu | 9 | 9 | True | Mana, shunday, oʻylar, bilan, hayot, kechiradi, Bibi, Salima, . |
| 473 | uz_ut-ud-test.conllu | 7 | 7 | True | Odamlar, allaqachon, uygʻonishib, ,, yumushlariga, urinishardi, . |
| 474 | uz_ut-ud-test.conllu | 11 | 11 | True | Kuppa, -, kunduzi, ham, bulutlar, bagʻrida, chaqmoqlar, chaqnayotgani, koʻrinib, turardi, . |
| 475 | uz_ut-ud-test.conllu | 13 | 13 | True | Olis, -, olislardagi, begona, diyorlardan, esuvchi, toʻlqinlar, seni, ham, men, kabi, aylantirsin, ! |
| 476 | uz_ut-ud-test.conllu | 16 | 16 | True | Bu, yerning, kishilari, uylarini, sohilga, yaqin, qurishgan, ,, poydevori, juda, baland, ,, toshu, xarsangdan, tiklangan, . |
| 477 | uz_ut-ud-test.conllu | 10 | 10 | True | Endi, odamlarni, ilgʻash, qiyin, ,, uylar, jimitday, boʻlib, koʻrinadi, . |
| 478 | uz_ut-ud-test.conllu | 7 | 7 | True | Qayiq, ostidagi, bahaybat, sharpa, hanuz, ilgarilaydi, . |
| 479 | uz_ut-ud-test.conllu | 8 | 8 | True | Ajabo, ,, qushlar, mening, tilimda, soʻz, aytadilar, ! |
| 480 | uz_ut-ud-test.conllu | 8 | 8 | True | Toʻsatdan, bu, yerda, Vaqt, yoʻqligini, ilgʻab, qolaman, . |
| 481 | uz_ut-ud-test.conllu | 9 | 9 | True | Qushlar, patlarini, tozalay, boshlasalar, ,, kun, issiq, keladi, … |
| 482 | uz_ut-ud-test.conllu | 10 | 10 | True | Ufq, ummon, bilan, qoʻshilib, ketgani, uchun, chegarasini, ilgʻab, boʻlmaydi, . |
| 483 | uz_ut-ud-test.conllu | 14 | 14 | True | Agar, poʻrtana, shamoli, boʻlib, chiqsa, ,, u, holda, shubhasiz, halokat, sari, suzgan, boʻlamiz, . |
| 484 | uz_ut-ud-test.conllu | 16 | 16 | True | Bu, yerda, ham, shom, qoʻndi, ,, ammo, kimsasiz, hududlarga, shoʻr, suv, va, baliq, hidi, anqidi, . |
| 485 | uz_ut-ud-test.conllu | 8 | 8 | True | Bepoyon, bu, ummon, uzra, dolgʻali, tun, choʻkmoqda, . |
| 486 | uz_ut-ud-test.conllu | 12 | 12 | True | Diydor, yoʻlidagi, barcha, xohishu, istaklar, uqubatli, ,, yor, esa, hamisha, diloromdir, … |
| 487 | uz_ut-ud-test.conllu | 13 | 13 | True | Yana, biri, bomdod, namozini, Buxoroda, ,, peshinni, Tabrizda, va, shomni, Kaʼbada, oʻqigan, . |
| 488 | uz_ut-ud-test.conllu | 9 | 9 | True | Avliyolarning, darajalari, mendan, juda, yuksakda, ekanini, qalbim, sezadi, . |
| 489 | uz_ut-ud-test.conllu | 9 | 9 | True | Sargʻimtir, pastak, uylar, ustida, dashtning, issiq, havosi, jimirlaydi, . |
| 490 | uz_ut-ud-test.conllu | 11 | 11 | True | Kishilar, ekinzorlarida, ,, uylarida, turli, -, tuman, yumushlar, bilan, ovora, . |
| 491 | uz_ut-ud-test.conllu | 11 | 11 | True | Xazina, egasining, hurmati, bois, shunday, uzun, daxma, qurilgan, boʻlsa, kerak, . |
| 492 | uz_ut-ud-test.conllu | 9 | 9 | True | Keyingi, manzilimga, yetib, kelganimda, ,, manzaralar, farqli, edi, . |
| 493 | uz_ut-ud-test.conllu | 15 | 15 | True | Nariroqda, uning, xotini, ,, onasi, va, ikki, -, uchta, qizalogʻi, ham, koʻzga, tashlanar, edi, . |
| 494 | uz_ut-ud-test.conllu | 15 | 15 | True | Ha, ,, olam, uzra, sochilib, ketgan, aziz, kishilarning, sanogʻini, Xudodan, oʻzga, hech, kim, bilolmaydi, . |
| 495 | uz_ut-ud-test.conllu | 11 | 11 | True | Bu, bepoyon, choʻllar, oʻz, bagʻrida, yana, qancha, sirlarni, yashirgan, ekan, ? |
| 496 | uz_ut-ud-test.conllu | 11 | 11 | True | Boʻladigan, voqealarni, oldindan, bilish, yanada, halokatliroq, bilim, ekaniga, shubha, yoʻq, . |
| 497 | uz_ut-ud-test.conllu | 12 | 12 | True | Nihoyasiz, shu, yoʻlimda, ketar, ekanman, ,, soʻqmoqda, yana, bir, miskin, uchradi, . |
| 498 | uz_ut-ud-test.conllu | 10 | 10 | True | Hazrati, Xizrni, qay, tarz, topish, mumkinligiga, oʻzimning, aqlim, yetmadi, . |
| 499 | uz_ut-ud-test.conllu | 10 | 10 | True | Bu, odam, hayoti, dunyoning, sirlariga, yetaman, deb, koʻp, urindi, . |
| 500 | uz_ut-ud-test.conllu | 13 | 13 | True | Samolarda, ulkan, qora, bulutlar, tez, suzib, ,, qat, -, qat, uyula, boshladilar, . |

## 3. UzUDT dep tokenlari (jami: 125)
| UPOS | Case | HEAD UPOS | soni |
|---|---|---|---|
| NOUN | Gen | NOUN | 32 |
| NOUN | Nom | NOUN | 28 |
| NOUN | yo'q | NOUN | 12 |
| PRON | Gen | NOUN | 8 |
| VERB | yo'q | VERB | 6 |
| NOUN | Nom | VERB | 4 |
| NOUN | Acc | VERB | 4 |
| X | yo'q | VERB | 4 |
| NUM | yo'q | NOUN | 3 |
| NOUN | yo'q | VERB | 3 |
| NOUN | Gen | ADJ | 2 |
| PRON | Gen | VERB | 2 |
| ADP | yo'q | NOUN | 2 |
| NOUN | Gen | PRON | 1 |
| NOUN | yo'q | PRON | 1 |
| ADJ | yo'q | ADJ | 1 |
| INTJ | yo'q | INTJ | 1 |
| PART | yo'q | NOUN | 1 |
| ADV | yo'q | ADV | 1 |
| PRON | Nom | NOUN | 1 |
| PRON | Abl | NOUN | 1 |
| NOUN | Gen | NUM | 1 |
| PRON | Dat | VERB | 1 |
| PRON | yo'q | ADJ | 1 |
| VERB | Nom | NOUN | 1 |
| PRON | Acc | VERB | 1 |
| NOUN | Nom | ADJ | 1 |
| PART | yo'q | VERB | 1 |

VERB bo'lganlar: 7
VerbForm taqsimoti:
| VerbForm | soni |
|---|---|
| Conv | 3 |
| yo'q | 3 |
| Part | 1 |
HEAD UPOS taqsimoti (VERB):
| HEAD UPOS | soni |
|---|---|
| VERB | 6 |
| NOUN | 1 |

## 4. VerbForm=Conv DEPREL; compound:lvc/svc
### UzUDT: VerbForm=Conv jami 328
| DEPREL | soni | % |
|---|---|---|
| advcl | 267 | 81.4 |
| xcomp | 17 | 5.18 |
| compound | 8 | 2.44 |
| compound:svc | 6 | 1.83 |
| compound:lvc | 6 | 1.83 |
| root | 5 | 1.52 |
| dep | 3 | 0.91 |
| obl | 3 | 0.91 |
| nmod | 3 | 0.91 |
| conj | 3 | 0.91 |
| case | 2 | 0.61 |
| mark | 2 | 0.61 |
| acl | 1 | 0.3 |
| parataxis | 1 | 0.3 |
| csubj | 1 | 0.3 |

compound:lvc (UPOS, VerbForm):
| UPOS | VerbForm | soni |
|---|---|---|
| NOUN | yo'q | 10 |
| VERB | Conv | 6 |
| VERB | yo'q | 4 |
| ADJ | yo'q | 1 |

compound:svc (UPOS, VerbForm):
| UPOS | VerbForm | soni |
|---|---|---|
| VERB | Conv | 6 |
| VERB | Part | 1 |
| ADJ | yo'q | 1 |

### UT: VerbForm=Conv jami 192
| DEPREL | soni | % |
|---|---|---|
| root | 55 | 28.65 |
| compound:svc | 51 | 26.56 |
| advcl | 49 | 25.52 |
| acl | 9 | 4.69 |
| compound | 6 | 3.12 |
| ccomp | 5 | 2.6 |
| case | 5 | 2.6 |
| conj | 4 | 2.08 |
| mark | 2 | 1.04 |
| compound:lvc | 2 | 1.04 |
| parataxis | 2 | 1.04 |
| csubj | 1 | 0.52 |
| compound:redup | 1 | 0.52 |

compound:lvc (UPOS, VerbForm):
| UPOS | VerbForm | soni |
|---|---|---|
| NOUN | yo'q | 168 |
| PART | yo'q | 23 |
| ADJ | yo'q | 17 |
| VERB | Fin | 3 |
| VERB | Conv | 2 |
| VERB | yo'q | 1 |
| ADV | yo'q | 1 |

compound:svc (UPOS, VerbForm):
| UPOS | VerbForm | soni |
|---|---|---|
| VERB | Conv | 51 |
| VERB | Fin | 47 |
| NOUN | yo'q | 14 |
| VERB | Part | 12 |
| VERB | Vnoun | 6 |
| VERB | yo'q | 4 |
| VERB | Inf | 3 |
| NUM | yo'q | 1 |

## 5. Imlo va tokenizatsiya
### UzUDT
| belgi | kod nuqtasi | soni |
|---|---|---|
| apostrof-o'xshash | U+0027 | 318 |
| apostrof-o'xshash | U+02BB | 611 |
| apostrof-o'xshash | U+02BC | 8 |
| apostrof-o'xshash | U+2018 | 4 |
| apostrof-o'xshash | U+2019 | 0 |
| apostrof-o'xshash | U+0060 | 1 |
| harf | U+00F6 (o') | 4 |
| harf | U+00FC (u') | 0 |
| harf | U+011F (g') | 0 |
| metrika | qiymat |
|---|---|
| "-" tokenlari | 182 |
| ichida "-" bor tokenlar | 23 |
| bosh harf ulushi (hammasi) | 0.0013 |
| bosh harf ulushi (gap boshisiz) | 0.0009 |
| ʻ va ASCII ' ikkalasi bor gaplar | 132 |

### UT
| belgi | kod nuqtasi | soni |
|---|---|---|
| apostrof-o'xshash | U+0027 | 0 |
| apostrof-o'xshash | U+02BB | 672 |
| apostrof-o'xshash | U+02BC | 52 |
| apostrof-o'xshash | U+2018 | 0 |
| apostrof-o'xshash | U+2019 | 0 |
| apostrof-o'xshash | U+0060 | 0 |
| harf | U+00F6 (o') | 0 |
| harf | U+00FC (u') | 0 |
| harf | U+011F (g') | 0 |
| metrika | qiymat |
|---|---|
| "-" tokenlari | 75 |
| ichida "-" bor tokenlar | 7 |
| bosh harf ulushi (hammasi) | 0.1556 |
| bosh harf ulushi (gap boshisiz) | 0.0649 |
| ʻ va ASCII ' ikkalasi bor gaplar | 0 |

## 6. Poss
### UzUDT

Poss=Yes:
| UPOS | soni |
|---|---|
| NOUN | 4 |

Person[psor]:
| UPOS | soni |
|---|---|
| NOUN | 418 |
| VERB | 17 |
| PRON | 13 |
| ADJ | 12 |
| NUM | 5 |

Number[psor]:
| UPOS | soni |
|---|---|
| NOUN | 397 |
| VERB | 19 |
| ADJ | 12 |
| PRON | 12 |
| NUM | 5 |

Har uchalasidan biri:
| UPOS | soni |
|---|---|
| NOUN | 419 |
| VERB | 19 |
| PRON | 13 |
| ADJ | 12 |
| NUM | 5 |

### UT: Poss=Yes
| UPOS | soni |
|---|---|
| NOUN | 160 |
| PROPN | 38 |
| PRON | 32 |

## 7. Gaplar tartibi (Jaccard)
### UzUDT
| metrika | qiymat |
|---|---|
| saqlangan lemma turlari (punktuatsiyasiz, >1 marta) | 734 |
| qo'shni juftliklar soni | 682 |
| qo'shni o'rtacha Jaccard | 0.0631 |
| tasodifiy juftliklar soni (seed=42) | 2000 |
| tasodifiy o'rtacha Jaccard | 0.0182 |

adjacent pairs: ketma-ket gaplar, faqat bir fayl ichida (fayl chegarasi kesilgan)

### UT
| metrika | qiymat |
|---|---|
| saqlangan lemma turlari (punktuatsiyasiz, >1 marta) | 759 |
| qo'shni juftliklar soni | 499 |
| qo'shni o'rtacha Jaccard | 0.0243 |
| tasodifiy juftliklar soni (seed=42) | 2000 |
| tasodifiy o'rtacha Jaccard | 0.014 |

adjacent pairs: ketma-ket gaplar, faqat bir fayl ichida (fayl chegarasi kesilgan)
