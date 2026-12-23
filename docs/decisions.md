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

Izoh (2026-12-23): yuqoridagi "so'z ichida yoki oxirida" iborasi
[normalizatsiya kodiga](../src/normalize_apostrophes.py) (`normalize`) mos emas.
Kodda `o/g/O/G` dan keyingi belgi U+02BB ga o'tadi; boshqa lotin harfidan
keyingi belgi faqat undan keyin ham lotin harfi kelsa (so'z ichida) U+02BC ga
o'tadi. So'z oxiridagi belgi (`o/g/O/G` dan keyingisidan tashqari)
o'zgarmaydi va R2 deb belgilanadi. Kod va ma'lumotlar o'zgartirilmadi;
yuqoridagi matn tarix uchun saqlanadi.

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

### C20. HF korpusi snapshot mavjudligi

2026-11-20 kuni tanlangan HF reviziyasi
`ba08f75ce2680c5fe35921ff45905f8c709db534` dan
`train-00025-of-00136.parquet` olishga urinish muvaffaqiyatsiz tugadi:
revision tree API `404`, `resolve` so'rovi `302` bilan CDN'ga yo'naldi
va CDN `403 AccessDenied` qaytardi. `huggingface_hub==2.4.0` bilan
shu shardni tokensiz yuklash ham HTTP `403` berdi. Ikkinchi shard
`train-00030-of-00136.parquet` yuklab ko'rilmadi, chunki jarayon
birinchi xatodan keyin to'xtatildi.
Bu kuzatuvlar snapshot fayllari o'chirilganini isbotlamaydi; bu faqat
tekshirilmagan faraz. Tekshiruv URLlari:
[revision tree API](https://huggingface.co/api/datasets/Digitaluz/uzbek-language-corpus/tree/ba08f75ce2680c5fe35921ff45905f8c709db534/data?recursive=false&expand=true),
[shard resolve](https://huggingface.co/datasets/Digitaluz/uzbek-language-corpus/resolve/ba08f75ce2680c5fe35921ff45905f8c709db534/data/train-00025-of-00136.parquet)
va [dataset API](https://huggingface.co/api/datasets/Digitaluz/uzbek-language-corpus);
2026-11-20.

Eski kompyuterda tasdiqlangani foydalanuvchi bildirgan pinlangan arxiv
qiymatlari:

| Shard | Hajm (bayt) | SHA-256 |
|---|---:|---|
| `train-00025-of-00136.parquet` | 130247333 | `c030d26a7aa04b85ed8a1be158ec97b3a354b73fc43d5fa9316e2ecf0eb1c16b` |
| `train-00030-of-00136.parquet` | 125604190 | `2dfe8ef4710c3446c0c5378c532bdfcc12836b0aa27aa4eb5f4a9b9625775d96` |

Bu arxiv nusxalar ushbu kompyuterda hali SHA-256 bilan tasdiqlanmagan:
`D:\maqolalar\data\ba08f75c` ichida Parquet shardlari yo'q; faqat
yuklash urinishidan qolgan hidden fayllar bor. Joriy HF `main` reviziyasi
`955412d35fca149ce5374daba0d01565c578a36d` alohida, tajribada
ishlatilmaydigan snapshot sifatida qayd etildi:

| Shard | Hajm (bayt) | SHA-256 |
|---|---:|---|
| `train-00025-of-00136.parquet` | 130224400 | `954279072978e3095f238ba70637ed57624cc5897d5342b5f111d857d07253c5` |
| `train-00030-of-00136.parquet` | 125600640 | `4e2fd64560b29a488edac5abb089a2afa52639461f26de253eadcaa70c9293bb` |

HF korpusi o'zgarishi mumkin. Data Availability ma'lumotida ishlatilgan
revision, har bir shard nomi, SHA-256 va yuklab olingan sana birga
ko'rsatilishi kerak. `main` dan olingan shardlarni pinlangan snapshot
o'rniga ishlatish yoki ularni aralashtirish mumkin emas; pinlangan arxiv
topilmaguncha tajriba ma'lumotlari qayta tiklangan deb hisoblanmaydi.
Pinlangan reviziyaning dataset kartasi bilan joriy kartani taqqoslash ham
API `404` sababli aniqlanmadi.

### C21. Tier 1 baseline siyosati

2026-11-20 da foydalanuvchi Tier 1 baseline siyosatini validation va
testdan oldin muzlatdi. Mashina-o'qiydigan nusxa
[tier1_policy.json](tier1_policy.json), SHA-256:
`b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`.
Har bir run logida aynan shu hash yoziladi; validation yoki test natijasi
ko'rilgach siyosat o'zgartirilmaydi.

PUNCT modeli gold UPOS'dan emas, asl `FORM` dagi barcha Unicode belgilar
P* yoki S* kategoriyasida ekanidan aniqlanadi. Ular ildiz tanlash va
non-PUNCT arc qurishdan chetda qoladi, ildizga ulanadi va fold-train'dagi
shu kichik harfli FORM uchun eng ko'p uchraydigan non-root DEPRELni oladi;
FORM OOV bo'lsa global non-root label ishlatiladi. Bu baseline qurish
qoidasi; baholashdagi PUNCTsiz ikkilamchi metrika gold UPOS=PUNCT bo'yicha
chiqariladi.

Left-chain ildizi birinchi non-PUNCT, right-chain ildizi oxirgi
non-PUNCT token; chain arc'lari qo'shni non-PUNCT tokenlarga ulanadi.
Barcha tokenlar PUNCT bo'lsa birinchi token ildiz. Root DEPREL `root`,
qolgan chain tokenlariga fold-train global non-root majority beriladi.

Statistik baseline sharoitlari alohida: faqat `model_form`, gold UPOS va
gold UPOS+FEATS. DEPREL lookup tegishli kalit bilan tuziladi; FEATS kaliti
OOV bo'lsa UPOS, keyin global non-root labelga qaytadi. Offset
`head_id - dependent_id`; faqat PUNCT bo'lmagan train arc'larida
(head'i ham PUNCT bo'lmasa) o'rganiladi. Arc juftligi ko'rilmagan bo'lsa
moslik yo'q va root-nearest fallback ishlaydi. Daraxt ildizdan boshlab
yetib borilgan head'lardan yangi dependent'larni qo'shib o'stiriladi;
har bir qadamda modal-offset arc eng yuqori train chastotasi bilan
tanlanadi. Root/offset tanlash va tenglik qoidalari
[siyosat faylida](tier1_policy.json) aniq qayd etilgan.

Gold UPOS sharoitlarida statistical root oxirgi VERB/AUX; topilmasa
oxirgi non-PUNCT token. `form_only` sharoitida UPOS ishlatilmaydi va
oxirgi non-PUNCT token olinadi. Oxirgi VERB/AUX tanlovi foydalanuvchi
belgilagan, o'zbek tilidagi fe'l-oxirgi tartibga tayanuvchi lingvistik
prior; u validation natijasiga qarab tanlanmagan. Barcha bashorat
daraxtlari bitta ildiz, to'liq head, siklsizlik va ildizga yetib borish
bo'yicha tekshiriladi; kutilgan noto'g'ri daraxtlar soni 0. Dalil:
foydalanuvchining 2026-11-20 dagi baseline siyosati tasdig'i.

### C22. Tier 1 `fix1` run va final test urinishlari

Run ID'dagi `fix1` final sensitivity hisobotini yozishda ishlatilgan
vaqtinchalik gold fayl nomi baseline'lar orasida takrorlangan xato
tuzatilganini bildiradi (`6a36b8b`). Birinchi final ishga tushirishda
birinchi baseline natijalari vaqtinchalik hisoblangan, keyingi baseline
uchun bir xil `gold_uzudt_test_without_flagged.conllu` nomi qayta
ochilganda `FileExistsError` bilan to'xtagan. To'liq yakuniy hisobot
yaratilmagan va muvaffaqiyatsiz urinishdagi natijalar ko'rilmagan yoki
model tanlash/tuning uchun ishlatilmagan.

`fix1` fayl nomi tuzatishi **birinchi 5-fold validation natijalari
ko'rilgandan keyin qilingan: ha**. Sababi final hisobot yozishda
vaqtinchalik fayl nomi to'qnashdi; bu natija sifati yoki baseline tanloviga
bog'liq emas. Baseline deterministic va tuning qilinmagan. Xato tuzatilgach,
final gate uchun kod hash'i CV bilan mos bo'lishi kerakligi sababli yangi
`fix1` run ID bilan CV qayta bajarildi (`9dbd525`). Baseline siyosati va
model qoidalari o'zgartirilmadi.

Frozen policy fayli o'zgarmaganini SHA-256 bilan tekshirdim. Joriy fayl,
`849370d`, dastlabki validation hisoboti `5d00515`, fayl tuzatishi
`6a36b8b`, yangi validation `9dbd525` va final hisobot `d83f801` da bir xil:
`b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`.

Final test **ikki marta ishga tushirilgan**: birinchi urinish sensitivity
gold fayl nomi to'qnashgani sababli to'liq tugamagan; foydalanuvchi
ruxsatidan keyingi ikkinchi ishga tushirish besh baseline va uchta test
view uchun hisobotlarni yozgan. Ikkinchi ishga tushirishdan keyin CLI
summary chiqarish qismi `list` obyektida `get` chaqirib, nonzero exit
qaytargan, ammo beshta hisobot avvaldan yozilgan edi.
CLI `ad4820d` da tuzatildi; undan keyin final ma'lumot qayta ochilmadi.
Baseline bashoratlari deterministic, test natijalari bilan tuning
qilinmagan.

### C23. Tier 2/3 siyosati muzlatildi

2026-11-20 da foydalanuvchi Tier 2/3 siyosat loyihasini o'zgartirishlar
bilan tasdiqladi va muzlatdi. Mashina-o'qiydigan siyosat
[tier23_policy.json](tier23_policy.json), SHA-256:
`bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`.
Siyosatda UDPipe 1, Stanza va SuPar pinlari, alohida venv'lar, Track A,
input sharoitlari, gridlar, xarajatga qarab seed qoidasi, model tanlash
va final testga alohida yozma tasdiq talabi qayd etilgan.

CV boshlanishidan oldin siyosat alohida commit qilinadi. Pipeline
sinovlari va xarajat logi CV'dan oldin bajariladi. UDPipe 1 uchun
fold 1 determinism tekshiruvi, Stanza/SuPar uchun tashqi pretrained
resurssiz sozlamalar va model/device mosligi alohida tekshiriladi.
Paket yoki model training'i tool-specific venv'dan tashqarida
o'tkazilmaydi. Test to'plamlari CV davomida ochilmaydi. Siyosat
muzlatilgach o'zgarish faqat yangi versiya va yozma asoslash bilan.

### C24. UDPipe 1 pipeline sinovi va CV xarajat qoidasi

Foydalanuvchi tasdiqlagan siyosat hash'i saqlanib, UDPipe 1
`venv-udpipe` ichiga `ufal.udpipe==1.4.0.1` sifatida o'rnatildi.
Fold 1 pipeline sinovi original gold `FORM`ni o'zgartirmaydigan
normalizatsiyalangan hosila bilan to'rt kirish sharoitini sinadi:
`form_only`, `gold_upos`, `gold_upos_feats` va fold-train taggerli
`predicted_morphology`. CoNLL-U round-trip o'tdi; har sharoitda noto'g'ri
daraxtlar soni 0. `gold_upos_feats` sharoitining ikki fitidagi validation
bashoratlari aynan teng; UDPipe binding seed argumentini bermaydi.

Pipeline sinovidagi o'lchangan vaqtlar va xarajat taxmini
[hisobotda](../results/tier23/udpipe1/pipeline_trial_v1.md) va
[siyosat logida](../results/tier23/udpipe1/search_budget_v1.json).
Grid 12 nuqta va to'rt sharoit uchun 5 fold x 5 seed'lik taxmin
16.6825 soat bo'lib, 12 soatlik chegaradan yuqori. UDPipe uchun seed
argumenti yo'qligi va takroriy bashoratlar teng chiqqani sababli
muzlatilgan determinism qoidasi ustun: har konfiguratsiya/sharoit/fold
uchun bitta run, 240 fit va taxminan 3.3365 CPU-soat. Bu C24 qaydi CV
boshlanishidan oldingi preflight holatini aks ettiradi; pipeline sinovining
validation ko'rsatkichlari model tanlashda ishlatilmadi. Keyingi CV
bajarilishi C25 da qayd etilgan. Final test ochilmadi.

### C25. UDPipe 1 Tier 2 CV yakunlandi

2026-11-20 da `tier23-udpipe1-cv-v1` run'i frozen policy SHA-256
`bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`
va V4 manifest SHA-256
`37fa6bbb13f63e9e5fe06d548091051a4f8b349a072123f6b1dacbe75db71beb`
asosida 5-fold validationda bajarildi. **240 fit** 12 grid sozlamasi
× 4 kirish sharoiti × 5 fold × 1 takrorni tashkil qildi. Pipeline
sinovidagi 5 seed xarajat taxmini 16.6825 soat bo'lib, 12 soatlik
chegaradan oshdi; UDPipe binding seed argumentini bermadi va fold 1 dagi
bir xil sozlama bilan ikki fit bashorati aynan teng bo'ldi. Shu sabab
oldindan qayd etilgan determinism istisnosi bo'yicha har konfiguratsiya/
fold/sharoitda bitta fit bajarildi. Metama'lumotlardagi training
vaqtlar yig'indisi 11809.08 soniya.

Pooled validation 483 gap va 5442 tokenni qamrab oldi. Har bir sharoitda
noto'g'ri daraxtlar soni 0. Tanlangan konfiguratsiyalar va CoNLL 2018
rasmiy evaluator metrikalari:

| Sharoit | Tanlangan (`structured_interval`, `learning_rate`, `l2`) | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS |
|---|---|---:|---:|---:|---:|
| `form_only` | `8, 0.03, 0.25` | 62.50% | 41.49% | 58.54% | 32.08% |
| `gold_upos` | `8, 0.03, 0.55` | 67.48% | 51.40% | 64.23% | 43.92% |
| `gold_upos_feats` | `10, 0.03, 0.55` | 69.28% | 56.32% | 66.81% | 50.44% |
| `predicted_morphology` | `0, 0.03, 0.55` | 66.91% | 50.15% | 64.14% | 42.97% |

Har sharoit uchun pooled official LAS eng yuqori bo'lgan sozlama tanlandi;
tenglikda kamroq murakkablik, so'ng parametrlarning leksikografik tartibi
qo'llandi. 240 validation bashorati saqlandi. UzUDT test va UT test
fayllariga kirmadi. Dalil:
[natijalar JSON](../results/tier23/udpipe1/cv_v1.json),
[Markdown hisobot](../results/tier23/udpipe1/cv_v1.md).
Stanza pipeline sinovi va SuPar CV navbatda.

### C26. Stanza va SuPar uchun ichki dev

2026-12-02 da foydalanuvchi muzlatilgan Tier 2/3 siyosatini
o'zgartirmaydigan qo'shimcha qarorni tasdiqladi: har bir tashqi fold
train qismining 10% gapi seed 42 bilan ichki devga ajratiladi; V4
yaqin gaplarning tranzitiv guruhlari bo'linmaydi. Bir fold uchun barcha
sharoitlar va seedlarda aynan bitta bo'linish, Stanza va SuPar uchun
bir xil fayllar qo'llanadi. Ichki dev faqat checkpoint tanlash va
early stopping uchun; konfiguratsiya tanlash tashqi CV LAS bo'yicha.
Sabab: tashqi validationni checkpoint tanlashga ishlatmaslik va har bir
tizim uchun takrorlanuvchi, guruhlarni saqlovchi dev yaratish.

Takrorlanadigan texnik tartib: 10% gap soni eng yaqin butun songa,
yarim holatda yuqoriga yaxlitlanadi; V4 manifestidagi bog'langan
komponentlar seed 42 bilan aralashtirilib, shu songa to'liq mos keladigan
guruhlar tanlanadi. Aniq son imkonsiz bo'lsa, skript xato bilan to'xtaydi.
Gap IDlari va fayllar hashlarini
[ichki dev manifesti](../data/splits/v4_internal_dev/manifest.json) qayd etadi.

O'sha qaror vaqtida UDPipe 1 qayta o'qitilmasligi belgilangan edi.
Unda tashqi fold validation fayli
`Trainer.train`ga validation sifatida uzatilgan va `early_stopping=1`
qo'llangan; xuddi shu tashqi fold bashoratlari CV bahosi va
konfiguratsiya tanlashda ishlatilgan. Shu bois UDPipe bahosi ichki dev
bilan checkpoint tanlaydigan Stanza/SuPar protokolidan farq qiladi:
UDPipe uchun tashqi fold early stoppingdan mustaqil held-out emas.
Dalil: [worker](../src/tier23_worker.py),
[CV orchestration](../src/tier23_cv.py).

### C27. UDPipe 1 CV'ni ichki dev bilan qayta bajarish

2026-12-02 da foydalanuvchi UDPipe 1 tashqi validationni early stopping
uchun ishlatganini metodologik kamchilik deb belgiladi va C26 dagi UDPipe'ni
qayta o'qitmaslik qarorini o'zgartirdi. UDPipe 1 CV aynan C26 ichki
train/dev bo'linishi bilan qayta bajariladi; tashqi fold faqat bashorat va
CV konfiguratsiya tanlovi uchun ishlatiladi. Grid va tanlash qoidasi
o'zgarmaydi. `cv_v1` arxiv bo'lib qoladi; yangi natijalar alohida
`results/tier23/udpipe1/cv_v2/` papkasiga yoziladi.
CPU parallel ishlar soni ko'pi bilan 6 ta. Bu qaror
[muzlatilgan siyosat faylini](tier23_policy.json) o'zgartirmaydi.

Izoh: ichki dev faqat early stopping va checkpoint tanlash uchun ishlatiladi.
Konfiguratsiya muzlatilgan siyosatga muvofiq tashqi CV validation LAS
bo'yicha tanlanadi. Tashqi held-out fold o'qitish va early stopping vaqtida
o'qilmaydi; u faqat o'qitish tugagandan keyin baholash uchun ishlatiladi.
UzUDT va UT final testlari ochilmaydi.

UDPipe versiyalari: `cv_v1` paket qaydida `ufal.udpipe==1.4.0.1`, worker
metama'lumotida esa `Version.current()` asosida `1.4.0` ko'rsatilgan.
Foydalanuvchi izohiga ko'ra paket versiyasidagi oxirgi `.1` Python
bog'lamasining build raqami; `Version.current()` esa ichki C++ kutubxonasi
versiyasining uch komponentini beradi. Joriy muhitdagi ikkala qiymat va
`pip freeze` [muhit qaydida](../results/tier23/udpipe1/cv_v2/env_freeze.txt).
Avvalgi worker qiymati [log metama'lumotida](../logs/tier23/udpipe1/cv_v1_native/tier23-udpipe1-cv-v1-fold1-gold_upos_feats-cfg12-rep1.json).

### C28. Stanza FEATS upstream backport

Foydalanuvchi Stanza 1.15.1 piniga upstream
[PR 1753](https://github.com/stanfordnlp/stanza/pull/1753) tuzatishini
backport qilishni tanladi. Avval FEATS embedding hisoblangan, ammo model
kirishiga uning o'rniga POS embedding qo'shilgan. CPU forward-pass
tekshiruvida tuzatishdan oldin FEATS o'zgarishi logitlarni o'zgartirmadi;
tuzatishdan keyin FEATS ham, UPOS ham arc va DEPREL logitlarini alohida
o'zgartirdi. Tekshiruv sintetik, trening emas.

Yuklangan diff SHA-256:
`3ae824e7f7673ff30b0d2396293fdac651dda69c42557f9d162fc46199b8ab28`.
Merge commit, sana, qo'llangan fayllar hashlari va qayta qo'llash tartibi
[backport qaydida](stanza_1753_backport.md). Bu o'zgarish
`tier23_policy.json`ni o'zgartirmaydi. Foydalanuvchi izohiga ko'ra,
neyron RQ2dan voz kechish bu savolni yo'qotadi; boshqa kirish tasviriga
o'tish esa kirish reprezentatsiyasini o'zgartiradi.

### C29. Ildiz bo'lmagan tokendagi `root` DEPREL — yorliq xatosi

2026-12-12 da foydalanuvchi qaror qildi: HEAD=0 bo'lmagan tokendagi `root`
DEPREL (yoki HEAD=0 tokendagi `root` bo'lmagan DEPREL) daraxt xatosi emas,
yorliq xatosi. Stanza HEAD'ni (MST) va DEPREL'ni alohida tanlaydi, shuning
uchun bunday holat tuzilmasi to'g'ri daraxtda ham uchraydi. Bashoratga hech
qanday post-processing qo'llanmaydi; rasmiy evaluator bu tokenni LAS'da
xato deb hisoblaydi.

Tier 2/3 baholash yo'lida (`src/tier23_common.py`, `inspect_predictions`)
qat'iy tekshiruvlar fitni yiqitadi: sent_id va token soni gold bilan mos,
har gapda aynan bitta HEAD=0, HEAD gap ichida, sikl yo'q. Yumshoq tekshiruv
yiqitmaydi: yuqoridagi ikki yorliq holati `root_label_mismatch_tokens`
sifatida `result.json` ga yoziladi. Tier 1 validatori
(`src/tier1_baselines.py`, `validate_tree`) o'zgarmadi.

Rasmiy `conll18_ud_eval.py` (SHA-256 `589506a8…`) sintetik misolni va
fold 3 dagi s590 gapini xatosiz baholadi. Stanza CV v2 dagi uch failed fit
(`fold3-gold_upos_feats-cfg05-seed42`, `fold1-gold_upos-cfg01-seed42`,
`fold3-gold_upos-cfg01-seed42`) qayta o'qitilmasdan saqlangan bashoratlardan
qayta baholandi (`scripts/stanza_c29_reevaluate.py`); manifest tarixida eski
xatolar qoldi, yangi yozuv: "re-evaluated under C29, no retraining".
Ikkala urinish bashorati baytma-bayt teng; kanonik urinish sifatida
uzilmagan treningli `attempt001` olindi, chunki `attempt002` checkpointdan
davom ettirilib early stoppingdan keyin ham qo'shimcha qadam o'qigan.
Bashorat hashlari qayta baholashdan keyin o'zgarmadi.

Hisobot ([JSON](../results/tier23/c29_root_label_mismatch.json),
[Markdown](../results/tier23/c29_root_label_mismatch.md)): Stanza CV v2 dagi
45 tugallangan fitdan 3 tasida jami 3 token; UDPipe 1 `cv_v2` dagi 240 fitda
0 token. Bu qaror `tier23_policy.json` ni o'zgartirmaydi; test to'plamlari
ochilmadi.

### C30. Stanza CV tanlovi va yakuniy baho: siyosat talqini

2026-12-17 da foydalanuvchi tasdiqladi. Bu yangi qaror emas, balki
[muzlatilgan siyosatni](tier23_policy.json) Stanza CV v2 ga qo'llash
talqini; siyosat fayli o'zgarmaydi.

- `above_threshold` tarmog'ida `selection.objective` ("Mean of the five
  per-seed pooled validation LAS values; within each seed, pool correct
  tokens over five folds") qidiruv seedlari [42, 43] bo'yicha qo'llandi.
  Har seedda token soni bir xil (5442), shuning uchun seedlar o'rtachasi
  ikki seedni birga pool qilish bilan aynan teng.
- `tie_break` dagi "less complex configuration" Stanza uchun kichikroq
  `hidden_dim` deb talqin qilindi, so'ng parametr qiymatlari bo'yicha
  leksikografik tartib. Tenglik bo'lmagani uchun amalda ishlatilmadi.
- Uchala sharoitda cfg03 (`hidden_dim`=200, `dropout`=0.5,
  `max_steps_before_stop`=1000) tanlandi
  ([xulosa](../results/tier23/stanza/cv_v2/summary.md)).
  `gold_upos_feats` da ikkinchi o'rindagi cfg04 dan farq 0.01 pp.
- Tanlangan cfg'ning yakuniy CV bahosi siyosatdagi
  `selected_configuration_seeds` [42, 43, 44, 45, 46] bo'yicha: seed 42 va
  43 fitlari qayta ishlatiladi, 44–46 uchun 3 sharoit × 5 fold × 3 seed =
  45 fit qo'shiladi. Ular alohida papka va run_id bilan, xuddi shu
  policy/patch/model/trainer/inner_manifest identifikatori, ichki dev,
  C29 validatori va runner bilan bajariladi; `selection_use=false`.
- Ahamiyatlilik testlari 5 seed tugagach B usulida: gap darajasida
  seedlar bo'yicha to'g'ri tokenlar yig'indisi (gap — juftlash birligi).
  UDPipe deterministik bo'lgani uchun (C24, C25: bir xil sozlamada
  bashoratlar aynan teng) uning yagona takrori seedlar soniga mos
  ko'paytiriladi. RQ2 interaksiyasi (gold_upos → gold_upos_feats LAS
  hissasi Stanza va UDPipe'da teng-mi) gap darajasida farqlar farqi
  testi bilan baholanadi. Test to'plamlari ochilmaydi.

### C31. Tier 2/3 CV ahamiyatlilik testlari: taqqoslashlar va Holm oilasi

2026-12-21 da foydalanuvchi tasdiqladi. [Muzlatilgan siyosat](tier23_policy.json)
ahamiyatlilik testlari, taqqoslashlar oilasi va ko'p taqqoslash tuzatishini
belgilamaydi; bu qaror C30 dagi B usulini aniqlashtiradi, siyosat fayli
o'zgarmaydi.

- Birlik: V4 fold validation gaplari (5 fold birlashtirilgan), juftlangan.
  Gap qiymati — to'g'ri tokenlar soni (LAS yoki UAS, punktuatsiya bilan).
- Stanza: tanlangan cfg03, har gap uchun seed 42–46 bo'yicha to'g'ri
  tokenlar yig'indisi. UDPipe 1: cv_v2 da tanlangan cfg (form_only cfg07,
  gold_upos cfg07, gold_upos_feats cfg08), yagona takror qiymati ×5.
  `predicted_morphology` kirmaydi.
- Taqqoslashlar va farq yo'nalishi:
  1. Stanza: gold_upos − form_only;
  2. Stanza: gold_upos_feats − gold_upos;
  3. form_only: Stanza − UDPipe;
  4. gold_upos: Stanza − UDPipe;
  5. gold_upos_feats: Stanza − UDPipe;
  6. RQ2 interaksiyasi: dᵢ = (S_feats − S_upos) − (U_feats − U_upos).
     Mavjud juftlangan funksiyalar a = S_feats + U_upos,
     b = S_upos + U_feats bilan ishlatiladi (a − b = dᵢ).
- Usul: Tier 1 va UDPipe testlari bilan bir xil `paired_randomization_test`
  va `paired_bootstrap_ci` (`src/evaluation.py`), 10 000 takror, seed 42,
  95% CI.
- Holm: 6 taqqoslash × LAS va UAS (punktuatsiya bilan) = 12 ta p qiymatdan
  iborat bitta oila. UDPipe cv_v2 ning avvalgi 8 p'lik oilasi qayta
  tuzatilmaydi. PUNCTsiz LAS/UAS faqat tavsifiy ko'rsatiladi.
- Gap va sent_id tartibi ikki parserda aynan bir xil bo'lishi tekshiriladi.
  Test to'plamlari ochilmaydi.

### C32. Tier 2/3 CV DEPREL tahlili: qamrov

2026-12-21 da foydalanuvchi tasdiqladi. Faqat tavsifiy tahlil; siyosat
fayli o'zgarmaydi, test to'plamlari ochilmaydi.

- Ma'lumot: V4 besh fold validation (CV), gold DEPREL asosiy yorlig'i
  (subtype'siz, CoNLL 2018 LAS ta'rifidagidek), PUNCT kiritilgan. Har yorliq
  uchun LAS va UAS (shu yorliqli gold tokenlar ustida).
- O'tishlar:
  - Stanza cfg03: form_only → gold_upos va gold_upos → gold_upos_feats;
    har gapda seed 42–46 yig'indisi (C31 dagidek);
  - UDPipe 1 cv_v2: gold_upos (cfg07) → gold_upos_feats (cfg08), ×5;
  - Tier 1 `stat` (run `tier1-v4-b6490ec03be4-seed42-fix1`):
    gold_upos → gold_upos_feats, saqlangan fold breakdown'laridan faqat
    tavsifiy taqqoslash uchun (CI yo'q).
- Statistika: har yorliq uchun farq va gap darajasida paired percentile
  bootstrap 95% CI (`paired_bootstrap_ci`, 10 000 takror, seed 42); qayta
  tanlash shu yorliqli kamida bitta gold tokeni bor gaplar ustida.
  Taqqoslashlar soni ko'p bo'lgani uchun p qiymat va Holm hisoblanmaydi;
  hisobotda shunday deb yoziladi.
- Gold'da 30 tokendan kam yorliqlar asosiy jadvalga kirmaydi; ular token
  soni bilan alohida "kam namunali" ro'yxatda beriladi.
- Yorliq chalkashligi: bashorat asosiy yorlig'i gold'dan farq qiladigan
  tokenlar (head hisobga olinmaydi), (gold → bashorat) juftliklari soni
  gold_upos va gold_upos_feats da; FEATS qo'shilganda |o'zgarish| bo'yicha
  top-10, Stanza va UDPipe uchun alohida (Stanza 5 seed yig'indisi,
  UDPipe ×5).
- Tier 1 post-hoc noaniqligi: avvalgi top-10 jadval (commit `98cd11c`,
  `tier1_extended_analysis_…-fix1.json`, SHA-256 `e533446a…`)
  `gold_upos_feats − form_only` umumiy farqi edi. Har yorliq uchun u
  UPOS hissasi (gold_upos − form_only) va FEATS hissasiga
  (gold_upos_feats − gold_upos) ajratib ko'rsatiladi.
- Tekshiruv: tokenlardan qayta hisoblangan yorliq sanoqlari har fitning
  rasmiy evaluator `deprel_base` breakdown'iga teng bo'lishi shart.
- Natija: `results/tier23/deprel_c32/`.

### C33. Tier 2/3 yakuniy test rejasi

2026-12-21 da foydalanuvchi rejani tasdiqladi. Bajarish ikki bosqichda:
1-bosqich — ichki dev va yakuniy modellarni o'qitish (test fayllari
ochilmaydi, ularga bashorat qilinmaydi); 2-bosqich — test bashorati va
baholash. [Siyosatdagi](tier23_policy.json) `final_test.enabled=false` va
`requires_separate_written_user_approval=true`: 2-bosqich faqat
foydalanuvchining alohida yozma tasdig'idan keyin, bitta skript bilan,
bir marta bajariladi. Siyosat fayli o'zgarmaydi.

**1. Yakuniy modellarni o'qitish**

- To'liq train: `data/splits/v4/uzudt_train.conllu` (483 gap, 5442 token;
  besh fold validation birlashmasi bilan aynan bir xil gaplar).
- Ichki dev: C26 tartibi to'liq train'ga qo'llanadi — 10% gap
  ((483 + 5) // 10 = 48 gap), V4 `train_grouping_pairs` tranzitiv
  guruhlari bo'linmaydi, seed 42 bilan aralashtirish, aniq songa mos guruhlar.
  Natija alohida manifestga yoziladi (masalan,
  `data/splits/v4_internal_dev_final/manifest.json`); ichki dev faqat
  early stopping/checkpoint uchun. Buning uchun `src/make_inner_splits.py`
  ga to'liq train rejimi qo'shilishi kerak (hali yozilmagan).
- Preprocessing siyosatdagidek: `NFC → R1/R2 apostrof → lower()` faqat
  model kirishida; FORM saqlanadi. Sharoitlar: form_only, gold_upos,
  gold_upos_feats (oracle).
- Stanza 1.15.1 + C28 backport, Track A (`--no_pretrain --no_bert_model`),
  test yo'li berilmaydi: uchala sharoitda cfg03 (hidden_dim=200,
  dropout=0.5, max_steps_before_stop=1000), seed 42–46 — 3 × 5 = 15 model.
  Natijalar ansambl qilinmaydi: har seed modeli alohida bashorat qiladi;
  asosiy ko'rsatkich — seedlar bo'yicha corpus LAS/UAS o'rtachasi ± SD
  (ddof=1); juftlangan testlarda har gap uchun 5 seed to'g'ri tokenlari
  yig'indisi (C31 dagidek).
- UDPipe 1 (1.4.0.1, CPU, C27 dagidek ichki dev bilan): form_only cfg07,
  gold_upos cfg07, gold_upos_feats cfg08, predicted_morphology cfg11 —
  4 model, deterministik, bitta takror; juftlangan testlarda ×5.
  predicted_morphology faqat tavsifiy.
- Taxminiy vaqt (reja, o'lchanmagan): Stanza tanlangan cfg fit o'rtachasi
  1296 s (`results/_stanza_cv_selected_seeds/budget.json`) × 15 ≈ 5,4 soat
  GPU (to'liq train CV fold train'dan ~25% katta, shuning uchun ko'proq
  bo'lishi mumkin); UDPipe 4 fit CPU.
- O'qitish tugab, model va bashorat yo'llari hamda hashlari manifestga
  yozilgunga qadar test fayllari ochilmaydi.

**2. Test to'plamlari va ko'rinishlar**

- UzUDT test, 197 gap (V4 asosiy; `s117`, `s129`, `s130`, `s132` V4 da
  allaqachon chiqarilgan).
- UzUDT test sensitivity, 195 gap (`s110`, `s131` chiqarilgan; C18) —
  shu bashoratdan, qayta o'qitishsiz.
- UT test, 500 gap.
- Har dataset uchun bitta bashorat yig'imi (har model bir marta); test
  natijasi bilan hech qanday tanlov, tuning yoki qayta o'qitish yo'q.

**3. Metrikalar**

- Asosiy: rasmiy CoNLL 2018 LAS (PUNCT bilan, evaluator SHA-256
  `589506a8…`). Qo'shimcha: UAS, PUNCTsiz LAS/UAS.
- Har model uchun `invalid_tree_count` va C29 `root_label_mismatch_tokens`.

**4. Juftlangan testlar (C31 dagidek)**

- Har dataset (UzUDT-197, UT-500) uchun alohida: C31 dagi 6 taqqoslash
  (Stanza form→upos, Stanza upos→feats, uch sharoitda Stanza − UDPipe,
  RQ2 interaksiyasi) × LAS/UAS; paired randomization va paired bootstrap
  95% CI, 10 000 takror, seed 42, `src/evaluation.py` funksiyalari.
- Holm: UzUDT-197 va UT-500 uchun alohida, har birida 12 p qiymatdan
  iborat bitta oila.
- Holm'dan tashqarida, faqat tavsifiy: UzUDT-195 sensitivity, PUNCTsiz
  metrikalar, UT registr tekshiruvi, UDPipe predicted_morphology
  (bootstrap 95% CI bor, p/Holm yo'q).

**5. UT registr robustlik tekshiruvi (PROJECT_STATE, annotation_plan)**

- Xuddi shu (lower bilan o'qitilgan) modellar UT'da ikki kirish bilan
  bashorat qiladi: (a) UT asosiy natijasi — `lower()` qilingan kirish
  (o'qitishga mos); (b) robustlik tekshiruvi — UT asl registri (`lower()`
  qilinmagan, NFC va apostrof normalizatsiyasi saqlanadi).
- Farq (a) − (b) LAS/UAS, paired bootstrap 95% CI, faqat tavsifiy;
  Holm oilasiga kirmaydi; qayta o'qitish yo'q.

**6. Tier 1 test natijalarini qayta ishlatish**

- Tier 1 (`tier1-v4-b6490ec03be4-seed42-fix1`, commit `d83f801`) final
  hisobotlari qayta ishga tushirilmaydi. Ulardagi saqlangan `sentence_scores`
  (`uzudt_test_all`, `uzudt_test_without_flagged`, `ut_test_all`) hash bilan
  tekshirilib, faqat tavsifiy jadval va Tier 2/3 bilan tavsifiy farq
  (bootstrap CI, p yo'q) uchun ishlatiladi.

**7. Bajarish tartibi va himoya**

- 1-bosqich: ichki dev manifesti (commit) → 15 Stanza va 4 UDPipe modelini
  o'qitish → model, checkpoint va kirish fayllari SHA-256 manifestga
  yoziladi. Test fayllari ochilmaydi.
- 2-bosqich (alohida yozma tasdiqdan keyin): test bashorati va baholash
  bitta skript bilan, bir marta; modellar manifestdagi hashlar bilan
  tekshiriladi, test fayllari SHA-256 V4 manifest bilan tekshiriladi.
- Xato bilan to'xtasa (C22 tajribasi), natijalar ko'rilmaydi va qayta
  ishga tushirish uchun yana yozma tasdiq olinadi.
- Natijalar: `results/tier23/final_test/` (bashoratlar, hisobot, JSON).

**8. Qarorlar (2026-12-21, foydalanuvchi)**

1. `runs_per_dataset: 1` — har datasetda bitta baholash bosqichi. Stanza:
   cfg03, seed 42–46, 15 model; natija seedlar o'rtachasi ± SD, juftlangan
   testlarda 5 seed yig'indisi.
2. SuPar bu maqolaga kirmaydi va keyin test uchun qo'shilmaydi.
   Siyosatdagi `input_conditions.unsupported_condition_handling`
   ("Record unsupported conditions with evidence; do not relabel another
   condition as equivalent") bo'yicha dalil: siyosatda pinlangan commit
   `bebdd350e034c517cd5b71185e056503290164fa` (supar 1.1.4) da
   [supar/cmds/dep/biaffine.py](https://raw.githubusercontent.com/yzhangcs/parser/bebdd350e034c517cd5b71185e056503290164fa/supar/cmds/dep/biaffine.py)
   `--feat` tanlovlari `['tag', 'char', 'elmo', 'bert']`;
   [supar/models/dep/biaffine/parser.py](https://raw.githubusercontent.com/yzhangcs/parser/bebdd350e034c517cd5b71185e056503290164fa/supar/models/dep/biaffine/parser.py)
   dagi `build()` faqat
   `CoNLL(FORM=(WORD, TEXT, CHAR, ELMO, BERT), CPOS=TAG, HEAD=ARC, DEPREL=REL)`
   ni bog'laydi — FEATS ustuniga hech qanday kirish maydoni bog'lanmaydi
   (tekshirilgan sana: 2026-12-21). Shuning uchun gold_upos_feats sharoiti
   qo'llab-quvvatlanmaydi va SuPar RQ2 ga javob bera olmaydi. Boshqa
   sharoit unga ekvivalent deb qayta nomlanmaydi. Tekshirilmagan:
   repozitoriydagi boshqa parser turlari (masalan, CRF2o) va
   `supar/utils/transform.py` dagi bazaviy `Transform`.
3. UDPipe predicted_morphology (cfg11) yakuniy testga faqat tavsifiy
   kiradi: bootstrap CI bor, Holm'ga kirmaydi.
4. Holm: har dataset (UzUDT-197, UT-500) uchun alohida 12 p. UzUDT-195
   sensitivity va UT registr tekshiruvi Holm'dan tashqarida. UT asosiy
   natijasi `lower()` kirish bilan, asl registr — robustlik tekshiruvi.

### C34. Test ochilgandan keyingi tadqiqiy (post-hoc) tahlil

2026-12-21 da foydalanuvchi qaror qildi. C33 2-bosqichi (commit `dfd8ec5`)
bajarilib, test natijalari ochilgandan keyingi tahlil tadqiqiy (exploratory)
hisoblanadi:

- Yangi o'qitish, tuning va model tanlash yo'q; faqat C33 da saqlangan
  bashoratlar (`results/tier23/final_test/predictions/`, gitignored) va gold
  fayllar ishlatiladi.
- Natijalar maqolada post-hoc deb belgilanadi; ular C33 natijalari yoki
  Holm oilalarini o'zgartirmaydi.
- Birinchi tahlil: UT'da UDPipe gold_upos_feats LAS pasayishi — (UPOS, FEATS)
  imzosi va FEATS kalit=qiymat juftliklari UzUDT train'da uchragan/uchramagan
  tokenlar bo'yicha (UT va UzUDT test), Stanza bilan birga; bootstrap CI,
  p yo'q. Shuningdek UDPipe 1 va Stanza'da FEATS kodlanishi va UDPipe'da
  registr ta'siri manba kodidan tekshiriladi. Natijalar:
  `results/tier23/posthoc_c34/`.
- Yakuniy tavsifiy tekshiruv (gold Case/Poss/Number bo'yicha DEPREL taqsimoti va
  UT chalkashliklari): `results/tier23/posthoc_c34/deprel_case_poss.{json,md}`.
- UDPipe gold_upos (cfg07) va gold_upos_feats (cfg08) konfiguratsiyalari farq
  qiladi; UDPipe'dagi FEATS farqi konfiguratsiya ta'siridan ajratilmagan
  (`source_evidence.md`, 4-bo'lim).
- C34 tahlili yopildi; boshqa post-hoc tahlil yo'q.

### C35. Gold annotatsiyaning tavsifiy sanog'i

2026-12-23 da foydalanuvchi tasdiqladi. Bu tahlil C33 test natijalari va C34
post-hoc natijalari ko'rilgandan keyin bajarildi.

- Faqat gold annotatsiyaning tavsifiy sanog'i: UzUDT train (V4, 483 gap) va UT
  test (V4, 500 gap); imzo tekshiruvi uchun `final_train.conllu` (435 gap, C33).
  Fayllar SHA-256 V4 va final ichki dev manifestlari bilan tekshiriladi.
- Sanoqlar: Poss=Yes × Case (Gen, boshqa qiymat, Case yo'q); Case=Gen
  tokenlarida Poss=Yes bor/yo'q; Person[psor] va Number[psor] bor tokenlar soni va
  asosiy DEPREL taqsimoti; Poss=Yes tokenlarining UPOS va to'liq DEPREL (subtype
  bilan) taqsimoti hamda 10 ta misol; UT Poss=Yes tokenlarining (UPOS, FEATS)
  imzosi `final_train` da bor/yo'qligi.
- Model, bashorat va p qiymat yo'q; yangi o'qitish yoki test ishga tushirish yo'q.
  C33 va C34 natijalari o'zgarmaydi. Talqin yo'q.
- Skript: `src/annotation_c35.py`; natija: `results/tier23/annotation_c35/`.
- Qo'shimcha (2026-12-23, foydalanuvchi tasdiqladi; faqat gold sanoq, test natijalari
  ko'rilgandan keyin): UzUDT train (483) va UT test (500) da FORM `-ning` bilan
  tugagan, asosiy DEPREL `nmod` bo'lgan NOUN/PROPN/PRON tokenlar soni; shundan
  Case=Gen bor, FEATS `_`, boshqa. Skript: `src/annotation_c35.py --ning`;
  natija: `results/tier23/annotation_c35/ning_feats.{json,md}`.

## Ochiq qarorlar

- Gold annotation hajmi; pilotning vaqt natijasidan keyin tanlanadi.
- QA: ikki annotator yoki bitta annotator + takroriy annotation, hamda
  double-annotation ulushi.
- Yangi Wikipedia goldning hajmi va train/dev/test nisbatlari.
