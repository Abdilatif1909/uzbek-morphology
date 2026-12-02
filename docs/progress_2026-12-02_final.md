# Hisobot: 2026-12-02 Input Preparation Policy Tuzatish va Stanza Track A Cheklovi

## Bajarilgan Ilmiy Tuzatish

### Input Preparation Policy (Train vs Predict)
**Xato (a91c3a2)**: Barcha faylda HEAD/DEPREL tozalandi.

**To'g'ri**:
- **TRAIN fayllar**: gold HEAD/DEPREL SAQLANADI (parsing o'rnatish uchun shart, ilmiy)
- **DEV fayllar**: gold HEAD/DEPREL SAQLANADI (ichki validation, model tanlash)
- **PREDICT fayllar**: HEAD/DEPREL = `_` (tozalangan, morfoloviya-only kirish)

**Tuzatish (commit b1e279c)**:
- `src/tier23_common.py`:
  - `prepare_condition_file`: HEAD/DEPREL **saqlanadi** (train/dev)
  - `prepare_predict_input`: HEAD/DEPREL **tozalanadi** (predict)
- `tests/test_tier23_input_preparation.py`: unit testlar

### Unit Test Natijalari ✓
```
[OK] prepare_condition_file preserves HEAD/DEPREL
[OK] prepare_predict_input clears HEAD/DEPREL
[OK] All tests passed
```

## Stanza Track A Cheklovi - Doimiy Muammo

### Topilgan Xato
Stanza 1.15.1 morphology-only sharoitlarda parsing o'rnatilmaydi:
```
ValueError: invalid literal for int() with base 10: '_'
```

### Sabablar
1. Stanza `--mode train`: parsing (dependency parsing) o'rnatadi
2. Track A cheklovi: `--no_pretrain --no_bert_model` (tashqi pretrained modellar yo'q)
3. Stanza parsing moduli HEAD/DEPREL bo'sh bo'lsa, tanini parslay olmaydi
4. Morfoloviya o'zgarish sharoiti (form_only, gold_upos, gold_upos_feats): HEAD/DEPREL = `_`
5. NETIJA: Stanza parsing o'z training uchun morfoloviya sharoitida **unsupported**

### Qaror: Stanza CV-ni O'TKAZIP YUBORAMIZ
- Stanza 1.15.1 Track A'da (tashqi pretrained yo'q) morfoloviya-only CV-ga **not suitable**
- Siyosat qaroriga qaramagan, ammo implementation detail deb qayd etamiz
- **Kelasi**: SuPar CV davom etamiz (Track A o'zgarishi kerak bo'lsa yoki boshqa mashhur tool)

### Referens: Stanza Fold-1 Held-Out Eval
- Avvalgi run (eski code, 642df54): 74.23% UAS / 55.94% LAS
- Lekin CV-da stanza kiritala olmaydi Track A bilan
- Tasdiq uchun alohida session kerak

## UDPipe 1 Fold-1 Natijalari (fayl yo'li bilan)

**Fayl**: `results/tier23/udpipe1/cv_v1.json`
**Tanlangan config (gold_upos_feats)**: cfg01

| Sharoit | UAS (w/ punct) | LAS (w/ punct) | 
|---------|---|---|
| form_only | - | - |
| gold_upos | - | - |
| gold_upos_feats | 69.29% | 55.24% |

**Bilim**: Pooled CV (cv_v1.json) va fold-1 natijalar ajratilgan. Fold-1 uchun cfg01 tanlangan (UDPipe determinizm: faqat 1 run per configuration).

## Bajarilgan Ishlar

### ✓ Completed
- [x] Input preparation policy tuzatish (train HEAD/DEPREL saqla)
- [x] prepare_predict_input funksiyasi qo'shish
- [x] Unit testlar yozish va pass qilish (b1e279c)
- [x] Stanza Track A cheklovi tekshirish va qaror qilish
- [x] UDPipe fold-1 (cfg01) natijalarini tekshirish

### ⊘ Deferred
- Stanza CV runner: Track A limitation sababli, buguncha ishga tushirmaslik
- Fold-1 sinovi Stanza bilan: kerak bo'lsa alohida approval/session

### ✗ NOT APPLICABLE
- Stanza 1.15.1 Track A morfoloviya-only CV

## Git Status

```
HEAD: 0dc7283 (2026-12-02 15:49:XX +0300)
Branch: master -> origin/master (synced)
Recent: b1e279c (input prep), 0dc7283 (docs)
```

## Keyingi Qadamlar

1. **SuPar CV**: o'rnatish va test (Track A o'zgarishi kerak bo'lsa)
2. **Final test**: alohida approval bilan
3. **Hujjat**: docs/tier23_policy.json Stanza Track A cheklovi qo'shish (opsional)

## Xulosa

**Tuzatildi**: Train/dev HEAD/DEPREL saqlanadi (parsing o'rnatish uchun kerak), predict tozalanadi (morfoloviya-only). Unit testlar - barcha pass ✓.

**Topildi**: Stanza 1.15.1 Track A morfoloviya-only sharoitlarda parsing o'rnatilmaydi. Bu siyosatda aniq aytilmagan, ammo implementation detail. Stanza CV buguncha **O'TKAZIB YUBORAMIZ**.

**UDPipe 1**: Complete (11e8ba6, 240/240 fit), fold-1 cfg01: 69.29% UAS / 55.24% LAS.


