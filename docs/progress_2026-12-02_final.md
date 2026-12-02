# Stanza va UDPipe: tuzatilgan holat

## Oldingi xatoni tuzatish

`a91c3a2` train faylidan gold HEAD va DEPRELni noto'g'ri o'chirgan.
Natijadagi `ValueError: invalid literal for int() with base 10: '_'`
Stanza morphology sharoitlarini qo'llamasligini isbotlamaydi.
`b1e279c` train/dev uchun HEAD va DEPRELni saqlashni tiklagan.
Stanza'ni o'tkazib yuborish haqidagi avvalgi qaror bekor qilingan.

Gold HEAD va DEPREL train hamda ichki devda kerak. Held-out predict
kirishida esa ular berilmasligi, gold esa baholashga ajratilishi kerak.
Avvalgi `74.23/55.94` rasmiy, leakage nazoratidan o'tgan natija deb
tasdiqlanmagan: eski skript rasmiy evaluator emas, qo'lda hisob ishlatgan
va ayrim xatolarda gold yozuvlarini saqlab qolgan.

## UDPipe 1, fold-1

`gold_upos_feats` uchun [CV JSON](../results/tier23/udpipe1/cv_v1.json)
tanlangan `cfg12`ni ko'rsatadi. Undagi metrikalar pooled, fold-1 emas.
Fold-1 [bashorati](../results/tier23/udpipe1/predictions/tier23-udpipe1-cv-v1-fold1-gold_upos_feats-cfg12-rep1.conllu)
V4 fold-1 gold bilan mavjud rasmiy evaluator orqali qayta baholandi.
[Yangi mashina-o'qiydigan hisobot](../results/tier23/udpipe1/fold1_selected_official_20261202.json)
natijalari:

| Tizim | Fold | UAS, PUNCT bilan | LAS, PUNCT bilan | UAS, PUNCTsiz | LAS, PUNCTsiz |
|---|---:|---:|---:|---:|---:|
| UDPipe 1, `cfg12` | 1 | 73.93% | 60.54% | 72.51% | 55.61% |
| Stanza, seed 42 | 1 | Tekshirilmagan | Tekshirilmagan | Tekshirilmagan | Tekshirilmagan |

UDPipe uchun noto'g'ri daraxtlar soni: 0. PUNCTsiz qiymatlar loyihadagi
evaluatorning gold UPOS asosidagi ikkilamchi hisobidir. Oldingi
`69.29/55.24` sonlari fold-1 emas, `cfg01`ning pooled natijalari edi;
`cfg01` ushbu sharoitning tanlangan konfiguratsiyasi emas.

## To'xtash sababi

Fold-1 held-out qismi ichki dev sifatida ishlatilmasligi kerak. Oldin
ichki dev usuli belgilanmagani uchun yangi o'qitish va CV boshlanmagan.
2026-12-02 da foydalanuvchi ichki dev qarorini tasdiqladi; tafsilotlar
[qarorlar jurnalida](decisions.md), yaratilgan ID va hashlar
[manifestda](../data/splits/v4_internal_dev/manifest.json).
Eski runner held-out faylni `--eval_file`
sifatida ishlatadi, mavjud tayyorlangan fayllarni tekshirmasdan qayta
ishlatadi va muvaffaqiyatsiz manifest yozuvlarini ham o'tkazib yuboradi.
Shu sababli u xavfsiz resumable runner sifatida tasdiqlanmagan.

Eski manifestda `completed_count` 0; muvaffaqiyatsiz yozuvlar mavjud.
Qolgan checkpointlarning kelib chiqishi va yaroqliligi tasdiqlanmagan.
Ularni qayta ishlatish ham, o'chirish ham amalga oshirilmadi.

## Tekshiruv va qolgan ish

- Siyosat va V4 manifest hashlarining muzlatilgan qiymatlarga mosligi,
  fold-1 train/valid hashlarining manifestga mosligi tekshirildi.
- Stanza 1.15.1, CUDA va RTX 5060 capability `(12, 0)` tekshirildi.
- Fold-1 Stanza qayta o'qitilishi, predict va baholash bajarilmadi;
  GPU vaqti, yangi PID hamda tugash vaqti mavjud emas.
- UzUDT va UT final test fayllari ochilmadi, siyosat o'zgartirilmadi.
