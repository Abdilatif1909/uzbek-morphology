# Tier 2/3 siyosat loyihasi

Holat: **loyiha, muzlatilmagan; foydalanuvchi tasdig'ini kutadi.**
2026-11-20 kuni rasmiy hujjatlar tekshirildi. Ushbu ishda parser
o'rnatilmadi va o'qitilmadi. Quyidagi search diapazonlari natija emas,
faqat keyingi bosqich uchun oldindan taklifdir.

## 1. Ma'lumot va input sharoitlari

- Faqat muzlatilgan V4 ma'lumotlari ishlatiladi. Har fold'da model,
  morphology tagger va boshqa o'rganiladigan preprocessing faqat
  fold-train'dan o'rganadi; tanlash faqat shu fold-valid'da.
- Gold `FORM` va chiqishdagi original `FORM` o'zgarmaydi. Model input
  `NFC -> R1/R2 apostrophe normalization -> lower()` siyosatini qo'llaydi.
  Derived input alohida yaratiladi; raw gold fayl tahrir qilinmaydi.
- Parser kirish sharoitlari alohida nomlanadi: `form_only`,
  `gold_upos`, `gold_upos_feats`, va model fold-train'da o'rgatgan
  taggerdan olingan `predicted_morphology`. Gold UPOS/FEATS bilan
  baholangan natija oracle-input nazorati bo'ladi, predicted morphology
  deb talqin qilinmaydi. Parser chiqishi `silver`, V4 gold esa `gold`.
- Har vositada qaysi sharoit haqiqatan qo'llab-quvvatlanishi adapter
  va CoNLL-U round-trip testi bilan tasdiqlanmaguncha natija
  taqqoslanmaydi. Xususan, SuPar `tag` xususiyati UPOS/XPOS va FEATS
  bilan qanday ishlashi tasdiqlanmagan.

## 2. Vositalar va versiyalar

| Pog'ona | Nomzod va pin | Taklif etilgan foydalanish | Hali tasdiqlanmagan |
|---|---|---|---|
| Tier 2 | UDPipe 1 Python binding `ufal.udpipe==1.4.0.1` | `Trainer.train` orqali `morphodita_parsito`; fold-train va fold-valid `Sentence` obyektlari bilan. Gold tokenizatsiya saqlanadi. | API binding'da training seed argumenti ko'rsatilmagan. Windows/Python 3.12 wheel va amaliy trening mosligi ushbu loyiha venv'ida tekshirilmagan. |
| Tier 3 | Stanza `1.15.1`, source commit `53d604d067c507837471354bbee16938585c164b` | `stanza.models.parser` low-level training entry point; fold-train va faqat fold-valid `--eval_file`. | Windows/CUDA training, data adapter va tagger pipeline'i hali tekshirilmagan. |
| Tier 3 | SuPar `1.1.4`, source commit `bebdd350e034c517cd5b71185e056503290164fa` | `dep-biaffine train`; local, commit/hash bilan mahkamlangan config. | Local config, embeddingni tarmoqsiz ishlatish va CoNLL-U format mosligi tekshirilmagan. |

### UDPipe 1

Rasmiy API hujjatida `Trainer::train` model o'rgatishi, qo'llab-quvvatlangan
usul `morphodita_parsito` ekani, fold-valid `heldout` sifatida berilishi
va model baytlari qaytishi ko'rsatilgan. Rasmiy API Python binding'ni
C++ binding API ning Python ko'rinishidagi varianti deb ta'riflaydi;
PyPI binding hujjatida ham `Trainer.train` bor. Demak pip paketi orqali
training qilish imkoniyati **hujjat bilan tasdiqlangan**, lekin bu
loyiha muhitida amalda sinovdan o'tmagan.

Rasmiy qo'llanmada parser uchun `structured_interval` `{0, 8, 10}`,
`learning_rate` `(0.005, 0.04)` log-uniform va `l2` `(0.2, 0.6)`
uniform random-search oralig'i ko'rsatilgan. Draft grid sifatida
`structured_interval={0,8,10}`, `learning_rate={0.01,0.03}` va
`l2={0.25,0.55}` taklif qilinadi. Boshqa sozlamalar qo'llanmadagi
qiymatlarda qotiriladi: `iterations=10`, `hidden_layer=200`,
`batch_size=10`, `learning_rate_final=0.001`; `early_stopping=1`
faqat fold-valid `heldout` berilganda ishlaydi. Bu qiymatlar loyiha
uchun taklif qilingan search, o'lchangan natija emas.

`ufal.udpipe` hujjatlangan `Trainer.train` imzosida seed yo'q; rasmiy
training CLI hujjatida ham seed parametri ko'rsatilmagan. Shuning uchun
UDPipe natijalariga `42..46` seed qo'llangan deb yozish mumkin emas.
Taklif: rasmiy manbada qayta o'qitishni boshqaradigan seed yo'li
tasdiqlanmaguncha UDPipe'ni seedlararo solishtirishga kiritmaslik yoki
foydalanuvchi tasdig'i bilan alohida reproducibility cheklovi sifatida
qayd etish. Har bir run hyperparameter nuqtasini aniq saqlashi kerak;
rasmiy random search'ni yashirincha ishlatmaslik lozim.

### Stanza

`run_depparse.py` wrapper'i `Mode.TRAIN` vaqtida parserni o'qitadi, so'ng
dev va test to'plamlarini alohida baholaydi. Bu **har epochdagi test
bahosi emas**, training tugagandan keyingi baho; baribir final testni
tasodifan ochmaslik uchun wrapper ishlatilmaydi. Pinned
`stanza.models.parser.main` ga faqat `--train_file` va fold-valid
`--eval_file` beriladi. Low-level training kodi `eval_file` ni
training davomida baholaydi; test yo'li berilmaydi. Dev bo'yicha
interval baholash va early stopping saqlanadi.

Taklif etiladigan search: `hidden_dim={200,400}`, `dropout={0.33,0.5}`,
`max_steps_before_stop={1000,2000}`. `eval_interval=100`,
`max_steps=50000`, `batch_size=5000`, boshqa optimizer qiymatlari source
defaultlari bilan qotiriladi. `--no_pretrain`, `--no_bert_model` qo'llanib,
fold-train'dan tashqari word-vector, BERT yoki CharLM yuklab olinmaydi.
Training seedlar `42, 43, 44, 45, 46`.

Stanza parserdagi gold tag embeddinglari ishlatilsa bu `gold_upos` yoki
`gold_upos_feats` oracle sharoitidir. `predicted_morphology` uchun POS
tagger har fold'da faqat fold-train'dan o'qitilib, fold-train va
fold-valid'ga qo'llanadi; shu parser inputlari `silver` deb belgilanadi.
Bunda fold-valid gold taglari tagger/parser training inputiga
aralashtirilmaydi.

### SuPar

Pinned `Parser.train` `train`, `dev`, `test`, `epochs`, `patience` va
`batch_size` qabul qiladi. `test=""` bo'lsa parser source `test`
datasetini yaratmaydi, epoch davomida testni hisoblamaydi va yakuniy
test score'ini ham chiqarmaydi. CLI'da `--test ""` ishlatilishi
rejalashtiriladi; start oldidan yakuniy config'dagi qiymat bo'sh
ekanini tekshirish shart. `dev` faqat V4 fold-valid bo'ladi.

Candidate search: `epochs={50,100}`, `patience={5,10}`,
`batch_size={1000,2000}`; `encoder=lstm`, `workers=0`,
`update_steps=1`, `amp=False` qotiriladi. Har training uchun
`--seed` qiymatlari `42, 43, 44, 45, 46`. FORM-only asosiy run'da
char feature ishlatish taklif qilinadi. `tag` feature ishlatilsa input
gold tag bo'lishi mumkinligi sababli alohida oracle sharoiti sifatida
hisobot qilinadi; FEATS qamrovi tekshirilmaguncha `gold_upos_feats`
deyilmaydi.

Pinned CLI'da `--embed` default qiymati tashqi `glove-6b-100` resursiga
taalluqli. Tarmoqdan implicit download qilmaslik uchun final buyruqda
bu default qoldirilmaydi. Local embedding hosil qilish usuli, hash va
pretrained resurslarsiz ishlash imkoniyati avval tekshiriladi; buning
imkoni bo'lmasa SuPar o'rnatish yoki ishga tushirishdan oldin to'xtaladi.

## 3. Validation va model tanlash

- Split seed `42`, besh V4 fold o'zgarmaydi. Har bir fold'da faqat
  `foldN_train.conllu` o'qitish, `foldN_valid.conllu` esa erta to'xtatish
  va search uchun ishlatiladi. UT test va UzUDT final test CV jarayonida
  ochilmaydi.
- Stanza va SuPar'da har parametr nuqtasi uchun har bir fold va har bir
  seed `42..46` alohida ishlaydi. Har seed uchun besh fold validation
  prediction'lari token soni bilan pooled qilinadi; parametr nuqtasining
  tanlash balli besh seed bo'yicha pooled LAS o'rtachasi bo'ladi.
  Tenglikda avval kamroq murakkab konfiguratsiya, keyin parametrlarning
  leksikografik tartibi tanlanadi.
- UDPipe seed boshqaruvi tasdiqlanmaguncha yuqoridagi seed-mean qoidasiga
  kiritilmaydi. Grid nuqtalari alohida saqlanadi; random-search
  natijalarini qayta yaratildi deb talqin qilinmaydi.
- Asosiy LAS rasmiy CoNLL 2018 evaluator bilan, punctuation kiritib
  hisoblanadi. PUNCTsiz LAS/UAS alohida ikkilamchi ko'rsatkich bo'ladi.
  Hyperparameter tanlash faqat CV'da; test emas.
- `predicted_morphology` pipeline bo'lsa, tagger ham shu fold-train'da
  o'qitiladi. Gold morphology bilan parser natijalari oracle deb
  belgilanadi va predicted sharoit bilan qo'shib yuborilmaydi.

## 4. Yakuniy test protokoli

Testga kirish faqat barcha vosita, versiya, input sharoiti, grid,
seedlar, tanlash qoidasi, code/config hash va run ID qotirilgach bo'ladi.
Tanlangan sozlama bilan to'liq UzUDT train'da final model bir marta
fit qilinadi. Final predictor(lar) oldindan belgilangan holda UzUDT
197, UT 500 gapga har biri bir marta prediction chiqaradi. Rasmiy
evaluation shu prediction'lardan bir marta bajariladi; UzUDT 195-gaplik
sensitivity ko'rinishi 197 prediction ichidan `s110` va `s131`ni
chiqarib hisoblanadi, qayta training/prediction qilinmaydi. Test natijasi
hech qanday qayta tanlash yoki tuzatishga olib kelmaydi.

## 5. Rasmiy manbalar

Quyidagi sahifalar 2026-11-20 kuni tekshirildi:

- UDPipe 1 PyPI binding, versiya va `Trainer.train`:
  https://pypi.org/project/ufal.udpipe/
- UDPipe 1 rasmiy API, `Trainer::train` va Python binding tavsifi:
  https://ufal.mff.cuni.cz/udpipe/1/api-reference
- UDPipe 1 training parametrlari va random-search oralig'i:
  https://ufal.mff.cuni.cz/udpipe/1/users-manual#model_training
- Stanza UD retraining protokoli:
  https://stanfordnlp.github.io/stanza/retrain_ud.html
- Stanza pinned training wrapper:
  https://github.com/stanfordnlp/stanza/blob/53d604d067c507837471354bbee16938585c164b/stanza/utils/training/run_depparse.py
- Stanza pinned parser argument va low-level train:
  https://github.com/stanfordnlp/stanza/blob/53d604d067c507837471354bbee16938585c164b/stanza/models/parser.py
- Stanza PyPI 1.15.1:
  https://pypi.org/project/stanza/1.15.1/
- SuPar pinned training CLI:
  https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/cmds/dep/biaffine.py
- SuPar pinned `--test` gate va `Parser.train`:
  https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/parser.py
- SuPar pinned version, seed va argument parse:
  https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/setup.py
  va
  https://github.com/yzhangcs/parser/blob/bebdd350e034c517cd5b71185e056503290164fa/supar/cmds/run.py

Ochiq qarorlar: UDPipe seed nazorati; SuPar local config va embedding
offline ishlashi; Stanza/SuPar uchun bir xil predicted morphology
sharoitining ta'rifi; barcha vositalar uchun Windows/CUDA va format
mosligi. Foydalanuvchi tasdig'isiz paket o'rnatish, model o'qitish yoki
pilot annotation qilinmaydi.
