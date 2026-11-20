# Loyiha qoidalari

## Majburiy manbalar

Ishni boshlashdan oldin quyidagi hujjatlarni o'qing va muzlatilgan
qarorlarni saqlang:

- [Loyiha holati](docs/PROJECT_STATE.md)
- [Ishga tushirish va qayta yaratish](README_RUN.md)
- [Qarorlar jurnali](docs/decisions.md)
- [Copilot ko'rsatmalari](.github/copilot-instructions.md)

## Ma'lumot va qayta yaratish

- `data/raw` treebank klonlarini va Git'dan tashqaridagi ma'lumot
  fayllarini qo'lda o'zgartirmang. Ma'lumotlarni faqat skriptlar va
  pinlangan commitlar orqali yarating.
- Hash yoki manifest mos kelmasa, to'xtang; faylni qo'lda tuzatmang.
- Mavjud papka tuzilishini o'zgartirmang; mavjud faylni ruxsatsiz
  ustidan yozmang.
- Testdan model tanlash, tuning yoki taqqoslash uchun foydalanmang.
  Yakuniy test faqat oxirida, bir marta bajariladi.
- Tasdiqsiz keyingi bosqichga o'tmang. Parser o'rnatish, o'qitish va
  pilot annotatsiyasi alohida tasdiq talab qiladi.
- Global dasturlarni o'rnatmang; PyTorch o'rnatishdan oldin foydalanuvchi
  tasdig'ini oling.
- Buzuvchi Git buyruqlarini (`reset --hard`, `clean`, force push)
  ruxsatsiz ishlatmang. Repozitoriydan tashqarida fayl yaratmang.

## Ilmiy halollik

- Raqamlar, versiyalar, natijalar, metrikalar, litsenziyalar va SHA'larni
  to'qimang; ularni haqiqiy fayl, log yoki rasmiy manbadan tekshiring.
- Bajarilmagan ishni natija emas, reja deb belgilang.
- Avtomatik annotatsiya `silver`, qo'lda tekshirilgani `gold` bo'lsin.
- Faqat gold test to'plamida baholang; test ma'lumotidan tuning uchun
  foydalanmang.
- Tashqi faktlarga URL yoki DOI va tekshirilgan sanani ko'rsating.

## Ish yuritish

- Har safar bitta bosqich bajaring; bosqich yakunida to'xtab, tasdiqni
  kuting.
- Har bosqich hisobotida buyruqlar, natija, tekshirilmagan jihatlar va
  xavflarni qisqa qayd eting.
- Javob va hujjatlarni o'zbek tilida, lotin yozuvida yozing; inglizcha
  texnik atamalar mumkin, boshqa yozuvlardan foydalanmang.
- Python 3.11+, Windows PowerShell, loyiha ildiziga nisbiy yo'llar,
  takrorlanuvchi kod va pinlangan bog'liqliklarga amal qiling.
