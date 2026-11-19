# V2 namuna va UD validatsiyasi

Sana: 2026-11-19. Bular korpusning faqat tekshirilgan shard boshidagi
namunasi uchun natijalar; butun Wikipedia qismiga umumlashtirilmaydi.

## Namuna

`src/extract_config.json` dagi `max_sentences_per_document=5` asosiy lotin
namunasiga qo'llanadi. Filtrdan o'tgan gaplar soni doc ID bo'yicha sanaladi;
kirill va aralash yozuvli gaplar alohida saqlanadi va limitga kirmaydi.
Oldingi chiqishlar saqlangan. Yangi chiqishlar e'tibordan chiqarilgan
`data/external/v2/` papkasida. Qisqartmalar ro'yxati o'zgartirilmagan;
20 ta segmentatsiya misolining qo'lda tekshiruvi hali kutilmoqda.
K har bir hujjatning birinchi filtrdan o'tgan gaplarini oladi, tasodifiy
tanlamaydi; bu tanlovning pozitsion og'ishini baholash kerak.

Buyruq (PowerShell):

```powershell
.\venv\Scripts\python.exe -B .\src\extract_sentences.py --shard D:\data\train-00025-of-00136.parquet
```

Keyingi ishga tushirish uchun yangi papkani `--output-dir` bilan ko'rsatish
kerak; mavjud fayllar ustiga yozilmaydi.

`data/external/v2/extraction_report.json` va JSONL dan tekshirilgan:
1 000 gap, 258 hujjat; bir hujjatdan 1 gap: 12 ta hujjat, 2: 19, 3: 83,
4: 19, 5: 125. Filtrlar tartibiga ko'ra 3 502 nomzod limit sababli
olib tashlangan; kalta 230, uzun 15, placeholder 13, dublikat 83, lotin
harfi yo'q 1. Aralash yozuvli 3 gap alohida; kirill 0; shovqin 0.
R2 bayrog'i 2; exact, normalized va trigram Jaccard >= 0.85 bo'yicha
gold bilan mosliklarning har biri 0. K limitidan keyingi gaplar asosiy
namuna uchun leakage hisobiga kiritilmagan.

## UD validatori

Rasmiy `UniversalDependencies/tools` commit
`670066fcaca89cd5d4325fe81b4ee08d20130b12`; manba:
https://github.com/UniversalDependencies/tools/tree/670066fcaca89cd5d4325fe81b4ee08d20130b12
(2026-11-19 tekshirildi). Klon repozitoriydan tashqari sessiya papkasida.
Python 3.12 muhitida alohida dependency kataloglari: `udapi==0.5.2`,
`regex==2024.11.6`, `colorama==0.4.6`, `termcolor==3.3.0`. Avvalgi
`regex==2026.11.19` DLL import xatosi bergani uchun ishlatilmadi.
Har bir fayl uchun `validate.py --lang uz --level 5 --max-err 0 <fayl>`
ishlatildi. To'liq loglar va exit code lar e'tibordan chiqarilgan
`data/external/ud-validation-670066fc/` da.

| Treebank / split | Nusxa | FORMAT | SYNTAX | WARNING | Exit |
|---|---|---:|---:|---:|---:|
| UzUDT train | raw | 1 | 0 | 0 | 1 |
| UzUDT train | normalized | 0 | 0 | 0 | 0 |
| UzUDT test | raw | 1 | 0 | 0 | 1 |
| UzUDT test | normalized | 0 | 0 | 0 | 0 |
| UT test | raw | 1 | 48 | 45 | 1 |
| UT test | normalized | 0 | 48 | 45 | 1 |

Har bir raw faylning bitta FORMAT hodisasi `non-unix-newline`:
lokal raw nusxalar CRLF, normallashtirilgan nusxalar LF. Bu hodisa
validator sanog'i bo'lib, CRLF satrlari soni emas. UT SYNTAX:
`obl-should-be-nmod` 47, `too-many-objects` 1. UT WARNING:
`verbform-fin-without-mood` 22, `pron-det-without-prontype` 23.
Raw fayllar o'zgartirilmagan; normallashtirishdan oldin/keyin validator
natijalari aynan bir xil emas, satr yakuni formati farq qiladi.

To'liq loglar lokal va gitga kirmaydi; tashqi validator va dependency
papkalari sessiya saqlash muddatiga bog'liq. Keyingi takrorlashda commit
va yuqoridagi versiyalarni qayta olish kerak.

## r2.18 va r2.19 qayta validatsiyasi

2026-11-19: rasmiy `tools` [r2.19 tagi](https://github.com/UniversalDependencies/tools/tree/r2.19),
commit `c616a8ce0e2a54af6864157bd747db640cbb281e`; `--lang uz --level 5
--max-err 0`. Oldingi va yangi nusxalar bir xil validator bilan tekshirildi.
UT r2.18 raw Git blobidan LF bilan olindi; lokal r2.19 raw Windows CRLF.
Normalizatsiyalangan nusxalar LF. Loglar `data/external/ud-validation-r219/`
da, Git'dan tashqarida.

| Treebank / split | Reliz va nusxa | FORMAT | SYNTAX | WARNING | Exit |
|---|---|---:|---:|---:|---:|
| UzUDT train | r2.18 / r2.19 raw | 1 | 0 | 0 | 1 |
| UzUDT train | r2.18 / r2.19 normalized | 0 | 0 | 0 | 0 |
| UzUDT test | r2.18 / r2.19 raw | 1 | 0 | 0 | 1 |
| UzUDT test | r2.18 / r2.19 normalized | 0 | 0 | 0 | 0 |
| UT test | r2.18 raw LF / normalized | 0 | 48 | 45 | 1 |
| UT test | r2.19 raw CRLF | 1 | 1 | 45 | 1 |
| UT test | r2.19 normalized | 0 | 1 | 45 | 1 |

UT r2.18 da `obl-should-be-nmod` 47 va `too-many-objects` 1;
r2.19 da birinchisi 0, ikkinchisi 1. Ikkala relizda
`verbform-fin-without-mood` 22 va `pron-det-without-prontype` 23.
UT DEPREL `obl` 602 → 555, `nmod` 350 → 395. Bevosita token
solishtiruvida 45 ta `obl` → `nmod`, 2 ta `obl` → `advcl`.

Yangi normalizatsiya hisoboti [JSON](../results/apostrophe_report_r219.json)
va [CSV](../results/apostrophe_changes_r219.csv) da. Uchala fayl
`conllu` bilan o'qildi, token/gap soni va annotation maydonlari saqlandi.
Yangi [dataset auditi](../results/dataset_audit_r219.md) va schema
comparison [1](../results/schema_comparison_r219.md),
[2](../results/schema_comparison2_r219.md),
[3](../results/schema_comparison_part3_r219.md) alohida nomlarda saqlandi.

## LF tiklangandan keyingi r2.19 validatsiya

2026-11-19: `tools` commit `c616a8ce0e2a54af6864157bd747db640cbb281e`,
`--lang uz --level 5 --max-err 0`. Raw fayllar LF holatida,
normalized nusxalar alohida. [JSON natija](../results/ud_validation_r219_lf.json)
kirish va log hashlarini, test ID va exit kodlarini saqlaydi. To'liq
loglar Git'dan tashqaridagi `data/external/ud-validation-r219-lf/` da.

| Treebank / split | Nusxa | FORMAT | SYNTAX | WARNING | Exit |
|---|---|---:|---:|---:|---:|
| UzUDT train | raw LF | 0 | 0 | 0 | 0 |
| UzUDT train | normalized | 0 | 0 | 0 | 0 |
| UzUDT test | raw LF | 0 | 0 | 0 | 0 |
| UzUDT test | normalized | 0 | 0 | 0 | 0 |
| UT test | raw LF | 0 | 1 | 45 | 1 |
| UT test | normalized | 0 | 1 | 45 | 1 |

UT ikkala nusxasida `too-many-objects` 1, `verbform-fin-without-mood`
22 va `pron-det-without-prontype` 23. Raw va normalized test ID sonlari
bir xil; oldingi raw CRLF FORMAT xatosi LF tiklangach qaytalanmadi.
