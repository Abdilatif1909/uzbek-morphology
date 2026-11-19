# V3 tasodifiy namuna va treebank auditi

Sana: 2026-11-19. Shard revision va hash:
`ba08f75ce2680c5fe35921ff45905f8c709db534`,
`c030d26a7aa04b85ed8a1be158ec97b3a354b73fc43d5fa9316e2ecf0eb1c16b`.

## Namuna usuli

Parquet bo'laklab o'qilib Wikipedia + Digital hujjat ID lari va row-group
indeksi yig'iladi: 7 797. `seed=42` bilan hujjatlarning tasodifiy
permutatsiyasi olinadi; shu tartibdagi guruhlar qayta o'qilib vaqtinchalik
diskdagi SQLite bazaga yoziladi, guruh bajarilgach bo'shatiladi. Har bir
hujjatning barcha segment indekslari alohida seeded RNG bilan aralashtiriladi.
Bu butun shard matnini xotiraga yig'maydi, lekin bitta batch va bitta
hujjatning segmentlari xotirada bo'ladi; disk ham kerak. `document_batch_size`
va `batch_size` sozlanadi. Tekshirilgan hujjatlar tartibida 1 000 mos gap
topilganda jarayon to'xtaydi; har bir hujjatdan eng ko'p 5 asosiy lotin
gap. Dedup va boshqa filtrlar tanlovni shartlaydi, shuning uchun yakuniy
gaplar barcha korpus gaplarining oddiy tasodifiy namunasi emas.

`data/external/v3/` — gitga kirmaydigan yangi natijalar. Har bir asosiy va
alohida gapda `sentence_index` (noldan) va `document_sentence_count` bor.
Segmentation misollari avtomatik va hali qo'lda tekshirilmagan.

| Ko'rsatkich | V2 | V3 |
|---|---:|---:|
| Asosiy gaplar | 1 000 | 1 000 |
| Hujjatlar | 258 | 219 |
| Birinchi uchdan bir | 673 | 383 |
| O'rta uchdan bir | 202 | 339 |
| Oxirgi uchdan bir | 125 | 278 |

O'rin `min(2, 3 * sentence_index // document_sentence_count)` bilan
guruhlandi. Qisqa hujjatlarda ba'zi guruhlar bo'sh bo'lishi mumkin;
bir gapli hujjat birinchi guruhga kiritiladi. V2 da gaplar umumiy soni
saqlanmaganligi sababli uning 258 ta hujjati aynan shu sharddan qayta
o'qilib, o'zgarmagan qisqartmalar bilan sanaldi. V3 da 220 hujjat ko'rildi,
219 tadan gap olindi; hujjatiga qarab gaplar soni: 1:6, 2:10, 3:14,
4:13, 5:176. R2: 2; exact, normalized va 3-gram Jaccard >= 0.85 gold
moslik: 0. Ikkinchi ishga tushirishda besh chiqish fayli baytma-bayt teng.
Fayllar hujjat nomi yoki URL bermasligi haqidagi oldingi cheklov saqlanadi.

## Validator tahlili

`data/external/ud-validation-670066fc/` dagi oldingi
`--lang uz --level 5 --max-err 0` loglar qayta sanaldi.
Hodisalar sent_id soni emas, validator bergan hodisalar sonidir.

| Daraja/test ID | Son | sent_id misollari | Ma'nosi |
|---|---:|---|---|
| SYNTAX `obl-should-be-nmod` | 47 | 7, 8, 10 | Nominal boshga bog'langan `obl` uchun `nmod` tavsiyasi: relatsiya yorlig'i/qoidasi, sikl yoki ildiz xatosi emas |
| SYNTAX `too-many-objects` | 1 | 277 | Predikat ostida bir nechta bevosita `obj` relatsiyasi: argument va yorliq qoidasi; bu hodisa o'zi sikl, ko'p ildiz yoki buzilgan HEAD testiga teng emas |
| WARNING `verbform-fin-without-mood` | 22 | 1, 2, 4 | Finite fe'lda Mood xususiyati yo'q |
| WARNING `pron-det-without-prontype` | 23 | 26, 27, 32 | PRON/DET uchun PronType xususiyati yo'q |

`too-many-objects` faqat bir marta uchragan: 3 ta alohida misol mavjud
emas. UzUDT train va test normalized loglarida ogohlantirish 0; UT 45 ta
ogohlantirishini UzUDTga tatbiq qilib bo'lmaydi. Raw fayllarda qo'shimcha
CRLF FORMAT hodisasi bor; tafsilotlar `validation_and_sample_v2.md` da.
Bu ro'yxat boshqa tekshiruvlarda xato bo'lmasligining umumiy isboti emas.

## UzUDT train-test dublikatlari

CoNLL-U `# text` maydonlari juftlab solishtirildi. Aynan teng: bitta
juftlik, train `s443` — test `s132`. Tasdiqlangan apostrof R1/R2
normalizatsiyasi qo'llanib teng: yana shu bitta juftlik, qo'shimcha juftlik
yo'q. Bu hisob katta-kichik harf yoki bo'shliqlarni qo'shimcha
normallashtirmaydi. Hech bir gap o'chirilmagan.
