# Journal check (ACM TALLIP)

Yangilangan: 2026-12-21. Har fakt yonida manba va tekshirish darajasi:

- **[F]** — foydalanuvchi 2026-12-21 da tekshirgan va taqdim etgan; agent sahifani
  alohida ochmagan.
- **[A]** — agent 2026-12-21 da rasmiy manbaning o'zini ochib tekshirgan.
- **[Q]** — faqat qidiruv tizimi parchasi orqali ko'rilgan (2026-12-21); rasmiy sahifa
  avtomatik so'rovga HTTP 403 qaytargan, shuning uchun sahifaning o'zi o'qilmagan.
- **[T]** — tasdiqlanmagan / topilmadi.

ACM sahifalari (`dl.acm.org`, `tallip.acm.org`, `www.acm.org/publications/...`)
2026-12-21 da avtomatik so'rovlarga (curl va web-fetch) HTTP 403 qaytardi. [Q] belgili
faktlarni brauzerda qo'lda tasdiqlash kerak.

## 1. Indekslash va kvartil

| Ko'rsatkich | Qiymat | Manba | Daraja |
|---|---|---|---|
| Scopus CiteScore | Computer Science (General): Q2, #94/233 | peeref.com (aniq URL berilmagan) | [F] |
| SJR | Q2, Computer Science (miscellaneous) | researcher.life (aniq URL berilmagan) | [F] |
| WoS JCR | Computer Science, Artificial Intelligence (SCIE): Q3 | letpub (aniq URL berilmagan) | [F] |
| Scopus Active | Scopus Sources May 2026 Excel faylida Active (`docs/ext_list_May_2026.xlsx`; master_prompt'dagi qayd) | foydalanuvchi fayli | [F] |

Eslatma: kvartillar uchinchi tomon saytlaridan; Scopus/Clarivate'ning o'z sahifasi
tekshirilmagan [T]. CiteScore/SJR/JCR yili ko'rsatilmagan [T].

## 2. Open access va APC

| Fakt | Qiymat | Manba | Daraja |
|---|---|---|---|
| ACM to'liq open access | 2026-01-01 dan | https://www.acm.org/publications/policies/policy-on-geographic-apc-waivers-and-discounts | [F] |
| Jurnal APC (subsidiyalangan) | $950 (kamida bitta ACM/SIG a'zosi bor) / $1,450 (a'zo yo'q) | o'sha sahifa | [F]; qidiruv parchasida ham shu raqamlar [Q] |
| Lower-middle income chegirmasi | $475 / $725 (50%) | o'sha sahifa | [Q] |
| To'liq waiver sharti | EIFL va Research4Life kelishuvlaridagi mamlakatlardagi corresponding author: 100% waiver; avtomatik, qabul qilingandan keyin, corresponding author mamlakati bo'yicha | o'sha sahifa | [F], [Q] |
| O'zbekiston | EIFL ro'yxatida, 100% waiver; shart: corresponding author O'zbekistondagi muassasada | https://www.acm.org/publications/policies/full-waiver-countries | [F]; qidiruv parchasida "Uzbekistan · Yes" [Q] |

## 3. TALLIP muallif ko'rsatmalari

Rasmiy sahifa: https://dl.acm.org/journal/tallip/author-guidelines (HTTP 403; to'liq
o'qilmagan).

| Talab | Qiymat | Manba | Daraja |
|---|---|---|---|
| Abstract | 150–200 so'z; qisqa, to'liq gaplar; maqsad, natijalar xulosasi va xulosa; birinchi shaxs, display matematika va iqtiboslarsiz | TALLIP author guidelines | [Q] |
| Kalit so'zlar | "Additional Keywords and Phrases"; umumiy (computer, system, automatic) va xususiy atamalar/qisqartmalardan qochish | TALLIP author guidelines | [Q] |
| Kalit so'zlar soni | aniq son TALLIP sahifasida ko'rinmadi (TALLIP'ga xos bo'lmagan ACM hujjatida "up to 5") | — | [T] |
| CCS concepts | ACM umumiy qoidasi: 2 sahifadan uzun maqolalar uchun majburiy | ACM umumiy ko'rsatmasi | [Q] |
| Mavzu | Osiyo yoki kam resursli til yoki nutqni qayta ishlashga oid bo'lishi shart | TALLIP author guidelines | [Q] |
| Sahifa/so'z chegarasi | topilmadi | — | [T] |
| Review rejimi (single/double-blind) | topilmadi | — | [T] |
| Data/code availability talabi | topilmadi | — | [T] |
| Topshirish tizimi | TALLIP submission site (special issue CfP PDF'larida tilga olingan); aniq URL tekshirilmagan | dl.acm.org pb-assets CfP PDF | [Q] |
| LaTeX klassi | `acmart`, format `acmsmall` (TALLIP ro'yxatda); `\acmJournal{TALLIP}` | acmart v2.22 (2026/11/24), `acmart.dtx` 326–336, 2268–2271 qatorlar: https://mirrors.ctan.org/macros/latex/contrib/acmart/acmart.dtx | [A] |
| acmart parametrlari | `review` (qator raqamlari), `screen`, `anonymous` (mualliflarni yashirish) mavjud; TALLIP qaysi birini talab qilishi topilmadi | `acmart.dtx` 419–425 qatorlar | [A] parametrlar; [T] TALLIP talabi |

## 4. Ochiq qolganlar

- TALLIP sahifa chegarasi, review rejimi, data availability talabi va kalit so'zlar soni —
  rasmiy sahifani brauzerda ochib tasdiqlash kerak.
- Kvartillarni Scopus (scopus.com/sources) va Clarivate JCR'ning o'zida tasdiqlash.
- APC va waiver: ACM sahifalarini brauzerda qayta tasdiqlash (avtomatik so'rov 403).
