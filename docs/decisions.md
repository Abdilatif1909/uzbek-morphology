# Qarorlar jurnali

Holat: tasdiqlangan qarorlar va ochiq qolgan tanlovlar alohida berilgan.
Dalillar faqat ko'rsatilgan fayl, commit yoki manbalardagi tekshirilgan
holatga asoslanadi.

## Tasdiqlangan

### C1. Raw treebanklar o'zgartirilmaydi

Raw treebank fayllari manba nusxasi bo'lib qoladi; hosila va tuzatishlar
alohida, versiyalangan joyda saqlanadi. Dalil: [data_sources.md](data_sources.md),
raw nusxalar tekshirilgan commitlar UzUDT `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9`
va UT `65cbf83058a121826ca30cd3bb33e6c48bec81a9`.
2026-11-19 da foydalanuvchi UT klonini `r2.19` tagiga o'tkazishga
ruxsat berdi; yangi pin [data_sources.md](data_sources.md) da.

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
keyin teng bo'lgan yagona juftlik train `s443` → test `s132`. Tasdiqlangan
qaror: `s132` final test hisobidan chiqariladi, `s443` esa trainda qoladi.
Raw fayldan hech narsa o'chirilmaydi. Dalil:
[schema_comparison.md](../results/schema_comparison.md),
[schema_comparison_part3.md](../results/schema_comparison_part3.md),
[V3 auditi](sampling_v3_audit.md), commit `8c74f1e` va foydalanuvchi
tasdig'i.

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
snapshotiga mos edi. Endi `r2.19` tanlangan: UzUDT ma'lumotlari
o'zgarmagan, UT r2.19 ga o'tkazilgan. Dalil:
[treebank reliz auditi](treebank_release_audit.md) va
[data_sources.md](data_sources.md).

### C8. Relizlararo matn mosligi va UDPipe leakage qayta hisobi

`r2.17` va `r2.18` relizlari R1/R2 apostrof qoidasi hamda bo'shliqlarni
birlashtirishdan keyin `# text` bo'yicha solishtirildi. `sent_id` bo'yicha
chiqarilgan avvalgi "480 train / 198 test matni o'zgargan" xulosasi
noto'g'ri: ID'lar relizlar orasida qayta raqamlangan. Matn bo'yicha
matritsa, 542 umumiy noyob matn, 138 faqat r2.17 da va 141 faqat r2.18
da uchragan matn [treebank auditida](treebank_release_audit.md), ID
mosliklari esa [CSV'da](../results/uzudt_r217_r218_idmap.csv).

UDPipe 2.17 train/dev manba to'plami bilan exact normalized-text overlap
oldingi v1 testda `s132` chiqarilganda 0/200; `s132` kiritilsa 1/201 (`s132` ↔
`s440`). Yaqin duplicate overlap va
UT test bilan kesishuv noma'lum; 0/200 exact match boshqa leakage turi
yo'qligini isbotlamaydi. Dalil: [silver vositalar tahlili](silver_tools.md)
va [treebank auditi](treebank_release_audit.md).

### C9. UT `obl` holati va gold annotation

Gold treebank yozuvlari o'zgartirilmaydi. Asosiy UT natijasi tanlangan
r2.19 relizidagi **as released** annotation bo'yicha beriladi; r2.18
bilan sensitivity analysis alohida ko'rilishi mumkin. Raw UT fayliga
mahalliy gold tuzatish kiritilmaydi.
Dalil: [validator auditi](sampling_v3_audit.md) va r2.18/r2.19
[reliz taqqoslash](treebank_release_audit.md); r2.19 upstream'da 45 ta
`obl` → `nmod`, 2 ta `obl` → `advcl` o'zgarishi bor. Avvalgi
47 ta `obl` → `nmod` degan xulosa tuzatildi.

### C10. Parser baseline va tayyor modeldan foydalanish

Ochiq baseline parserlar tasdiqlangan loyiha splitida qayta o'qitiladi.
Tayyor parserlar faqat tashqi data point; ular asosiy gold test natijasi
sifatida talqin qilinmaydi. UDPipe 2.17 r2.18 testdan `s132` chiqarilgan
200 gap bilan exact normalized-text kesishuvida 0/200. Yaqin duplicate
kesishuv va UT overlap noma'lum. Dalil: [silver vositalar tahlili](silver_tools.md)
va [split protokoli](split_protocol.md).

### C11. Yangi gold annotation sxemasi

UzUDT konvensiyalari (Variant A) yozma qo'llanma bilan amal qilinadi.
UT'ni taqqoslash uchun Variant C mapping faqat alohida evaluation view'da
qo'llanadi; asl gold annotation o'zgarmaydi. Variant B tanlanmagan.
Dalil: [annotation rejasi](annotation_plan.md) va foydalanuvchi tasdig'i.

### C12. Pilot pre-annotation

Pilot manual-first bo'ladi; UDPipe 2 (CC BY-NC-SA) pre-annotation
ishlatilmaydi. O'zimiz qayta o'qitgan parser bilan pre-annotation faqat
keyingi, alohida tajriba sifatida ko'rilishi mumkin. Dalil:
[pilot protokoli](pilot_protocol.md), [annotation rejasi](annotation_plan.md)
va foydalanuvchi tasdig'i.

### C13. Reliz va cross-validation parametrlari

Foydalanuvchi UD `r2.19`, `K=5` va `seed=42` ni tasdiqladi.
Dalil: 2026-11-19 dagi foydalanuvchi ko'rsatmasi;
[reliz auditi](treebank_release_audit.md).

### C14. Testdan ikkinchi yaqin gapni chiqarish

Foydalanuvchi `s130`ni ham testdan chiqarishni tasdiqladi; `s442`
train'da qoladi. `s132` ham chiqarilgan, `s443` train'da qoladi.
V2 test 199 gap. `s110` va `s129` uchun qo'shimcha chiqarish qarori
o'sha paytda qabul qilinmagan. Dalil: [split auditi](split_protocol.md)
va 2026-11-19 foydalanuvchi qarori. Keyingi qaror: C15.

### C15. V3 test va tekshirish flaglari

Foydalanuvchi `s129`ni ham testdan chiqarishni tasdiqladi; `s441`
train'da qoladi. V3 test 198 gap. `s110` testda qoladi va `s438` bilan
yaqin juft sifatida manifestda belgilanadi. Yangi aniqlangan `s117` va
foldlararo `s563`/`s566` uchun qo'shimcha chiqarish yoki foldni
o'zgartirish o'sha paytda tasdiqlanmagan; keyingi qaror C16.
Dalil: 2026-11-19 foydalanuvchi ko'rsatmasi,
[containment auditi](../results/containment_block_audit_v3.json),
[V3 manifest](../data/splits/v3/manifest.json).

### C16. V4 split va fold guruhlari

`s117` testdan chiqariladi, `s439` trainda qoladi; `s131` hozircha
testda. `s110` testda qoladi va `s438` bilan yaqin juft sifatida
belgilanadi. Train ichida Jaccard `>=0.6` yoki butun gap kamida
4 FORM tokendan iborat ketma-ket containment bo'lsa, transitive
connected-component guruhi bir foldda saqlanadi. `s563`/`s566`
shu sabab bitta foldda. V4 test 197 gap.
Dalil: 2026-11-19 foydalanuvchi qarori va
[V4 manifest](../data/splits/v4/manifest.json).

### C17. Baseline vositalari

Tier 1: majority, FORM va statistical morphology-aware variantlari.
Tier 2: UDPipe 1; MaltParser faqat Java va litsenziya tekshiruvidan keyin
alohida. Tier 3: Stanza va SuPar. Legacy UDPipe 2, Trankit va MaChAmp
hozircha chiqarilgan. Har vositada faqat train fold validation, yakuniy
test esa faqat oxirida; sabab va manbalar [reja](baseline_plan.md) da.
Dalil: 2026-11-19 foydalanuvchi qarori.

### C18. V4 testning ikki baholash varianti

Split V4 muzlatildi: UzUDT train 483, test 197, UT test 500. `s110` va
`s131` asosiy testda qoladi; gap darajasida aynan dublikat topilmagan,
`s110` esa `s438` bilan yaqin juft, `s131` esa qo'shimcha belgilangan flag
sifatida qaraladi. Baholash ikkita oldindan belgilangan variantda
hisoblanadi:

1. barcha 197 test gapi bilan (asosiy);
2. `s110` va `s131` chiqarilgan 195 test gapi bilan (sensitivity).

Ikkala metrika bir xil muzlatilgan prediction'dan olinadi va ikkinchi
variantda qayta training qilinmaydi. Dalil: 2026-11-19 foydalanuvchi
qarori, [V4 manifest](../data/splits/v4/manifest.json),
[registr/domen auditi](../results/case_domain_audit.md).

### C19. Registr, gold FORM va yangi gold split

2026-11-19 foydalanuvchi quyidagi qarorlarni tasdiqladi:

1. Asosiy tajribalarda model kirishi `NFC → R1/R2 apostrof
   normalizatsiyasi → lower()` tartibida qayta ishlanadi. Raw va gold
   fayllardagi asl `FORM` o'zgartirilmaydi; kichik harf preprocessing
   kirishida vaqtinchalik qiymat bo'ladi.
2. Registr ablation hozir o'tkazilmaydi, chunki UzUDT train'da bosh harfli
   o'qitish namunasi yetarli emas. Robustlik uchun kichik harfda
   o'qitilgan model UT'da (a) asl registrda va (b) kichik harfga
   keltirilgan kirishda baholanadi.
3. Yangi gold `FORM` asl registrda yoziladi. Bu UzUDT konvensiyasidan
   ataylab qilingan yagona registr farqidir.
4. Yangi Wikipedia gold hajm aniqlangandan keyin page/revision
   guruhlarini buzmasdan train/dev/testga bo'linadi.
5. Uchta mustaqil test saqlanadi: UzUDT (hikoya), UT (yangilik + badiiy)
   va Wikipedia gold (ensiklopedik).

Dalil: [registr/domen auditi](../results/case_domain_audit.md). UzUDT
train'da bosh harfli FORM 4/4304 (0,09%) va gap boshidagi bosh
harf 0/483; UT'da mos ravishda 775/4981 (15,6%) va 492/500 (98,4%).
UzUDT train/testdagi `" ,"` bilan belgilangan oldindan tokenizatsiya
qilingan gaplar 49,482402% va 53,299492%, UTda 0%.

## Ochiq qarorlar

- Gold annotation hajmi; pilotning vaqt natijasidan keyin tanlanadi.
- QA: ikki annotator yoki bitta annotator + takroriy annotation, hamda
  double-annotation ulushi.
- Yangi Wikipedia goldning hajmi va train/dev/test nisbatlari.
