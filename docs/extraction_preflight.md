# 2-bosqich: dastlabki yozuv tekshiruvi

Holat: **qisman**, 2026-11-19. Quyidagi sonlar mavjud raw CoNLL-U
fayllarini o'qib hisoblangan; raw fayllar o'zgartirilmagan. Harflar soni
CoNLL-Uning oddiy token IDlari `FORM` ustunidagi belgi uchrashlari;
punktuatsiya soni `UPOS=PUNCT` tokenning butun `FORM` qiymati; yozuv
tasnifi `# text` ustunidagi Unicode LATIN/CYRILLIC harf nomlariga asoslangan.

## Apostrofga o'xshash belgilar

| Kod nuqta | UzUDT | UT |
|---|---:|---:|
| U+0027 | 318 | 0 |
| U+0060 | 1 | 0 |
| U+02BB | 611 | 672 |
| U+02BC | 8 | 52 |
| U+2018 | 4 | 0 |
| U+2019, U+00B4, U+02C8 | 0 har biri | 0 har biri |

U+00F6 token shaklida UzUDTda 4, UTda 0 marta uchradi. `# text` bo'yicha
UzUDTning 684 va UTning 500 gapi lotin deb tasniflandi; kirill yoki aralash
deb tasniflangan gap topilmadi. Bu `# text`dagi Unicode harf nomlari bo'yicha
hisob, tilning haqiqiyligini yoki barcha yozuv nuqsonlari yo'qligini
tasdiqlamaydi.

## Tinish belgisi sifatida belgilangan token shakllari

| FORM | UzUDT | UT |
|---|---:|---:|
| `.` | 517 | 452 |
| `,` | 524 | 232 |
| `-` | 182 | 75 |
| `:` | 39 | 3 |
| `;` | 11 | 1 |
| `?` | 43 | 23 |
| `!` | 40 | 12 |
| `(` / `)` | 3 / 3 | 1 / 1 |
| `«` / `»` | 23 / 21 | 0 / 0 |
| `‹` / `›` | 40 / 40 | 0 / 0 |
| `“` / `”` | 0 / 0 | 16 / 16 |
| `–` / `—` | 23 / 3 | 6 / 6 |
| `…` / `..` | 1 / 0 | 15 / 1 |
| `<` / `>` / `_` | 30 / 14 / 12 | 0 / 0 / 0 |
| `biri` / `kelolmaydi` | 1 / 1 | 0 / 0 |

Bu jadval UPOS qiymatini aks ettiradi; oxirgi satr tokenlarining tabiiy
punktuatsiya ekanini tasdiqlamaydi.

## Qaror va bajarilmagan ishlar

- Foydalanuvchi tanlovi: kirill va aralash gaplar alohida belgilansin;
  asosiy namuna lotin bo'lsin. Transliterator tanlanmagan.
- Treebanklarda bir nechta apostrof varianti borligi normalizatsiyani asoslaydi,
  ammo barcha apostroflarni kontekstsiz bitta belgiga almashtirish o'/g'
  bilan boshqa apostrof vazifalarini aralashtirishi mumkin. Amaliy qoida,
  xom matnni saqlash va ta'siri hali namunalarda tekshirilmagan.
- Wikipedia/Digital haqiqiy hujjatlari, sahifa sarlavhasi/URL atribusiyasi,
  gap ajratish xatolari, leakage va namunaviy filtr sonlari tekshirilmagan:
  serverga kirishdagi xatolar [reja](external_corpus_plan.md)da qayd etilgan.
- `pyarrow` 26.0.1 ning Parquet DLL importi muvaffaqiyatsiz tugadi;
  loyiha `venv`ida 23.0.1 o'rnatilib, `pyarrow.parquet` importi tekshirildi.

## Foydalanuvchi taqdim etgan fayllar kelib chiqishi

### 2026-11-19: reviziyalar qayta solishtirildi

Tanlangan reviziya `ba08f75ce2680c5fe35921ff45905f8c709db534`.
Lokal `00025` va `00030`
fayllarining hajmi va SHA-256 qiymati aynan ushbu reviziyaga mos keldi;
ular pastdagi eski `7bf3ad4047159a64d78d9266e2a52e94b9b06a3e` reviziyasiga
mos emas. [Tanlangan reviziya fayl metadatasi](https://huggingface.co/api/datasets/Digitaluz/uzbek-language-corpus/tree/ba08f75ce2680c5fe35921ff45905f8c709db534/data?recursive=false&limit=200)
va pastdagi eski API ro'yxati bilan taqqoslandi.

| Fayl | Hajm (bayt) | SHA-256 | Reviziya |
|---|---:|---|---|
| `train-00025-of-00136.parquet` | 130247333 | `c030d26a7aa04b85ed8a1be158ec97b3a354b73fc43d5fa9316e2ecf0eb1c16b` | `ba08f75ce2680c5fe35921ff45905f8c709db534` |
| `train-00030-of-00136.parquet` | 125604190 | `2dfe8ef4710c3446c0c5378c532bdfcc12836b0aa27aa4eb5f4a9b9625775d96` | `ba08f75ce2680c5fe35921ff45905f8c709db534` |

| Ko'rsatkich | Version 1: eskirgan `7bf3ad4047159a64d78d9266e2a52e94b9b06a3e` | Version 1.1.1: `ba08f75ce2680c5fe35921ff45905f8c709db534` |
|---|---:|---:|
| Hujjat | 5,638,325 | 5,637,393 |
| So'z | 6,072,581,063 | 6,062,316,993 |
| Parquet fayl | 136 | 136 |
| Karta hajmi | 16.3 GB | 16.2 GB |
| Wikipedia hujjat | 122,798 | 122,764 |
| Wikipedia so'z | 31,344,026 | 31,339,440 |

[Tanlangan reviziya kartasi](https://huggingface.co/datasets/Digitaluz/uzbek-language-corpus/blob/ba08f75ce2680c5fe35921ff45905f8c709db534/README.md)
hajmni 16.2 GB deb ko'rsatadi; API fayl o'lchamlari yig'indisi
16,194,519,297 bayt. API ro'yxatlaridagi barcha 136 fayl nomi bir xil,
ammo ularning har biri uchun hajm va SHA-256 o'zgargan.
Avval shu lokal fayllar uchun sanalgan Wikipedia/Digital sonlari endi
aynan tekshirilgan reviziya shardlari bilan bog'lanadi; butun dataset yoki
filtr soni sifatida talqin qilinmasin.

Foydalanuvchi keyingi ishlarda `ba08f75ce2680c5fe35921ff45905f8c709db534`
reviziyasini pin qilishni tanladi; extraction hali boshlanmagan.
Har ikki lokal faylda faqat Parquet schema ustunlari qayta o'qildi: sarlavha,
sahifa nomi yoki URL uchun alohida ustun yo'q. Bu tekshiruv haqiqiy matndan
manbani tiklash mumkin yoki mumkin emasligini isbotlamaydi.

### Oldingi tekshiruv qaydi

Quyidagi yozuv **eskirgan Version 1** bilan tarixiy solishtirishdir.
Foydalanuvchi bergan `00025` va `00030` fayllari o'qildi. Lokal fayllarda
`source == "Wikipedia"` va `format_origin == "Digital"` uchun mos ravishda
7,797 va 8,016 hujjat sanaldi. Bu sonlar **faqat taqdim etilgan fayllar**
uchun; ular eski reviziya emas, yuqoridagi tanlangan reviziyaga mos.

| Shard | Lokal bayt | API bayt | Lokal SHA-256 | API LFS SHA-256 |
|---|---:|---:|---|---|
| 00025 | 130247333 | 130305215 | `c030d26a7aa04b85ed8a1be158ec97b3a354b73fc43d5fa9316e2ecf0eb1c16b` | `d04def60b6011f619c5535287214336e86c0ac0c795e4f6afd1658646b883471` |
| 00030 | 125604190 | 125640011 | `2dfe8ef4710c3446c0c5378c532bdfcc12836b0aa27aa4eb5f4a9b9625775d96` | `8b7b7a5af05dfa904ea83a5674accbbcb0318fc92f5e9566a5f9237b2efbc121` |

API: [qayd etilgan korpus reviziyasidagi fayl metadatasi](https://huggingface.co/api/datasets/Digitaluz/uzbek-language-corpus/tree/7bf3ad4047159a64d78d9266e2a52e94b9b06a3e/data?recursive=false&limit=200),
2026-11-19 kuni tekshirildi. Yo'llar qayta taqdim etilgach, lokal fayllar
hashlari qayta hisoblandi va nomuvofiqlik saqlanib qoldi. Foydalanuvchi
tasdiqlangan nusxadan foydalanishni tanlagan, shu sababli bu fayllardan
gap namunalari ishlab chiqarilmadi.
