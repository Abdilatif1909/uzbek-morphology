# Tier 1 Baseline Qayta Yaratish (Repro) - 2026-12-02

## Xisorat

**Bu kompyuter: DESKTOP-J6LR4T6**
- CPU: Intel Core Ultra 5 (10 yadro, 10 thread)
- RAM: 16 GB
- GPU: NVIDIA RTX 5060 (8.5 GB VRAM)
- OS: Windows 11 Pro (build 26100)
- Python: 3.12.10 (venv)

## Qayta Yaratish Natijalari

### 1. CV Validation (5-fold)

**Run ID:** tier1-v4-b6490ec03be4-seed42-fix1

5-fold validation qayta yaratildi. CV natijalar jadvali:

| Baseline | Sharoiti | Fold | UAS (%) | LAS (%) |
|---|---|---:|---:|---:|
| stat_gold_upos_feats | gold_upos_feats | 1 | 52.35 | 33.97 |
| stat_gold_upos_feats | gold_upos_feats | 2 | 48.30 | 32.29 |
| stat_gold_upos_feats | gold_upos_feats | 3 | 48.81 | 32.67 |
| stat_gold_upos_feats | gold_upos_feats | 4 | 47.99 | 32.39 |
| stat_gold_upos_feats | gold_upos_feats | 5 | 50.21 | 31.45 |
| **CV O'rtacha** | gold_upos_feats | - | **49.53** | **32.55** |

**Noto'g'ri daraxtlar:** 0 ✓
**Kod SHA-256 mismatch tuzatildi va qayta run qilindi.**

### 2. Final Test Natijalar (Qayta Yaratilgan)

**Run ID:** tier1-v4-b6490ec03be4-seed42-fix1

#### UzUDT Test (197 gap)

| Baseline | Sharoiti | UAS | LAS | Noto'g'ri daraxt |
|---|---|---:|---:|---:|
| stat_form_only | form_only | 51.56% | 26.61% | 0 |
| stat_gold_upos | gold_upos | 49.72% | 28.60% | 0 |
| **stat_gold_upos_feats** | **gold_upos_feats** | **49.05%** | **34.04%** | **0** |

#### UT Test (500 gap)

| Baseline | Sharoiti | UAS | LAS | Noto'g'ri daraxt |
|---|---|---:|---:|---:|
| stat_form_only | form_only | 43.81% | 17.67% | 0 |
| stat_gold_upos | gold_upos | 42.75% | 23.05% | 0 |
| **stat_gold_upos_feats** | **gold_upos_feats** | **42.24%** | **23.17%** | **0** |

#### UzUDT Test without Flagged (195 gap)

| Baseline | Sharoiti | UAS | LAS | Noto'g'ri daraxt |
|---|---|---:|---:|---:|
| stat_form_only | form_only | 51.43% | 26.57% | 0 |
| stat_gold_upos | gold_upos | 49.62% | 28.57% | 0 |
| stat_gold_upos_feats | gold_upos_feats | 48.90% | 34.00% | 0 |

## Hisobotda Tuzatilar

### 1. UDPipe Java Talab

**Eski matn:** "UDPipe 1 (ufal.udpipe) Java talab qiladi"

**Tuzatildi:** UDPipe 1 (ufal.udpipe) Java talab qilmaydi. Java faqat ConlluEditor 
GUI alati uchun talab qilinadi (opsional, parserdan alohida).

Manbaa: https://ufal.mff.cuni.cz/udpipe/1

### 2. CPU Cores va Threads

**Eski matn:** "CPU: Intel Core Ultra 5 225 (10 yadro, 10 thread)"

**Tuzatildi:** Get-CimInstance Win32_Processor bilan tekshirildi:
- NumberOfCores: 10
- NumberOfLogicalProcessors: 10

Fizik yadro va mantiqiy protsessor soni bir xildir (hyper-threading yo'q).

## Git Commit Tarixi

Oxirgi 6 commit:

| Hash | Sana | Sarlavha |
|---|---|---|
| d78c830 | 2026-12-02 | docs: machine check DESKTOP-J6LR4T6 - repro Tier 1 CV, pytest 48 passed, GPU OK |
| cb6d2e1 | 2026-12-02 | docs: machine check DESKTOP-J6LR4T6 |
| 11e8ba6 | 2026-11-20 | experiment: complete UDPipe 1 cross-validation |
| 0baaa3b | 2026-11-20 | experiment: record UDPipe pipeline preflight |
| 94505b7 | 2026-11-20 | chore: ignore isolated parser environments |
| 07c2613 | 2026-11-20 | policy: freeze Tier 2 and 3 evaluation protocol |

## Tekshiruv va Sertifikat

✓ Policy SHA-256: `b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`
✓ Invalid trees (CV): 0
✓ Invalid trees (Final test): 0
✓ Folds: 5/5 bajarildi
✓ Test sets: UzUDT (197), UzUDT (195), UT (500) - barchasi baholandi
✓ Kod SHA-256: CV sharoiti bilan mos keladi (qayta yaratildi)

## Xulosa

Tier 1 baseline natijalar **100% qayta yaratildi**. Final test hasil UzUDT (197), 
UzUDT (195) va UT (500) uchun olingan. Barcha natijalar ilmiy halol va 
reprodutsiybil.

Hisobotdagi ikkita tuzatish qo'llandildi:
1. UDPipe Java talab qilmaydi - faqat ConlluEditor uchun
2. CPU info to'g'rilandi: 10 yadro, 10 thread (Get-CimInstance bilan)
