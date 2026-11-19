# Baseline va baholash rejasi

Holat: faqat reja, 2026-11-19. Hech qanday parser o'rnatilmagan yoki
o'qitilmagan, eksperiment natijasi yo'q. Manbalar shu sanada tekshirildi.
Ma'lumot: UD r2.19, [V2 manifest](../data/splits/v2/manifest.json);
UzUDT train 483, test 199; UT 500 faqat alohida qo'shimcha test.
`s130` va `s132` testdan chiqarilgan. [Leakage auditi](split_protocol.md)
dagi `s110` va `s129` uchun qo'shimcha chiqarish hali tasdiqlanmagan.

## 1. Sodda baseline nomzodlari

Quyidagilar **taklif**, hali kod yoki natija emas:

1. **Majority / fixed-head:** gapdagi birinchi tokenni `root` deb tanlash;
   boshqa tokenlarni unga ulash, non-root uchun faqat fold-train'dagi eng
   ko'p DEPRELni qo'llash. Bitta root va siklsiz daraxt ta'minlanadi.
   Bu kuchsiz structural reference, til qoidasi deb talqin qilinmaydi.
2. **So'z darajasidagi frequency:** yuqoridagi head qoidasini saqlab,
   FORM bo'yicha fold-train'dan eng ko'p labelni tanlash; noma'lum FORM
   uchun fold-train majority label. Root uchun `root`. Lookup va fallback
   hech qachon dev/test ma'lumotidan qurilmaydi.
3. **Statistical morphology-aware nomzod:** fold-train'da head/dependent
   POS va morfologik feature, yo'nalish va relation kombinatsiyalari
   chastotasidan smoothing bilan arc score hisoblash; bitta root va daraxt
   cheklovi bilan eng yaxshi struktura tanlash. Smoothing va feature
   variantlari faqat CV'da tanlanadi. Maqola
   [E06-1012](https://aclanthology.org/E06-1012/) turk tilidagi statistical
   dependency parsing va inflectional group'larni o'rganadi. Bu taklif
   so'z darajasida uning g'oyasiga yaqin, **maqolaning aynan replikatsiyasi
   emas**; UzUDT'da alohida IG gold mavjudligi tasdiqlanmagan.

Hamma model uchun boshlang'ich taqqoslashda gold token chegaralari bir
xil beriladi. Testda gold UPOS/FEATS berilsa bu alohida **oracle-input**
sharoiti bo'ladi; uni taxmin qilingan morphology bilan ishlaydigan
pipeline bilan bir xil deb ko'rsatmaslik kerak. Oddiy FORM baseline
gold UPOS/FEATS ni ko'rmaydi. End-to-end tokenization alohida natija
sifatida rejalashtiriladi.

## 2. Qayta o'qitiladigan vositalar

Pinlar nomzod: moslik va tashqi model/embedding litsenziyasi
tekshirilmaguncha tajriba tasdiqlangan degani emas.

| Vosita / pin nomzodi | Training kodi va o'zbek konfiguratsiyasi | Kod litsenziyasi | Qurilma va cheklov |
|---|---|---|---|
| [UDPipe 1, commit `9158bf7bb9270fd8d22cc06da36ee9e98b64922c`](https://github.com/ufal/udpipe/tree/9158bf7bb9270fd8d22cc06da36ee9e98b64922c) | [CoNLL-U bilan training](https://ufal.mff.cuni.cz/udpipe/1/users-manual#model_training) bor; loyiha splitiga tayyor o'zbek config topilmadi | MPL-2.0; tarqatilgan tayyor modellarda CC BY-NC-SA, yangi model va barcha resurs shartlari alohida tekshiriladi | CPU baseline nomzodi; rasmiy binary Windows/Linux uchun. Mazkur qurilmadagi tezlik va RAM o'lchanmagan |
| [UDPipe 2, commit `223da86f482d2242a89998599cfa614e26fb483d`](https://github.com/ufal/udpipe/tree/223da86f482d2242a89998599cfa614e26fb483d) | `udpipe2.py` training kodi va umumiy skriptlar bor; rasmiy UD 2.17 o'zbek modeli bor, bizning split uchun tayyor config topilmadi | MPL-2.0; [tarqatilgan UD 2.17 model](https://ufal.mff.cuni.cz/udpipe/2/models#universal_dependencies_217_models) CC BY-NC-SA | Rasmiy README: training TF 1 va Python 3.7 yoki eski; faqat Linuxda sinovdan o'tgan, maqbul tezlik uchun GPU kerak. Tokenizer uchun UDPipe 1 kerak; bizning Python 3.11+ loyiha muhitiga o'rnatilmaydi. RTX 5070 bilan TF 1/CUDA mosligi topilmadi |
| [Stanza 1.15.1, tag `53d604d067c507837471354bbee16938585c164b`](https://github.com/stanfordnlp/stanza/tree/53d604d067c507837471354bbee16938585c164b) | [UD training skriptlari](https://stanfordnlp.github.io/stanza/retrain_ud.html) bor; `uzudt_nocharlm` tayyor resurs mavjud, bizning split uchun tayyor training config topilmadi | Apache-2.0; word vectors va boshqa model litsenziyasi alohida | Inference CPU yoki CUDA; shu konfiguratsiyada training CPU/GPU resurs talabi topilmadi. Rasmiy tutorial Linuxda tekshirilgan, Windows buyruqlari bevosita kafolatlanmagan |
| [Trankit 1.1.2](https://pypi.org/project/trankit/1.1.2/) | [`TPipeline` posdep training](https://trankit.readthedocs.io/en/latest/training.html) bor; o'zbek trainable tillar ro'yxatida, bizning split uchun tayyor config topilmadi | Apache-2.0; XLM-R va boshqa model litsenziyasi alohida | Training kodi GPU mavjud bo'lsa CUDA, aks holda CPU ishlatadi; VRAM/vaqt talabi topilmadi. 1.1.2 wheel training setup'da seed `1234` ni hardcode qiladi: bir nechta seed uchun xavfsiz konfiguratsiya yoki alohida hujjatlashtirilgan o'zgartirish avval tekshirilishi kerak |

Trankit wheel SHA-256:
`46aa90e5eae04d3c17b5d2ed56dddbbcea2acc65c669403cc3c8fe07701e1137`;
metadata [PyPI JSON](https://pypi.org/pypi/trankit/1.1.2/json).
Stanza wheel SHA-256:
`15e9fc15fb964d2edd1d880eb6923dcd8b25ec5b162863231ade9619a0d7b065`;
metadata [PyPI JSON](https://pypi.org/pypi/stanza/1.15.1/json).

Tayyor parserlar asosiy splitda mustaqil baholangan deb hisoblanmaydi:
training data va model leakage noma'lum bo'lishi mumkin. Tashqi embedding,
tokenizer, POS tagger va boshqa checkpoint uchun manba, versiya, hash,
litsenziya va o'quv ma'lumoti alohida qayd etiladi. Stanza training
pipeline avtomatik oldindan o'qitilgan tagger/vector yuklashi mumkin;
fold uchun ruxsatsiz resurs ishlatilmasligi oldindan tekshiriladi.
UDPipe 2 training'dagi `--test` parametriga yakuniy testni bermaslik kerak.

## 3. Baholash va punctuation

**UAS:** to'g'ri HEAD biriktirilgan so'zlar ulushi; **LAS:** HEAD va
DEPREL ikkalasi to'g'ri so'zlar ulushi, tokenlar mos bo'lganda.
Asosiy o'lchov rasmiy [CoNLL 2018 tavsifi](https://universaldependencies.org/conll18/evaluation.html)
va [UFAL evaluation skripti](https://github.com/ufal/conll2018/blob/f2bc4dd16326d149d68bb53b427d3266fbe6a00a/evaluation_script/conll18_ud_eval.py)
bo'yicha: aligned word'lar, precision/recall/F1 va `-v` bilan aligned
accuracy. Tokenization farqli bo'lsa F1 oddiy token accuracy bilan teng
deb olinmaydi. Root va punctuation tokenlari UAS/LAS hisobiga kiradi.
CoNLL 2018 LAS `DEPREL` subtype'ni hisobga olmaydi, masalan
`compound:lvc` `compound` sifatida baholanadi. Subtype'ni saqlaydigan
qo'shimcha LAS faqat alohida, oldindan belgilangan metrika bo'ladi.

Skript changelog versiyasi **1.2**, repozitoriy commit
`f2bc4dd16326d149d68bb53b427d3266fbe6a00a`, fayl SHA-256
`589506a892ccb4aa8b0164b2dcc6536ecb571441786f0618c0f6328656c1a582`,
litsenziya MPL-2.0. Rasmiy UD saytida taqdim etilgan
[fayl](https://universaldependencies.org/conll18/conll18_ud_eval.py)
hashi `1072e02af00b1a56205b5e8216d51dee9b8944a104d80744afaccc78859fcb16`;
ikkala fayl bayt bo'yicha bir xil emas. Tajribada aynan yuqoridagi
commit/hash qo'llanadi; ularning tengligi taxmin qilinmaydi.

## 4. Tanlash, seed va ishonchlilik

1. Har bir nomzodning hyperparameter qidiruvi faqat seed `42` bilan
   yaratilgan besh fold train/validation'da. Tagger va preprocessing ham
   fold-train'dan o'qitiladi; validation yoki testga moslashtirilmaydi.
2. Model, konfiguratsiya, seedlar, metrikalar va taqqoslashlar test
   ochilishidan oldin muzlatiladi. Bir nechta training seed taklifi:
   `42, 43, 44, 45, 46`; split seed `42` o'zgarmaydi. Har vositada
   seed haqiqatan boshqarilishini tekshirish kerak; Trankit cheklovi yuqorida.
3. Yakuniy model(lar) tanlangan sozlamalar bilan to'liq 483 train gapida
   qayta o'qitiladi. UzUDT 199 va UT 500 alohida testlarda bitta yakuniy
   baholash bosqichi o'tkaziladi; seedlar oldindan belgilangan bo'ladi,
   natijaga qarab qayta tanlanmaydi.
4. Reja: gaplarni birlik qilib juftlangan bootstrap, 10 000 resample,
   bootstrap seed `42`, percentile 95% interval; tizimlar farqi uchun
   bir xil resample ID'lari ishlatiladi. Juftlangan permutation/randomization
   testi ham oldindan belgilangan asosiy model juftligiga qo'llanadi.
   Ko'p taqqoslash bo'lsa family va correction oldindan qayd etiladi.
   Test natijasidan keyin hech biri o'zgartirilmaydi.

Gaplar bir-biridan mustaqil ekanligi isbotlanmagan; qo'shni va yaqin
gaplar confidence intervalni toraytirishi mumkin. Hujjat guruhlari
tasdiqlansa cluster bootstrap varianti alohida ko'rib chiqiladi.
UT sxema farqi sababli UzUDT bilan alohida baholanadi; gold o'zgarmaydi.

## 5. Kuchli kompyuterga ko'chirish

Foydalanuvchi ko'rsatgan maqsadli konfiguratsiya: i9-14900KF, 32 GB RAM,
RTX 5070, taxminan 12 GB VRAM. Bu qurilma, driver, haqiqiy VRAM, OS va
CUDA mosligi bu yerda tekshirilmagan; training vaqti yoki batch hajmi
taxmin qilinmaydi.

- Git commitlar, [V2 manifest](../data/splits/v2/manifest.json), CC BY-SA
  attribution va raw/normalized/split fayl hashlarini tekshirib ko'chirish.
- OS, Python, driver, CUDA, framework, dependency va embedding versiyalarini
  har vosita uchun alohida pinlash; UDPipe 2 eski TF 1 muhitini loyiha
  Python muhitidan ajratish va mosligini avval tekshirish.
- Test fayllarini training/CV konfiguratsiyasidan va avtomatik yuklab
  olinadigan model resurslaridan ajratish; internetga yuborilmasin.
- Har run uchun seed, fold, resurs, configuration, log, checkpoint va
  output hashini saqlash; o'lchangan vaqt, RAM va VRAMni keyin yozish.

Hech bir yangi vosita o'rnatilmagan, model o'qitilmagan va test bahosi
hisoblanmagan.
