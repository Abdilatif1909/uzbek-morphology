# Tier 2/3 Fold-1 Trial: Stanza va SuPar

## Jarayoni

### 1. Venv Setup
- ✅ Stanza 1.15.1 (commit 53d604d067c507837471354bbee16938585c164b) o'rnatildi venv-stanza'da
- ✅ SuPar 1.1.4 (commit bebdd350e034c517cd5b71185e056503290164fa) o'rnatildi venv-supar'da
- ✅ PyTorch 2.15.0+cu134 ikkala venv'da ham o'rnatildi (GPU support)

### 2. Stanza fold-1 Trial
**Parametrlar:**
- Condition: gold_upos_feats
- Seed: 42
- Fold: 1
- Architecture: hidden_dim=200, dropout=0.33, max_steps_before_stop=1000
- Other settings: eval_interval=100, max_steps=50000, batch_size=5000
- Track A: --no_pretrain, --no_bert_model

**Natija:**
- ✅ **Training tugadi:** 1193.0 sekund (19 minut 53 sekund)
- **Dev evaluation metrics (koNLL 2018, tinish belgilari bilan):**
  - Final (step 3300, early-stopped at 1000 patience): LAS=58.44, MLAS=49.21, BLEX=51.96
  - Best (step 1300): LAS=60.94
- **Model:** `results/_trials_2026_12_02/stanza/fold1_gold_upos_feats_s42_checkpoint`

**Muammolar:**
- Stanza validation epoch'lari faqat MLAS va BLEX ko'rsatadilar, rasmiy CoNLL 2018 UAS/LAS (tinish belgilari bilan/ularsiz) ko'rsatilmadi
- Full metric extraction uchun predictions fayli va evaluation tool kerak

---

### 3. SuPar fold-1 Trial

**Muvaffaqiyatsiz:** SuPar 1.1.4 CLI argumentlari siyosat'da tavsiylangan argumentlarni qo'llab-quvvatlamadi.

**Tekshirilgan CLI options:**
```
python -m supar.cmds.dep.biaffine train --help

usage: biaffine.py train [-h] [--feat [...]] [--build] [--checkpoint]
                         [--encoder {lstm,transformer,bert}] [--punct]
                         [--max-len MAX_LEN] [--buckets BUCKETS]
                         [--train TRAIN] [--dev DEV] [--test TEST]
                         [--embed EMBED] [--bert BERT]

Mavjud options:
  --feat, --build, --checkpoint, --encoder, --punct, --max-len, --buckets,
  --train, --dev, --test, --embed, --bert

Yetishmayotgan options (siyosat'da tavsiylangan):
  --epochs (siyosat grid: 50, 100)
  --patience (siyosat grid: 5, 10)
  --batch-size (siyosat grid: 1000, 2000)
  --seed (siyosat fixed: 42)
  --path (model save path)
  --workers (siyosat fixed: 0)
  --update-steps (siyosat fixed: 1)
  --amp (siyosat fixed: false)
```

**Xatolar:**
1. `--path` parametri yo'q → model saqlash yo'li aniq qilina olmadi
2. `--epochs`, `--patience`, `--batch-size` parametrlari yo'q → training configuration siyosatga mos kelma
3. `--seed` parametri yo'q → determinism/replicability siyosatga mos kelma

**Javob:**
SuPar 1.1.4 CLI minimal va siyosat grid search configuration'ni qo'llab-quvvatlamadi. Training configuration uchun SuPar Python API kerak bo'ladi (agar bor bo'lsa) yoki config file yoki katta zext training framework (tune, ray, wandb, etc.)

---

## Muhim O'rganish

Siyostat'da (docs/tier23_policy.json):
- Stanza va SuPar API va CLI tafsilotlari ko'rsatilmadi
- Faqat "tool standard/default training settings" shunaqa aytildi
- SuPar CLI argumentlari siyostat grid'iga mos kelmadi

---

## To'xtash Sababi

**TO'XTA: SuPar 1.1.4 CLI siyosat requirements'larni qo'llab-quvvatlamadi.**

Quyidagilardan biri kerak:
1. SuPar Python API tushuntirish va fold-1 trial qayta yozish
2. SuPar config file tuzish va training setup'ini qayta yozish
3. Siyosatni o'zgartirish va SuPar CLI-compatible requirements qo'yish (lekin siyosat muzlatilgan)
4. SuPar training uchun boshqa tool (ray, tune, wandb integration, etc.)

---

## Keyingi Qadamlar

1. SuPar Python API tekshirish va config file format'ini o'rganish
2. Siyosatni o'zgartirmasdan SuPar CLI-compatible trial'ni qayta yozish (yoki Python API)
3. Stanza predictions fayli'dan proper UAS/LAS (tinish bilan/ularsiz) extraction

---

## Vaqt Hisob

- Stanza fold-1: ~20 minut
- Taxminiy to'liq CV (5 fold): ~100 minut (1 soat 40 minut) **siyosat threshold 12 soat'dan qancha kam**
- SuPar: Hali aniq emas (CLI blokada)

---

## Fayllar

- `logs_stanza_fold1_v2.log` - Stanza training log
- `results/_trials_2026_12_02/stanza/fold1_gold_upos_feats_s42_checkpoint/` - Stanza model
- `logs_supar_fold1_minimal.log` - SuPar CLI xatosi
- Commit: c9ab14b
