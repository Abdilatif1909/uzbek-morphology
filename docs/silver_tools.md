# O'zbekcha silver annotatsiya vositalari

Holat: tadqiqot va reja, 2026-11-19. Hech bir parser yoki morfologik
vosita bu bosqichda o'rnatilmagan yoki o'qitilmagan. Quyidagi sifat
raqamlari tashqi manbaning o'z bahosi; bizning eksperiment natijamiz emas.
UAS/LAS faqat dependency parsingga tegishli. Manbalar shu sanada tekshirildi.

## Vositalar

| Vosita / versiya | Til va model | O'quv ma'lumoti, UD va split | Litsenziya | Bizning testga leakage | UAS / LAS | Tavsiya |
|---|---|---|---|---|---|---|
| [Stanza 1.15.1](https://pypi.org/project/stanza/) | [O'zbek `uzudt_nocharlm`](https://huggingface.co/stanfordnlp/stanza-uz/tree/4238e700e8249657454e959d979466995e80ac14): tokenizer, POS, lemma, depparse; `fasttext157` | Model nomi UzUDT ni bildiradi; aniq UD versiyasi, o'qitish fayllari va train/dev/test tafsilotlari topilmadi. [1.15.0 resurs registri](https://raw.githubusercontent.com/stanfordnlp/stanza-resources/bc9e4f548a8d0c4cfc1b4ec72cf8c08943fbeeb3/resources_1.15.0.json) va HF model revision `4238e700e8249657454e959d979466995e80ac14` | [Kod Apache-2.0](https://raw.githubusercontent.com/stanfordnlp/stanza/main/LICENSE); HF karta model uchun Apache-2.0 deb belgilaydi; treebank/embedding shartlari alohida tekshiriladi | **Noma'lum, xavf mavjud**: UzUDT train va bizning testda dublikat bor; model qaysi yozuvlar bilan o'qitilgani tasdiqlanmagan. UT uchun ham noma'lum | O'zbek modeli uchun rasmiy UAS/LAS topilmadi | Nomzod; mustaqil gold bilan va kelib chiqishi aniqlangach baholash |
| [UDPipe 2, `uzbek-uzudt-ud-2.17-251125`](https://ufal.mff.cuni.cz/udpipe/2/models#universal_dependencies_217_models) | O'zbek tokenizer, tagger, lemma, parser | UD 2.17 UzUDT; release train 483, test 198, alohida dev yo'q. Ishlab chiquvchi train bor, dev yo'q treebanklarda oxirgi 10% ni dev sifatida ajratganini yozadi | [UDPipe 2 kodi MPL-2.0](https://raw.githubusercontent.com/ufal/udpipe/udpipe-2/LICENSE); [2.17 model CC BY-NC-SA](https://ufal.mff.cuni.cz/udpipe/2/models#universal_dependencies_217_models), ma'lumot va embedding shartlari ham amal qiladi | r2.18 testdan `s132` chiqarilgandagi 200 gapning r2.17 train/dev manba to'plami bilan normallashtirilgan exact-text kesishuvi 0/200; `s132` qo'shilsa 1/201 (`s132` ↔ `s440`). Yaqin duplicate overlap va UT bilan kesishuv noma'lum. | Manba testida raw text: **71.16 / 55.78**; gold tokenizatsiya: **73.63 / 57.97**, F1. Bu bizning natija emas | Tayyor model faqat tashqi data point; asosiy parser baseline'lari tasdiqlangan splitda qayta o'qitiladi. Test leakage mustaqil deb xulosa qilinmaydi |
| [Trankit 1.1.2](https://pypi.org/project/trankit/) | [O'zbek o'qitiladigan tillar ro'yxatida](https://trankit.readthedocs.io/en/latest/pkgnames.html), lekin shu sahifaning tayyor pipeline jadvalida topilmadi | Tayyor o'zbek model/split/UD versiyasi topilmadi | [Kod Apache-2.0](https://raw.githubusercontent.com/nlp-uoregon/trankit/master/LICENSE); bo'lajak model va embeddinglar litsenziyasi alohida | Tayyor model uchun noma'lum; o'z modelida splitga bog'liq | Topilmadi | Faqat keyingi bosqichda o'z modelini o'qitish nomzodi |
| [uzmorph 0.9.0](https://github.com/javohirmat/uzmorph) | O'zbek finite-state morfologik analizator/generator, dependency parser emas | Apertium asosli, ranker `uz-books-v2` da; UD parser split yo'q. Muallifning [baholash hujjati](https://github.com/javohirmat/uzmorph/blob/main/eval/README.md) ko'p belgilar avtomatik yoki AI orqali olinganini va hammasi inson tomonidan tekshirilmaganini yozadi | [GPL-3.0-only](https://raw.githubusercontent.com/javohirmat/uzmorph/main/pyproject.toml) | Bizning gold test bilan corpus/lexicon kesishuvi noma'lum | UAS/LAS qo'llanmaydi; muallif bahosi to'liq qo'lda tekshirilgan gold emas | Morfologik yordamchi nomzod, UD FEATS ga moslash va mustaqil gold bilan tekshirish kerak |
| [UzMorphAnalyser 0.0.22](https://pypi.org/project/UzMorphAnalyser/) | O'zbek lemma va morfologik analiz; dependency parser emas | Qoidalarga/affikslarga asoslangan; UD train/dev/test va foydalanilgan leksik manbalar tafsiloti topilmadi | [MIT matni](https://raw.githubusercontent.com/UlugbekSalaev/UzMorphAnalyser/main/LICENSE); qo'shilgan resurslar alohida tekshirilsin | Noma'lum | UAS/LAS qo'llanmaydi | Morfologik yordamchi sifatida sinash mumkin; UD mapping va gold sifat tekshiruvi kerak |

Tayyor model topilmaganligi haqidagi xulosa faqat ko'rsatilgan rasmiy
ro'yxatlar doirasida; bu boshqa tarqatilgan modellar mavjud emas degani emas.
Stanza sahifasidagi umumiy UD 2.12 bayonoti bilan yangi o'zbek registri
bir xil model versiyasi ekanini tasdiqlovchi dalil topilmadi. Resurs nomi
o'qitish jarayonining to'liq manifesti emas.

## UDPipe test overlap dalili

[UD 2.17 UzUDT release](https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/tree/e98650d312c8de2b7a111b1f89dacd99466d0535)
train/test fayllari xotirada o'qildi; raw yoki boshqa lokal fayl
o'zgartirilmadi. Taqqoslashda R1/R2 apostrof normalizatsiyasi va
bo'shliqlarni birlashtirish qo'llandi.

* Lokal r2.18 testdagi `s132` matni r2.17 train'dagi `s440` bilan mos.
  Train tartibida `s440` 242/483-o'rinda; hujjatlashtirilgan oxirgi 10%
  dev ajratmasidan oldinda.
* Tasdiqlangan final test variantidagi 200 ta r2.18 test gapi r2.17
  train/dev manba to'plamidagi matnlar bilan 0 ta exact, apostrophe-normalized
  matchga ega. `s132` testda qoldirilsa, exact match 1/201 bo'ladi.
  `s132` testdan chiqariladi; `s443` train'da qoladi.
* r2.18 train'dagi 356/483 gap r2.17 train/dev manba to'plamiga matn
  bo'yicha mos. Bu ayni treebankning relizlararo train ma'lumotlari kesishuvini
  ko'rsatadi; **modelning aniq optimizatsiya subseti** bilan moslik deb
  talqin qilinmasin, chunki UDPipe'ning ichki dev ID ro'yxati
  e'lon qilinmagan.
* r2.17 test va r2.18 test o'rtasida 187 ta matn mosligi bor.
  Yana bitta matn r2.17 test `s129` va r2.18 train `s443` orasida mos.
  Relizlararo matnlar va ID'lar to'liqroq
  [treebank auditida](treebank_release_audit.md) va
  [ID map CSV'da](../results/uzudt_r217_r218_idmap.csv) berilgan.

UT testining r2.17 train/test bilan avvalgi exact normalized-text
kesishuvi 0 edi; bu yaqin dublikatlarni yoki boshqa o'quv manbalari bilan
kesishuvni inkor etmaydi. UT va UDPipe model o'quv matni orasidagi
yaqin duplicate overlap noma'lum. UDPipe 2.17 release treebanki va
lokal r2.18 snapshot baytma-bayt teng emas.

## Gold bilan tanlash va silver protokoli

* **Variant A — yangi gold dev**: manbasi va tarqatish huquqi aniq,
  mustaqil hujjatlardan oldindan ajratilgan, qo'lda tekshirilgan dev.
  Model tanlash, segmentatsiya va giperparametrlar faqat train/dev bilan;
  test bir marta yakuniy baholash uchun. Doc, aniq, normalizatsiyalangan
  va yaqin dublikat kesishuvlarini qayd etish zarur.
* **Variant B — train ichida grouped cross-validation**: testlarni butunlay
  chetga olib, hujjat/manba bo'yicha guruhlash; dublikatlar bitta guruhda.
  Hujjat chegaralari topilmasa buni yashirmaslik; loyiha qarorlaridagi
  blok va bufer yondashuvi faqat tekshirilgan alternativ bo'lib, mustaqillik
  kafolati emas. Foldlar soni, seed, ajratish va tanlov qoidasi oldindan
  belgilanadi. Har bir fold uchun model shu folddan tashqarida o'qitiladi;
  UT faqat test sifatida saqlansa uni CV trainiga qo'shmaslik kerak.
  Pretrained model training overlapini tekshirmasdan fold bahosi mustaqil
  deb aytilmaydi.
* **200–300 silver gapni qo'lda tekshirish — reja**: silver chiqishidan
  hujjatlar bo'yicha ajratilgan, oldindan seed va qatlamlari belgilangan
  namuna olish; tokenizatsiya, lemma, UPOS, FEATS, HEAD va DEPRELni ikki
  annotator mustaqil ko'rib, kelishmovchiliklarni adjudikatsiya qilish.
  Mos tokenlarda UAS/LAS va morfologiya aniqligi, tokenizatsiya
  nomuvofiqligi va xato toifalarini alohida qayd etish. Annotatorlar va
  mezonlar tasdiqlanmaguncha bu baholash o'tkazilgan emas. Faqat
  to'liq qo'lda tekshirilgan yakuniy nusxa gold; avtomatik asl nusxa silver.
  Agar bu namuna model tanlashda ishlatilsa, u dev bo'ladi, test emas.
* Silver faqat train; dev/testga hech bir silver gap yoki shu hujjatdan
  sizib kirishiga yo'l qo'yilmaydi. `source`, vosita, model, versiya,
  ma'lumot manbasi va qo'lda tekshiruv holati metadata bilan qayd etiladi.

## O'zimiz o'qitish rejasi

Avval yengilroq, CPUda o'qitiladigan UDPipe 1 pipeline baseline sifatida,
keyin [Stanza o'z modelini o'qitish](https://stanfordnlp.github.io/stanza/training.html)
variantini train/dev da taqqoslash taklif etiladi; hech biri hozir
o'qitilmagan. GPU talab qiladigan transformer variantlari faqat kuchli
kompyuterda alohida reja. Modellarni birlashtirishdan avval UD sxema
farqlari, UT validatsiya xatolari, provenance va split qarorlari
hal qilinishi kerak; UT testini uning test rolini o'zgartirishga ruxsatsiz
o'quvga qo'shmaslik kerak. Taxminan 1 200 mavjud gap darajasidagi kichik
resursga o'qitilgan parserning silver sifati past bo'lishi mumkin; real
UAS/LAS noma'lum.

Resurslar: UDPipe 1 uchun CPU/RAM, Stanza uchun CPU yoki mavjud GPU va
disk kerak bo'ladi; GPU talabi, xotira va vaqtning miqdoriy bahosi mazkur
model/konfiguratsiyada o'lchanmagan va bu yerda taxmin qilinmaydi.
Maqsadli 32 GB RAM va RTX 5070 da ham moslik hamda batch hajmi sinov
bilan aniqlanadi. Parser va embedding ma'lumotining testga ta'siri,
litsenziyalari va aniq versiyalari ishga tushirishdan oldin pin qilinadi.
