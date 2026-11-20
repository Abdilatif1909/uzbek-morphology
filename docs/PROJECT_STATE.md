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
- Tier 1 baseline'lar 5-fold validation va final testda baholandi; run ID
  `tier1-v4-b6490ec03be4-seed42-fix1`. CV'da 25 run, noto'g'ri daraxtlar 0;
  final hisobotlarida ham barcha ko'rinishlarda noto'g'ri daraxtlar 0.
  [CV hisoboti](../results/baselines/tier1_validation_tier1-v4-b6490ec03be4-seed42-fix1.md),
  [final natijalar](../results/baselines/) va
  [batafsil reja/natijalar](baseline_plan.md).
- Tier 1 gold UPOS va gold UPOS+FEATS sharoitlari oracle-input nazorati;
  predicted morphology natijasi emas. Testdan tuning qilinmagan.
- Tier 1 post-hoc tahlili yakunlandi: saqlangan bashoratlardan 24 juftlangan
  bootstrap/randomization taqqoslashlari, faqat CV validation'dagi RQ2
  DEPREL LAS va FEATS ablation, hamda UT/UzUDT FEATS tavsifiy sanog'i.
  [Post-hoc hisobot](../results/baselines/tier1_extended_analysis_tier1-v4-b6490ec03be4-seed42-fix1.md),
  [UT FEATS diagnostikasi](../results/baselines/ut_feats_diagnostic_v4.md).
  Juftlangan test taqqoslashlarida saqlangan prediction score'lari
  ishlatildi va test CoNLL-U qayta ochilmadi. Alohida UT FEATS sanog'i
  uchun UT test ataylab faqat o'qildi; baholash/tuning qilinmadi. RQ2 fold
  natijalari saqlangan CV sentence score'lari bilan tengligi tekshirildi.
- Qo'shimcha CV-only tadqiqiy tahlilda gold UPOS + Case LAS 31.42%,
  gold UPOS + Case + VerbForm LAS 32.47%, to'liq FEATS LAS 32.51% bo'ldi;
  bu sharoitlar oldindan muzlatilmagan va baseline emas. Muzlatilgan
  `tier1_policy.json` SHA-256 o'zgarmagan.
  [CV follow-up](../results/baselines/tier1_cv_followup_v1.md).
- UT DEPREL tavsifiy sanog'ida UzUDT train bilan 28 ta base-DEPREL umumiy,
  UzUDT train'dagina 4 ta, UT'dagina 1 ta yorliq bor; UT'dagi 5930 tokenning
  1 tasi train'da uchramagan yorliqqa ega. UT faqat shu sanash uchun o'qildi,
  model baholash yoki tuning bajarilmadi.
  [UT DEPREL diagnostikasi](../results/baselines/ut_deprel_diagnostic_v4.md).
- Final hisobot yozilgandan keyin CLI summary xatosi tuzatildi; final
  ma'lumotlar CLI tuzatishidan so'ng qayta ochilmadi. Birinchi to'liq
  urinish fayl nomi to'qnashuvi bilan to'xtagan, yakuniy run esa foydalanuvchi
  tasdig'idan keyin bajarilgan.
- Tier 2/3 siyosati foydalanuvchi tomonidan 2026-11-20 da tasdiqlanib
  muzlatildi. [Mashina-o'qiydigan siyosat](tier23_policy.json) SHA-256:
  `bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`.
  UDPipe 1 pipeline sinovi va CV to'rt sharoitda o'tdi. 5 seed'lik xarajat
  taxmini 16.6825 soat bo'lgani, seed argumenti yo'qligi va fold-1
  takroriy bashoratlari aynan teng chiqqani sabab bir konfiguratsiya/fold/
  sharoitga bitta run bajarildi: 240 fit. Barcha 483 validation gap bo'yicha
  noto'g'ri daraxtlar 0; tanlangan konfiguratsiyalar va UAS/LAS
  [CV hisobotida](../results/tier23/udpipe1/cv_v1.md), batafsil natijalar
  [JSON hisobotida](../results/tier23/udpipe1/cv_v1.json). Final test
  ochilmadi. Stanza `1.15.1` pinned commitda alohida venv'ga o'rnatilgan;
  pipeline sinovi va CV hali bajarilmadi. SuPar o'rnatilmadi.
  Final test alohida yozma tasdiqni talab qiladi.
- Windows venv GPU pinlari: PyTorch `2.15.0+cu134`, torchvision
  `0.29.2+cu134`; RTX 5070 `sm_120` tekshiruvi o'tgan. Tier 1 hisoblari CPU'da.

## Qolgan/open masalalar

- Yangi gold hajmi va train/dev/test nisbatlari.
- Stanza pipeline sinovi va CV, so'ng SuPar o'rnatish/pipeline sinovi va
  CV qolgan. Ular muzlatilgan siyosatdagi tartib bilan bajariladi.
  Final test alohida yozma tasdiqsiz ochilmaydi.
- Gold annotation hajmi va QA rejimi pilot natijasidan keyin.
- Windows/Linux cross-platform test hali bajarilmagan.
- Tier 2/3 runtime, input sharoitlari va Windows/Blackwell mosligi
  pipeline sinovlarida aniqlanishi kerak; siyosatdagi pinlarni o'zgartirish
  yangi versiya va asoslashni talab qiladi.

## Hujjatlar xaritasi

- [data_sources.md](data_sources.md): URL, commit, hash, environment.
- [decisions.md](decisions.md): tasdiqlangan va ochiq qarorlar.
- [split_protocol.md](split_protocol.md): split va leakage protokoli.
- [baseline_plan.md](baseline_plan.md): model, seed, evaluation rejasi.
- [case_domain_audit.md](../results/case_domain_audit.md): registr/domen hisoblari.
- [README_RUN.md](../README_RUN.md): ko'chirish va qayta yaratish buyruqlari.
- [pilot_protocol.md](pilot_protocol.md) va [annotation_plan.md](annotation_plan.md):
  faqat tasdiqdan keyingi annotatsiya bosqichi.
