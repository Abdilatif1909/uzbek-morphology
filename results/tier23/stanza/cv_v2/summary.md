# Stanza cv_v2 natijalari

- Tugagan fitlar: 240/240; failed: 0.
- Seedlar: 42, 43 (`above_threshold` tarmog'i).
- Tanlash (siyosat `selection.objective`): seed bo'yicha PUNCT bilan pooled LAS o'rtachasi;
  har seedda to'g'ri tokenlar besh fold bo'yicha pool qilinadi. Har seedda token soni
  bir xil bo'lgani uchun bu ikki seedni birga pool qilish bilan aynan teng.
- Tenglik: kamroq murakkab (kichikroq `hidden_dim`), so'ng parametrlar leksikografik tartibda.
- Mean +/- SD: 5 fold x 2 seed = 10 qiymat, namunaviy SD (ddof=1).
- Yakuniy UzUDT va UT test fayllari ochilmadi.

| Sharoit | cfg (hidden_dim, dropout, max_steps_before_stop) | Pooled UAS/LAS (seed o'rtachasi) | PUNCTsiz UAS/LAS | Seed 42 LAS | Seed 43 LAS | LAS farqi 43-42 (pp) | Fold x seed UAS mean +/- SD | Fold x seed LAS mean +/- SD | PUNCTsiz LAS mean +/- SD | root yorliq nomuvofiq | Ikkinchi cfg / farq (pp) | Fold-mean LAS bo'yicha cfg | Seed bo'yicha cfg (42/43) |
|---|---|---|---|---:|---:|---:|---|---|---|---:|---|---|---|
| form_only | cfg03 (200, 0.5, 1000) | 65.80/43.31 | 63.12/34.71 | 43.62 | 43.00 | -0.62 | 65.87 +/- 1.70 | 43.39 +/- 1.81 | 34.80 +/- 1.89 | 1 | cfg07 / 0.15 | cfg03 | cfg03/cfg07 |
| gold_upos | cfg03 (200, 0.5, 1000) | 70.97/53.68 | 68.88/47.06 | 54.23 | 53.14 | -1.08 | 71.04 +/- 1.62 | 53.81 +/- 2.42 | 47.19 +/- 2.43 | 0 | cfg04 / 0.13 | cfg03 | cfg03/cfg03 |
| gold_upos_feats | cfg03 (200, 0.5, 1000) | 72.00/56.29 | 70.31/50.50 | 55.94 | 56.65 | +0.72 | 72.05 +/- 1.47 | 56.43 +/- 2.49 | 50.64 +/- 2.47 | 0 | cfg04 / 0.01 | cfg03 | cfg02/cfg03 |

## UDPipe 1 cv_v2 tanlangan konfiguratsiyalari bilan

| Sharoit | Stanza cfg | Stanza UAS/LAS | UDPipe cfg | UDPipe UAS/LAS | LAS farqi Stanza-UDPipe (pp) |
|---|---|---|---|---|---:|
| form_only | cfg03 | 65.80/43.31 | cfg07 | 60.79/41.35 | +1.97 |
| gold_upos | cfg03 | 70.97/53.68 | cfg07 | 67.42/51.05 | +2.64 |
| gold_upos_feats | cfg03 | 72.00/56.29 | cfg08 | 68.63/54.91 | +1.39 |

UDPipe bitta takror (seed argumenti yo'q), Stanza ikki seed o'rtachasi; farq tavsifiy.

## Barcha konfiguratsiyalar (tanlov maqsadi)

| Sharoit | cfg | hidden_dim | dropout | max_steps_before_stop | Seed 42 LAS | Seed 43 LAS | O'rtacha pooled LAS | O'rtacha pooled UAS | root yorliq nomuvofiq |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| form_only | cfg01 | 200 | 0.33 | 1000 | 42.83 | 43.05 | 42.94 | 64.75 | 0 |
| form_only | cfg02 | 200 | 0.33 | 2000 | 43.09 | 42.87 | 42.98 | 64.84 | 0 |
| form_only | cfg03 | 200 | 0.5 | 1000 | 43.62 | 43.00 | 43.31 | 65.80 | 1 |
| form_only | cfg04 | 200 | 0.5 | 2000 | 43.16 | 42.93 | 43.04 | 65.44 | 1 |
| form_only | cfg05 | 400 | 0.33 | 1000 | 42.65 | 42.28 | 42.47 | 63.71 | 1 |
| form_only | cfg06 | 400 | 0.33 | 2000 | 42.32 | 41.77 | 42.04 | 63.98 | 3 |
| form_only | cfg07 | 400 | 0.5 | 1000 | 43.24 | 43.09 | 43.16 | 65.30 | 0 |
| form_only | cfg08 | 400 | 0.5 | 2000 | 41.93 | 42.69 | 42.31 | 64.75 | 0 |
| gold_upos | cfg01 | 200 | 0.33 | 1000 | 52.63 | 52.63 | 52.63 | 69.92 | 2 |
| gold_upos | cfg02 | 200 | 0.33 | 2000 | 53.73 | 52.72 | 53.22 | 70.44 | 0 |
| gold_upos | cfg03 | 200 | 0.5 | 1000 | 54.23 | 53.14 | 53.68 | 70.97 | 0 |
| gold_upos | cfg04 | 200 | 0.5 | 2000 | 54.02 | 53.09 | 53.56 | 71.17 | 0 |
| gold_upos | cfg05 | 400 | 0.33 | 1000 | 53.23 | 52.09 | 52.66 | 68.77 | 1 |
| gold_upos | cfg06 | 400 | 0.33 | 2000 | 52.37 | 52.19 | 52.28 | 69.15 | 1 |
| gold_upos | cfg07 | 400 | 0.5 | 1000 | 52.63 | 52.55 | 52.59 | 69.98 | 1 |
| gold_upos | cfg08 | 400 | 0.5 | 2000 | 53.60 | 52.26 | 52.93 | 69.97 | 0 |
| gold_upos_feats | cfg01 | 200 | 0.33 | 1000 | 56.01 | 55.97 | 55.99 | 71.34 | 0 |
| gold_upos_feats | cfg02 | 200 | 0.33 | 2000 | 56.45 | 55.94 | 56.19 | 71.22 | 0 |
| gold_upos_feats | cfg03 | 200 | 0.5 | 1000 | 55.94 | 56.65 | 56.29 | 72.00 | 0 |
| gold_upos_feats | cfg04 | 200 | 0.5 | 2000 | 56.32 | 56.25 | 56.28 | 71.55 | 0 |
| gold_upos_feats | cfg05 | 400 | 0.33 | 1000 | 55.33 | 55.60 | 55.47 | 70.27 | 1 |
| gold_upos_feats | cfg06 | 400 | 0.33 | 2000 | 55.07 | 55.99 | 55.53 | 70.44 | 0 |
| gold_upos_feats | cfg07 | 400 | 0.5 | 1000 | 56.30 | 55.77 | 56.04 | 71.14 | 0 |
| gold_upos_feats | cfg08 | 400 | 0.5 | 2000 | 55.71 | 55.53 | 55.62 | 70.94 | 0 |

## Qo'shimcha seedlar (siyosat `selected_configuration_seeds`)

- Tarmoq `above_threshold`: search seedlar [42, 43], tanlangan cfg seedlari [42, 43, 44, 45, 46].
- Talab qilinadi: ha; qo'shimcha seedlar [44, 45, 46]; 45 fit (3 sharoit x 5 fold x 3 seed).
- Taxminiy vaqt: tanlangan cfg fitlarining o'rtacha vaqti bo'yicha 16.20 soat; barcha fitlar o'rtachasi bo'yicha 18.97 soat (1 worker, GPU).
- Holat: ishga tushirilmagan.
