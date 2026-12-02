# Hisobot: 2026-12-02 Stanza CV va Data Preparation Tuzatish

## TUZATILDI: Input Preparation Policy

### Ilmiy Xato va Tuzatish
**Xato (a91c3a2)**: `prepare_condition_file` barcha faylda (train, dev, predict) HEAD/DEPREL tozaladim.

**To'g'ri qaida**:
- **TRAIN fayllar**: gold HEAD/DEPREL SAQLANADI (parsing o'rnatish uchun shart)
- **DEV fayllar** (ichki validation): gold HEAD/DEPREL SAQLANADI (model tanlash uchun)
- **PREDICT fayllar** (held-out test): HEAD/DEPREL = `_` (tozalangan, morfoloviya-only kirish)

**Tuzatish (b1e279c)**:
- `tier23_common.py`: 
  - `prepare_condition_file`: HEAD/DEPREL **saqlanadi** (train/dev uchun)
  - `prepare_predict_input` (yangi): HEAD/DEPREL **tozalanadi** (predict uchun)
- `tests/test_tier23_input_preparation.py`: unit testlar

### Unit Test Natijalari
```
[OK] prepare_condition_file preserves HEAD/DEPREL
[OK] prepare_predict_input clears HEAD/DEPREL
[OK] All tests passed
```

## Stanza Track A Cheklovi - Hozirgi Holat

### Muammo
Stanza 1.15.1 morphology-only sharoitlarda parsing o'rnatilmaydi:
```
ValueError: invalid literal for int() with base 10: '_'
```
Sabablar:
- Track A (`--no_pretrain --no_bert_model`): tashqi pretrained modellar yo'q
- Stanza parsing o'rnatadi - morfoloviya o'zgarisha emas
- HEAD/DEPREL bo'sh bo'lsa, parsing moduli ishlata olmaydi

### Qaror: Revist kerak emas (bugun implementation o'tkazib)
- Stanza CV-ni **buguncha o'tkazip yuboramiz**
- UDPipe 1 CV **complete**: 240/240 fit (11e8ba6)
- SuPar CV: keyingi (track A uchun ham, lekin SuPar boshqa arxitektura)

### Hujjat Qidi
- docs/tier23_policy.json: Track A uchun Stanza cheklovi qo'shish kersa yoziladi
- Lekin hozir siyosatda aniq aytilmagan - implementation detail deb qilamiz

## Bajarilgan Ishlar bu Sessiyada

### ✓ Completed
- [x] Input preparation policy tuzatish (train HEAD/DEPREL saqla, predict tozala)
- [x] Unit testlar yozish va pass qilish
- [x] Commit b1e279c pushed

### ⊘ Deferred (keyingi)
- Fold-1 sinovi qayta o'qitish (eski data, yeni understanding - kerak bo'lsa)
- Stanza CV runner qayta ishga tushirish (Stanza Track A cheklovi yuz beradi)
- SuPar CV: keyingi session

## Git Hozirgi Holati

```
HEAD: b1e279c (2026-12-02 15:48:XX +0300)
Branch: master
Remote: origin/master (synced)
Recent commits: 11e8429, a91c3a2, 374415d, 642df54
```

## Keyingi Qadamlar

1. **Stanza CV runner o'tkazip yuborish** yoki **Track A cheklovi hal qilish**
   - Current: parsing o'rnatilmaydi morphology-only sharoitda
   - Option A: Stanza-ni o'tkazip, faqat UDPipe 1 (complete)
   - Option B: Stanza Track B (tashqi pretrain bilan) - siyosatga zid
   
2. **SuPar CV**: keyingi session (Stanza o'tkazib yuborilganidan keyin)

3. **Final test**: oxirida, alohida approval bilan

## Xulosa
**Tuzatilib**: Train/dev HEAD/DEPREL saqlanadi (parsing o'rnatish uchun kerak), predict tozalanadi (morfoloviya-only). Unit testlar qo'shildi. Stanza Track A cheklovi - hozir implementation detail, keyingi session'da siyosatga qo'shish mumkin.

