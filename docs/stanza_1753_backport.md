# Stanza FEATS backport

Foydalanuvchi taqdim etgan [diff](../patches/stanza-1753.diff):
SHA-256 `3ae824e7f7673ff30b0d2396293fdac651dda69c42557f9d162fc46199b8ab28`.
[Upstream PR](https://github.com/stanfordnlp/stanza/pull/1753) `dev`
shoxiga 2026-11-29 18:38:49 UTC da birlashtirilgan; merge commit
`2e0700bbb9e025d19ea5d8e3f8a9e760dfc3c28d`. Manba 2026-12-11 tekshirildi.

Stanza 1.15.1 pinlangan commit `53d604d067c507837471354bbee16938585c164b`.
Patch `stanza/models` ostidagi uch faylga qo'llandi; upstream test fayli
qo'llanmadi. Quyidagi yo'llar `venv-stanza/Lib/site-packages` ichidadir:

| Fayl | Qo'llangandan keyingi SHA-256 |
|---|---|
| `stanza/models/depparse/model.py` | `26cc711dbf09ce85c7292d6d4e1a4b1a080c999a386019a9b39243ab4765d773` |
| `stanza/models/depparse/trainer.py` | `f922b1fdd63bb145800875db85fdbc7c9d0b019ecea8a5b0220509fb5cb93dbb` |
| `stanza/models/parser.py` | `ba9f6547532b016e5c41472bb7de062b53aa0746b449b82e1beadc4122e2c005` |

Loyiha ildizida tekshirish va qo'llash:

```powershell
.\venv\Scripts\python.exe -B .\scripts\apply_stanza_1753.py --check
.\venv\Scripts\python.exe -B .\scripts\apply_stanza_1753.py
```

Skript patch hashini va o'rnatilgan commit pinini tekshiradi. `--check`
o'zgartirmaydi; allaqachon qo'llangan holatda uchala fayl hashi mos bo'lishi
kerak. Yangi model `Trainer` tomonidan `ufeats_embedding_fixed=True` bilan
yaratiladi; eski modelda bayroq bo'lmasa eski xatti-harakat saqlanadi.

CPU forward-pass testi: `.\venv\Scripts\python.exe -B -m pytest -q -s
.\tests\test_stanza_1753.py`. Bajarilgan testda FEATS va UPOS alohida
o'zgartirilganda arc hamda DEPREL logitlari o'zgardi; eski xatti-harakatda
FEATS o'zgarishi logitlarni o'zgartirmadi. Trening bajarilmadi.
