# Manual-first pilot protokoli

Holat: pilot material tayyor; qo'lda annotatsiya hali boshlanmagan.
Annotation vositasi o'rnatilmagan. r2.19 split alohida yaratilgan;
pilot unga kiritilmagan.

## Namuna va fayllar

Pilot V3 namunasidan seed `42` bilan tanlangan. Har gap boshqa hujjatdan,
8–25 tokenli, lotin yozuvida, `apos_flag=false` va normalized UzUDT/UT
gaplari bilan exact yoki character 3-gram Jaccard `>= 0.85` yaqin
kesishuvsiz. Taqqoslashda 1 184 ta normalized treebank gapi ishlatildi.
V3 namunasidagi 1 000 gapdan ushbu mezonlarga mos 672 gap va 215 hujjat
topildi; 30 hujjatdan bittadan gap tanlandi. 30 tanlangan gapning token
soni 8–21 oralig'ida.

Oldingi audit qaydida 671 nomzod yozilgan edi. Joriy hisob aynan
`src/extract_sentences.py` dagi tokenizer regexi bilan qayta bajarildi
va 672 chiqdi; ushbu pilot 672 soniga asoslandi. R2 flagli 2 gap
namunadan chiqarildi. Exact/near treebank kesishuviga ega gap topilmadi.

* [pilot30_skeleton.conllu](../data/pilot/pilot30_skeleton.conllu):
  token ID va FORM saqlanadi, qolgan CoNLL-U ustunlari `_`. Har gapda
  HF document ID, shard, dataset revision commiti va sentence index
  metadata sifatida bor.
* [annotation_time_log.csv](../data/pilot/annotation_time_log.csv):
  30 `sent_id` uchun start/end time, elapsed seconds, note va noaniq UD
  qarori maydonlari.

Bu HF pilot namunasida Wikipedia sahifa nomi, page revision ID yoki
permalink attributioni yo'q; saqlangan dataset revisioni Wikipedia
revisioni emas. Shuning uchun fayllar pipeline va ichki annotatsiya
jarayoni uchun; ochiq tarqatiladigan gold dataset emas.

[Annotatsiya qo'llanmasi v0](annotation_guideline_v0.md) UzUDT r2.19
train misollariga asoslanadi; noaniq holatlarni jurnalga yozing.

## ConlluEditor tayyorligi

2026-11-19: `java` PATH'da topilmadi, `JAVA_HOME` bo'sh va tekshirilgan
standart Java kataloglari hamda JavaSoft registry kalitlarida runtime
topilmadi. Boshqa joyda runtime yo'qligi to'liq isbotlanmagan.
ConlluEditor o'rnatilmadi; round-trip va arxiv SHA-256 tekshirilmadi.

Keyingi qadamlar: JRE 17+ mavjudligini `java -version` bilan tekshirish;
kerak bo'lsa foydalanuvchi tanlagan ishonchli manbadan JRE o'rnatish;
[rasmiy 3.1.1 relizini](https://github.com/Orange-OpenSource/conllueditor/releases/tag/V3.1.1)
loyiha tashqarisiga olish va SHA-256 hisoblash; UzUDT train nusxasida
bitta gapni saqlab, asl nusxa bilan bayt va annotation diff qilish.
Pilot skeletini bu sinovda ochmaslik kerak. Litsenziya: BSD 3-Clause
([rasmiy repo](https://github.com/Orange-OpenSource/conllueditor)).

## Ish tartibi

1. Annotator `pilot30_skeleton.conllu` dagi har gapni manual-first
   usulda annotatsiya qiladi. Parser output ko'rsatilmaydi.
2. Har gapni boshlashdan oldin `start_time`, yakunlangach `end_time`
   yoziladi. Tanaffus yoki uzilish bo'lsa, `notes` ichida qayd etilib,
   `elapsed_seconds` dan chiqariladi.
3. `unclear_ud_decision` maydonida noaniq hodisa, mumkin bo'lgan UD
   qarorlari va hal qilish uchun kerakli qo'llanma savoli yoziladi.
4. Qo'llanmadagi bo'shliq topilsa, tegishli UD misoli, qoida nomi va
   qo'shilishi kerak bo'lgan izoh qayd etiladi; annotation avtomatik
   o'zgartirilmaydi.

## Hisoblash

Gap bo'yicha elapsed time `end_time - start_time` dan tanaffus/uzilish
vaqtini ayirib olinadi. Hisobotda jami faol vaqt, gap boshiga mean va
median soniya, token boshiga faol vaqt, token soni taqsimoti va
hal qilinmagan UD savollari toifalar bo'yicha sanaladi. Qo'llanma
bo'shliqlari uchun har bir masala tavsifi, tegishli qoida va talab
qilingan aniqlik qayd qilinadi. Noaniq qarorlar yakunlangan, unresolved yoki
qo'llanma yangilanishi kerak deb belgilanadi.

Ushbu 30 gap vaqt va qo'llanma ehtiyojini o'lchash uchun; annotation
sifati yoki model sifati bo'yicha statistik xulosa bermaydi.
Inter-annotator agreement o'lchanmaydi, chunki hozir ikkinchi annotator
belgilanmagan. Pilotdan keyin gold hajmi, QA ulushi va annotatorlar
tarkibi alohida tasdiqlanadi.
