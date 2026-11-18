# Decisions log
Har bir qaror "tasdiqlangan" yoki "taklif" holatida. Raqamlar results/ dagi skript chiqishidan.

## D1. Raw ma'lumotga tegilmaydi (tasdiqlangan)
Barcha o'zgartirishlar data/processed/ da, skript va versiya bilan. Raw repolarning URL va commit hash lari docs/data_sources.md da.

## D2. Baholash tuzilmasi (taklif)
Har treebank alohida baholanadi. Qo'shimcha: birlashtirilgan o'qitish (treebank belgisi bilan) va cross-treebank test (UzUDT->UT, UT->UzUDT).

## D3. Cross-validation va leakage (taklif)
Gaplar ketma-ket bloklarga bo'linadi; train va test bloklari orasida kamida 30 gaplik bo'sh oraliq. Asos: UzUDT da qo'shni gaplar leksik o'xshashligi tasodifiy darajaga (o'rtacha + 2*SE qoidasi) faqat k=25 da tushadi (schema_comparison_part3). Bu minimal baho; UT uchun lag natijasi hali ko'rilmagan.

## D4. Takroriy gap (tasdiqlangan topilma)
"yaqinlashib qarasa , bir yonayotgan gulxan ekan ." UzUDT test (s132) va train (s443) da. HEAD lar bir xil, DEPREL 2 ta tokenda farq qiladi. Baholashda test dagi nusxa chiqariladi va holat hisobotda qayd etiladi.

## D5. Normalizatsiya (taklif, kutilmoqda)
Apostrof variantlari (U+0027, U+02BB, U+02BC, U+2018, U+0060) bir belgiga, ö -> oʻ va hokazo, bir xil qoida barcha modellarga; asl forma saqlanadi. Kichik/bosh harf va ko'rinmas belgilar qoidasi schema_comparison_part3 ning 3-bo'limi ko'rilgach belgilanadi.

## D6. FEATS moslashtirish (taklif)
XPOS ishlatilmaydi (UT da hammasi "_"). Egalik: UzUDT dagi Person[psor]/Number[psor] va UT dagi Poss=Yes umumiy belgiga keltiriladi. Number=Sing UT da nominallarda doim yoziladi, UzUDT da faqat belgilanganda; yagona qoida tanlanadi. Vergulli qiymatlar (Number[psor]=Plur,Sing) ajratiladi.

## D7. Gold annotatsiyaga tegilmaydi (tasdiqlangan)
HEAD/DEPREL avtomatik o'zgartirilmaydi. Treebanklar farqlari (Conv/advcl/compound:svc, dep, iobj, compound:lvc) hisobotda alohida tahlil qilinadi.

## D8. Ochiq masalalar
- Gold ma'lumotni kengaytirish hajmi: qo'lda tekshiruvchilar mavjudligiga bog'liq (javob kutilmoqda).
- UT da 55/500 gapning ildizi VerbForm=Conv (UzUDT: 5/684): sababi aniqlanmagan.
- TALLIP talablari, kvartil, APC: 0-bosqich bajarilmagan.
