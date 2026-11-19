# Qarorlar jurnali

Holat: qarorlar tasdiqlangan topilmalar va foydalanuvchi tanlashi kerak
bo'lgan takliflarga ajratilgan. Dalillar faqat ko'rsatilgan fayl, commit
yoki manbalardagi tekshirilgan holatdir.

## Tasdiqlangan

### C1. Raw treebanklar o'zgartirilmaydi

Raw treebank fayllari manba nusxasi bo'lib qoladi; hosila va tuzatishlar
alohida, versiyalangan joyda saqlanadi. Dalil: [data_sources.md](data_sources.md),
raw nusxalar tekshirilgan commitlar UzUDT `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9`
va UT `65cbf83058a121826ca30cd3bb33e6c48bec81a9`.

### C2. Tashqi korpus reviziyasi

Wikipedia + Digital tajriba korpusi uchun tanlangan reviziya
`ba08f75ce2680c5fe35921ff45905f8c709db534`. Faqat tekshirilgan
`train-00025-of-00136.parquet` shardidan foydalanilgan. Dalil:
[extraction_preflight.md](extraction_preflight.md),
[V3 auditi](sampling_v3_audit.md), commit `d4e1f4d` va
`8c74f1e7ad5b95bb5cf2fc0f72882fbaf0d6771b`.

### C3. Apostrof normalizatsiyasi R1/R2

Tasdiqlangan qoida [normalizatsiya modulida](../src/normalize_apostrophes.py)
va [normalizatsiya testlarida](../tests/test_normalize.py) joriy qilingan:
R1 belgilar `o/g/O/G` dan keyin U+02BB, boshqa lotin harfidan keyin
(so'z ichida yoki oxirida) U+02BC ga o'tadi. R2 holatlar o'zgartirilmay,
belgilanadi. Dalil: [apostrof hisoboti](../results/apostrophe_report.json),
commit `376dfe4`.

### C4. UD validatsiyasi qaydi

Rasmiy UD validator `tools` commit
`670066fcaca89cd5d4325fe81b4ee08d20130b12`, `--lang uz --level 5`
bilan ishga tushirilgan. Raw UzUDT train/test va UT testda `non-unix-newline`
FORMAT hodisasi; normalizatsiyalangan nusxalarda bu hodisa yo'q. UT testda
48 SYNTAX hodisasi va 45 WARNING bor; UzUDT train/test normalized loglarida
ogohlantirish 0. Dalil:
[validatsiya hisoboti](validation_and_sample_v2.md) va
[hodisalar tahlili](sampling_v3_audit.md), commit `63b187c` va
`8c74f1e`.

### C5. UzUDT train-test dublikat

`# text` bo'yicha aynan teng va tasdiqlangan apostrof normalizatsiyasidan
keyin teng bo'lgan yagona juftlik train `s443` → test `s132`. Dalil:
[schema_comparison.md](../results/schema_comparison.md),
[schema_comparison_part3.md](../results/schema_comparison_part3.md),
[V3 auditi](sampling_v3_audit.md), commit `8c74f1e`.

### C6. Pre-annotation natijasi silver bo'lib qoladi

Parser yoki avtomatik vosita chiqargan annotatsiya `silver`; faqat
to'liq qo'lda tekshirilgan va adjudikatsiya qilingan nusxa `gold` hisoblanadi.
Silver dev/testga qo'shilmaydi. Dalil: tasdiqlangan loyiha qoidalari va
[silver vositalar tahlili](silver_tools.md), commit `63b187c`.

### C7. Lokal treebanklarning UD reliz snapshoti

Lokal UzUDT va UT train/test CoNLL-U fayllari `r2.18` tagidagi
ma'lumot fayllariga Git blob darajasida teng. UzUDT README changelogida
2.16 initial release va machine-readable metadata'da UD 2.17 dan mavjud
deb yozadi; UT README 2.15 initial release deydi. Bu tarihiy metadata
lokal fayl snapshotini o'zi aniqlamaydi; tag/blob tekshiruvi esa v2.18
snapshotiga mos kelishini ko'rsatadi. 2026-11-19 holatida UD v2.19
rasmiy relizi e'lon qilingan, lekin loyiha klonlari v2.18 ma'lumot
snapshotiga mos. Dalil: [treebank reliz auditi](treebank_release_audit.md),
mahalliy pin commitlar va `r2.18` taglar.

### C8. Relizlararo matn mosligi va UDPipe leakage qayta hisobi

`r2.17` va `r2.18` relizlari R1/R2 apostrof qoidasi hamda bo'shliqlarni
birlashtirishdan keyin `# text` bo'yicha solishtirildi. `sent_id` bo'yicha
chiqarilgan avvalgi "480 train / 198 test matni o'zgargan" xulosasi
noto'g'ri: ID'lar relizlar orasida qayta raqamlangan. Matn bo'yicha
matritsa, 542 umumiy noyob matn, 138 faqat r2.17 da va 141 faqat r2.18
da uchragan matn [treebank auditida](treebank_release_audit.md), ID
mosliklari esa [CSV'da](../results/uzudt_r217_r218_idmap.csv).

UDPipe 2.17 train/dev manba to'plami bilan r2.18 testning kesishuvi
`s132` chiqarilgan variantda 0/200; `s132` kiritilsa, 1/201 (`s132` ↔
`s440`). r2.18 train'dagi 356/483 gap r2.17 train/dev manba to'plamiga
mos. Bu matn mosligining qayta hisobi; `s132`ni chiqarish qarori ham,
modelning aniq optimizer ma'lumotlari ham shu bilan tasdiqlanmaydi. Dalil:
[silver vositalar tahlili](silver_tools.md) va yuqoridagi ID map.

## Takliflar — foydalanuvchi tasdig'i kutiladi

### P1. `s132` test nusxasini baholashdan chiqarish

Taklif: yakuniy gold test metrikasidan `s132`ni olib tashlash, uni o'chirmasdan
istisno sifatida qayd etish. Tasdiqlanmagan. Dalil: yagona dublikat `s443`
→ `s132` ekani [V3 auditida](sampling_v3_audit.md) ko'rsatilgan.

### P2. UT `obl` → `nmod` validator holati

Asosiy tajribada UTni **as released** saqlash yoki `obl-should-be-nmod`
hodisalari bo'yicha alohida, versiyalangan tuzatilgan nusxa yaratish
variantlaridan biri tanlanishi kerak. Raw fayllar o'zgarmaydi; tuzatilgan
variant tanlansa, natija alohida dataset sifatida belgilanadi, avtomatik
ravishda gold deb hisoblanmaydi. Dalil: UT testda 47 `obl-should-be-nmod`
va 1 `too-many-objects` hodisasi ([audit](sampling_v3_audit.md));
oldin/keyin loglar ([validatsiya hisoboti](validation_and_sample_v2.md)).

### P3. Parserni qayta o'qitish

Taklif: gold train/dev bo'linishini tasdiqlagandan keyin ochiq parserlarni
faqat loyiha uchun tasdiqlangan train qismida qayta o'qitish. UT testini
alohida qarorsiz train ga qo'shmaslik. Tasdiqdan oldin train/dev/test
orasida gap, hujjat va yaqin dublikatlarni tekshirish. Dalil:
[model leakage tahlili va protokol](silver_tools.md).

### P4. Wikipedia gold, sxema, pre-annotation va QA

[annotation_plan.md](annotation_plan.md) da Wikipedia dump tanlovi,
UzUDT/UT sxema variantlari, parserdan oldindan parse qilish, vositalar,
pilot va ikki marta annotatsiya qilish rejasi yozilgan. Bular taklif:
gold hajmi, yagona sxema, pre-annotation vositasi va QA qamrovi
foydalanuvchi tomonidan hali tasdiqlanmagan.

## Ochiq qarorlar

- `s132` dublikatini yakuniy test hisobiga kiritish yoki chiqarmaslik.
- UT validatoridagi 47 ta relation tavsiyasini asosiy tajribada
  `as released` saqlash yoki alohida tuzatilgan nusxa yaratish.
- Gold kengaytirish sxemasi, parser pre-annotation va vositalar zanjiri.
- Gold gaplar hajmi va ikki annotator yoki bitta annotator + takroriy
  annotatsiya variantini tanlash.
