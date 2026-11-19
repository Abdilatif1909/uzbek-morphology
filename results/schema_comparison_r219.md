# Schema comparison (skript chiqishi)

## 1. UzUDT takroriy gaplar
Takroriy matnlar soni: 1
| text | count | sent_ids | files |
|---|---|---|---|
| yaqinlashib qarasa , bir yonayotgan gulxan ekan . | 2 | s132, s443 | uz_uzudt-ud-test.conllu, uz_uzudt-ud-train.conllu |

Train va test o'rtasida umumiy matn (leakage): 1 ta
- yaqinlashib qarasa , bir yonayotgan gulxan ekan .

## 2. Metadata
### UzUDT
| meta kalit | gaplar soni |
|---|---|
| sent_id | 684 |
| text | 684 |

sent_id guruhlari (top 20):
| guruh | soni | misollar |
|---|---|---|
| s | 684 | s1, s2 |

### UT
| meta kalit | gaplar soni |
|---|---|
| sent_id | 500 |
| text | 500 |

sent_id guruhlari (top 20):
| guruh | soni | misollar |
|---|---|---|
| (bo'sh) | 500 | 1, 2 |

## 3. UzUDT: XPOS = `_`
Umumiy soni: 73
| sent_id | form | UPOS |
|---|---|---|
| s1 | Shevalarni | NOUN |
| s1 | saqlash | VERB |
| s1 | shevasi | NOUN |
| s1 | . | PUNCT |
| s2 | Shu | PRON |
| s2 | paytgacha | NOUN |
| s2 | bizda | PRON |
| s2 | shevalar | NOUN |
| s2 | böyicha | ADP |
| s2 | tadqiqotlarda | NOUN |
| s2 | ularning | PRON |
| s2 | adabiy | ADJ |
| s2 | tildan | NOUN |
| s2 | farqi | NOUN |
| s2 | qancha | PRON |
| s2 | köp | ADV |
| s2 | körsatilsa | VERB |
| s2 | , | PUNCT |
| s2 | shuncha | PRON |
| s2 | ijobiy | ADJ |
| s2 | baholanib | VERB |
| s2 | kelinmoqda | VERB |
| s2 | . | PUNCT |
| s3 | Aslida | ADV |
| s3 | bunday | DET |
| s3 | tadqiqotlarda | NOUN |
| s3 | biror | DET |
| s3 | sheva | NOUN |
| s3 | yoki | CCONJ |
| s3 | lahjaning | NOUN |

## 4. `dep` munosabatli tokenlar
### UzUDT (jami: 125)
| sent_id | gap | form | UPOS | HEAD form |
|---|---|---|---|---|
| s4 | buni sezib qolgan afandi xatning oxiriga yozibdi : | sezib | VERB | qolgan |
| s4 | buni sezib qolgan afandi xatning oxiriga yozibdi : | xatning | NOUN | oxiriga |
| s9 | - ogʻrilikcha oʻqimagan boʻlsangiz , haqorat qilganligimni qayerdan bildingiz ? - debdi afandi . | oʻqimagan | VERB | boʻlsangiz |
| s14 | bola boyning uyiga borib , kelish maqsadini aytganidan keyin soʻrabdi . | boyning | NOUN | uyiga |
| s15 | - siz bu yil teriladigan hosilning qaysi qismini oldingiz ? | hosilning | NOUN | qismini |
| s16 | « dadasi hamaqatning mushtdek shumni advokatini qaranglar , - deb kulibdi boy ichida , | hamaqatning | NOUN | advokatini |
| s19 | bola qaytib kelib , oilasidagilarga bugʻdoy ekishni maslahat beribdi . | qaytib | VERB | kelib |
| s21 | dehqon bugʻdoylarining boshogʻini uzib olib , gʻoʻlasini boyga qoldiribdi . | bugʻdoylarining | NOUN | boshogʻini |
| s26 | - bu yil hosilning usti qisminimu , pastki qisminimu olaman , - debdi . | hosilning | NOUN | usti |
| s29 | bu holni koʻrib arvohi uchgan boy baqiribdi . | arvohi | NOUN | uchgan |
| s30 | - men bu yilgi hosilning usti qisminimi , pastki qisminimi olaman degan edimku ! | hosilning | NOUN | qisminimi |
| s32 | - bu qonaq shoxlarining ustimu , ostimu shu payti turibdimi ! | qonaq | NOUN | shoxlarining |
| s32 | - bu qonaq shoxlarining ustimu , ostimu shu payti turibdimi ! | shoxlarining | NOUN | ustimu |
| s35 | - yerdan unib chiqqanning hammasini olaman ! - debdi . | chiqqanning | NOUN | hammasini |
| s37 | dehqon ogʻlining maslahati boʻyicha piyoz ekibdi . | ogʻlining | NOUN | maslahati |

### UT (jami: 0)
| sent_id | gap | form | UPOS | HEAD form |
|---|---|---|---|---|

## 5. FEATS kalitlari (UPOS bo'yicha), Number, PROPN/NOUN
### UzUDT
| UPOS | FEATS kalitlari |
|---|---|
| ADJ | Case, Number, Number[psor], Person[psor] |
| NOUN | Case, Number, Number[psor], Person[psor], Poss |
| PROPN | Case, Number |
| VERB | Aspect, Case, Evident, Mood, Number, Number[psor], Person, Person[psor], Polarity, Tense, VerbForm, Voice |

NOUN jami: 2526, Number kaliti bor: 311; PROPN jami: 26

PROPN misollari (10):
| sent_id | gap | form | lemma |
|---|---|---|---|
| s618 | - habballi , toʻgʻri yozibsiz , qizim , - dedi mirza mahmud suyunib , | mirza | mirza |
| s54 | shimolda tangritogʻ , janubda qoraqurutogʻi , sharqda taklimakan choʻli , gʻarbda pomir togʻlari bilan tutashgan . | taklimakan | Taklimakan |
| s50 | tatilda ota - onam bilan qashqarga bormoqchiligimizni anglagan muallim dedi . | qashqarga | qashqar |
| s62 | qashqarni elimizning « gʻarbiy darvozasi » deyishgan edi . | qashqarni | qashqar |
| s61 | tarixda dengiz yoʻli ochilmasdan oldin , qashqar qadimgi « ipak yoʻlining muhim savdo markazi boʻlgan . | qashqar | qashqar |
| s625 | omonniso chiqib ketgandan keyin mirza mahmud oʻz ishiga tutindi . | mirza | mirza |
| s54 | shimolda tangritogʻ , janubda qoraqurutogʻi , sharqda taklimakan choʻli , gʻarbda pomir togʻlari bilan tutashgan . | pomir | Pomir |
| s631 | ajoyib , shunday aqlli bo'ling , qizim , - dedi mirza mahmud ich kuyarlik bilan qizining peshonasidan oʻpib qoʻyib , | mirza | mirza |
| s612 | qani boshladik , qogʻoz qalamingizni tayyorlang , qizim , - dedi mirza mahmud . | mirza | mirza |
| s53 | va sayohatga chiqishdan oldin qashqarga doir bir muncha ashyolarni koʻrib , bu haqida hali savodli boʻlib qoldim . | qashqarga | qashqar |

NOUN misollari (bosh harfli, 10):
| sent_id | gap | form | lemma |
|---|---|---|---|
| s459 | u Kompyuter orqali oy sharidagi eng katta savdo markaziga kirdi . | Kompyuter | Kompyuter |
| s1 | Shevalarni saqlash shevasi. | Shevalarni | sheva |

### UT
| UPOS | FEATS kalitlari |
|---|---|
| ADJ | Case, Degree, ExtPos, Foreign, Number, Person |
| NOUN | Abbr, Case, Foreign, Number, Poss |
| PROPN | Abbr, Case, Foreign, Number, Poss |
| VERB | Aspect, Case, Mood, Number, Person, Polarity, Tense, VerbForm, Voice |

NOUN jami: 2152, Number kaliti bor: 2107; PROPN jami: 308

PROPN misollari (10):
| sent_id | gap | form | lemma |
|---|---|---|---|
| 12 | Vladimir Zelenskiy 10-noyabr kuni Ukraina Qurolli kuchlari Ukraina janubidagi 40 dan ortiq aholi punktlarini ozod qilganini maʼlum qildi. | Zelenskiy | Zelenskiy |
| 38 | U AQSHga Ukraina suvereniteti va hududiy yaxlitligini himoya qilishda yordam bergani uchun minnatdorlik bildirgan. | Ukraina | Ukraina |
| 99 | “Kamolot” yoshlar ijtimoiy harakati tomonidan ham ayni yoʻnalishda bir qator xayrli ishlar amalga oshirilmoqda. | Kamolot | Kamolot |
| 100 | Oʻzbekiston terma jamoasi aʼzolaridan Sharofiddin Lutfullayev, Jonibek Muqimov, Olim Xudoyqulov va Botir Xoʻjayev bronza medal bilan taqdirlandi. | Botir | Botir |
| 302 | Zuhraning koʻzlari yumuq, qalin kipriklari orasidan yosh sizar edi. | Zuhraning | Zuhra |
| 11 | Alloh taolo yaqinlashayotgan Ramazon hayitini barchalarimizga muborak qilsin! | Alloh | Alloh |
| 378 | Bir kuni xoʻjayin Jek Londonning kitobini ovoz chiqarib oʻqiyotganimni koʻrib qoldi. | Jek | Jek |
| 92 | Perulik sudya Mario Gerra Bonifasio mamlakat sobiq prezidenti Alexandro Toledo va uning turmush oʻrtogʻi Eliane Karpni hibsga olishga order berdi. | Gerra | Gerra |
| 347 | Qirq kun deganda Jayxunning Xorazm sohillarida Amir Temur lashkarlarining toʻzon bulutlari va “suron” sadolari osmonni tutdi. | Xorazm | Xorazm |
| 209 | Mirzaobod tumanida Sirdaryo viloyati iqtisodiyotini rivojlantirishga doir loyihalar taqdimoti oʻtkazildi. | Sirdaryo | Sirdaryo |

NOUN misollari (bosh harfli, 10):
| sent_id | gap | form | lemma |
|---|---|---|---|
| 110 | Odam choʻkishni ixtiyor qilgan boʻlsa, uni qutqarishning imkoni yoʻq. | Odam | odam |
| 238 | Suv tejovchi texnologiyalarni keng joriy qilish sohadagi eng asosiy vazifadir. | Suv | suv |
| 319 | Maktabda shunaqa narsalarni oʻrgatmasa nimani oʻrgatadi? | Maktabda | maktab |
| 143 | Yigʻilishda mutasaddilar sohadagi chora-tadbirlar ijrosi yuzasidan hisobot berdi. | Yigʻilishda | yigʻilish |
| 420 | Qishloq xotinlarining mehnatda qavargan qoʻllari, qizargan ol yonoqlari, kampirlarning bujur kaftlarini tamsil etadigan mumsik va oʻksik buta timsolga aylandi. | Qishloq | qishloq |
| 457 | Oriyati bor odam erdan chiqqan xotinga oshiq boʻladimi? | Oriyati | oriyat |
| 3 | Qirgʻiziston Respublikasi prezidenti Sadir Japarov 10-noyabr kuni Turkiy davlatlar tashkiloti Davlat rahbarlari kengashi yigʻilishida ishtirok etish uchun Oʻzbekistonga keldi. | Davlat | davlat |
| 401 | Odamlar pishirgan taomlaridan boshqalarga ilinishardi. | Odamlar | odam |
| 418 | Qish sovuqlarida odamlar ogʻzidan hovur chiqa-chiqa toʻy-tomosha qilishadi. | Qish | qish |
| 77 | Pensionerlar pensiyaning butun miqdori yoki uning bir qismi plastik kartaga oʻtkazilishidan bosh tortish huquqiga egami? | Pensionerlar | pensioner |

## 6. compound:lvc, compound:svc, iobj
### UzUDT / compound:lvc (jami: 21)
| gap | form | HEAD form |
|---|---|---|
| biz bu boʻlimdagi matnlarni oʻqish orqali , hayotning go'zal va rangdorligini shunday his qila olamiz . | his | qila |
| seni shuhratparaslikning qalami  qilishni xayol qilganlarga hargiz ochilmaysan . | xayol | qilganlarga |
| yaxshilab uzoqqa nazar soladigan boʻlsangiz , koʻkka talpinuvchi burgut , bolasini bagʻrigʻa bosib yotgan ona , qatorlashib bir - biriga o'ralashib yotgan ilon - ilon ajdaho , sher , yoʻlbarslar koʻz oldingizga keladi . … | nazar | soladigan |
| - kema choʻkib ketishga yana qancha daqiqa bor ? | choʻkib | ketishga |
| kishilar shumlik purkab turadigan nafis bir qatlam tuman ichida bu qora rangli haykalning dengiz qo'yniga kirib katganiga qarab turdi . | purkab | turadigan |
| kishilar shumlik purkab turadigan nafis bir qatlam tuman ichida bu qora rangli haykalning dengiz qo'yniga kirib katganiga qarab turdi . | kirib | katganiga |
| nima uchun birov uni shuncha koʻp pulga sotib oldi ? › › | sotib | oldi |
| yoʻl ustidagi muzlar pora - pora bo'lib ketgan shisha parchalaridek sochilib yotadi . | bo'lib | ketgan |

### UzUDT / compound:svc (jami: 8)
| gap | form | HEAD form |
|---|---|---|
| Aslida bunday tadqiqotlarda biror sheva yoki lahjaning adabiy tildan farqidan oldin umumiyligini körsatib berish kerak. | körsatib | berish |
| u yetishtirilgan hamma piyozni yigʻib olmoqchi bo'lgan ekan , bola shartnomani koʻrsitib turib debdi . | bo'lgan | ekan |
| biz turmushda har xil muammolarga duch kelib turamiz . | duch | kelib |
| eng tanish zamondoshlaringni tasvirlash orqali ularga odam boshidan oʻtkazib kelishi mumkin boʻlgan qiyinchiliklarni soʻzlatasan . | oʻtkazib | kelishi |
| birlari boshini quyi solib , koʻzlarini yumib , hasrat ichida mungli turgan qari boboga o'xshasa , gohi birlari boshiga toj taqqan , ustiga oltin jilvali uzun koʻylak kiygan qizga , yana birlari yo'g'on chopon kiyib olgan zabardast polvonlarga o'xshaydi . | kiyib | olgan |
| kunlarning birda dalada ishlayotgan dehqon nihoyatda asl bir marmar haykalni qazib oldi – da , uni olib borib xilma-xil noyob sanʼat buyumlarini yigʻib saqlaguvchiga sotdi . | olib | borib |
| shuning bilan hasharotlarning barcha turi muzlab oʻlib ketdi . | oʻlib | ketdi |
| siz « yetti oʻlchab bir kes » , « yaxshi chora ishning yarmi » , « savob qilsang savatda suv to'xtaydi » degan maqollarni tushunib olganmisiz ? | tushunib | olganmisiz |

### UzUDT / iobj (jami: 3)
| gap | form | HEAD form |
|---|---|---|
| Shu paytgacha bizda shevalar böyicha tadqiqotlarda ularning adabiy tildan farqi qancha köp körsatilsa, shuncha ijobiy baholanib kelinmoqda. | tildan | farqi |
| eng tanish zamondoshlaringni tasvirlash orqali ularga odam boshidan oʻtkazib kelishi mumkin boʻlgan qiyinchiliklarni soʻzlatasan . | ularga | soʻzlatasan |
| ularga kishilik hayotining haqiqatini tanitasan . | ularga | tanitasan |

### UT / compound:lvc (jami: 215)
| gap | form | HEAD form |
|---|---|---|
| Oʻzbekistonda yil boshidan beri soliq tushumlari qanday oʻzgargani tahlil qilindi. | tahlil | qilindi |
| Qirgʻiziston Respublikasi prezidenti Sadir Japarov 10-noyabr kuni Turkiy davlatlar tashkiloti Davlat rahbarlari kengashi yigʻilishida ishtirok etish uchun Oʻzbekistonga keldi. | ishtirok | etish |
| Chilonzor tumanida 58 tup daraxtni kesib tashlab, tabiatga qariyb 800 mln soʻmlik zarar yetkazgani uchun Dream House Stroy kompaniyasi mansabdorlariga nisbatan jinoyat ishi ochildi. | zarar | yetkazgani |
| Soʻnggi ikki yil ichidagi voqealar dunyodagi milliardlab odamlarning hayotiga halokatli taʼsir koʻrsatdi. | taʼsir | koʻrsatdi |
| Ispaniya kutilmaganda Oʻrtayer dengizidan Italiyaga kirib kelayotgan muhojirlarni oʻziga qabul qilish toʻgʻrisidagi taklif bilan chiqqan. | qabul | qilish |
| Alloh taolo yaqinlashayotgan Ramazon hayitini barchalarimizga muborak qilsin! | muborak | qilsin |
| Vladimir Zelenskiy 10-noyabr kuni Ukraina Qurolli kuchlari Ukraina janubidagi 40 dan ortiq aholi punktlarini ozod qilganini maʼlum qildi. | ozod | qilganini |
| Vladimir Zelenskiy 10-noyabr kuni Ukraina Qurolli kuchlari Ukraina janubidagi 40 dan ortiq aholi punktlarini ozod qilganini maʼlum qildi. | maʼlum | qildi |

### UT / compound:svc (jami: 138)
| gap | form | HEAD form |
|---|---|---|
| Ichki ishlar vazirligi, “UzAuto Motors” AJ tomonidan yuqorida keltirilgan chora-tadbirlar ijrosi bajarilishi hamda natijasi boʻyicha Agentlikka axborot kiritib borilishiga kelishildi. | borilishiga | kiritib |
| Pekin shahrida Oʻzbekiston va Xitoy aviatsiya hukumatlari oʻrtasida muzokaralar boʻlib oʻtdi. | oʻtdi | boʻlib |
| 46 yoshli mutaxassis bunga qadar “Mahalla” xayriya fondining Toshkent shahar boʻlimiga boshliq vazifasida ishlab kelayotgandi. | ishlab | kelayotgandi |
| Samarqandda viloyat epidemiyaga qarshi kurashish favqulodda komissiyasining navbatdagi yigʻilishi boʻlib oʻtdi. | oʻtdi | boʻlib |
| Qolgan turlardan soʻng futbolchilar bilan yangi shartnomalar borasida muzokaralar olib boramiz. | muzokaralar | boramiz |
| Qolgan turlardan soʻng futbolchilar bilan yangi shartnomalar borasida muzokaralar olib boramiz. | olib | boramiz |
| U portlash paytida metroda boʻlgan hamda voqeadan soʻng aloqaga chiqmay qoʻygan. | aloqaga | qoʻygan |
| U portlash paytida metroda boʻlgan hamda voqeadan soʻng aloqaga chiqmay qoʻygan. | chiqmay | qoʻygan |

### UT / iobj (jami: 69)
| gap | form | HEAD form |
|---|---|---|
| Chilonzor tumanida 58 tup daraxtni kesib tashlab, tabiatga qariyb 800 mln soʻmlik zarar yetkazgani uchun Dream House Stroy kompaniyasi mansabdorlariga nisbatan jinoyat ishi ochildi. | mansabdorlariga | ochildi |
| Soʻnggi ikki yil ichidagi voqealar dunyodagi milliardlab odamlarning hayotiga halokatli taʼsir koʻrsatdi. | hayotiga | koʻrsatdi |
| Ispaniya kutilmaganda Oʻrtayer dengizidan Italiyaga kirib kelayotgan muhojirlarni oʻziga qabul qilish toʻgʻrisidagi taklif bilan chiqqan. | oʻziga | qabul |
| Ispaniya kutilmaganda Oʻrtayer dengizidan Italiyaga kirib kelayotgan muhojirlarni oʻziga qabul qilish toʻgʻrisidagi taklif bilan chiqqan. | taklif | chiqqan |
| Alloh taolo yaqinlashayotgan Ramazon hayitini barchalarimizga muborak qilsin! | barchalarimizga | qilsin |
| Samarqandda viloyat epidemiyaga qarshi kurashish favqulodda komissiyasining navbatdagi yigʻilishi boʻlib oʻtdi. | epidemiyaga | kurashish |
| Barcha avtosalonlar avtomobillarni xaridorlarga berishni qayta tikladi va odatiy tartibda oʻz faoliyatini davom ettirmoqda. | xaridorlarga | berishni |
| Janubiy Koreya hukumati mamlakat prezidentiga tuhfa qilingan delikates qoʻziqorinlarga javob tariqasida Shimoliy Koreyaga 200 tonna mandarin joʻnatdi. | qoʻziqorinlarga | javob |

## 7. FEATS ko'p qiymatli holatlar
### UzUDT: jami 353 ta
| sent_id | form | FEATS |
|---|---|---|
| s37 | maslahati | Number[psor]=Plur,Sing |
| s41 | koʻki | Number[psor]=Plur,Sing |
| s44 | qishloqdagi | Number[psor]=Plur,Sing |
| s44 | qutulganiga | Number[psor]=Plur,Sing |
| s56 | aholisi | Number[psor]=Plur,Sing |
| s57 | aholisining | Number[psor]=Plur,Sing |
| s57 | qismini | Number[psor]=Plur,Sing |
| s58 | shahri | Number[psor]=Plur,Sing |
| s58 | viloyatining | Number[psor]=Plur,Sing |
| s58 | markazi | Number[psor]=Plur,Sing |

### UT: jami 0 ta
| sent_id | form | FEATS |
|---|---|---|
