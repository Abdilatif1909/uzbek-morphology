# Tashqi korpus: manba va litsenziya rejasi

Holat: 1-bosqich; tavsiyalar, ma'lumot yuklash yoki annotatsiya bajarilgani emas.
Manbalar 2026-11-19 kuni tekshirildi. Bu huquqiy maslahat emas.

## 2-bosqich: Wikimedia dump va dastlabki tekshiruv

2026-11-19 kuni rasmiy [Uzbek Wikipedia dump indeksi](https://dumps.wikimedia.org/uzwiki/)
va [20261101 nashri](https://dumps.wikimedia.org/uzwiki/20261101/) tekshirildi:
nashr `Dump complete` deb ko'rsatilgan; maqolalar uchun XML `.bz2` va
multistream XML `.bz2`, shuningdek multistream indeks mavjud. Dump yuklab
olinmadi. [Wikimedia litsenziya izohi](https://dumps.wikimedia.org/legal.html)
matn uchun CC BY-SA 4.0 va ko'p hollarda GFDLni ko'rsatadi, biroq
istisnolar va boshqa huquqlar bo'lishi mumkin. Asl maqola, reviziya,
mualliflik va o'zgarishlar bo'yicha atribusiya alohida tekshirilishi kerak.
[Wikimedia backup indeksiga](https://dumps.wikimedia.org/backup-index.html)
ko'ra eski XML dump tizimi 2027-yil yanvarida to'xtatilishi rejalashtirilgan;
[Content File Exports](https://wikitech.wikimedia.org/wiki/MediaWiki_Content_File_Exports)
o'rnini bosuvchi yo'l sifatida ko'rsatilgan. Ushbu yangi eksportning aniq
uzwiki nashri mavjudligi mustaqil tekshirilmagan.

Parquet footerlarini cheklangan HTTP byte-range so'rovlari bilan tekshirish
136 sharddan 84 tasida muvaffaqiyatli bo'ldi, 52 tasida HTTP 403/404 xatosi
qaytdi. Tekshirilgan footerlarning 16 ta shardida `source` bo'yicha row-group
minimum yoki maksimum qiymati aynan `Wikipedia` bo'lgani shu shardlarda
Wikipedia qiymati mavjudligini ko'rsatadi. Jumladan, `00025` va `00030`
shardlari ikkalasi ham Wikipedia qiymatiga ega; ular orasidagi boshqa
manbali row-group diapazonlari oddiy bitta uzluksiz shard bloki farazini
tasdiqlamaydi. `format_origin == "Digital"` uchun mavjudlik va sonlar,
qolgan shardlar hamda haqiqiy namunalar **hali tekshirilmagan**.
Manba bo'yicha min/max oralig'iga Wikipedia tushishi o'z-o'zidan shu
qiymat mavjudligini isbotlamaydi.

Dataset viewerning Wikipedia va Digital bo'yicha filtr so'rovi HTTP 500,
so'nggi shard byte-range so'rovi HTTP 403 `AccessDenied` qaytardi.
Shu sababli hujjat sahifasi/URLini namunadan tiklash ham, kerakli shardni
to'liq yuklab haqiqiy gaplarga ajratish ham bu tekshiruvda bajarilmadi.

## Tekshirilgan korpus va versiya

Manba: [Digitaluz/uzbek-language-corpus dataset kartasi, qayd etilgan reviziya](https://huggingface.co/datasets/Digitaluz/uzbek-language-corpus/blob/7bf3ad4047159a64d78d9266e2a52e94b9b06a3e/README.md).
[Hugging Face API](https://huggingface.co/api/datasets/Digitaluz/uzbek-language-corpus/revision/7bf3ad4047159a64d78d9266e2a52e94b9b06a3e)
2026-11-19 kuni `7bf3ad4047159a64d78d9266e2a52e94b9b06a3e` HEADni
va oxirgi yangilanish vaqtini `2026-11-18T14:03:15Z` deb ko'rsatdi. Bu
treebank commitlari emas, tashqi korpusning o'z Git reviziyasidir.

- Karta Version 1 (2026-yil noyabr), 5,638,325 hujjat, 6,072,581,063
  so'z, faqat `train` nomli split va 136 ta Parquet faylni bildiradi.
  Kartadagi hajm 16.3 GB; API fayl ro'yxatidagi o'lchamlar yig'indisi
  16,273,241,111 bayt. Bular kartadagi/API dagi qiymatlar, yuklab olingan
  fayllarni o'lchash natijasi emas.
- [Reviziyalangan fayl ro'yxati](https://huggingface.co/api/datasets/Digitaluz/uzbek-language-corpus/tree/7bf3ad4047159a64d78d9266e2a52e94b9b06a3e/data?recursive=false&limit=200)
  136 ta `data/train-00000-of-00136.parquet` dan
  `data/train-00135-of-00136.parquet` gacha bo'lgan faylni ko'rsatdi.
  `README.md`, `.gitattributes` va Tahrirchi litsenziya matni ham mavjud.
- Kartadagi maydonlar: `id`, `text`, `source`, `domain`, `topics`,
  `register`, `script`, `format_origin`, `publication_year`, `word_count`,
  `processed_at`. Ro'yxatda gap chegaralari yoki UD `HEAD`, `DEPREL`,
  `UPOS`, `FEATS`, `lemma` maydonlari yo'q. Shardlar mazmuni mustaqil
  tekshirilmadi. HF `train` nomi tadqiqotning leakage'siz train splitiga
  teng emas.
- Karta hujjatlar source bo'yicha tartiblanganini, ayrim matnlar OCR
  xatolarini va ehtimoliy mashina tarjimasini o'z ichiga olishini aytadi.
  `domain`, `topics`, `register` til modeli tomonidan berilgan, tekshirilgan
  gold yorliq emas; `script` va `format_origin` qoidalar bilan aniqlangan.
  Karta tayyorlovchilar tarjima yoki yangi matn yaratish uchun til modelidan
  foydalanmaganini, ammo korpusning ayrim asl matnlari mashina tarjimasi
  bo'lishi mumkinligini aytadi: bu ikki da'vo bir-biriga zid emas.
- Karta faqat hujjat darajasidagi aniq dublikatlar olib tashlanganini
  bildiradi; gaplar orasida yoki mavjud treebanklar bilan dublikat yo'qligi
  tasdiqlanmagan. Shaxsiy ma'lumotlar qoldiqlari bo'lishi mumkin.

## Litsenziya va qayta tarqatish

Karta korpus bazasini [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/)
deb belgilaydi. Litsenziya matniga ko'ra u ma'lumotlar bazasiga tegishli;
uning alohida matnlaridagi huquqlarni o'zi hal qilmaydi. Karta ham matn
huquqlari muallif va huquq egalarida qolishini aytadi. Annotatsiya qo'shish
asl matn huquqlarini bekor qilmaydi.

| Karta source qiymati | Manbada ko'rsatilgan huquq va ehtiyot chorasi | Annotatsiyalangan matnni ochiq tarqatish holati |
|---|---|---|
| Wikipedia | Karta [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) deydi. Tegishli kredit, litsenziya havolasi, o'zgarishlarni ko'rsatish va mos ShareAlike shartlari muhim. | **Shartli nomzod:** har bir matnning asl sahifasi va yetarli attribution ma'lumoti topilib, shartlar bajarilgandan keyin. Tekshirilgan maydonlar ro'yxatida asl URL/sahifa reviziyasi yoki mualliflar maydoni ko'rsatilmagan; mavjud `id`ning o'zi yetarliligi isbotlanmagan. |
| Tahrirchi | Karta va [Tahrirchi kartasi](https://huggingface.co/datasets/tahrirchi/uz-books-v2) MIT deydi; [korpusdagi MIT matni](https://huggingface.co/datasets/Digitaluz/uzbek-language-corpus/blob/7bf3ad4047159a64d78d9266e2a52e94b9b06a3e/LICENSES/tahrirchi-uz-books-v2-MIT.txt) copyright va ruxsat matnini nusxa yoki muhim qismlarda saqlashni talab qiladi. Asl kitoblar turli manbalardan yig'ilgan va OCR qilingan. | **Shartli nomzod:** MIT notice va ODC-By attribution bilan birga asl kitob huquqlari va nashr manbasi bo'yicha yetarli ruxsat tasdiqlangandan keyin; faqat dataset yorlig'i barcha uchinchi tomon huquqlarini tasdiqlamaydi. |
| Lex.uz | Karta yuridik aktlar deydi, alohida qayta tarqatish litsenziyasini bermaydi. O'zbekiston [mualliflik huquqi qonunining 8-moddasi](https://lex.uz/docs/1023494) rasmiy hujjatlar va ularning rasmiy tarjimalarini mualliflik huquqi obyektlari qatoriga kiritmaydi. | **Alohida tekshiruv:** har bir yozuv haqiqiy rasmiy hujjat yoki rasmiy tarjima ekani, boshqa qo'shimchalar, ma'lumotlar bazasi va boshqa tegishli huquqlar aniqlanmaguncha ochiq tarqatishga ruxsat tasdiqlanmagan. |
| Web | Karta [Common Crawl shartlari](https://commoncrawl.org/terms-of-use)ga havola beradi; bu har bir uchinchi tomon sahifasini ochiq litsenziyalash degani emas. | Manba sahifasi, huquq egasi va ruxsat hujjat bo'yicha tekshirilmaguncha **tasdiqlanmagan**. |
| National Library | Karta skan qilingan kitoblar, davriy nashrlar va dissertatsiya avtoreferatlarini sanaydi; matnlar uchun alohida ruxsat ko'rsatilmagan. | Har bir asarning huquqlari va provenansi tekshirilmaguncha **tasdiqlanmagan**. |
| Uzarchive | Karta skan qilingan arxiv hujjatlarini ko'rsatadi; alohida litsenziya va maxfiylik shartlari topilmadi. | Huquqlar va shaxsiy ma'lumotlar tekshirilmaguncha **tasdiqlanmagan**. |
| Ziyonet/Ziyouz | Karta badiiy va ta'lim matnlarini ko'rsatadi; har bir asarga oid ochiq litsenziya ko'rsatilmagan. | Asl asar va ruxsat tekshirilmaguncha **tasdiqlanmagan**. |
| Telegram | Karta ochiq kanallardagi postlarni ko'rsatadi; ommaviy ko'rinish qayta tarqatish ruxsati emas. | Muallif huquqi, manba va shaxsiy ma'lumotlar tekshirilmaguncha **tasdiqlanmagan**. |
| Academy of Sciences | Karta ilmiy nashrlarni ko'rsatadi; asar darajasidagi litsenziya ko'rsatilmagan. | Nashr va muallif ruxsati tekshirilmaguncha **tasdiqlanmagan**. |
| Subordinate Organizations | Karta davlat tashkilotlari hujjatlarini ko'rsatadi; barcha yozuvlar rasmiy hujjat yoki erkin tarqatiladi degan tasdiq topilmadi. | Hujjat turi, kelib chiqishi va huquqlar tekshirilmaguncha **tasdiqlanmagan**. |

Bu jadvaldagi ta'rif va cheklovlar, boshqa URL berilmagan joylarda,
yuqoridagi reviziyalangan dataset kartasiga asoslangan. Litsenziya shartlariga
rioya qilish bilan birga, maxfiylik va boshqa tegishli huquqlar ham alohida
baholanadi.

## Boshlash ustuvorligi: taklif

1. **Wikipedia va Digital**: `source == "Wikipedia"` va
   `format_origin == "Digital"` ni kichik, qo'lda sifat tekshiriladigan
   namuna uchun boshlang'ich nomzod deb olish. Digital yorliq OCRdan xoli
   yoki lingvistik sifat tasdiqlanganini kafolatlamaydi. Asl sahifa va
   attributionni tiklash ochiq tarqatishdan oldingi to'siq.
2. **Lex.uz**: rasmiy hujjat maqomi va provenansini alohida tekshirib,
   huquqiy-rasmiy uslub alohida domen ekanini saqlagan holda baholash.
   Karta matnni amaldagi qonunning nufuzli manbasi deb ishlatmaslikni aytadi.
3. **Tahrirchi**: kartadagi MIT belgisi sabab ko'rib chiqish mumkin, biroq
   yuqoridagi asl kitob huquqlari va OCR/transliteratsiya xavflari hal
   qilinmaguncha ochiq tarqatishga qo'shmaslik.
4. Qolgan to'plamlar faqat manba huquqlari, maxfiylik va sifat nazorati
   aniqlangach ko'rib chiqiladi. Bu tartib empirik sifat reytingi emas:
   namunalar solishtirilmagan.

Kelgusi ish uchun har bir yozuvda korpus reviziyasi, shard, hujjat `id`si,
`source`, mavjud `domain`, `register`, `script`, `format_origin` hamda
tekshirilgan asl manba URLi/versiyasi, litsenziya va attribution qaydi
saqlanishi tavsiya etiladi. `domain` va `register` avtomatik yorliq sifatida
belgilanadi. Manba URLi yoki huquqni tiklab bo'lmasa, matnni ochiq
tarqatish uchun ruxsat berilgan deb belgilamaslik kerak.

## Gold, silver va leakage chegarasi

- Tashqi korpusdagi xom matn annotatsiyalangan gold ham, silver parse ham
  emas. Avtomatik parse **silver**; tegishli tartibda qo'lda tekshirilgan
  annotatsiya **gold** deb belgilanadi.
- Faqat gold dev/test; silver faqat train. Har bir keyingi CoNLL-U gapida
  gold/silver kelib chiqishi va qo'llangan vosita nomi/versiyasi metadata
  sifatida qayd etilsin. Qo'lda annotatsiya uchun avtomatik vosita
  qo'llanmagan bo'lsa, buni aniq qayd etish kerak.
- Hujjat va gap kesishuvlarini mavjud gold train/dev/test hamda tashqi
  manbalar orasida nazorat qilish rejalashtiriladi. Bunday tekshiruv
  ushbu bosqichda bajarilmadi.

## Loyiha bilan solishtirish va ochiq masalalar

Mahalliy [data_sources.md](data_sources.md) va
[dataset_audit.md](../results/dataset_audit.md) mavjud treebank versiya,
litsenziya va audit sonlarini qayd etadi. Mahalliy `master` HEAD `6f142ee`;
treebank HEADlari UzUDT `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9`
va UT `65cbf83058a121826ca30cd3bb33e6c48bec81a9`.
Mavjud Python muhiti `venv`, Python 3.12.10; `.venv` nomi
`data_sources.md`da yozilgan, ammo hozir mavjud emas.

UTning saqlangan [eval.log](../data/raw/UD_Uzbek-UT/eval.log) faylida
48 ta SYNTAX xato bor; joriy validatsiya ushbu bosqichda qayta bajarilmadi.
UzUDT splitlari orasida takroriy gap, dev splitlarning yo'qligi va sxema
farqlari mavjud [qarorlar](decisions.md) hamda
[sxema hisobotlarida](../results/schema_comparison_part3.md) qayd etilgan.
`data/processed`, `configs`, `experiments`, `paper` hozir papka emas,
placeholder fayllardir; tuzilmani o'zgartirish ushbu bosqichga kirmaydi.

Tasdiq kerak yoki topilmadi:

- Korpus kartasidagi manba/format yorliqlari real shardlarda qay darajada
  to'g'ri ekanligi va har bir filtrdagi hujjat/gaplar soni.
- Wikipedia matnlari uchun asl sahifa va tegishli mualliflik atributsiyasini
  hujjat bo'yicha qayta tiklash imkoniyati; Tahrirchi kitoblarining alohida
  huquqlari va Lex.uz yozuvlarining maqomi.
- Kirillni chiqarish yoki transliteratsiya qilish qarori; bu qaror keyingi
  bosqichda foydalanuvchiga variantlar bilan taqdim etiladi.
- Hujjatlar bo'yicha mustaqil sifat, maxfiylik tekshiruvi va ruxsat.
  Ushbu bosqichda korpus shardlari yuklab olinmadi, gaplar ajratilmadi va
  kod, parser yoki model ishga tushirilmadi.
