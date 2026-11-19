# Data split va leakage nazorati protokoli

Holat: UD r2.19, `K=5`, `seed=42` tasdiqlangan va split yaratilgan.
Parser o'qitilmagan.

## 1. Ma'lumot rollari

| Manba | Roli | Dalil | Xavf va cheklov |
|---|---|---|---|
| UzUDT `r2.19` train (483 gap) | Asosiy gold train manbasi | [Treebank auditi](treebank_release_audit.md), [schema comparison](../results/schema_comparison_r219.md) | Train kichik; sxema va dublikatlar modelga ta'sir qiladi |
| UzUDT `r2.19` test (201 gap) | `s117`, `s129`, `s130`, `s132` chiqarilgan, 197 gap baholanadi | [Qarorlar jurnali](decisions.md), [containment auditi](../results/containment_block_audit_v3.json) | To'rtala gap manbada; `s439`, `s441`, `s442`, `s443` train'da qoladi |
| UT `r2.19` test (500 gap) | Faqat qo'shimcha test; train/dev emas; `as released` | [Data source qaydlari](data_sources.md), [r2.19 auditi](treebank_release_audit.md) | UT sxemasi UzUDT'dan farq qiladi; natijalar alohida beriladi |
| Keyinchalik yaratiladigan Wikipedia gold | Provenance saqlanadi; hajm aniqlangach train/dev/testga bo'linadi | [Annotatsiya rejasi](annotation_plan.md), [tashqi korpus rejasi](external_corpus_plan.md) | Bir xil maqola/revision yoki takror gaplar train va baholash qismlariga tarqalishi mumkin |
| Parser yoki avtomatik vosita chiqargan silver | Faqat alohida, tasdiqlangan train tajribasi | [Silver vositalar tahlili](silver_tools.md) | Dev/testga kiritilmaydi; gold natijasi deb berilmaydi |

### UzUDT test varianti

Tasdiqlangan asosiy baholash to'plami — r2.19 UzUDT testidan `s117`,
`s129`, `s130` va `s132` chiqarilgan 197 gap. `s131` testda qoladi.
Train'dagi `s439`, `s441`, `s442` va `s443` qoladi. To'rtala gap raw
yoki normallashtirilgan fayldan
o'chirilmaydi; manifestda
`excluded_from_primary_test` sifatida qayd etilgan.

**Dalil:** [V3 auditi](sampling_v3_audit.md) `s443` → `s132` ni UzUDT
train-test orasidagi yagona aynan/normalizatsiyadan keyin teng gap jufti
deb qayd etadi.

**Xavf:** 197 gaplik test natijasi dublikatni chiqarish qaroriga
bog'liq. Test natijasiga qarab model yoki sozlamalarni tanlash mumkin emas.

Yakuniy UzUDT bahosi bir xil prediction faylidan ikki marta hisoblanadi:

1. asosiy 197 gap: `s110` va `s131` kiritilgan;
2. sensitivity 195 gap: faqat `s110` va `s131` metrikaga kiritilmagan.

`s110` `s438` bilan yaqin juft sifatida manifestda flaglangan. `s131`
gap darajasida duplicate emas, ammo belgilangan test flagi. Ikkinchi
variantda qayta training, seed yoki sozlama o'zgartirilmaydi.

## 2. Hyperparameter tanlash: train ichida 5-fold cross-validation

UzUDT uchun alohida dev split yo'qligi sababli, tavsiya — 483 gaplik
train to'plamida `K=5` cross-validation. Har bir fold taxminan 96–97
gapni validatsiyaga, 386–387 gapni fold-train qismiga qoldiradi. Bu
train to'plami kichik bo'lganda bitta doimiy dev qismiga ko'p ma'lumot
ajratmasdan, bir nechta validation natijasini ko'rish imkonini beradi.
`K=5` va `seed=42` foydalanuvchi tomonidan tasdiqlangan.

Tartib:

1. Splitdan avval butun train to'plamida aynan teng, apostrof
   normalizatsiyasidan keyin teng va Jaccard `>=0.6` yoki kamida 4 FORM
   tokenli butun gap containment juftlarini qidirish.
2. Bir xil gap yoki tasdiqlangan dublikatlar topilsa, ularni alohida
   foldlarga bo'lmasdan bitta guruhda saqlash.
3. Foldlarni `seed=42` bilan yaratish; qiymat manifestda yoziladi.
4. Har bir foldda hyperparameter/model tanlashni fold-train qismida
   bajarib, fold-validatsiya ko'rsatkichlarini qayd etish.
5. Tanlovni besh fold natijalarining o'rtacha va tarqalishiga tayash.
   Yakuniy model tanlangan sozlamalar bilan to'liq, tasdiqlangan train
   qismida qayta o'qitiladi.
6. Yakuniy bahoni bir marta, o'zgarmas UzUDT testida berish. Test
   foldlarga, early stopping'ga, feature/model tanlashga yoki threshold
   sozlashga ishlatish mumkin emas.

**Dalil:** UzUDT klonida 483 train gap bor va dev yo'q
([silver_tools.md](silver_tools.md), [validation hisobot](validation_and_sample_v2.md)).

**Xavf:** foldlar kichik bo'lgani uchun ular orasidagi tarqalish katta
bo'lishi va kam uchraydigan grammatik hodisalar foldlarga teng
taqsimlanmasligi mumkin. Har bir foldning UAS/LAS qiymatlari, o'rtacha
va tarqalishi birga beriladi; cross-validation natijasi yakuniy test
natijasi deb nomlanmaydi.

## 3. UT qo'shimcha testi

UT'ning 500 gapi qo'shimcha test sifatida alohida saqlanadi; train/dev
va hyperparameter tanlashda ishlatilmaydi. Main result tanlangan
relizdagi `as released` annotation bilan beriladi; gold o'zgartirilmaydi.
r2.18 dagi 47 ta validator hodisasi r2.19 da qolmagan; oldingi reliz
bilan sensitivity analysis bo'lsa, alohida ko'rsatiladi.
Natijalar UzUDT natijasiga qo'shilmaydi yoki bitta umumiy ko'rsatkichga
birlashtirilmaydi.

**Dalil:** UT klonida faqat test split bor, `XPOS` mavjud emas va
[schema comparison](../results/schema_comparison_r219.md) UzUDT bilan
relation/FEATS farqlarini qayd etadi. UT r2.18 validator hisobotidagi
47 `obl-should-be-nmod` hodisasi r2.19 da qolmagan
([validator qaydi](validation_and_sample_v2.md)).

**Xavf:** UzUDT sxemasida o'qitilgan modelni UT'da tekshirish LAS'ga
label-sxema farqlarini qo'shib yuboradi. UAS va LAS alohida beriladi.
Canonical mapping faqat alohida evaluation view'da ishlatilishi mumkin;
as-released gold va natija o'zgarmaydi. UT natijasiga qarab model
tanlash ham test leakage hisoblanadi. r2.19 UT'da 45 ta `obl` → `nmod`
va 2 ta `obl` → `advcl` o'zgarishi bor
([release audit](treebank_release_audit.md)).

## 4. Yangi Wikipedia gold gaplar

4-bosqichda qo'lda annotatsiya va sifat nazoratidan o'tgan gaplar gold
hisoblanadi. Ular mavjud UzUDT train/test va UT testdan alohida
bo'limda saqlanadi. **Yangi gold gaplar UzUDT yoki UT testiga
qo'shilmaydi**, biroq ularning o'zining page/revision guruhlangan
train/dev/test bo'linishi bo'ladi. Hajm va nisbatlar gold hajmi
aniqlangandan keyin, test ko'rilmasidan oldin tasdiqlanadi.

Wikipedia goldni bo'lish va train tajribasiga qo'shishda:

* `page_id`, `revision_id`, URL, sentence index va matn hash'i
  provenance bilan saqlanadi ([annotation plan](annotation_plan.md)).
* Bir Wikipedia maqolasi yoki revisiondan olingan gaplar turli train/dev
  guruhlariga tushmasligi uchun page-level group nazorati qo'llanadi.
* Gold gaplar avval treebanklarning train va test gaplari bilan raw
  matnda, tasdiqlangan R1/R2 normalizatsiyasidan keyin va yaqin matn
  qidiruvi orqali solishtiriladi.
* Har bir topilma flag va misol bilan hisobotga yoziladi; avtomatik
  o'chirish bo'lmaydi. Qarorni tasdiqlangan annotatsiya/provenance
  jarayoni hal qiladi.

Baholashda uch alohida test: UzUDT (hikoya), UT (yangilik + badiiy) va
Wikipedia gold (ensiklopedik). Yangi gold train/dev faqat tanlangan
tasdiqlangan rejimlarda ishlatiladi; uning testi model tanlashga
ishlatilmaydi.

**Dalil:** [Annotation plan](annotation_plan.md) Wikipedia rasmiy
dumpsidan foydalanishni va HF pilot gaplarini ochiq gold sifatida
tarqatmaslikni belgilaydi.

**Xavf:** sahifa, revision va matn provenance'i to'liq bo'lmasa,
article-level leakage va attribution xavfini oldindan bartaraf etib
bo'lmaydi. Boshqa sahifalarda takrorlangan iqtibos va umumiy iboralar
kabi yaqin o'xshashliklarni fuzzy usul topishi mumkin, ammo bu topilma
yolg'iz o'zi chiqarish qarori bo'lmaydi.

## 5. Leakage tekshiruvi va split manifest

Har bir split yaratilishidan avval va keyin quyidagilar tekshiriladi:

1. Raw `# text` bo'yicha aynan teng gaplar.
2. R1/R2 apostrof normalizatsiyasidan keyin teng gaplar
   ([normalizatsiya moduli](../src/normalize_apostrophes.py)).
3. Bo'shliq va Unicode belgilariga chidamli yaqin dublikatlar; masalan,
   belgi 3-gram Jaccard. Threshold `>= 0.85`.
4. Wikipedia gold uchun page/revision darajasidagi train-evaluation
   kesishuvlari.
5. Yakuniy manifestdagi train/dev/test ID'lari, manba, sxema, seed,
   normalizatsiya versiyasi, dublikat flaglari va chiqarilgan gaplar.

Har bir taqqoslashda raw va normalizatsiyalangan matn alohida saqlanadi.
Yaqin o'xshashlik topilmasi **flag** qilinadi, lekin tasdiqsiz o'chirish
yoki relabel qilishga olib kelmaydi. UT testi, UzUDT testi va yangi gold
baholash to'plamlari gold-only bo'ladi; silver faqat train tomonida.

**Dalil:** UzUDT'da `s443`/`s132` exact duplicate
[V3 auditida](sampling_v3_audit.md) qayd etilgan; HF namunasida URL
bo'lmagani sababli u gold source emas
([external corpus plan](external_corpus_plan.md)).

**Xavf:** fuzzy chegara boshqa datasetlar bilan solishtirishdan oldin
tanlanmasa, qaror natijaga moslab o'zgarishi mumkin. Threshold va
normalizatsiya variantini test metric'ini ko'rishdan oldin belgilash
kerak.

## 6. Parserlarni qayta o'qitish va tayyor modellar

Qayta o'qitiladigan UDPipe 2, Stanza yoki boshqa ochiq parserlar uchun
baseline'larni tasdiqlangan loyiha splitida qayta o'qitish qarori qabul
qilingan. Ma'lumot rollari: UzUDT train va
cross-validation foldlari sozlash uchun; UzUDT test yakuniy test uchun;
UT alohida test; Wikipedia goldning train/dev qismi faqat tasdiqlangan
splitdan keyin yangi domen uchun, testi esa yakuniy alohida baholash
uchun. Model o'qitishda UT, UzUDT yoki yangi gold test ishlatilmaydi.

Tayyor parser ko'rsatkichlari faqat tashqi ma'lumot nuqtasi sifatida
beriladi. Ularni qayta o'qitilgan model bilan bevosita taqqoslab
bo'lmaydi: UDPipe 2 UzUDT modeli UD 2.17 ma'lumotidan olingan, lokal
klon esa `r2.18` fayllariga mos. [Treebank release auditi](treebank_release_audit.md)
relizlararo ID map va matn mosligini ko'rsatadi. UDPipe 2.17 train/dev
manba to'plamiga r2.18 testdan `s132`ni kiritganda 1/201 gap mos keladi;
oldingi v1 200-gap test variantida exact normalized-text kesishuvi
0/200. Yaqin duplicate overlap va UT kesishuvi noma'lum. r2.18 train bilan
r2.17 train/dev manba to'plamining mosligi 356/483. Bu hisoblar
[silver vositalar tahlilida](silver_tools.md) berilgan; aniq optimizer
subseti uchun modelning dev ID ro'yxati topilmagan.

| Qaror | Dalil | Xavf / kerakli nazorat |
|---|---|---|
| Tayyor modellarni faqat tashqi data point deb belgilash | UDPipe 2 UD 2.17 model hujjati va [treebank release auditi](treebank_release_audit.md) | Oldingi V1 testda `s132` chiqarilganda exact overlap 0/200; near duplicate va UT overlap noma'lum |
| Ochiq parserlarni tasdiqlangan splitda qayta o'qitish | [Silver vositalar tahlili](silver_tools.md) va yuqoridagi split rollari | Litsenziya, treebank sxemasi, seed, versiya va hyperparameter oldindan qayd etiladi; testga moslash taqiqlanadi |
| UT'ni qo'shimcha test sifatida alohida ko'rsatish | UT faqat test, sxema farqlari mavjud | LAS schema mapping'ga sezgir; mapping variantlari alohida va oldindan belgilangan bo'lishi kerak |

## 7. V2 split va oldingi audit

[V2 manifest](../data/splits/v2/manifest.json),
[v1 arxiv](../data/splits/manifest_v1.json) va
[skript](../src/make_splits.py): train 483, test 199, UT test 500.
Train ichida 483 ta connected-component guruh; validation foldlar
97, 97, 97, 96, 96 gap. Har bir fold train/validation kesishuvi
exact va threshold bo'yicha 0.

UzUDT train `s442` va test `s130` orasida bitta yaqin juft bor:
casefold, R1/R2 va whitespace collapse'dan keyingi character 3-gram
Jaccard `0.88235294`. Gaplardan biri boshlang'ich tire bilan farqlanadi.
Raw yoki normalized exact match emas. Foydalanuvchi `s130`ni chiqarishni
tasdiqladi; `s442` train'da qoladi. V2 da threshold `>=0.85` bo'yicha
train–test, train–UT va test–UT juftliklari 0. Hisoblar juftliklar soni,
yaqinlik mazmuniy aynanlik isboti emas.

### Chuqur leakage auditi

[JSON natija](../results/split_leakage_audit_v2.json) va
[skript](../src/audit_split_leakage.py). Scope: `s132` chiqarilgan,
`s130` hali mavjud 200 test gapi. Har bir gap barcha 483 train gapi bilan
solishtirildi; R1/R2, whitespace collapse, casefold va character 3-gram
set Jaccard. Quyidagi oraliqlarning chap cheti kiritilgan, o'ng cheti
kiritilmagan.

| Eng yaqin train gapiga o'xshashlik | Test gaplari |
|---|---:|
| `<0.5` | 195 |
| `0.5–<0.6` | 2 |
| `0.6–<0.7` | 1 |
| `0.7–<0.85` | 1 |
| `>=0.85` | 1 |

`>=0.6` bo'lgan **barcha juftliklar**, faqat eng yaqinlari emas:

| Test | Train | Jaccard | Matn farqi |
|---|---|---:|---|
| `s110` | `s438` | 0.702703 | So'z shakllari farqi (`aytganini`/`aytganlarini`, `xalqi`/`xalq`) |
| `s129` | `s441` | 0.629032 | Testdagi matn train gapining ichida, train'da qo'shimcha matn bor |
| `s130` | `s442` | 0.882353 | Boshlang'ich tire |

`s110` va `s129` V2 testida saqlangan edi; keyinchalik `s129`ni chiqarish
tasdiqlandi, `s110` esa V3 da saqlanadi.
Qo'shni oynada `s129`–`s441` va `s130`–`s442` ikki ketma-ket yaqin
juft, `s132`–`s443` esa aynan teng. `s131` ning `s440`–`s443` bilan
eng yuqori o'xshashligi 0.072727; to'rt gapli uzluksiz takror blok
tasdiqlanmaydi. Butun korpus bo'ylab blok identifikatsiyasi qilinmagan.
UT ↔ train va UT ↔ yuqoridagi 200 gaplik test bo'yicha `>=0.7` juftlik
0; demak uning 199 gaplik subsetida ham 0.

CoNLL-U splitlar Git'dan tashqarida; kichik bo'lsa ham manba matni va
CC BY-SA 4.0 attribution talablarini qayta tarqatishda saqlash kerak.
Manifest manba URL, reviziya, hash va litsenziya qaydini beradi.
Splitlar normallashtirilgan fayllardan yaratiladi; raw manbalar saqlanadi.
Wikipedia goldning train qismi faqat tasdiqlangan page/revision group
splitdan keyin ishlatiladi; uning dev/test qismi trainingga kirmaydi.

## 8. V3 containment va blok auditi

[Audit JSON](../results/containment_block_audit_v3.json) va
[skript](../src/audit_containment.py) to'liq r2.19 release: 483 train,
201 test, 500 UT gapini hisoblaydi. Containment: R1/R2 va casefold'dan
keyingi CoNLL-U integer-ID FORM tokenlari, punctuation bilan; bir gapning
**barcha** tokenlari boshqa gapda ketma-ket, kamida 4 token. Quyidagi
test/train jadvali chiqarilgan gaplarni ham tarixiy aniqlik uchun ko'rsatadi.

| Test | Train | Yo'nalish; token uzunliklari | Jaccard | V3 holati |
|---|---|---|---:|---|
| `s117` | `s439` | test train ichida; 6 / 16 | 0.463768 | **Yangi**, testda qoladi; qaror kutiladi |
| `s129` | `s441` | test train ichida; 8 / 14 | 0.629032 | Testdan chiqarilgan |
| `s130` | `s442` | train test ichida; 6 / 5 | 0.882353 | Testdan chiqarilgan |
| `s132` | `s443` | ikki yo'nalishda teng; 8 / 8 | 1.000000 | Testdan chiqarilgan |

`s110`–`s438` containment emas, ammo Jaccard 0.702703 va so'z shakllari
farq qiladi; testda qoladi. Train ichida containment 0; `>=0.6` juftlik
`s563`–`s566`, Jaccard 0.65, V3 validation fold 4 va 5. Keyinchalik
ularni bitta foldga guruhlash tasdiqlandi. Test ichida `s27`–`s31` Jaccard
0.603175; bu train/test leakage emas. UT bilan to'liq UzUDT train yoki
test orasida containment 0, `>=0.6` Jaccard juftlik ham 0.

Blok nomzodi: kamida ikki mos juft, moslik containment yoki Jaccard
`>=0.6`; ID yo'nalishi parallel yoki teskari. Strict rejimda har ikki
ID 1 qadam siljiydi; gap rejimida bir tomonda har qadamda ko'pi bilan
bitta ID o'tkazilishi mumkin. Maksimal yo'llar hisobotga olinadi:

| Rejim | Test oralig'i | Train oralig'i | Juftlik |
|---|---|---|---:|
| Strict | `s129`–`s130` | `s441`–`s442` | 2 |
| Gap | `s129`–`s132` | `s441`–`s443` | 3 |

Ikkinchi blok birinchisini qamraydi; `s131` mos emas. Boshqa train,
test, UT ichki yoki o'zaro blok nomzodi ushbu qoidalarda topilmadi.
Bu qidiruv ixtiyoriy uzun ID oraliqlari yoki tartibsiz bloklar uchun
isbot emas.

[V3 manifest](../data/splits/v3/manifest.json): train 483, test 198,
UT 500; 483 guruh va V2 bilan bir xil 97/97/97/96/96 fold. `>=0.85`
bo'yicha fold va to'plamlararo kesishuv 0; bu `s117` containment yoki
`s563`–`s566`ning pastroq threshold'dagi xavfini inkor etmaydi.
V3 manifestdagi review flaglar o'sha paytda qo'shimcha chiqarish yoki
qayta guruhlash qarori emas edi; V4 qarori quyida.

## 9. V4 split va fold nazorati

[V4 manifest](../data/splits/v4/manifest.json), [V3 arxiv](../data/splits/v3/manifest.json).
UzUDT train 483, test 197, UT test 500. `s117`, `s129`, `s130`, `s132`
testdan chiqarilgan; `s131` va `s110` testda qoladi. Train'da barcha
gaplar saqlangan.

Train uchun R1/R2, whitespace collapse, casefold va character 3-gram
set Jaccard `>=0.6` **yoki** R1/R2, casefold qilingan CoNLL-U FORM
tokenlarida kamida 4 tokenli butun gap containment juftlari, shuningdek
exact juftlar connected-component guruhlariga birlashtiriladi. 482 ta
guruh; yagona juft `s563`–`s566` fold 1 validation qismida birga.
Validation foldlar 97/97/97/96/96; har foldda shu mezonlar bo'yicha
train–validation kesishuv 0. Transitive guruhlar bo'linmaydi.

Train/test va UT o'rtasidagi avvalgi `>=0.85` overlap tekshiruvi alohida
saqlanadi; u fold guruhlash chegarasi emas. Test `s110`–train `s438`
Jaccard 0.702703 flag bilan qoladi. V3 auditidagi `s117` va eski fold
raqamlari tarixiy holatdir.
