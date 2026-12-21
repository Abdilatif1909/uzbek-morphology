# Maqola skeleti (ACM acmart, acmsmall)

- `main.tex` — skelet; matnda faqat qarorlarda qayd etilgan faktlar, qolgani TODO.
- `refs.bib` — faqat 2026-12-21 da rasmiy sahifadan tekshirilgan manbalar
  (har yozuv ustida URL).
- `make_tables.py` — barcha jadvallarni saqlangan natija JSON'laridan yaratadi;
  kirishlar SHA-256 si `tables/sources.json` ga yoziladi.

Jadvallarni qayta yaratish (loyiha ildizidan):

```
.\venv\Scripts\python.exe paper\make_tables.py
```

Kompilyatsiya uchun TeX distributivi va `acmart` klassi kerak (bu mashinada
o'rnatilmagan; global o'rnatilmagan). Masalan: `latexmk -pdf main.tex`.

Tekshirilmagan: ACM TALLIP'ning amaldagi muallif ko'rsatmalari
(`docs/journal_check.md`, 0-bosqich bajarilmagan).
