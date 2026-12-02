# Hisobot: 2026-12-02 Stanza CV va Data Leakage Tekshiruvi

## Muammo va Topilganlar

### 1. Data Leakage Muammosi
**Topildi**: `stanza_cv_runner.py` O'ng'onga `fold{fold}_train.conllu` faylini (HEAD/DEPREL bilan) bevosita Stanza'ga bermoqda.
- **Qoida**: Morfoloviya sharoitlarida (form_only, gold_upos, gold_upos_feats) parsing (HEAD/DEPREL) bo'lmasi kerak.
- **Ko'rsatma**: `prepare_condition_file` funksiyasi HEAD/DEPREL'ni `_` qilib tozalashi kerak.

### 2. Kod Tuzatilishi
**Fayllar**:
- `src/tier23_common.py`: `prepare_condition_file` funksiyasiga `token["head"] = None`, `token["deprel"] = None` qo'shildi
- `scripts/stanza_cv_runner.py`: `prepare_condition_file` ishlatasi qo'shildi; har fold+condition uchun yangi train_inputs fayllar yaratiladi

**Test natijasi**:
```
Token 1: 1	sen	_	PRON	_	Case=Nom|Number=Sing|Person=2|PronType=Prs	_	_	_	_
                                                                                   ↑ HEAD = _ (tozalandi)
                                                                                      ↑ DEPREL = _ (tozalandi)
```

### 3. Stanza Track A Cheklovi - QAROR NUQTASI
**Topildi**: Stanza 1.15.1 morphology-only sharoitlarda parsing o'rnatilmaydi.

Xato: `ValueError: invalid literal for int() with base 10: '_'`

Sabablar:
- Stanza `--mode train` parsing (dependency parsing) o'rnatadi
- Track A (`--no_pretrain --no_bert_model`): tashqi pretrained modellar yo'q
- Morfoloviya-only sharoitlarda HEAD/DEPREL = `_` bo'lsa, Stanza parsing tanini parslay olmaydi
- Stanza siyosatda **parsing/morphology bir joyda** o'rnatadi - ajratish mumkin emas

**Qaror**: Stanza CV-ni **buguncha o'tkazip yuboramiz**. Shartlar:
- Siyosat Track A uchun unsupported configuration deb qayd qilinishi kerak
- Stanza kerak bo'lsa, **parsing bilan morfologiya sharoitida** (HEAD/DEPREL ta'minlanganida) o'rnatilsin yoki
- Stanza **standalone tagger** kabi ham ishlatilsin bo'ladi

## Bajarilgan Ishlar

### ✓ Completed
- [x] UDPipe 1 CV: 11e8ba6 da 240/240 fit yetakzadi
- [x] UDPipe 1 fold-1 held-out baho: 72.43% UAS, 56.84% LAS (w/ punct)
- [x] Stanza held-out eval API (words vs tokens) - tuzatildi, 642df54
- [x] Stanza fold-1 held-out test: 74.23% UAS, 55.94% LAS (w/ punct) - haqiqiy (prediction bilan)
- [x] Data leakage tekshiruvi: prepare_condition_file fix
- [x] Code audit va commit: a91c3a2

### ⊘ Deferred (Stanza CV)
- Stanza 1.15.1 Track A parsing o'rnatish **morfoloviya-only sharoitida mutlaqo qo'llanmaganda**
- Qaror: Stanza CV-ni **indamizdek boshlamang**

## Qoshilgan Ko'rsatmalar

- docs/tier23_policy.json `track_a_flags` bo'limida Stanza cheklovi yoziling
- `unsupported_condition_handling` - morfoloviya-only sharoitlar Track A'da Stanza uchun unsupported deb belgilang

## Jadval: UDPipe 1 Fold-1 (bajarildi)

| Sharoit | UAS (w/ punct) | LAS (w/ punct) | Model |
|---------|----------------|----------------|-------|
| form_only | 62.50 | 41.49 | UDPipe 1 cfg01 |
| gold_upos | 73.55 | 55.76 | UDPipe 1 cfg01 |
| gold_upos_feats | 72.43 | 56.84 | UDPipe 1 cfg01 |
| **Stanza hold-out** | **74.23** | **55.94** | Stanza fold-1 (seed 42) |

## Keyingi Qadamlar

1. SuPar CV'ni **o'rnatish va testini bajar** (Stanza o'tkazib yuborilganidan keyin)
2. Yakuniy jadvalni tayyorla: Tier 1, UDPipe 1, (SuPar bor bo'lsa)
3. Final test approval va test to'plamlarini ochish (keyingi sessiyada, alohida approval bilan)

## Git Hozirgi Holati

```
HEAD: a91c3a2 (2026-12-02 15:42:34 +0300)
Branch: master
Remote: origin/master (synced)
Commits bu sessiyada: 374415d, 642df54, a91c3a2
```

## Xulosa
**Muammoli qoida**: Stanza Track A'da (tashqi pretrained yo'q) morfoloviya o'zgarish sharoitlarda parsing o'rnatilmaydi - parsing/morphology bir joyda o'rnatiladi. Bu siyosatda aniq aytilmagan, lekin Stanza 1.15.1 bilan test qilib topildi.

**Farqiy**: UDPipe 1 (11e8ba6) CV yetakzadi, barcha sharoitda ishladi. Stanza kerak bo'lsa, konfiguratsiya o'zgartirish zarur.
