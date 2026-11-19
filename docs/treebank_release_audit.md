# Raw treebank releasini taqqoslash

Tekshiruv sanasi: 2026-11-19. Raw fayllar va treebank Git klonlari
o'zgartirilmagan.

## Klonlar va UD relizi

Universal Dependencies rasmiy [release sahifasi](https://universaldependencies.org/download.html)
v2.18 relizini 2026-05-15, v2.19 relizini 2026-11-15 deb ko'rsatadi.
Shu sababli tekshiruv kuni v2.19 eng so'nggi UD relizi bo'lgan; loyiha
klonlarida undan oldingi treebank fayllari bor.

| Treebank / split | Lokal commit | `r2.18` tag commit | Lokal CoNLL-U blob | `r2.18` CoNLL-U blob | Mos |
|---|---|---|---|---|---|
| UzUDT train | `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9` | `170a1b303619b58273b4bc84fe45c241a039101f` | `a4fab70b8a1cf58a1166526ce555347a73f33cc4` | `a4fab70b8a1cf58a1166526ce555347a73f33cc4` | Ha |
| UzUDT test | `186b97a5fbc6d06ed22f8d941bd45c30c5528bc9` | `170a1b303619b58273b4bc84fe45c241a039101f` | `8b3a93a226330dec197c137a40aec607686a65c4` | `8b3a93a226330dec197c137a40aec607686a65c4` | Ha |
| UT test | `65cbf83058a121826ca30cd3bb33e6c48bec81a9` | `7e326ddd6e911273d0d477eb222a3a584bd8e7f2` | `9bd4b39c1133cdf411c3d90f50b519e841f21a17` | `9bd4b39c1133cdf411c3d90f50b519e841f21a17` | Ha |

Lokal train/test CoNLL-U fayllari `r2.18` tagidagi mos fayllarga Git blob
darajasida aynan teng. Lokal klonlarning HEAD commitlari tag commitlari bilan aynan bir xil emas,
lekin ma'lumot fayli bir xil blob.

README history:

* UzUDT README changelogida `2025-10-01 v2.16` ni initial release deb
  yozadi; machine-readable metadata esa `Data available since: UD v2.17`
  deydi. Bu ikki satr reliz tarixini ifodalaydi; lokal fayl snapshoti
  qaysi release tagiga mosligini blob solishtiruvi bilan aniqlash mumkin.
* UT README changelog va metadata `UD v2.15` initial release/data since
  deb ko'rsatadi. UT CoNLL-U test fayli 2.18 tagida ham aynan bir xil.

## UzUDT test: UD 2.17 (UDPipe 2 modeli) va lokal 201 gap

Lokal `uz_uzudt-ud-test.conllu` 201 gap; UD `r2.17` tagida 198 gap.
`sent_id` bo'yicha farq:

| Taqqoslash | Faqat shu tomonda |
|---|---|
| Lokal r2.18 snapshotda bor, r2.17 da yo'q | `s199`, `s200`, `s201` |
| r2.17 da bor, lokalda yo'q | Hech biri |

Lokal test faylining `r2.18` test fayli bilan blob aynan teng. `sent_id`
to'plami taqqoslanganda r2.18 da 3 yangi ID (`s199`–`s201`) bor; r2.17
ID'lari olib tashlanmagan. Lekin umumiy 198 ta test ID uchun ham `# text`
qiymatlari r2.17 va r2.18 orasida o'zgargan; demak, butun treebank
yangilanishini faqat uchta yangi gap deb talqin qilib bo'lmaydi. Train
splitida ham 480 ta umumiy `sent_id` bor; ularning `# text` qiymati
o'zgargan, r2.17 dagi 3 ID olib tashlanib, r2.18 da 3 yangi ID
(`s682`–`s684`) qo'shilgan. Bu — matn/metama'lumot yangilanishi
borligining dalili, lekin o'zgarishlarning sababini ushbu tekshiruv
aniqlamadi. UDPipe 2 hisoboti UD 2.17 ma'lumoti va uning test splitida
o'lchangan; shuning uchun 198 soni lokal r2.18 klonini ifodalamaydi.
`s199`–`s201` gaplarining annotation sifati yoki parserga kirgan-kirmagani
alohida aniqlanmagan.

## `# text` o'zgarish turlari: UD 2.17 va 2.18

Taqqoslash usuli: `sent_id` ikkala snapshotda ham mavjud bo'lgan gaplar
uchun `# text` qiymatlari birma-bir solishtirildi. Toifa faqat bitta
o'zgarish amali butun satrlarni tenglashtirganda berildi:

* **Apostrof/belgi almashtirish** — U+0027, U+02BB, U+02BC, U+2018,
  U+2019, U+0060, U+00B4, U+02BD, U+02BE va U+FF07 belgilarini bitta
  belgiga keltirganda satrlar teng.
* **Bo'shliq** — bo'shliqlarni olib tashlaganda satrlar teng.
* **Bosh/kichik harf** — Unicode `casefold` dan keyin satrlar teng.
* **Tinish belgisi** — Unicode tinish belgilarini olib tashlaganda satrlar
  teng.
* **Boshqa** — yuqoridagi yakka o'zgarishlardan biri bilan teng bo'lmagan
  holat; bir nechta o'zgarish aralashgan yoki matnning o'zi almashgan
  holatlar ham shu yerga kiradi. Toifalar o'zaro istisno.

| Split | Umumiy `sent_id` | Apostrof/belgi almashtirish | Bo'shliq | Bosh/kichik harf | Tinish belgisi | Boshqa |
|---|---:|---:|---:|---:|---:|---:|
| UzUDT train | 480 | 0 | 0 | 0 | 0 | 480 |
| UzUDT test | 198 | 0 | 0 | 0 | 0 | 198 |

Shu sababli nol chiqqan toifalar uchun misol yo'q. Quyidagi misollar
`sent_id` bo'yicha solishtirilgan "boshqa" satrlardan o'zgartirishsiz olindi:

### Train: 5 ta "boshqa" misol

| `sent_id` | r2.17 `# text` | r2.18 `# text` |
|---|---|---|
| `s202` | `eng tanish zamondoshlaringni tasvirlash orqali ularga odam boshidan oʻtkazib kelishi mumkin boʻlgan qiyinchiliklarni soʻzlatasan .` | `sen kishilarga kishilik hayotining naqadar rango-rang va egri - to'g'riligini aytib berasan .` |
| `s203` | `odamlar senda aks etgan quvonch va qaygʻu , baxt va qayg'ularning tasirida ba'zan shodlanib kulsa , baʻzan azoblanib achchiq yosh toʻkadi .` | `sen oʻz sahnangda har xil odamlarni rol o'ynatib , ularga yurakni larzaga soladigan komediya va tragediyilarni o'ynatasan .` |
| `s204` | `sen — uzoq oʻtmish , shuningdek odmillab oʻtayotgan tunu kun .` | `necha ming yil burun yashagan kishilarni tilga kirgizib , ularning hissiyotli holda suratlarini chizasan .` |
| `s205` | `sen — cheki yoʻq kelajak .` | `eng tanish zamondoshlaringni tasvirlash orqali ularga odam boshidan oʻtkazib kelishi mumkin boʻlgan qiyinchiliklarni soʻzlatasan .` |
| `s206` | `nafis varaqlardan bitilgan kitob agar bir yelkanli kemaga yelkan qilinsa , sen o'qurmanlaringni shu kemaga solib , cheksiz vaqt oqimlarida erta-yu - kech sayr qildirasan .` | `odamlar senda aks etgan quvonch va qaygʻu , baxt va qayg'ularning tasirida ba'zan shodlanib kulsa , baʻzan azoblanib achchiq yosh toʻkadi .` |

### Test: 5 ta "boshqa" misol

| `sent_id` | r2.17 `# text` | r2.18 `# text` |
|---|---|---|
| `s1` | `buni sezib qolgan afandi xatning oxiriga yozibdi :` | `Shevalarni saqlash shevasi.` |
| `s2` | `« aziz agʻina , senga yozadigan gaplarim koʻp edi ,` | `Shu paytgacha bizda shevalar böyicha tadqiqotlarda ularning adabiy tildan farqi qancha köp körsatilsa, shuncha ijobiy baholanib kelinmoqda.` |
| `s3` | `biroq nomusni bilmaydigan bir odam yonimda turib xatimni ogʻrilikcha oʻqiyapti » .` | `Aslida bunday tadqiqotlarda biror sheva yoki lahjaning adabiy tildan farqidan oldin umumiyligini körsatib berish kerak.` |
| `s4` | `- afandim , odamni nimaga haqorat qilasiz ,` | `buni sezib qolgan afandi xatning oxiriga yozibdi :` |
| `s5` | `xatingizni kim oʻqibdi ? - debdi haligi odam tikilib .` | `« aziz aka , senga yozadigan gaplarim koʻp edi ,` |

**Muhim ID izohi:** Bir xil `sent_id` bo'yicha solishtirganda barcha umumiy
ID qatorlarining `# text` qiymati farq qiladi. Bu barcha gaplarning matni
almashtirilgan degani emas. ID'ni hisobga olmasdan aynan bir xil `# text`
qiymatlari solishtirilganda, train'da 483 gapdan 356 tasi, test'da esa
eski 198 va yangi 201 gapdan 187 tasi ikki relizda mos keldi. Masalan,
testdagi eski `s1` matni yangi snapshotda `s4` ID'siga ega. Shuning uchun
ID o'zgarishi va matn o'zgarishini alohida ko'rish kerak; yuqoridagi
toifalar jadvali faqat bir xil ID'lardagi `# text` juftlarini qamrab oladi.

## Dalil manbalari

- Rasmiy UD reliz ro'yxati: https://universaldependencies.org/download.html
  (2026-11-19 tekshirildi).
- Treebank README va Git `r2.17` / `r2.18` tags; yuqoridagi pinned
  local commitlar va blob qiymatlari.
- Lokal `sent_id` ro'yxatlarini tegishli tag fayllari bilan taqqoslash;
  fayllar o'qildi, lekin saqlanmadi yoki tahrirlanmadi.
