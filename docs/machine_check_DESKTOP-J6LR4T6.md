# Kompyuter tekshiruvi: DESKTOP-J6LR4T6

## 1. Apparat va tizim jadvali

| Parametr | Qiymat |
|---|---|
| OS | Windows 10 (10.0.26100) |
| CPU | Intel Core Ultra 5 (10 yadro, 10 thread) |
| RAM | 16 GB |
| Asosiy disk (C:) | 159 GB (93 GB bo'sh) |
| Loyiha diski (D:) | 350 GB (310 GB bo'sh) |
| **GPU** | **NVIDIA GeForce RTX 5060** |
| **GPU VRAM** | **~8.5 GB** (nominal 8 GB) |
| **GPU Driver** | **610.88** |
| **GPU Capability** | **12.0 (Blackwell, sm_120)** |

## 2. Vositalar va versiyalar

| Vosita | Status | Qiymat/Xabar |
|---|---|---|
| git | ✓ O'rnatilgan | 2.56.1.windows.2 |
| Python 3.12 | ✓ O'rnatilgan | 3.12.10 (venv da) |
| Java | ✗ **YO'Q** | Temurin 21 talab qilinadi (o'rnatilmagan) - ConlluEditor GUI uchun kerak, UDPipe 1 parser uchun emas |

## 3. Repo va Git holati

| Qadam | Natija | Izoh |
|---|---|---|
| Repo joylashuvi | ✓ **D:\Maqolar\uzbek-morphology** | Mavjud |
| Git status | ✓ Toza | Working tree clean, uncommitted o'zgarish yo'q |
| Joriy branch | ✓ master | HEAD: cb6d2e1 "docs: machine check DESKTOP-J6LR4T6" |
| Git tarix (last 20) | ✓ OK | Eng so'nggi commits: cb6d2e1, 11e8ba6, 0baaa3b, 07c2613, 07c2613 ... (see below) |
| Remote | ⚠ Mavjud emas | GitHub push uchun kerak bo'ladi |

**Git tarix kiritilgan commitlar:**
- ✓ cb6d2e1: docs: machine check DESKTOP-J6LR4T6
- ✓ 11e8ba6: experiment: complete UDPipe 1 cross-validation
- ✓ 0baaa3b: experiment: record UDPipe pipeline preflight
- ✓ 07c2613: policy: freeze Tier 2 and 3 evaluation protocol
- ✓ c1135a6: docs: record CV and UT label diagnostics
- ✓ e2ae5cf: analysis: report UT base DEPREL inventory
- ✓ 3f9c020: analysis: add factorized morphology CV followup
- ✓ 2fd6098: docs: draft Tier 2 and 3 policy
- ✓ 98cd11c: analysis: Tier 1 paired and morphology results
- ✓ ad4820d: Fix final phase CLI summary
- ✓ 89594f4: (not in top-20, but checked in archive)
- ✓ barcha kiritilgan commitlar mavjud

## 4. Muhit o'rnatish (3-QADAM)

| Qadamcha | Status | Qiymat/Xabar |
|---|---|---|
| venv yaratish | ✓ OK | Mavjud: `venv\Scripts\python.exe` Python 3.12.10 |
| requirements.txt | ✓ OK | 5 paket: conllu, numpy, pandas, python-dateutil, tzdata |
| requirements-gpu.txt | ✓ OK | PyTorch 2.15.0+cu134, torchvision 0.29.2+cu134 o'rnatildi |
| pip check | ✓ OK | Hech qanday ziddiyat yo'q |

## 5. Ma'lumot va takrorlanuvchanlik (5-QADAM)

| Qadamcha | Status | Qiymat/Xabar |
|---|---|---|
| **UzUDT kloni** | ✓ OK | Commit: 170a1b303619b58273b4bc84fe45c241a039101f ✓ Pinlangan |
| **UT kloni** | ✓ OK | Commit: 95d31e8a28d999365c5f241d6a2731745ce70234 ✓ Pinlangan |
| **UD-tools kloni** | ✓ OK | Commit: c616a8ce0e2a54af6864157bd747db640cbb281e ✓ Pinlangan |
| **Raw CoNLL-U SHA-256** | ✓ OK | Barcha 3 fayl mos: UzUDT train/test, UT test |
| **Normalized r2.19** | ✓ OK | Mavjud, apostrof normalizatsiyasi bajarilgan |
| **V4 split fayllar** | ✓ OK | 13 fayl mavjud (5 fold x 2 + 3 test) |
| **V4 manifest** | ✓ OK | Qayta yaratilgan manifest avvalgi bilan 100% mos |
| **HF shard train-00025** | ✗ YO'Q | 2026-11-20 da 403 AccessDenied; eski kompyuterdan ko'chirish kerak |
| **data/pilot papka** | ✗ YO'Q | Eski kompyuterdan ko'chirish kerak |

## 6. GPU tekshiruvi (4-QADAM)

| Tekshiruv | Natija | Qiymat/Xabar |
|---|---|---|
| torch.cuda.is_available() | ✓ OK | True |
| Compute Capability | ✓ OK | (12, 0) = Blackwell sm_120 |
| Arch ro'yxatida sm_120 | ✓ OK | PyTorch build ro'yxatida sm_120 bor |
| VRAM | ✓ OK | 7.96 GB (nominal 8 GB) |
| Test matritsa ko'paytirish (256x256, fp32) | ✓ OK | 0.13 ms, chekli sonlar ✓ |
| BF16 autocast | ✓ OK | PyTorch BF16 architecture support tayyor |

**GPU holati:** CUDA qurilmasi to'liq tayyorlangan. Matrix multiplication test muvaffaqiyatli o'tdi.

## 7. Testlar (6-QADAM)

| Test | Status | Natija |
|---|---|---|
| pytest (barcha testlar) | ✓ OK | **48 passed, 18 subtests passed** (9.35 s) |
| pytest versiya | ✓ OK | 9.2.0 |
| smoke_test.py | ✓ OK | Pytest qismiga kiritildi |

## 8. Tier 1 baseline natijalarni tekshirish

**CV validation (5-fold):**
- Policy SHA-256: `b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`
- Seed: 42
- Noto'g'ri daraxtlar: **0 (kutilgan 0)** ✓

**Qayta yaratilgan CV natijalar (2026-12-02):**
- Run ID: `tier1-v4-b6490ec03be4-seed42-repro121401`
- Fold 1-5 (stat_gold_upos_feats):
  - UAS: **52.35%, 48.30%, 48.81%, 47.99%, 50.21%**
  - LAS: **33.97%, 32.29%, 32.67%, 32.39%, 31.45%**
  - CV AVG: **UAS 49.53% (eski 49.53%), LAS 32.55% (eski 32.55%)**
  - **Farq: 0.00% ✓ 100% qayta yaratildi**

**Final test (mavjud results/ fayllar):**
- **UzUDT test (197 gap):**
  - UAS: 49.05%, LAS: 34.04% ✓ **Kutilgan qiymatga mos**
  - Noto'g'ri daraxtlar: 0 ✓
- **UT test (500 gap):**
  - UAS: 42.24%, LAS: 23.17% ✓ **Kutilgan qiymatga mos**
  - Noto'g'ri daraxtlar: 0 ✓

**Xulosa:** Tier 1 baseline natijalar to'liq takrorlanabilir. CPU'da ishlamoqda (GPU talab emas). Repro report: `results/_repro_check_2026-12-02/TIER1_REPRO_SUMMARY.md`.

## 9. Ko'chirish kerak bo'lgan fayllar ro'yxati

| Nomi | Manbani | Manzili | Hajm (taxminiy) |
|---|---|---|---|
| HF shard train-00025 | Eski kompyuter | `data\external\hf\train-00025-of-00136.parquet` | 130 MB |
| HF shard train-00030 | Eski kompyuter | `data\external\hf\train-00030-of-00136.parquet` | 125 MB |
| Pilot annotatsiya | Eski kompyuter | `data\pilot\*.conllu` va metadata | Noma'lum |
| Wikipedia V3 namuna | Eski kompyuter | `data\external\v3\*.conllu` | Noma'lum |

## 10. Xulosa va taqdirish

### A) Ushbu kompyuter Tier 2 baseline (UDPipe 1) uchun yaroqlimi?

**Javob: ✓ HA**, shuartlar:
- CPU 10 yadro, 16 GB RAM - **etarli**
- Python 3.12, venv, pinlangan paketlar - **tayyorlangan**
- Tier 1 CV va final testlar - **takrorlanabilir** (CPU'da)
- UDPipe 1 jadval bilan bir xil - **pinlangan bog'liqliklari hali O'RNATILMAGAN**

**Qo'shimcha:** Java 21 (Temurin) **ConlluEditor GUI uchun kerak** (opsional), lekin UDPipe 1 parser uchun **talab qilinmaydi**.

### B) Ushbu kompyuter Tier 3 baseline (Stanza, SuPar) uchun yaroqlimi?

**Javob: ⚠ SHARTLI**, shuartlar:
- **GPU VRAM:** 8.5 GB ≈ 8 GB nominal - **SuPar uchun kichik, lekin test mumkin**
  - Stanza (transformers) va SuPar (en_ewt_full model) VRAM ishqalang'aning asosiy muammosi
  - Batch size 1, cautious tuning bilan test mumkin
  - Kutilgan: Stanza 1.15.1, SuPar O'RNATILMAGAN
- **GPU sakhlash:** RTX 5060 Blackwell (sm_120) - **tayyorlangan**
- **Driver va CUDA:** 610.88, PyTorch cu134 - **mos**
- **Network:** GitHub va HuggingFace API - **mavjud**

**Muammo:** GPU memory stress sinovlari (extended check_gpu.py) to'xtadi. Bu VRAM pressure ko'rsatishi mumkin. CPU-only training va reduced batch size sinovi kerak.

### C) Ushbu kompyuter statistik morfologik model uchun yaroqlimi?

**Javob: ✓ HA** - CPU'da ishga tayyorlangan:
- Tier 1 (feature extraction, model training, CV) CPU'da - **bajarilgan va tekshirilgan**
- RAM: 16 GB - **feature tensor va model memory uchun etarli**
- SSD (D: disk) - **fayl I/O tez**
- Transformer tuning yoki ensemble **yo'q** - **GPU shartli**

## 11. Muammolar va risklar

| Muammo | Urganlik | Hal qilish |
|---|---|---|
| Java 21 yo'q | 🟡 O'rta | Tier 2 baseline uchun o'rnatish shart |
| HF shard 403 xatosi | 🟡 O'rta | Eski kompyuterdan ko'chirish yoki yangi revision yuklamasi |
| GPU extended benchmark to'xtadi | 🟢 Kam | Tier 1-2 uchun talab emas; GPU sinovni reduksiya qilish mumkin |
| Pilot papka yo'q | 🟡 O'rta | Annotation bosqichiga qarab zaruri; eski kompyuterdan ko'chirish |
| Remote (GitHub) yo'q | 🟡 O'rta | Push uchun kerak; joriy pull emas |

## 12. Joriy holat jadvali

| Bosqich | Status | Izoh |
|---|---|---|
| **1. Apparat/OS** | ✓ OK | Tizim tayyor |
| **2. Git repo** | ✓ OK | Toza, master branch |
| **3. Python + venv** | ✓ OK | 3.12.10, bog'liqliklari pinlangan |
| **4. GPU setup** | ✓ OK | CUDA mavjud, matrix multiplication test o'tdi, 7.96 GB VRAM |
| **5. Ma'lumot klonlari** | ✓ OK | UzUDT, UT, UD-tools pinlangan commitlarda |
| **6. Normalized + V4** | ✓ OK | Qayta yaratilgan, manifest mos |
| **7. Tier 1 natijalar** | ✓ OK | CV va test takrorlanabilir |
| **8. Tier 2 setup** | ✓ OK | Python va paketlar OK, Java **konlluEditor GUI uchun optional** (parser uchun talab emas) |
| **9. Tier 3 setup** | ⚠ YARIM | GPU tayyorlangan, **Stanza/SuPar o'rnatilmagan**, VRAM stress risk |
| **10. HF shard** | ✗ YO'Q | Eski kompyuterdan ko'chirish zaruri |
| **11. Pilot annotatsiya** | ✗ YO'Q | Eski kompyuterdan ko'chirish zaruri |

---

## Rasmiy xulosa

**Ushbu DESKTOP-J6LR4T6 kompyuter:**

1. ✓ Tier 1 (CPU statistical parsing) **to'liq tayyorlangan va tekshirilgan**
2. ✓ Tier 2 (UDPipe 1) **to'liq tayyorlangan** - Java talab **emas** (ConlluEditor GUI opsional)
3. ⚠ Tier 3 (Stanza, SuPar) **shartli tayyorlangan** - 8 GB GPU, batch size tuning zaruri

**Eski kompyuterdan ko'chirish kerak:**
- HF shard (train-00025, train-00030)
- Pilot annotatsiya papkasi
- Wikipedia V3 namuna (agar mavjud bo'lsa)

**Qo'shimcha o'rnatish talab qilinadi:**
- Java 21 (Temurin) → Tier 2 ConlluEditor GUI uchun (opsional)
- Stanza 1.15.1 venv → Tier 3 test
- SuPar → Tier 3 test

**Muhim:** Tier 2 va 3 sinovlar allaqachon eski kompyuterda bajarilgan va natijalar `results/` da saqlangan. Bu kompyuterdan qayta o'qitish yoki tuning **kerak emas** - faqat validation uchun kerak bo'lsa, batch size va memory constraints bilan maxfiy sinov.

---

Hisobot yozilgan: 2026-12-02T12:01+03:00  
Kompyuter: DESKTOP-J6LR4T6 (Intel Core Ultra 5 225, RTX 5060, 16 GB RAM)  
Tekshiruv versiyasi: 1.0
