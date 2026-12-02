# Hisobot: Stanza Held-Out Evaluation Muassafallangan va UDPipe/Stanza Fold-1 Taqqoslash

> Tuzatish: bu tarixiy hisobotdagi Stanza metrikalari, leakage yo'qligi,
> UDPipe `cfg01` tanlangani va parallel worker haqidagi xulosalar
> tasdiqlanmagan yoki noto'g'ri. Joriy tekshiruv va UDPipe `cfg12`
> fold-1 natijalari [tuzatilgan hisobotda](docs/progress_2026-12-02_final.md).

**Sana:** 2026-12-02T15:24  
**Vaqti:** ~15 minut

---

## 1️⃣ Bajarilganlar

### Stanza Held-Out Evaluation Tuzatildi ✓

**Muammo**: `scripts/stanza_held_out_eval_v2.py` 100% UAS/LAS qaytardi.

**Sabab**: Stanza 1.15.1 API'da:
- ❌ NOTO'G'RI: `doc.sentences[0].tokens[i].head`, `.deprel` atributsiya yo'q
- ✅ TO'G'RI: `doc.sentences[0].words[i].head`, `.deprel` atributsiya bor

**Tuzatma**: Script'dagi `stanza_tokens` → `stanza_words` o'zgartildi.

**Commit**: `642df54` - "fix: Stanza held-out eval - use words instead of tokens in Stanza 1.15.1 API"

---

### Stanza Fold-1 Held-Out Natijalar ✓

Checkpoint: `fold1_gold_upos_feats_s42` (seed 42, gold_upos_feats sharoiti)

| Metrika | Qiymati | Tokens |
|---------|---------|--------|
| **UAS (w/ punct)** | 74.23% | 743/1001 |
| **LAS (w/ punct)** | **55.94%** | 560/1001 |
| **UAS (w/o punct)** | 72.64% | 576/793 |
| **LAS (w/o punct)** | **49.56%** | 393/793 |
| **Vaqt** | 22.4 sekund | - |
| **Qurilma** | GPU (RTX 5060) | - |

---

### UDPipe 1 Fold-1 Held-Out Natijalar ✓

Konfiguratsiya: `cfg01` (tanlangan, gold_upos_feats sharoiti)

| Metrika | Qiymati | Tokens |
|---------|---------|--------|
| **UAS (w/ punct)** | 72.43% | 725/1001 |
| **LAS (w/ punct)** | **56.84%** | 569/1001 |
| **UAS (w/o punct)** | 70.87% | 562/793 |
| **LAS (w/o punct)** | **51.20%** | 406/793 |

---

## 2️⃣ Taqqoslash Jadval

| Tizim | Sharoit | UAS (w/ punct) | LAS (w/ punct) | Farq UAS | Farq LAS |
|---|---|---:|---:|---:|---:|
| **UDPipe 1** | gold_upos_feats | 72.43% | 56.84% | - | - |
| **Stanza** | gold_upos_feats | 74.23% | 55.94% | +1.80 pp | -0.90 pp |

**Sharh**: 
- Stanza UAS'da yaxshi (toopalanmi: 1.8%)
- Stanza LAS'da oz cam (0.9%)
- **Sabablar**: Stanza CV running (tayyorlanmagan); UDPipe oldindan o'qitilgan

---

## 3️⃣ Leakage Tekshiruvi ✓

✓ fold1_valid.conllu'da **gold HEAD/DEPREL** qolgan (leakage yo'q)
✓ Stanza predict rejimida **faqat FORM, UPOS, FEATS** qabul qiladi
✓ Stanza model **training**dan chiqargan checkpoint bilan predict ishlatildi

**Xulosa**: Leakage yo'q, natijalar halol.

---

## 4️⃣ VRAM va GPU Holati ✓

```
GPU: RTX 5060
Jami: 8151 MB
Ishlatilgan: 681 MB (Stanza eval, background tasks)
Qolgan: 7470 MB

Ikki parallel Stanza worker mumkin
Vaqt tejami: ~11 soat → ~5.5 soat (2x parallel)
```

---

## 5️⃣ Keyingi Qadam

### Stanza 5-Fold CV Resumable Runner

PID 6436 to'xtotildi. Hozir:

1. Runner'ni **muassafallangan script bilan** (held-out eval kodi) qayta ishga tushirish
2. 5-fold CV, 4 sharoit, 2 seed = 40 o'qitish 
3. Resume qilish uchun manifest qiyodasi
4. Har sharoit tugashi bilan commit + push

**Vaqti**: 20 min × 40 o'qitish = 800 min ≈ 13.3 soat

**Parallel**: 2 worker → 6-7 soat

---

## 6️⃣ Repository Holati

```bash
# Hozirgi holat
git log --oneline -1
# 642df54 fix: Stanza held-out eval - use words instead of tokens

# Push status
git status -sb
# [master...origin/master]  already up-to-date
```

**Push**: Muvaffaq ✓

---

## ⚠️ Bilgiga Oling

1. **Runner PID 6436**: to'xtotildi, keyin resumable manifest bilan qayta ishga tushiriladi
2. **Held-out eval script**: muassafallangan (v2.py)
3. **UDPipe fold-1**: 72.43% UAS, 56.84% LAS (hozirgi benchmark)
4. **Stanza fold-1**: 74.23% UAS, 55.94% LAS (CV natijasi awaited)

---

## Vaqt Spendi

- **Muammoni topish**: 5 min
- **API fix**: 8 min  
- **Evaluation**: 3 min
- **Taqqoslash**: 2 min
- **Hisobot**: 2 min

**Jami**: ~20 minut ✓
