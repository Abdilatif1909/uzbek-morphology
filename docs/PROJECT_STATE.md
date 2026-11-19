# Loyiha holati

Bu hujjat yangi sessiya uchun qisqa, faktlarga asoslangan o'tkazma.
Batafsil manba va qarorlar uchun quyidagi xaritaga qarang.

## Maqsad

O'zbek tili morfologiyasini inobatga oladigan dependency parsing
tajribalarini gold UD ma'lumotlarida ilmiy halol, qayta yaratiladigan va
leakage nazoratli tarzda baholash.

## Majburiy ilmiy halollik

- Son, metric, p-value, DOI yoki natijani ixtiro qilmaslik; faqat skript
  outputi/logidan olish.
- Tajriba bajarilmaguncha natija demaslik; planned deb belgilash.
- Avtomatik parser annotationi `silver`; qo'lda tekshirilgani `gold`.
- Faqat gold testda baholash. Testga qarab tuning yoki taqqoslash mumkin emas.
- Raw gold fayllarni o'zgartirmaslik. Derivative fayllar alohida va hash bilan.
- Tashqi faktlar URL/DOI va tekshiruv sanasi bilan keltiriladi.

## Muzlatilgan ma'lumot pinlari

- UzUDT: `170a1b303619b58273b4bc84fe45c241a039101f`.
- UT: `95d31e8a28d999365c5f241d6a2731745ce70234`.
- UD tools: `c616a8ce0e2a54af6864157bd747db640cbb281e`.
- HF korpus: `ba08f75ce2680c5fe35921ff45905f8c709db534`.
- HF shard: `train-00025-of-00136.parquet`,
  SHA-256 `c030d26a7aa04b85ed8a1be158ec97b3a354b73fc43d5fa9316e2ecf0eb1c16b`.
- UD r2.19, split `K=5`, seed `42`.

## Split V4 va yakuniy qarorlar

V4 `data\splits\v4\manifest.json` da muzlatilgan:

- UzUDT train: 483.
- UzUDT asosiy test: 197 (`s117`, `s129`, `s130`, `s132` chiqarilgan).
- UT test: 500, train/devga kirmaydi.
- `s110` va `s131` asosiy testda qoladi.
- `s110` → `s438` yaqin juft; `s131` gap darajasida dublikat emas, ammo
  alohida belgilangan flag.
- `s563`/`s566` bitta validation foldda.

Baholash bir xil prediction faylidan ikki variantda:

1. barcha 197 UzUDT test gapi;
2. `s110` va `s131` chiqarilgan 195 gaplik sensitivity variant.

Ikkinchi variantni hisoblash uchun model qayta o'qitilmaydi.

## Registr va tokenizatsiya qarori

- Asosiy tajriba kirishi: `NFC → R1/R2 apostrof normalizatsiyasi → lower()`.
  Bu faqat preprocessing; raw va gold `FORM` o'zgarmaydi.
- Dalil: UzUDT train'da bosh harfli FORM 4/4304 (0,09%) va gap boshi
  0/483; UTda 775/4981 (15,6%) va gap boshi 492/500 (98,4%).
- Registr ablation hozir yo'q. UT robustlik tekshiruvi bir xil, kichik
  harfda o'qitilgan modelni UT asl registrida va lower qilingan kirishda
  baholaydi.
- Yangi gold `FORM` asl registrda: UzUDTning kichik harfli FORM
  amaliyotidan ataylab qilingan yagona registr farqi.
- UzUDT `# text` oldindan tokenizatsiyalangan: verguldan oldin bo'shliq
  49–53% gaplarda. UT va Wikipedia oddiy matn tokenizatsiyasi bilan
  keladi. Asosiy baholash gold token chegarilarida.
- Kelajak qadami: xom matn tokenizerining UzUDT va UT gold
  tokenizatsiyasiga mosligini alohida o'lchash.

Yangi Wikipedia goldning hajmi aniqlangach page/revision guruhlari buzilmay
train/dev/testga bo'linadi. Maqoladagi uch test: UzUDT hikoya, UT
yangilik+badiiy, Wikipedia ensiklopedik.

## Dataset bo'limiga qisqa yozuv

- **UzUDT:** badiiy adabiyot va ta'lim yozuvi; `Genre: fiction academic`.
  Manba: [UzUDT README](https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/tree/170a1b303619b58273b4bc84fe45c241a039101f),
  2026-11-19 tekshirildi.
- **UT:** 500 gap, 250 yangilik va 250 badiiy; `Genre: news fiction`.
  Manba: [UT README](https://github.com/UniversalDependencies/UD_Uzbek-UT/tree/95d31e8a28d999365c5f241d6a2731745ce70234),
  2026-11-19 tekshirildi.
- **Wikipedia V3:** asosan Arts/Culture (414), Science (241), Geography
  (147); register Academic (475) va Educational (275). Labelar avtomatik,
  qo'lda tasdiqlanmagan.

## Bajarilgan bosqichlar

- UD r2.19 manba/reviziya pinlari va LF reproduktivligi.
- Apostrof normalizatsiyasi va auditlari.
- V4 split, leakage va containment nazorati.
- Registr/domen hisob auditi (`results/case_domain_audit.json`).
- Baseline va evaluation protokoli tayyor.
- Kuchli kompyuter setup, GPU diagnostics va smoke test qo'shildi.

## Qolgan/open masalalar

- Yangi gold hajmi va train/dev/test nisbatlari.
- PyTorch/CUDA versiyasi rasmiy selector va haqiqiy GPU bo'yicha pinlanadi.
- Parser tanlash, pilot annotatsiya, parser o'rnatish va training hali
  boshlanmagan; faqat keyingi tasdiqdan so'ng.
- Gold annotation hajmi va QA rejimi pilot natijasidan keyin.
- Windows/Linux cross-platform test hali bajarilmagan.

## Hujjatlar xaritasi

- [data_sources.md](data_sources.md): URL, commit, hash, environment.
- [decisions.md](decisions.md): tasdiqlangan va ochiq qarorlar.
- [split_protocol.md](split_protocol.md): split va leakage protokoli.
- [baseline_plan.md](baseline_plan.md): model, seed, evaluation rejasi.
- [case_domain_audit.md](../results/case_domain_audit.md): registr/domen hisoblari.
- [README_RUN.md](../README_RUN.md): ko'chirish va qayta yaratish buyruqlari.
- [pilot_protocol.md](pilot_protocol.md) va [annotation_plan.md](annotation_plan.md):
  faqat tasdiqdan keyingi annotatsiya bosqichi.
