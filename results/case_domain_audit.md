# Harf registri va domen auditi

Sana: 2026-11-19. Bu faqat tavsifiy hisob; kirish ma'lumotlari o'zgartirilmagan.

## Ta'riflar

- `FORM`: CoNLL-Udagi integer IDli tokenlar; biror Unicode bosh harf borligi sanaladi.
- `# text`: Unicode alfanumerik ketma-ketliklar so'z tokeni sifatida ajratilgan; tinish belgilarining har biri alohida token. FORM tokenizatsiyasi bilan mos bo'lishi talab qilinmaydi.
- Gap boshi: gapdagi birinchi harfli token. Unicode `isupper()` asosida aniqlanadi.
- PROPN: faqat CoNLL-U `UPOS=PROPN`; V3 JSONLda UPOS yo'q.
- Tirelar: alohida `-` va umumiy `-–—‑` to'plami.

## Asosiy jadval

| To'plam | Gap | FORM bosh harf % | # text bosh harf % | Gap boshi FORM % | Gap boshi text % | PROPN bosh harf % | birinchi FORM PUNCT % | birinchi comma % | birinchi '-' % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| UzUDT train | 483 | 0.092937 | 0.092678 | 0.0 | 0.0 | 13.333333 | 14.285714 | 0.0 | 9.109731 |
| UzUDT test | 197 | 0.238521 | 0.236827 | 2.030457 | 2.030457 | 0.0 | 13.19797 | 0.0 | 10.152284 |
| UT test | 500 | 15.559125 | 15.568022 | 98.4 | 98.4 | 100.0 | 1.8 | 0.0 | 0.0 |
| V3 Wikipedia namunasi | 1000 | — | 20.942029 | — | 88.7 | — | — | — | — |

To'liq count/total va barcha tire/tinish belgisi ko'rsatkichlari [case_domain_audit.json](../results/case_domain_audit.json) da.

## Domen va janr ta'rifi

- UzUDT README: 684 gap o'zbek badiiy adabiyoti va ta'lim matnlaridan; machine-readable metadata `Genre: fiction academic`. Manba: `data/raw/UD_Uzbek-UzUDT/README.md`, pin `170a1b303619b58273b4bc84fe45c241a039101f` (https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/tree/170a1b303619b58273b4bc84fe45c241a039101f), 2026-11-19 tekshirildi.
- UT README: 500 gapning 250 tasi yangiliklar, 250 tasi badiiy matn; machine-readable metadata `Genre: news fiction`. Manba: `data/raw/UD_Uzbek-UT/README.md`, pin `95d31e8a28d999365c5f241d6a2731745ce70234` (https://github.com/UniversalDependencies/UD_Uzbek-UT/tree/95d31e8a28d999365c5f241d6a2731745ce70234), 2026-11-19 tekshirildi.
- V3 namunada `domain` va `register` qiymatlari [extraction skriptida](../src/extract_sentences.py) avtomatik yaratiladi, gold/qo'lda tekshirilgan ta'rif emas. Manba yozuvi muhim: `source=Wikipedia`; namuna bitta pinlangan sharddan va `seed=42` filtrli tanlovdan olingan.

### V3 avtomatik domain labelari

| Domain | Gap | Ulush % |
|---|---:|---:|
| Agriculture and Food | 35 | 3.500 |
| Arts and Culture | 414 | 41.400 |
| Defense and Public Safety | 5 | 0.500 |
| Economy and Business | 23 | 2.300 |
| Education | 12 | 1.200 |
| Geography | 147 | 14.700 |
| Health and Medicine | 30 | 3.000 |
| History | 30 | 3.000 |
| Law | 20 | 2.000 |
| Science | 241 | 24.100 |
| Society | 14 | 1.400 |
| Sports | 17 | 1.700 |
| Technology | 12 | 1.200 |

### V3 avtomatik register labelari

| Register | Gap | Ulush % |
|---|---:|---:|
| Academic | 475 | 47.500 |
| Educational | 275 | 27.500 |
| Journalistic | 103 | 10.300 |
| Literary | 5 | 0.500 |
| Official | 142 | 14.200 |

## Harf registri variantlari

1. **Barcha kirishlarni kichik harfga keltirish.** Model uchun so'z shakli registrini kamaytiradi; ayni vaqtda PROPN/gap boshi signalini yo'qotadi. Bu variantdagi xususiyatni faqat train preprocessingda o'rganish mumkin.
2. **Asl registrni saqlash.** PROPN, qisqartma, gap boshi va domen farqidagi signal saqlanadi; kam uchraydigan bosh harfli shakllar va yozilish farqlari sparse bo'lishi mumkin.
3. **Ikkalasini ablation sifatida solishtirish.** Eng kuzatiladigan taqqoslash: bir xil split, seed va model; faqat case normalization ayiriladi. Qaror test natijasiga qarab emas, oldindan belgilangan CV qoidasi bo'yicha qabul qilinadi.

Jadvaldagi farqlar sababli asosiy registr tanlovi foydalanuvchi tomonidan qabul qilinadi; ushbu audit tanlovni qabul qilmaydi.
