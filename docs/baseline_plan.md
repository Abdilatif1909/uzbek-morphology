# Baseline va baholash rejasi

Holat: Tier 1 baseline'lar 2026-11-20 da bajarildi. Tier 2/3 siyosati
muzlatilgan. UDPipe 1 alohida venv'ga o'rnatilib, pipeline sinovi va
5-fold CV bajarildi. Stanza pinned commitda alohida venv'ga o'rnatilgan,
ammo pipeline sinovi va CV hali bajarilmadi. SuPar o'rnatilmagan va
o'qitilmagan.
Ma'lumot: UD r2.19, [V4 manifest](../data/splits/v4/manifest.json);
UzUDT train 483, test 197; UT 500 faqat alohida qo'shimcha test.
`s117`, `s129`, `s130` va `s132` testdan chiqarilgan; `s110` va `s131`
testda qoladi. `s563`/`s566` bir foldda.
Tier 1 qoidalari [muzlatilgan siyosat](tier1_policy.json) va uning
SHA-256 `b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`
bilan belgilangan.
Tier 2/3 siyosati foydalanuvchi tomonidan 2026-11-20 da tasdiqlanib
muzlatildi: [tier23_policy.json](tier23_policy.json), SHA-256
`bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`.
Siyosatga muvofiq alohida venv, pipeline sinovlari va CV bajarilishi
kerak. UDPipe bosqichi tugagan; Stanza va SuPar bosqichlari qolgan.
Yakuniy test alohida yozma tasdiq talab qiladi. Draft'dagi texnik asos va havolalar
[tier23_policy_draft.md](tier23_policy_draft.md) da saqlanadi.

## 0. Harf registri va domen dalillari

[Registr/domen auditi](../results/case_domain_audit.md) UzUDT train/test,
UT test va V3 Wikipedia namunasi bo'yicha faqat tavsifiy hisob beradi.
Asosiy tajribalarda tasdiqlangan kirish zanjiri:
`NFC → R1/R2 apostrof normalizatsiyasi → lower()`. Raw/gold `FORM`
o'zgarmaydi; lower faqat model preprocessingida qo'llanadi.

Dalil: UzUDT train'da bosh harfli FORM 4/4304 (0,09%) va gap boshi
0/483; UTda 775/4981 (15,6%) va 492/500 (98,4%). Shu sabab registr
ablation hozir o'tkazilmaydi: UzUDTda bosh harf bo'yicha o'qitish
ma'lumoti deyarli yo'q. Uning o'rniga kichik harfda o'qitilgan model
UTda asl registrda va lower qilingan kirishda alohida robustlik tekshiruvi
bo'ladi; bu model tanlashga ishlatilmaydi.

UzUDT `# text` oldindan tokenizatsiyalangan: verguldan oldin bo'shliq
49,482402% train va 53,299492% V4 test gaplarda uchraydi. UT va V3
Wikipedia oddiy matn. Asosiy UAS/LAS gold token chegarilarida hisoblanadi.
Xom matn tokenizerining UzUDT va UT gold tokenizatsiyasiga mosligi
kelajakdagi alohida baholash bosqichidir.

## 1. Tier 1 baseline'lar

Quyidagi besh baseline muzlatilgan qoidalar bilan implementatsiya qilinib,
5-fold validation va final testda baholandi:

1. `trivial_left_chain` va `trivial_right_chain`: PUNCT bo'lmagan tokenlar
   zanjiri, fold-train majority DEPREL va siyosatda belgilangan root.
2. `stat_form_only`: faqat normalizatsiyalangan kichik harfli FORM.
3. `stat_gold_upos`: FORM va gold UPOS.
4. `stat_gold_upos_feats`: FORM, gold UPOS va gold FEATS.

Statistik baseline chastotalari faqat tegishli fold-train'dan tuziladi;
final test prediction'lari uchun to'liq UzUDT train ishlatiladi. Gold
UPOS/FEATS variantlari oracle-input nazorat sharoitlari bo'lib, predicted
morphology deb talqin qilinmaydi. Hyperparameter qidiruvi yoki testga
asoslangan model tanlovi qilinmagan. Batafsil qoidalar
[tier1_policy.json](tier1_policy.json) da.

Barcha sharoitlarda gold token chegaralari bir xil. End-to-end
tokenization va predicted morphology pipeline'i alohida, hozircha
rejalashtirilgan tajriba.

## 2. Qayta o'qitiladigan vositalar

Tier 2/3 vositalari, pinlar, gridlar va test gate'i muzlatilgan
[mashina-o'qiydigan siyosat](tier23_policy.json) bilan boshqariladi.
UDPipe 1 pipeline sinovi va CV yakunlangan; Stanza pipeline sinovi/CV
hamda SuPar bosqichi qolgan. Quyidagi tarixiy jadvalda chiqarilgan
vositalar ham sabablari bilan saqlanadi, lekin muzlatilgan tajriba
matritsasiga kirmaydi.

| Vosita / pin nomzodi | Training kodi va o'zbek konfiguratsiyasi | Kod litsenziyasi | Qurilma va cheklov |
|---|---|---|---|
| [UDPipe 1, commit `9158bf7bb9270fd8d22cc06da36ee9e98b64922c`](https://github.com/ufal/udpipe/tree/9158bf7bb9270fd8d22cc06da36ee9e98b64922c) | [CoNLL-U bilan training](https://ufal.mff.cuni.cz/udpipe/1/users-manual#model_training) bor; loyiha splitiga tayyor o'zbek config topilmadi | MPL-2.0; tarqatilgan tayyor modellarda CC BY-NC-SA, yangi model va barcha resurs shartlari alohida tekshiriladi | CPU baseline nomzodi; rasmiy binary Windows/Linux uchun. Mazkur qurilmadagi tezlik va RAM o'lchanmagan |
| [UDPipe 2, commit `223da86f482d2242a89998599cfa614e26fb483d`](https://github.com/ufal/udpipe/tree/223da86f482d2242a89998599cfa614e26fb483d) | `udpipe2.py` training kodi va umumiy skriptlar bor; rasmiy UD 2.17 o'zbek modeli bor, bizning split uchun tayyor config topilmadi | MPL-2.0; [tarqatilgan UD 2.17 model](https://ufal.mff.cuni.cz/udpipe/2/models#universal_dependencies_217_models) CC BY-NC-SA | Rasmiy README: training TF 1 va Python 3.7 yoki eski; faqat Linuxda sinovdan o'tgan, maqbul tezlik uchun GPU kerak. Tokenizer uchun UDPipe 1 kerak; bizning Python 3.11+ loyiha muhitiga o'rnatilmaydi. RTX 5070 bilan TF 1/CUDA mosligi topilmadi |
| [Stanza 1.15.1, tag `53d604d067c507837471354bbee16938585c164b`](https://github.com/stanfordnlp/stanza/tree/53d604d067c507837471354bbee16938585c164b) | [UD training skriptlari](https://stanfordnlp.github.io/stanza/retrain_ud.html) bor; `uzudt_nocharlm` tayyor resurs mavjud, bizning split uchun tayyor training config topilmadi | Apache-2.0; word vectors va boshqa model litsenziyasi alohida | Inference CPU yoki CUDA; shu konfiguratsiyada training CPU/GPU resurs talabi topilmadi. Rasmiy tutorial Linuxda tekshirilgan, Windows buyruqlari bevosita kafolatlanmagan |
| [Trankit 1.1.2](https://pypi.org/project/trankit/1.1.2/) | [`TPipeline` posdep training](https://trankit.readthedocs.io/en/latest/training.html) bor; o'zbek trainable tillar ro'yxatida, bizning split uchun tayyor config topilmadi | Apache-2.0; XLM-R va boshqa model litsenziyasi alohida | Training kodi GPU mavjud bo'lsa CUDA, aks holda CPU ishlatadi; VRAM/vaqt talabi topilmadi. 1.1.2 wheel training setup'da seed `1234` ni hardcode qiladi: bir nechta seed uchun xavfsiz konfiguratsiya yoki alohida hujjatlashtirilgan o'zgartirish avval tekshirilishi kerak |
| [MaChAmp, commit `33f9b970388199f02438acb583082f477201e7ea`](https://github.com/machamp-nlp/machamp/tree/33f9b970388199f02438acb583082f477201e7ea) | `train.py` va `predict.py` bor; UD CoNLL-U ustunli train/dev va shunday formatdagi prediction; loyiha uchun o'zbek config topilmadi | [LICENSE](https://github.com/machamp-nlp/machamp/blob/33f9b970388199f02438acb583082f477201e7ea/LICENSE) Apache-2.0, ammo README badge MIT deydi: nomuvofiqlik aniqlashtirilishi kerak | `--seed` bor; `--device -1` CPU. README split/inserted word formatini qo'llamaslikdan ogohlantiradi; raw faylni tozalovchi skript bilan o'zgartirmaslik kerak. MWT/empty node va output round-trip mosligi tekshirilmagan |
| [SuPar, commit `bebdd350e034c517cd5b71185e056503290164fa`](https://github.com/yzhangcs/parser/tree/bebdd350e034c517cd5b71185e056503290164fa) | Biaffine dependency [training va prediction](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/cmds/dep/biaffine.py) bor; CoNLL-U/CoNLL-X uslubidagi kirish va chiqish; o'zbek uchun loyiha config topilmadi | MIT; embedding va tayyor model litsenziyalari alohida | `--seed` bor. `--test` berilsa har epochda baholanadi; haqiqiy final testni trainingga umuman bermaslik, default test yo'lini ham o'chirish zarur. Punctuation default o'lchovi CoNLL 2018 bilan bir xil deb olinmaydi; rasmiy evaluator ishlatiladi |
| [MaltParser 1.9.2](https://www.maltparser.org/download.html) | Java source va `learn`/`parse` mavjud; rasmiy misol CoNLL-X, CoNLL-U uchun format adapter va round-trip tekshiruvi kerak; o'zbek config topilmadi | [BSD 3-bandli shartlar](https://www.maltparser.org/license.html); dependency shartlari alohida | JRE 7 yoki yangi; source build uchun JDK 6+ va Ant 1.7+. Java PATH'da topilmagan. Seed nazorati learnerga bog'liq, ushbu kombinatsiya uchun topilmadi |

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
SuPar [source](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/parser.py)
`test` mavjud bo'lsa har epochda ham baholaydi.
Stanza dependency parser [`--seed`](https://github.com/stanfordnlp/stanza/blob/53d604d067c507837471354bbee16938585c164b/stanza/models/parser.py),
MaChAmp [`--seed`](https://github.com/machamp-nlp/machamp/blob/33f9b970388199f02438acb583082f477201e7ea/train.py),
SuPar [`--seed`](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/cmds/run.py)
qabul qiladi; bir xil seed barcha GPU operatsiyalarida deterministik
natija berishi bu yerda tekshirilmagan.

### Blackwell va CPU bo'yicha dalillar

- [NVIDIA jadvali](https://developer.nvidia.com/cuda/gpus): GeForce RTX
  5070 compute capability `12.0` (`sm_120`); ushbu muhitda GPU mavjudligi
  va qurilma bilan CUDA ishlashi tekshirilgan.
- PyTorch rasmiy [o'rnatish sahifasida](https://pytorch.org/get-started/locally/)
  2026-11-20 kuni Windows, pip, Python 3.12 va CUDA 13.4 tanlovi
  tekshirildi. `torch==2.15.0+cu134` va `torchvision==0.29.2+cu134`
  loyiha venv'iga pinlangan; `sm_120` diagnostikasi muvaffaqiyatli.
- UDPipe 2 training [README](https://github.com/ufal/udpipe/blob/223da86f482d2242a89998599cfa614e26fb483d/README.md)
  TF 1 va Python 3.7 yoki eski talab qiladi. TensorFlow rasmiy
  [Linux build jadvali](https://www.tensorflow.org/install/source#gpu)
  TF GPU 1.15.0 uchun CUDA 10.0 va cuDNN 7.4 ko'rsatadi; UDPipe 2
  [requirements](https://github.com/ufal/udpipe/blob/223da86f482d2242a89998599cfa614e26fb483d/requirements.txt)
  esa `tensorflow_gpu~=1.15.4` deydi. Aniq TF 1.15.4 + RTX 5070
  kombinatsiyasi uchun rasmiy qo'llab-quvvatlash **topilmadi**.
- [NVIDIA Blackwell qo'llanmasi](https://docs.nvidia.com/cuda/archive/12.8.1/blackwell-compatibility-guide/index.html)
  eski CUDA binarlari ham kernel'larda mos PTX bo'lsa ishlashi mumkinligini
  aytadi. TF 1 wheel va uning barcha kutubxonalarida bu shart bajarilishi
  tekshirilmagan: eski CUDA bo'lgani uchungina ishlamaydi deb ham,
  ishlaydi deb ham xulosa qilinmaydi.
- CPU-only UDPipe 2 alohida eski Python/TF muhitida tekshiriladigan
  variant; rasmiy README maqbul tezlik uchun GPU kerakligini aytadi.
  CPU bilan pipeline va embedding ishlashi ham, vaqt sarfi ham
  tekshirilmagan; sekinlik muhim xavf. Hech qanday muhit o'rnatilmadi.

### Tasdiqlangan pog'onalar va chiqarilgan vositalar

| Tier | Tanlov | Asosiy xavf |
|---|---|---|
| 1: oddiy statistika | Trivial left/right chain va FORM, gold UPOS, gold UPOS+FEATS statistik baseline'lari | Bajarildi; gold morphology sharoitlari oracle-input nazorati |
| 2: klassik | UDPipe 1 | Kichik train; mustaqil training seed boshqaruvi topilmadi |
| 3: neyron | Stanza, SuPar | GPU/dependency va embedding provenance; seed, testga kirish va format xavflari |

MaltParser qo'shimcha nomzod: Java va litsenziya/dependency shartlari
tekshirilgandan keyingina alohida qaror bilan kiritiladi; hozir asosiy
matritsada emas. Hozircha chiqarilgan: UDPipe 2 — TF1/RTX 5070 mosligi
tasdiqlanmagan; Trankit — foydalanuvchi tanlovi, 1.1.2 da seed
hardcode xavfi ham bor; MaChAmp — README badge va LICENSE o'rtasidagi
litsenziya nomuvofiqligi. Bu sifati haqida eksperiment xulosasi emas.

### Testni trainingdan ajratish

* Tier 1: frequency va barcha tanlovlar faqat fold-train'dan; validation
  faqat o'sha fold-valid. Test faqat barcha sozlamalar muzlatilgandan keyin.
* UDPipe 1: [`--heldout`](https://ufal.mff.cuni.cz/udpipe/1/users-manual#model_training)
  faqat fold-valid bo'lishi mumkin; rasmiy qo'llanmaga ko'ra u early
  stopping uchun ishlatiladi. Final test `--heldout` yoki train input
  sifatida berilmaydi.
* Stanza: parserning [`--eval_file`](https://github.com/stanfordnlp/stanza/blob/53d604d067c507837471354bbee16938585c164b/stanza/models/parser.py)
  faqat fold-valid; training wrapper avtomatik yo'llari va yuklanadigan
  resurslar tekshiriladi. Yakuniy test training jarayoniga berilmaydi.
* SuPar: [CLI kodi](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/cmds/dep/biaffine.py)
  `--test` ga standart test yo'lini beradi. Uni shunchaki tashlab ketish
  yetarli emas. Shu pin uchun trainingda `--test=` bo'sh qiymati yoki
  Python API'da `parser.train(..., test="", ...)` ishlatish rejalashtiriladi.
  [Config.update](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/config.py)
  qiymatni saqlaydi; [parser kodi](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/parser.py)
  `if not args.test` bo'lsa test datasetini yuklamaydi va test bahosini
  hisoblamaydi. CLI argumenti va yakuniy config bo'shligi ishga tushirishdan
  avval tekshiriladi. Bu koddan chiqarilgan usul; amalda sinovdan o'tmagan.
  SuPar standart validation'da punctuation'ni chiqaradi; [CLI va parser
  kodi](https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/models/dep/biaffine/parser.py)
  asosida `--punct` bilan kiritish rejalashtiriladi. Yakuniy hisob baribir
  rasmiy CoNLL skripti bilan, har vositada bir xil qoida asosida qilinadi.

Faqat fold-valid model tanlash va early stopping uchun ishlatiladi. Tier 1
baseline'lar fold-train'dan o'rganilgan holatda CV'da, so'ng to'liq 483-gap
train statistikasi bilan final testda baholandi. Keyingi parserlar uchun
yakuniy 483-gap refit'da training muddati oldindan belgilanadi; final test
early stopping yoki tanlovga berilmaydi.

### Eksperiment matritsasi

Split `K=5`, `seed=42`. Tier 1 uchun bajarilgan natijalar 6-bo'limda.
Quyidagi jadvalda qolgan parser tajribalari va seed rejalari ko'rsatilgan;
ular bajarilmagan.

| Vosita | Fold | Training seed / boshqaruv | Resurs va vaqt |
|---|---|---|---|
| UDPipe 1 | 1–5 | Besh training seedni mustaqil boshqarish usuli topilmadi. Rasmiy `run` random hyperparameter search'ni ham o'zgartiradi, oddiy seed o'rnida ko'rsatilmaydi | CPU; maqsadli mashina va shu data uchun vaqt/RAM topilmadi |
| Stanza | 1–5 | `--seed` bilan 42–46 nomzod; barcha GPU operatsiyalarining deterministikligi tekshirilmagan | PyTorch/CUDA muhit pinlandi; training vaqti/VRAM topilmadi |
| SuPar | 1–5 | `--seed` bilan 42–46 nomzod; to'liq deterministiklik tekshirilmagan | PyTorch/CUDA muhit pinlandi; training vaqti/VRAM topilmadi |

UDPipe 1 [`run` hujjati](https://ufal.mff.cuni.cz/udpipe/1/users-manual#model_training_random_search)
hyperparameterlarni ham o'zgartirishini bildiradi. Seed imkoniyati
aniqlanmaguncha UDPipe uchun besh mustaqil training seed natijasi
va'da qilinmaydi.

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

Tier 1 siyosati validation'dan oldin muzlatilgan; CV natijasi tuning yoki
testga qarab tanlash uchun ishlatilmagan. Tier 1 deterministik bo'lgani
uchun har foldda bitta run bajarilgan. Ushbu bo'limdagi training va seed
qoidalari keyingi, hali bajarilmagan parser tajribalariga tegishli.

1. Har bir nomzodning hyperparameter qidiruvi faqat seed `42` bilan
   yaratilgan besh fold train/validation'da. Tagger va preprocessing ham
   fold-train'dan o'qitiladi; validation yoki testga moslashtirilmaydi.
2. Model, konfiguratsiya, seedlar, metrikalar va taqqoslashlar test
   ochilishidan oldin muzlatiladi. Bir nechta training seed taklifi:
   `42, 43, 44, 45, 46`; split seed `42` o'zgarmaydi. Har vositada
   seed haqiqatan boshqarilishini tekshirish kerak; UDPipe 1 cheklovi yuqorida.
3. Yakuniy model(lar) tanlangan sozlamalar bilan to'liq 483 train gapida
   qayta o'qitiladi. Yakuniy baholash uchta test to'plamida alohida
   hisoblanadi: UzUDT (hikoya), UT (yangilik + badiiy) va yangi Wikipedia
   gold (ensiklopedik). Seedlar oldindan belgilangan bo'ladi, natijaga
   qarab qayta tanlanmaydi.
4. Muzlatilgan UzUDT testning ikki hisob varianti:
   (a) asosiy: barcha 197 gap, shu jumladan belgilangan `s110` va `s131`;
   (b) sensitivity: faqat shu ikki belgilangan flagli gap chiqarilganda 195
   gap. `s110` → `s438` yaqin juft, `s131` gap darajasida duplicate emas,
   ammo belgilangan qo'lda ko'rib chiqiladigan test flagi sifatida saqlanadi.
   Har ikkala variant aynan bir xil muzlatilgan prediction fayllaridan
   hisoblanadi; ikkinchi variant uchun qayta training bo'lmaydi.
5. Juftlangan bootstrap CI va randomization test Tier 1 saqlangan
   bashoratlardan bajarildi: 3 baseline jufti x 2 metrika x 4 to'plam =
   24 ta taqqoslash. Bootstrap 10 000 resample, seed `42`, percentile 95%
   interval bilan gap darajasida; randomization ikki tomonlama va gap
   darajasida. Holm tuzatishi bitta 24 p-qiymatli oilaga qo'llandi.
   `CV`, UzUDT test (197 gap), flaglarsiz UzUDT test (195 gap) va UT test
   (500 gap) natijalari [post-hoc hisobotda](../results/baselines/tier1_extended_analysis_tier1-v4-b6490ec03be4-seed42-fix1.md).
   Test CoNLL-U fayllari qayta ochilmadi; mavjud final hisobotlaridagi
   sentence score'lardan foydalanildi.

Gaplar bir-biridan mustaqil ekanligi isbotlanmagan; qo'shni va yaqin
gaplar confidence intervalni toraytirishi mumkin. Hujjat guruhlari
tasdiqlansa cluster bootstrap varianti alohida ko'rib chiqiladi.
UT sxema farqi sababli UzUDT bilan alohida baholanadi; gold o'zgarmaydi.

## 5. Muhit va qayta yaratish

Windows venv'da Python 3.12.10, PyTorch `2.15.0+cu134` va torchvision
`0.29.2+cu134` ishlatilgan. GPU tekshiruvida RTX 5070, `sm_120` va CUDA
13.4 qayd etilgan. Tier 1 hisoblari CPU'da bajarilgan; GPU ishlatilmagan.

- Git commitlar, [V4 manifest](../data/splits/v4/manifest.json), CC BY-SA
  attribution va raw/normalized/split fayl hashlarini tekshirib ko'chirish.
- OS, Python, driver, CUDA, framework, dependency va embedding versiyalarini
  har tanlangan parser uchun alohida pinlash va mosligini avval tekshirish.
- Test fayllarini training/CV konfiguratsiyasidan va avtomatik yuklab
  olinadigan model resurslaridan ajratish; internetga yuborilmasin.
- Har run uchun seed, fold, configuration, log va output hashini saqlash.

## 6. Bajarilgan Tier 1 natijalari

Run ID: `tier1-v4-b6490ec03be4-seed42-fix1`. Siyosat SHA-256:
`b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`.
5-fold CV'da 25 baseline-fold run va noto'g'ri daraxtlar soni 0 bo'ldi.
Final test hisobotlarida har bir ko'rinish uchun noto'g'ri daraxtlar soni
0. Primary UAS/LAS rasmiy CoNLL 2018 evaluator'dan, punctuation bilan;
ikkilamchi ko'rsatkich gold `UPOS=PUNCT` tokenlarini chiqaradi.

- CV: [Markdown hisoboti](../results/baselines/tier1_validation_tier1-v4-b6490ec03be4-seed42-fix1.md),
  [JSON hisoboti](../results/baselines/tier1_validation_tier1-v4-b6490ec03be4-seed42-fix1.json).
- Har bir baseline uchun final testning Markdown va JSON hisobotlari
  [results/baselines](../results/baselines/) papkasida, run ID bo'yicha.

| Baseline | CV rasmiy UAS | CV rasmiy LAS | CV PUNCTsiz UAS | CV PUNCTsiz LAS |
|---|---:|---:|---:|---:|
| `trivial_left_chain` | 6.36% | 1.55% | 6.12% | 0.04% |
| `trivial_right_chain` | 50.23% | 15.77% | 52.28% | 8.75% |
| `stat_form_only` | 50.26% | 27.23% | 52.31% | 23.23% |
| `stat_gold_upos` | 50.20% | 27.60% | 52.32% | 23.77% |
| `stat_gold_upos_feats` | 49.53% | 32.55% | 51.48% | 30.03% |

| Baseline | Test ko'rinishi | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS |
|---|---|---:|---:|---:|---:|
| `trivial_left_chain` | UzUDT, barcha 197 | 6.68% | 1.33% | 6.77% | 0.06% |
| `trivial_left_chain` | UzUDT, flaglarsiz 195 | 6.71% | 1.33% | 6.81% | 0.06% |
| `trivial_left_chain` | UT, 500 | 10.52% | 0.78% | 11.46% | 0.06% |
| `trivial_right_chain` | UzUDT, barcha 197 | 50.99% | 16.43% | 52.61% | 9.26% |
| `trivial_right_chain` | UzUDT, flaglarsiz 195 | 50.86% | 16.33% | 52.51% | 9.20% |
| `trivial_right_chain` | UT, 500 | 43.79% | 11.94% | 43.77% | 6.51% |
| `stat_form_only` | UzUDT, barcha 197 | 51.56% | 26.61% | 53.33% | 22.03% |
| `stat_form_only` | UzUDT, flaglarsiz 195 | 51.43% | 26.57% | 53.23% | 22.04% |
| `stat_form_only` | UT, 500 | 43.81% | 17.67% | 43.79% | 13.21% |
| `stat_gold_upos` | UzUDT, barcha 197 | 49.72% | 28.60% | 51.01% | 24.52% |
| `stat_gold_upos` | UzUDT, flaglarsiz 195 | 49.62% | 28.57% | 50.96% | 24.55% |
| `stat_gold_upos` | UT, 500 | 42.75% | 23.05% | 42.98% | 19.94% |
| `stat_gold_upos_feats` | UzUDT, barcha 197 | 49.05% | 34.04% | 50.12% | 31.29% |
| `stat_gold_upos_feats` | UzUDT, flaglarsiz 195 | 48.90% | 34.00% | 50.00% | 31.30% |
| `stat_gold_upos_feats` | UT, 500 | 42.24% | 23.17% | 42.39% | 20.08% |

Gold UPOS/FEATS sharoitlari oracle-input nazoratidir; predicted morphology
natijasi emas. Testdan model tanlash yoki tuning qilinmadi.

Juftlangan bootstrap/randomization natijalari, RQ2 bo'yicha CV DEPREL LAS
va CV FEATS ablation [post-hoc JSON/Markdown hisobotida](../results/baselines/tier1_extended_analysis_tier1-v4-b6490ec03be4-seed42-fix1.md)
saqlangan. RQ2 CV prediction'lari deterministik qayta hosil qilindi va
har bir gapning UAS/LAS/token sanog'i saqlangan CV hisoboti bilan
taqqoslandi; nomuvofiqlik bo'lsa analiz to'xtaydigan tekshiruv qo'llandi.
UT/UzUDT FEATS farqining faqat tavsifiy sanog'i
[alohida hisobotda](../results/baselines/ut_feats_diagnostic_v4.md);
UT gold to'plamiga ataylab kirildi, lekin model baholash yoki tuning
qilinmadi.

Qo'shimcha CV-only tadqiqiy tahlil oldindan muzlatilmagan, baseline
hisoblanmaydi. To'liq FEATS sharoitida UAS/LAS 49.50%/32.51%; gold
UPOS + Case sharoitida 49.83%/31.42%; gold UPOS + Case + VerbForm
sharoitida 49.71%/32.47% bo'ldi. Muzlatilgan Tier 1 policy
`docs/tier1_policy.json` o'zgarmagan.
[Tafsilotlar](../results/baselines/tier1_cv_followup_v1.md).

UT base-DEPREL tavsifiy sanog'ida UzUDT train bilan 28 ta yorliq umumiy,
4 tasi faqat UzUDT train'da, 1 tasi faqat UT'da uchradi. UT tokenlarining
1/5930 (0.0169%) train'da ko'rilmagan base-DEPREL yorlig'iga ega; UT faqat
sanash uchun o'qildi, baholash yoki tuning qilmadi.
[Tafsilotlar](../results/baselines/ut_deprel_diagnostic_v4.md).

Final baholashning birinchi urinishida sensitivity gold fayl nomi to'qnashib,
to'liq hisobot yaratilmagan; o'sha urinishdagi natijalar ko'rilmadi. Foydalanuvchi
tasdiqlagach yangi run ID bilan to'liq baholash bajarildi. Yakuniy JSON
summary xatosi faqat konsol chiqishida edi; beshta final hisoboti yozildi.
Keyingi CLI tuzatishidan so'ng test ma'lumotlari qayta ochilmadi. Har bir
hisobotda tajriba vaqtida ishlatilgan kod hashlar qayd etilgan.
