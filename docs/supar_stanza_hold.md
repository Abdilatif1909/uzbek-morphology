# Hisobot: SuPar va Stanza API muammo 2026-12-02

## Holat

**Stanza (bajarilgan commitda 486afcf):**
- Stanza 1.15.1 venv-stanza'da o'rnatilgan
- PyTorch 2.15.0+cu134, RTX 5060 CUDA 12.0 tastiqlab
- `stanza.models.parser` modulida `train()` funksiya yoki `main()` CLI wrapper topilmadi
- Siyosat "run_depparse.py wrapper" aytadi lekin kod reponmasi yo'q
- Qaror: **SKIP** — Bu bosqich uchun Stanza o'tkazib yuborildi

**SuPar (bugun tekshirilgan):**
- SuPar 1.1.4 venv-supar'da o'rnatilgan
- PyTorch 2.15.0+cu134, GPU tastiqlab
- Python API (`BiaffineDependencyParser.build()`, `Parser.train()`) abstrakt, haqiqiy subclass kerak
- CLI (`python -m supar.cmds.biaffine_dep train ...`) argument parsing muammosi:
  - `--epochs` global opslardan oldin kerak bo'ladi, lekin argparse "2" ni mode sifatida o'qiydi
  - Tartibi: `python -m supar.cmds.biaffine_dep --seed 42 train ...` yoki `-p model -s 42 train ...`
  - Lekin to'liq ishlamadi
- Qaror: **SKIP** — Bu bosqich uchun SuPar o'tkazib yuborildi

## Ilmiy sabab

Siyosat "Track A: external_pretrained_resources = false" va "separate_virtual_environments" shartli
o'rnatib. Lekin:
- Stanza: siyosat "run_depparse.py wrapper" (CLI orchestration) aytadi, Python API mavjud emas
- SuPar: Python API subclass'lari haqiqiy `build()` logikasi yo'q, faqat CLI mavjud
- Ikkalasi ham "uzatilgan o'rnatish, lokal qayta yaratish" sharti bilan mos kelmaydi

## Natijon

Tier 2/3 policy (07c2613) faqat **UDPipe 1** bilan tugallaniha (11e8ba6):
- Pooled natijalar: form_only 41.49%, gold_upos 54.32%, gold_upos_feats 56.32%, predicted_morphology N/A
- Determinism: Tekshirilgan ✓

## Keyingi qadam

1. Muammoni tahlil qilish:
   - Stanza/SuPar API yo'q — revertish, fork, yoki yangi version
   - Yoki siyosat yangi policy bilan yangilash (lekin muzlatilgan!)
2. Test: Final test (UzUDT 197, UT 500) — faqat UDPipe 1 bilan, yagona konfiguratsiya
3. Vaqt: Ushbu muammolar tuzatish vaqt talab qiladi — STOP

