# Stanza cv_v2: tanlangan cfg ning 5 seedlik yakuniy CV bahosi

- Seedlar: 42, 43, 44, 45, 46 (siyosat `selected_configuration_seeds`, C30).
- cfg tanlovi qayta ko'rib chiqilmadi: [tanlov xulosasi](../cv_v2/summary.md).
- Har seedda to'g'ri tokenlar besh fold bo'yicha pool qilinadi; jadvalda seed bo'yicha
  pooled qiymatlarning o'rtachasi +/- namunaviy SD (ddof=1, n=5 seed).
- Fitlar: seed 42/43 `results/_stanza_cv_search_v2`, 44-46 `results/_stanza_cv_selected_seeds`; jami 75 fit.
- Yakuniy UzUDT va UT test fayllari ochilmadi.

| Sharoit | cfg (hidden_dim, dropout, max_steps) | LAS mean +/- SD | UAS mean +/- SD | PUNCTsiz LAS mean +/- SD | PUNCTsiz UAS mean +/- SD | Seed 42 LAS | Seed 43 LAS | Seed 44 LAS | Seed 45 LAS | Seed 46 LAS | Fold x seed LAS mean +/- SD (n=25) | root yorliq nomuvofiq (qayta hisob) |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---:|
| form_only | cfg03 (200, 0.5, 1000) | 43.54 +/- 0.31 | 65.92 +/- 0.45 | 35.01 +/- 0.34 | 63.28 +/- 0.40 | 43.62 | 43.00 | 43.75 | 43.70 | 43.61 | 43.61 +/- 1.64 | 2 |
| gold_upos | cfg03 (200, 0.5, 1000) | 53.65 +/- 0.48 | 70.83 +/- 0.45 | 47.03 +/- 0.51 | 68.73 +/- 0.46 | 54.23 | 53.14 | 54.08 | 53.33 | 53.45 | 53.77 +/- 2.38 | 0 |
| gold_upos_feats | cfg03 (200, 0.5, 1000) | 56.41 +/- 0.29 | 71.81 +/- 0.27 | 50.52 +/- 0.38 | 69.97 +/- 0.45 | 55.94 | 56.65 | 56.41 | 56.65 | 56.38 | 56.53 +/- 2.28 | 0 |

## Tekshiruvlar

- Qidiruv runi: 240 fit (result/bashorat SHA-256, provenance) tekshirildi; qo'shimcha seedlar: 45/45 fit tugagan, failed 0.
- Ikki run manifestidagi SHA-256 bir xil:

  - `policy_sha256`: `bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`
  - `inner_manifest_sha256`: `53b873dd44ecf08fb24663c4e172e37546eee5fd6383450c77e3ef0ebd7f8c25`
  - `patch_sha256`: `3ae824e7f7673ff30b0d2396293fdac651dda69c42557f9d162fc46199b8ab28`
  - `model_sha256`: `26cc711dbf09ce85c7292d6d4e1a4b1a080c999a386019a9b39243ab4765d773`
  - `trainer_sha256`: `f922b1fdd63bb145800875db85fdbc7c9d0b019ecea8a5b0220509fb5cb93dbb`

- O'rnatilgan Stanza backport fayllari SHA-256 kutilganiga mos: True.
- Har fold/sharoitda ichki train/dev SHA-256 5 seedda bir xil: True.
- root DEPREL nomuvofiqligi va qat'iy validator 75 fit bashoratida qayta bajarildi; qat'iy xato 0. Saqlangan qiymat 5 fitda yo'q edi (C29 dan oldingi fitlar), qolganlarida qayta hisob bilan teng.
- 44-46 fitlarida `Continuing from checkpoint` belgisi: 0; seed 42/43 cfg tanlangan fitlarida: 0.

## Qayta boshlangan fitlar (44-46)

- `fold3-gold_upos_feats-cfg03-seed44`: 5 urinish; [1, 2, 3, 4] interrupted; xulosa faqat `results\_stanza_cv_selected_seeds\fits\fold3-gold_upos_feats-cfg03-seed44\attempt005` dan. resume_info=None, resumed_from=None, train.log da checkpoint davom belgisi yo'q, birinchi qayd STEP 20, oxirgi global_step 2400.
