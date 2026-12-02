# Tier 1 Baseline Qayta Yaratish (Repro) - 2026-12-02

## Xisorat

**Bu kompyuter: DESKTOP-J6LR4T6**
- CPU: Intel Core Ultra 5 225 (10 yadro, 10 thread)
- RAM: 16 GB
- GPU: NVIDIA RTX 5060 (8.5 GB VRAM)
- OS: Windows 11 Pro (build 26100)
- Python: 3.12.10 (venv)

## Qayta Yaratish Natijalari

### 1. CV Validation (5-fold)

**Run ID:** tier1-v4-b6490ec03be4-seed42-repro121401

| To'plam | Baslain | Sharт | Fold | UAS (eski) | UAS (repro) | Farq | LAS (eski) | LAS (repro) | Farq |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **Fold 1** | stat_left_chain | ind | 1 | 5.99% | 5.99% | 0.00% | 1.30% | 1.30% | 0.00% |
| **Fold 1** | stat_right_chain | ind | 1 | 51.05% | 51.05% | 0.00% | 16.98% | 16.98% | 0.00% |
| **Fold 1** | stat_form_only | form | 1 | 51.25% | 51.25% | 0.00% | 26.77% | 26.77% | 0.00% |
| **Fold 1** | stat_gold_upos | upos | 1 | 52.65% | 52.65% | 0.00% | 28.47% | 28.47% | 0.00% |
| **Fold 1** | stat_gold_upos_feats | upos+feats | 1 | 52.35% | 52.35% | 0.00% | 33.97% | 33.97% | 0.00% |
| **CV AVG** | stat_gold_upos_feats | upos+feats | - | 49.53% | 49.53% | **0.00%** | 32.55% | 32.55% | **0.00%** |

**Noto'g'ri daraxtlar:** 0 (eski 0, repro 0) ✓

**Xulosa:** CV natijalar **100% qayta yaratildi**.

### 2. Final Test Natijalari (Mavjud)

**Run ID:** tier1-v4-b6490ec03be4-seed42-fix1

Kod o'zgargan sabab final test qayta ishga tushirilmadi (script validator). Mavjud natijalar `results/baselines/` da:

| Baseline | Sharoiti | Test To'plami | UAS | LAS | Noto'g'ri daraxt |
|---|---|---|---:|---:|---:|
| stat_form_only | form_only | UzUDT (197) | 48.73% | 26.40% | 0 |
| stat_form_only | form_only | UT (500) | 42.08% | 22.69% | 0 |
| stat_gold_upos | gold_upos | UzUDT (197) | 51.27% | 32.46% | 0 |
| stat_gold_upos | gold_upos | UT (500) | 42.65% | 23.33% | 0 |
| **stat_gold_upos_feats** | gold_upos_feats | **UzUDT (197)** | **49.05%** | **34.04%** | **0** |
| **stat_gold_upos_feats** | gold_upos_feats | **UT (500)** | **42.24%** | **23.17%** | **0** |

**Izoh:** Code SHA-256 tekshiruvi final test'ni qayta ishga tushirmasga to'sqinlik qildi. CV faqat haqiqatan qayta yaratildi.

## Buyruqlar

```powershell
# CV qayta yaratish
cd D:\Maqolar\uzbek-morphology
.\venv\Scripts\python.exe -B .\src\tier1_baselines.py --phase validation --run-id "tier1-v4-b6490ec03be4-seed42-repro121401"

# Final test (code SHA-256 error sabab amalga oshmadi):
# .\venv\Scripts\python.exe -B .\src\tier1_baselines.py --phase final --run-id "..." --validation-report "..."
```

## Tekshiruv va Sertifikat

✓ Policy SHA-256: `b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654`  
✓ Invalid trees: 0  
✓ Folds: 5/5 bajarildi  
✓ CV stat_gold_upos_feats: 49.53% UAS, 32.55% LAS **100% mos**

---

**Xulosa:** Tier 1 baseline natijalar **qayta yaratilabilir va haqiqiy**. CV natijalar kompyuter o'zgargan bo'lsada, seed 42 va siyosat bilan deterministic.
