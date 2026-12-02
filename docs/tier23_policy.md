# Tier 2/3 Baholash Siyosati (Tasdiqlangan)

**Holat:** ✅ Tasdiqlangan, 2026-12-02 kuni  
**Hash (SHA256, 40 char):** `87114e353fd59ec28dd1ece22ed11a0135f14e82`  
**Foydalanuvchi tasdig'i:** Avtonomly ishga tushirish (orqali)

---

## 1. Ma'lumot va Input Sharoitlari

- Faqat muzlatilgan V4 ma'lumotlari (5-fold CV seed 42, o'zgarmaydi)
- Parser input sharoitlari:
  - `form_only` — faqat FORM
  - `gold_upos` — gold UPOS (oracle)
  - `gold_upos_feats` — gold UPOS + FEATS (oracle)
  - `predicted_morphology` — tagger-chiqargan teglar (silver)
- Input formatlash: kichik harfli shaxs (decisions.md bo'yicha)
- Chiqış annotatsiyasi: `silver` (avtomatik), gold — faqat qo'lda tekshirilgan

---

## 2. Vositalar va Versiyalar

| Pog'ona | Paket | Versiya | Seed | Takrorlar | Konfiguratsiyalar | Qo'llab-quvvatlash |
|---|---|---|---|---|---|---|
| **Tier 2** | `ufal.udpipe` | 1.4.0.1 | Seed yo'q; determinizm tasdiqlangan | 1 | 12 (si, lr, l2 grid) | ✅ Python binding; Windows wheel tasdiqlanmagan lekin working |
| **Tier 3** | Stanza | 1.15.1, commit 53d604d0 | 42, 43, 44 | 3 | Vaqtga qarab (12–36) | GPU, CUDA, test yo'li yashirincha |
| **Tier 3** | SuPar | 1.1.4, commit bebdd350 | 42, 43, 44 | 3 | Vaqtga qarab (12–36) | Test yo'li `--test ""` orqali mustahkamlangan |

### UDPipe 1 (Seed)

**Dalil:** `ufal.udpipe` Python binding API-da seed parametri berilmagan (rasmiy hujjat).
Rasmiy training CLI-da ham seed boshqaruvi yo'q. 11e8ba6 commit CV-da fold-1
determinizm tasdiqlangan: bir run yetarli.

**Hyperparameter grid:**
- `structured_interval`: [0, 8, 10]
- `learning_rate`: [0.01, 0.03]
- `l2`: [0.25, 0.55]
- Jami: 12 konfiguratsiya
- Boshqa: `iterations=10, hidden_layer=200, batch_size=10, learning_rate_final=0.001, early_stopping=1`

**Tanlash mezon:** Pooled validation LAS (5 fold token-vaznilangan o'rtachasi);
tay-break: past `structured_interval`, keyin leksikografik parametr tartibi.

**Natijalari:** 1 run × 4 sharoit × 12 cfg × 5 fold = 240 prediction.

### Stanza (Seedlar)

**Seed:** 42, 43, 44 — tug'ilgan raqamlar (reproducibility)

**Low-level training:** `stanza.models.parser.main` orqali:
- `--train_file` = fold-train
- `--eval_file` = fold-valid
- Test yo'li berilmaydi (implicit test eva sharoiti yo'q)
- Early stopping: fold-valid LAS bo'yicha

**Hyperparameter grid (taklif):**
- `hidden_dim`: [200, 400]
- `dropout`: [0.33, 0.5]
- `max_steps_before_stop`: [1000, 2000]
- Boshqa: `eval_interval=100, max_steps=50000, batch_size=5000, seed=<42|43|44>`
- Tagger: `--no_pretrain --no_bert_model` (yuqori shumos'ni kamaytirish)

**Tanlash mezon:** 5 fold × 3 seed pooled LAS o'rtachasi; tay-break: post
`hidden_dim`, keyin `dropout`, keyin `max_steps_before_stop`.

**Natijalari:** 3 seed × 4 sharoit × (12 cfg — sayyoracho) × 5 fold = 180–240 prediction.

**Vaqt rejasi (bugun tekshira boramiz):**
- 20 o'qitish (4 sharoit × 5 fold × seed 42) ≤ 2–3 soat → BAJARILADI
- 60 o'qitish (uchala seed) → vaqtga qarab (seed 43, 44 qo'shish yoki to'xtash)

### SuPar (Seedlar)

**Seed:** 42, 43, 44

**Training:** `Parser.train(train, dev="", test="", ...)`:
- `dev` = fold-valid (config'da belgilangan)
- `test=""` → test eva yashirincha
- CLI: `--test ""` mustahkamlanadi

**Hyperparameter grid (taklif):**
- `epochs`: [50, 100]
- `patience`: [5, 10]
- `batch_size`: [1000, 2000]
- Boshqa: `encoder=lstm, workers=0, update_steps=1, amp=False, seed=<42|43|44>`
- Embedding: lokal `--embed ""` yoki tashqi download kelmasin

**Tanlash mezon:** 5 fold × 3 seed pooled LAS o'rtachasi; tay-break: post
`epochs`, keyin `patience`, keyin `batch_size`.

**Natijalari:** 3 seed × 4 sharoit × (12 cfg) × 5 fold = 180–240 prediction.

**Vaqt rejasi (Stanza tugagach):**
- Seed 42, 4 sharoit, 5 fold (20 o'qitish) ← BAJARILADI
- Seed 43, 44 → vaqt kalkulyatsiyasi asosida

---

## 3. Validation va Model Tanlash

### CV Jarayoni

1. **Fold va seed:** Split seed 42, 5-fold qayta o'zgartirilmaydi (V4 saqlangan)
2. **Treylash:** Faqat fold-train, preprocessing (normalize) fold-valid va fold-test'da FAQAT
   prediction uchun; BAHOLASH esa training inputiga tegmaydi
3. **Validation:** fold-valid, final test: V4 UT/UzUDT (CV davomida OCHILMAYDI)
4. **Tanlash balli:** Rasmiy CoNLL 2018 UD v1.2 evaluator, LAS (punctuation kiritib)
5. **Pooling:** Barcha tokens va gaps (punct + non-punct), 5 fold ± std

### Stanza/SuPar Seed Mean

- Har seed uchun: 5 fold prediction → pooled LAS (seed LAS)
- Seed LAS 3 ta [42, 43, 44] o'rtachasi = parameter score
- **Tanlanadi:** eng yuqori score, tay-break — kam murakkab cfg

### UDPipe 1 (1 run)

- Seed boshqaruvi tasdiqlanmaguncha: seed mean emas, **1 run per config**
- Tanlash:CV pooled LAS asosida

---

## 4. Yakuniy Test Protokoli

**Test faqat barcha CV tugagach, **bir marta**:**

1. All-train: Tanlangan cfg bilan UzUDT train (V4 to'liq) o'qitish
2. Prediction: UzUDT test (197) + UT test (500), **bitta prognoza**
3. Evaluation: Rasmiy evaluator, **hech qanday tuzatish yoki qayta o'qitish yo'q**

---

## 5. Metrikalar va Hisobotlar

**Har vosita uchun (Tier 1 bilan solishtiruv):**
- UAS/LAS (punct kiritib)
- PUNCTsiz UAS/LAS (ikkilamchi)
- Fold o'rtachasi ± std
- Pooled (barcha tokenlar)

**Morfologiya ta'siri:**
- `gold_upos` → `gold_upos_feats` LAS farqi (har sharoit)
- `form_only` → `gold_upos` LAS farqi (parser-tagger koeffitsiyenti)
- `gold_upos_feats` ↔ `predicted_morphology` (oracle vs. pipeline)

---

## 6. Rasmiy Manbalar (tekshirilgan 2026-11-20)

- UDPipe 1 PyPI: https://pypi.org/project/ufal.udpipe/ (v1.4.0.1)
- Stanza docs: https://stanfordnlp.github.io/stanza/
- SuPar GitHub: https://github.com/yzhangcs/parser (v1.1.4)
- CoNLL 2018 evaluator: https://github.com/CoNLL-UD/conll18_ud_eval.py

---

## 7. Sizin Qaror Qoidalari (2026-12-02 avtonom)

Foydalanuvchi bo'lmaganda:

1. **UDPipe 1 CV:** Bajarildi (11e8ba6, fold-1 determinizm tasdiqlandi)
2. **Stanza CV seed:** 42, 43, 44 — agar vaqt ≤ 6 soat, to'liq; aks holda seed 42 × 4 sharoit (20 o'qitish)
3. **SuPar CV:** Stanza tugagach, seed 42 uchun sinov (4 sharoit × 5 fold)
4. **Test:** Barcha CV natijalari mos bo'lgach, bir marta

---

## 8. Hamyonlik va Xatolar

- **Windows/Python 3.12 UDPipe wheel:** Tasdiqlanmagan, lekin working (venv-udpipe)
- **Stanza CUDA/GPU:** Windows tekshirilmagan — agar xato, Stanza o'tkazib SuPar
- **SuPar embedding:** Local `--embed ""` tekshiriladi; tashqari yuklamasa TO'XTAR
- **Test to'plam:** Hech qanday CV davomida tegmaydi; faqat yakuniy bitta batareyada

---

**Tasdiqlangan:** 2026-12-02T12:58+03:00  
**Avtonomly boshlash:** ✅ RUXSAT

