# Gold kengaytirish va annotatsiya rejasi

Holat: **taklif**, annotatsiya boshlanmagan. Ushbu hujjat 4-bosqich uchun
reja; Wikipedia dump yuklanmadi, gaplar tanlanmadi, vosita o'rnatilmadi.
Foydalanuvchi sxema, pre-annotation usuli, annotatorlar va yakuniy hajmni
tasdiqlaydi. Tashqi manbalar 2026-11-19 kuni tekshirildi.

## 1. Manba, versiya va attribution

Ochiq tarqatish rejasida manba — Wikimedia rasmiy
[uzwiki 20261101 dump sahifasi](https://dumps.wikimedia.org/uzwiki/20261101/).
Sahifa dump'ni tugallangan deb ko'rsatadi va maqolalar uchun
`uzwiki-20261101-pages-articles-multistream.xml.bz2` hamda indeks faylini
beradi. **Dump bu bosqichda yuklanmaydi.**

[Wikimedia dump litsenziya qaydi](https://dumps.wikimedia.org/legal.html)
matnlarning aksariyati GFDL va CC BY-SA 4.0 ostida ekanini, ayrim matnlar
faqat CC litsenziyasida yoki qo'shimcha shartlarda bo'lishi mumkinligini
va istisnolar mavjudligini aytadi. Shu sababli loyihaning maqsadi CC
BY-SA 4.0 shartlariga mos holda ochiq gold tarqatish, biroq har bir
maqolaning manba va litsenziya qaydini tekshirishdir. Bu yuridik xulosa
emas; huquqiy holati noaniq materialni tarqatmaslik va tegishli
mutaxassisga ko'rsatish kerak.

Har bir gold gap uchun quyidagi provenance maydonlarini saqlash taklif
qilinadi:

| Maydon | Mazmuni |
|---|---|
| `source` | `Wikipedia` |
| `source_dump` | `uzwiki-20261101-pages-articles-multistream.xml.bz2` |
| `source_dump_date` | `20261101` |
| `page_title`, `page_id`, `namespace` | Sahifa sarlavhasi, barqaror ID va namespace; asosiy maqola namespace'i alohida tasdiqlanadi |
| `revision_id`, `revision_timestamp` | Matn olingan aniq sahifa reviziyasi va vaqti |
| `source_url` | `https://uz.wikipedia.org/w/index.php?title=<URL-encoded-title>&oldid=<revision_id>` ko'rinishidagi permalink |
| `sentence_index`, `char_start`, `char_end` | Sahifadagi gap tartibi va asl matndagi Unicode belgi chegaralari |
| `text_sha256` | Asl gap matnining UTF-8 SHA-256 qiymati |
| `source_license`, `license_evidence` | Manba sahifasida tekshirilgan litsenziya va qayd/URL; noaniq bo'lsa `unknown` |
| `transformations` | Normalizatsiya, format yoki imlo o'zgarishlari; o'zgarish bo'lmasa bo'sh |
| `annotation_status`, `annotator_ids`, `adjudication_status` | `silver` / `gold`, annotatsiya va hal qilish tarixi |

Shu maydonlarni gap bilan birga manifestda yoki CoNLL-U sentence metadata
(masalan `# source = Wikipedia`, `# source_url = ...`,
`# page_id = ...`, `# revision_id = ...`, `# source_dump_date = 20261101`,
`# source_license = CC BY-SA 4.0`, `# annotation_status = gold`)
ko'rinishida saqlash. Bir nechta revisiondan tiklash mumkin bo'lgan gap
holatida qaysi revision ishlatilgani taxmin qilinmaydi; asl matn va
belgi chegaralari bilan tekshiriladi. Citation maqola va revisionga
boradigan URLni, attribution va kiritilgan o'zgarishlarni aniq ko'rsatadi.
CC BY-SA deed kredit, litsenziya havolasi va o'zgarishlarni ko'rsatishni
talab qiladi. Muayyan foydalanishdagi boshqa shartlar bu reja bilan
yuridik jihatdan hal qilinmagan.

Hugging Face Digitaluz korpusi va shardlari **faqat pipeline pilot**
uchun; sahifa URL/sarlavhasi bilan attribution qilib bo'lmaydi, shu
sababli u yerdan olingan gaplar ochiq gold sifatida tarqatilmaydi.
Bu cheklov [korpus rejasida](external_corpus_plan.md) qayd etilgan.

## 2. Annotatsiya sxemasi — tanlov kerak

Schema solishtirishdagi dalillar:

Lokal treebank CoNLL-U fayllari `r2.18` tagining fayllari bilan bir xil;
rasmiy UD reliz sahifasida v2.19 2026-11-15 relizi deb ko'rsatilgan.
Shu sababli yangi gold uchun v2.19 guidelinesni yoki foydalanuvchi
tanlagan boshqa aniq versiyani pin qilish variantlardan biri; v2.18
data snapshot va v2.19 annotation guidelines ni aralashtirish qarori
alohida qayd etilishi kerak. Reliz dalili:
[treebank_release_audit.md](treebank_release_audit.md).

* UzUDT README feature, lemma, UPOS va basic dependency UD asosida,
  native annotatorlar tomonidan yozilib, ko'rib chiqilganini bildiradi.
  Bu loyihadagi kengroq va qo'lda tekshirilgan manba treebank.
* UT README tokenization va lemmalar avtomatik, POS va relationlar
  yarim avtomatik bajarilib, so'ng qo'lda tuzatilganini aytadi.
* [Schema comparison](../results/schema_comparison.md) da `dep`
  relation UzUDTda 125, UTda 0; `compound:lvc` 21 va 215;
  `compound:svc` 8 va 138; `iobj` 3 va 69.
* FEATS farqlari: UzUDT `Person[psor]` / `Number[psor]`, UT esa
  `Poss=Yes` ishlatadi; `Number=Sing` qaydi, XPOS va boshqa belgilar
  tarqalishi bir xil emas. Bularni birlashtirish imlo normalizatsiyasi
  emas, annotatsiya qoidasini tanlash va qo'lda hal qilishni talab etadi.
* UzUDT duplicate `s132`/`s443` matnlari teng, ammo ikki tokenning
  DEPREL qiymati farq qiladi: `yaqinlashib` uchun `advcl`/`obl`,
  `yonayotgan` uchun `amod`/`acl`
  ([schema_comparison2](../results/schema_comparison2.md),
  [part 3](../results/schema_comparison_part3.md)).
* UT raw validatorida 47 `obl-should-be-nmod`, 1 `too-many-objects`
  bor ([validator hisoboti](validation_and_sample_v2.md)). Bu
  annotatsiya sxemasi haqida avtomatik hukm emas; har bir holatni
  annotatorlar UD qoidalari va o'zbek tili misollari bilan ko'rib
  chiqishi kerak.

Tanlash variantlari:

| Variant | Yondashuv | Afzallik | Xavf / ish |
|---|---|---|---|
| A. UzUDT bilan mos | Yangi gold uchun UzUDT amaldagi konvensiyalarini yozma qo'llanma qilib kengaytirish | Mavjud, nisbatan katta manual gold bilan izchil; leksik/grammatik qarorlar qayta ishlatiladi | UT bilan sxema farqi saqlanadi; `dep`, compounds, FEATS kabi belgilarni to'g'ridan-to'g'ri birlashtirib bo'lmaydi |
| B. Joriy UD qoidalariga tayangan bir xil sxema | UD 2.19 guidelines (2026-11-19 da ko'rilgan eng so'nggi reliz) yoki foydalanuvchi tasdiqlagan, aniq pinlangan versiya; Uzbek-specific qo'shimcha qoida; farqlarni adjudikatsiya bilan hal qilish | Yangi gold uchun yagona aniq siyosat; umumiy UD ko'rinishiga moslash oson | Mavjud treebanklarni qayta ko'rish kerak bo'lishi mumkin; qoidani foydalanuvchi va annotatorlar tasdiqlashi kerak |
| C. Asl sxemani saqlab, baholashda canonical mapping | Manba gold fayllarini o'zgartirmasdan, aniq mappingni faqat alohida evaluation view'da qo'llash; yangi goldni tanlangan sxemada belgilash | Manba qarorlari yo'qolmaydi; transformatsiyalar qayta ishlab bo'ladi | Mapping natijasini asl annotation deb ko'rsatmaslik, har bir mappingni hujjatlashtirish va raw/canonical qiymatni saqlash kerak |

Bu rejada variant tanlanmagan. `obl` ni `nmod` ga o'tkazish, `dep` ni
olib tashlash, compound relationlarni ko'chirish yoki FEATSni avtomatik
birlashtirishga ruxsat berilgan deb tushunilmasin.

## 3. Parser pre-annotation — tanlov va xavflar

Nomzod: UDPipe 2 UzUDT modeli. Rasmiy UD 2.17 test ko'rsatkichida
LAS raw text rejimida 55.78, gold tokenizatsiyada 57.97; bu loyiha
goldidagi yangi natija emas. Model CC BY-NC-SA 4.0 deb tarqatilgan.
Model va uning annotatsiyadan chiqqan materialini saqlash/tarqatishdan
oldin litsenziya shartlari va korpusning o'z huquqlarini mutaxassis bilan
tekshirish zarur; bu hujjat yuridik xulosa bermaydi. Ochiq tarqatishga
mos deb avtomatik hisoblanmaydi.

Model UD 2.17 UzUDTda o'qitilgan va uning train manba to'plamida
r2.18 test `s132` bilan normallashtirilgan matn mosligi bor
([silver_tools.md](silver_tools.md)). `s132` chiqarilgan taklifdagi
200-gap r2.18 test to'plamining r2.17 train/dev manba to'plami bilan
matn kesishuvi 0; `s132` kiritilsa, 1/201. `s132`ni yakuniy baholashdan
chiqarish alohida tasdiq talab qiladi. UT testi bilan tekshirilgan,
aynan normallashtirilgan kesishuv 0; bu yaqin matn yoki noma'lum qo'shimcha
training data kesishuvini inkor etmaydi. Shuning uchun UDPipe natijasini
gold test bahosi deb ko'rsatib bo'lmaydi.

Pre-annotation tokenization, lemma, UPOS/FEATS, HEAD/DEPREL uchun dastlabki
taklif beradi. 56–58 LAS atrofida bo'lgani sababli asosiy vazifasi
annotatorni almashtirish emas, alohida tajribada ish jarayonini
taqqoslashdir. Asosiy xavf — annotatorning oldindan parse qilingan
natijaga ortiqcha tayanishi va xatoni sezmay qolishi (anchoring).

Xavfni kamaytirish taklifi:

1. 30 gaplik pilotning manual-first guruhida parser outputni annotatsiya
   yakunlanib qulflanmaguncha yashirish.
2. Assisted guruhda parse takliflarini ko'rsatganda har birini qabul
   qilish yoki o'zgartirishni annotatordan talab etish; defaultni to'g'ri
   deb qabul qilmaslik.
3. Dastlabki parse, annotator o'zgarishlari va yakuniy adjudicationni
   alohida saqlab, qaysi maydon parserdan kelganini qayd etish.
4. Pre-annotation sozlagan odamni gold testni ko'rish/tuzatishdan
   ajratish; testdan model yoki qoida tanlash uchun foydalanmaslik.
5. Ikki parser kelishuviga asoslangan tajriba bo'lsa, kelishmovchilik,
   confidence va filtrlash qoidalarini oldindan belgilash; filtrdan
   o'tgan subset ham qo'lda tekshirilmaguncha silver bo'lib qoladi.

Boshqa parser ishlatilsa, uning versiyasi, training data, test leakage,
license, offline ishlashi va CoNLL-U chiqishi oldindan tekshiriladi.
Hozir muqobil tanlanmadi.

## 4. Lokal CoNLL-U annotatsiya vositalari — o'rnatilmagan

| Nomzod | Litsenziya | Lokal ishlash va o'rnatish talabi | Eslatma |
|---|---|---|---|
| [ConlluEditor 3.1.1](https://github.com/Orange-OpenSource/conllueditor) | BSD 3-Clause | Lokal Java server, brauzer interfeysi; JRE 17+, manbadan yig'ish uchun JDK 17+ va Maven. Docker yoki tayyor relizning talablari ishlatiladigan versiyada tekshiriladi | CoNLL-U ochish/saqlash, morfologik maydonlar va dependency tree tahriri; siklik bo'lmagan daraxtni tekshiradi. Birinchi sinash nomzodi |
| [UD Annotatrix](https://github.com/jonorthwash/ud-annotatrix) | GPL-3.0 | Brauzer-only lokal static mode; manba yig'ish yoki server uchun Node.js/npm va `npm install`. Yuklangan baza browser `localStorage` da qolishi mumkin, shuning uchun saqlash/backup usuli tekshiriladi | Dependency tree va CoNLL-U table view uchun. Ma'lumot yubormaydigan local rejimda tekshirish mumkin |
| [INCEpTION](https://github.com/eclipse-inception/inception) | Apache-2.0 | Lokal web application; joriy developer guide JRE 21+ va DB (MariaDB 10.11+, MySQL 8.4+; ayrim backendlar tajribaviy) talab qiladi | CoNLL-U export hujjatlashtirilgan; ko'p qatlamli annotatsiya ehtiyojiga mos bo'lishi mumkin, ammo dependency-parse jarayoni va round-trip sinovi kerak |

Talablar rasmiy repository README va hujjatlarga asoslangan; versiyaga
qarab farq qilishi mumkin. Jadval amalda ishlash kafolati emas. Hech biri
bu bosqichda o'rnatilmagan yoki pilotdan o'tmagan.

## 5. Pilot va hajmni vaqtga bog'lash

Pilot: 30 ta maqoladan, page va revision provenance'i to'liq gap.
Qisqa/o'rta/uzun gaplar hamda oldindan belgilangan grammatik
hodisalarga qarab qatlamlanadi. Pilotning bir varianti: 15 gapni
parser yashirilgan manual-first sharoitda, 15 gapni parser taklifi
bilan ishlash; ikki annotator bo'lsa, har ikkalasi ikkala sharoitda
muvozanatli ishlaydi. Parserli guruhning bir qismini keyin model
ko'rinmaydigan mutaxassis tekshiradi. Bu hajm jarayon va vaqtni
o'lchash uchun; sifatni yoki umumlashtirishni statistik tasdiqlamaydi.
Bu pilot dizayni tasdiqlanmagan taklif.

Har gap uchun annotator ID, boshlash/tugatish faol vaqti, token soni,
segmentatsiya/tokenization, lemma, UPOS, FEATS, HEAD, DEPREL
o'zgarishlari va hal qilinmagan savollar qayd etiladi. Faqat faol
annotatsiya/adjudication vaqti o'lchanadi; tanaffuslar ajratiladi.
Gap va token boshiga o'rtacha/median vaqt, xato turlari, parser-assisted
va manual-only sharoitlaridagi o'zgarishlar hisoblanadi. Pilotdan oldin
annotatsiya tezligi yoki umumiy vaqt taxmin qilinmaydi.

Belgilashlar:

- `t1`, `t2`: bir gapdagi birinchi va ikkinchi annotation uchun o'lchangan
  o'rtacha soniya.
- `p`: ikkinchi annotation oladigan gaplar ulushi.
- `q`: pilotda ikki annotator kelisha olmagan ikki martalik gaplar ulushi.
- `ta`: bitta kelishmovchilikni adjudicate qilish uchun o'lchangan o'rtacha
  soniya.
- `T0`: manbani tayyorlash, qo'llanma bo'yicha trening va QA hisobotining
  o'lchangan doimiy odam-soati.

N gapda har biriga birinchi annotation, `pN` gapga ikkinchi annotation
va `q*p*N` kelishmovchilikka adjudication kerak bo'lsa:

`Person-hours(N) = T0 + N*t1/3600 + p*N*t2/3600 + p*q*N*ta/3600`.

| Hajm varianti (hali tanlanmagan) | Pilotdan keyingi hisob |
|---:|---|
| 300 gap | Formulada `N=300` |
| 1 000 gap | Formulada `N=1000` |
| 3 000 gap | Formulada `N=3000` |

`t1`, `t2`, `ta`, `q`, `p` pilot va QA siyosatidan olinadi; hozir hech
bir qiymat taxmin qilinmagan. Hajm va vaqtni foydalanuvchi belgilaydi.

## 6. Sifat nazorati va annotatorlar kelishuvi

Variantlar:

* **A — ikki annotator mustaqil:** pilotdagi 30 gapning barchasi ikki
  marta annotatsiya qilinadi. To'liq gold kengaytmasida ham hamma gapni
  ikki marta ko'rish sifat jihatidan kuchli, ammo ish hajmi pilotdan keyin
  baholanadi.
* **B — bitta annotator + ikki martalik qism:** barcha gaplarga birinchi
  annotation; ikkinchi annotator seed bilan tanlangan, manba/uzunlik/
  hodisalar bo'yicha qatlamlangan qismni blind qayta annotatsiya qiladi.
  Dastlabki QA taklifi `p=20%`, lekin tasdiqlanmagan. Pilotda hamma gapni
  ikki marta annotatsiya qilish kelishmovchilik ulushini o'lchaydi.
* Ikkinchi annotator bo'lmasa, birinchi annotator vaqt o'tgach oldingi
  javoblarini ko'rmay qayta annotatsiya qilishi mumkin. Bu annotatorlar
  orasidagi emas, bitta annotatorning intra-annotator izchilligi sifatida
  alohida belgilanadi.

Adjudicationdan oldin annotatorlarning nusxalari saqlanib, o'zgartirilmaydi.
Kelishmovchilikni ikki annotator dalil bilan muhokama qiladi; hal
bo'lmaganini uchinchi katta mutaxassis ko'radi. Qaror va qo'llanmadagi
yangi misol qayd etiladi. Parser chiqishi adjudicatorning gold qarori emas.

Ikki martalik annotatsiyada:

* Tokenization/segment chegaralari bo'yicha exact agreement va alignment
  qilingandan keyingi token kelishuvi alohida beriladi.
* HEAD kelishuvi UAS (bir xil token alignmentda bosh so'z), HEAD +
  DEPREL kelishuvi LAS orqali, root bilan birga o'lchanadi.
* UPOS va DEPREL kategoriyalariga Cohen's kappa; FEATS uchun feature
  key/value bo'yicha kelishuv beriladi. FEATS to'plamini ko'p belgili
  kategoriyaga aylantirish qoidasi sxema tanlangandan keyin belgilanadi.
* Adjudicationdan oldingi kelishuv asosiy ko'rsatkich. Adjudicate qilingan
  yakuniy natijani ikki annotator avvaldan kelishgandek qayta hisoblamaslik.
  Oddiy foiz kelishuvi ham kappa bilan birga beriladi.
* Pilotning barcha gaplarini ikki annotator ko'rishi taklif qilinadi.
  To'liq korpus uchun `20%` ikki martalik QA — taklif, foydalanuvchi
  hali tasdiqlamagan.

## 7. Silver ishlatish

UDPipe 2 UzUDT uchun hujjatlashtirilgan LAS taxminan 56–58 va test
leakage xavfi bor. Shu sabab silver asosiy tajribaning gold
train/dev/testiga qo'shilmaydi; faqat **alohida qo'shimcha tajriba**
bo'ladi. Mumkin bo'lgan tajriba: ikki parserning kelishuvi, confidence
yoki oldindan belgilangan qoida orqali silver subset tanlash va
tasdiqlangan train qismida o'qitish. Kelishuv filtri bilan tanlangan
ma'lumot ham qo'lda tekshirilmaguncha silver.

Asosiy natija faqat foydalanuvchi tanlagan sxema bo'yicha qo'lda
annotatsiya qilingan va sifat nazoratidan o'tgan gold asosida beriladi.
Silver orqali hyperparameter tanlab, gold testga moslashtirilmaydi.
Silver/gold, source/revision, tool/model/license, confidence/filter va
odam tahriri alohida fayl/manifestda qayd etiladi. UDPipe modelining
CC BY-NC-SA litsenziyasi sabab silver materialni chiqarish va tarqatish
qarori huquqiy ko'rib chiqishsiz qabul qilinmaydi.
