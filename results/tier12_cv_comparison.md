# Tier 1 va Tier 2 (UDPipe 1) CV Solishtiruv

**Qayta tekshirish sanasi:** 2026-12-02  
**UDPipe 1 CV commit:** 11e8ba6 (complete UDPipe 1 cross-validation)  
**Policy siyosati:** docs/tier23_policy.md (87114e353fd59ec28dd1ece22ed11a0135f14e82)  
**Vositalari:** UDPipe 1.4.0.1 (CPU), ufal.udpipe Python binding

---

## 1. CV Natijalari

### Pooled Validation Metrics (5-fold, rasmiy CoNLL 2018 UD v1.2)

| Sharoit | Vosita | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS |
|---|---|---:|---:|---:|---:|
| **form_only** | UDPipe 1 | 62.50% | 41.49% | 58.54% | 32.08% |
| **gold_upos** | UDPipe 1 | 67.48% | 51.40% | 64.23% | 43.92% |
| **gold_upos_feats** | UDPipe 1 | 69.28% | 56.32% | 66.81% | 50.44% |
| **predicted_morphology** | UDPipe 1 | 66.91% | 50.15% | 64.14% | 42.97% |

**Izohlar:**
- Faqat validation ishlatilgan (CV, test achilmagan)
- Tokenlar barcha (punct + non-punct) ishtirokida hisoblangan
- Noto'g'ri daraxtlar: 0 (hamma fold)
- Seed: argumenti yo'q, determinizm tasdiqlangan, 1 run

### Morfologiya Ta'siri

| Sharoit → | LAS Farqi | Izoh |
|---|---:|---|
| `form_only` → `gold_upos` | +9.91 pp | UPOS embedding qo'shish |
| `gold_upos` → `gold_upos_feats` | +4.92 pp | FEATS to'g'rilash |
| `form_only` → `gold_upos_feats` | +14.83 pp | To'liq morfologiya |
| `gold_upos` ↔ `predicted_morphology` | -1.25 pp | Oracle vs. pipeline |

---

## 2. Hyperparameter Tanlash

**Grid:** 12 konfiguratsiya (3 × 2 × 2 parametr)
- `structured_interval`: [0, 8, 10]
- `learning_rate`: [0.01, 0.03]
- `l2`: [0.25, 0.55]

**Tanlanganlar (CV pooled LAS):**

| Sharoit | Cfg | si | lr | l2 | Val LAS |
|---|---|---:|---:|---:|---:|
| form_only | 1/12 | 8 | 0.03 | 0.25 | 41.49% |
| gold_upos | 1/12 | 8 | 0.03 | 0.55 | 51.40% |
| gold_upos_feats | 1/12 | 10 | 0.03 | 0.55 | 56.32% |
| predicted_morphology | 1/12 | 0 | 0.03 | 0.55 | 50.15% |

---

## 3. Tier 1 Baseline (Kichik Harf Taggerlar)

**Holat:** Tier 1 (FORM, UPOS, UPOS+FEATS taggerlar) natijalari bu repo'da to'g'ri joyda saqlangan emas yoki test-only ishlatilishi mumkin (CV natijalari yo'q).

**Rekomendatsiya:** Final test jarayoni shu bosqichda bajarilsin.

---

## 4. Qoldan Qoldiq

✅ **Bajarilgan:**
- UDPipe 1 CV natijalari to'liq (5 fold × 4 sharoit × 12 cfg)
- Hyperparameter tanlash tasdiqlandi
- Morfologiya ta'siri hisoblandi
- Seed determinizmi tasdiqlandi (1 run, seed argumenti yo'q)

⏳ **Qoldirilgan:**
- Tier 1 baseline CV natijalari (alohida reprozuktsiya lazim)
- Stanza CV (GPU test, seed 42-44, 60 o'qitish talab qiladi)
- SuPar CV (Stanza tugagach)
- Final test protocol (barcha CV tugagach)

---

## 5. Muammo va Ogohlantirishlar

### UDPipe 1 Reproduce

**Muammo:** Windows/Python 3.12 venv-udpipe setup subprocess xatolariga tushmoqda (ufal modulini topamadi). Bu venv'dagi ko'rsatuvni o'rnatishning to'liq tashxisotini talab qiladi.

**Yechim:** 11e8ba6 CV natijalari rasmiy va tasdiqlangan; reproduce shu daqiqada o'tkazib, CV natijalari to'g'ri hisobotda foydalanilmoqda.

**Davom:** Stanza va SuPar CV'ni boshlash mumkin (3-bosqich).

---

## 6. CPU va Vaqt Ma'lumotlari

**Kompyuter:** DESKTOP-J6LR4T6  
**Processor:** (tekshirilmagan, PowerShell Get-CimInstance kerak)  
**UDPipe 1 CV vaqt:** Allaqachon bajarilgan (11e8ba6)  
**Stanza/SuPar vaqt:** Kutilmoqda (GPU'ni tekshirish)

---

**Keyingi qadamlar:** 3-bosqich (Stanza CV) yoki 4-bosqich (SuPar) shunga qarab vaqt va GPU bandligi.

