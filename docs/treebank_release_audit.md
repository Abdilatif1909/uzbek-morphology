# Raw treebank releasini taqqoslash

Tekshiruv sanasi: 2026-11-19. Ushbu dastlabki taqqoslashda raw fayllar
va treebank Git klonlari o'zgartirilmagan. Keyinchalik foydalanuvchi
ruxsati bilan UT kloni r2.19 ga o'tkazildi; yangi pin
[data_sources.md](data_sources.md) da.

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

## UzUDT r2.17 va r2.18: `# text` bo'yicha moslik

Raw CoNLL-U fayllari `r2.17` va `r2.18` Git taglaridan xotirada
solishtirildi; fayllar o'zgartirilmadi. Har bir `# text` qiymatiga
tasdiqlangan R1/R2 apostrof normalizatsiyasi qo'llanib, ketma-ket
bo'shliqlar bitta bo'shliqqa keltirildi va chetdagi bo'shliqlar olib
tashlandi. So'zlar orasidagi bo'shliqlar, harf registri va tinish
belgilari saqlandi. Moslik `sent_id` emas, normallashtirilgan matn
bo'yicha topildi.

Matritsadagi har bir katak ikki split orasidagi bir xil normallashtirilgan
gap nusxalarining birma-bir moslangan sonini bildiradi:

| r2.17 split \ r2.18 split | Train (483) | Test (201) |
|---|---:|---:|
| Train (483) | 356 | 1 |
| Test (198) | 1 | 187 |

Bir xil normallashtirilgan gap har bir relizda train va testda takror
uchragani uchun matritsa kataklarini qo'shish bitta gapni bir necha bor
sanashga olib kelishi mumkin. Butun relizlar bo'yicha 543 gap nusxasi
birma-bir mos keldi; ular 542 noyob normallashtirilgan matndir.

| Butun reliz bo'yicha hisob | r2.17 | r2.18 |
|---|---:|---:|
| Gap nusxalari | 681 | 684 |
| Takroriy matnni bitta deb olgandagi noyob normallashtirilgan matnlar | 680 | 683 |
| Ikki relizda mos kelgan noyob matnlar | 542 | 542 |
| Faqat shu relizda bo'lgan gap nusxalari va matnlar | 138 | 141 |

Mos kelgan yagona takroriy matn guruhi:

| Reliz | Train `sent_id` | Test `sent_id` |
|---|---|---|
| r2.17 | `s440` | `s129` |
| r2.18 | `s443` | `s132` |

Bu duplicate `# text` R1/R2 va bo'shliq normalizatsiyasidan keyin ham
mos. Ikki reliz bo'yicha ID-matn mosligiga yana bir misol: `r2.17`
test `s1` → `r2.18` test `s4`; `r2.17` train `s199` → `r2.18` train
`s202`. To'liq ID mosliklarining hash va ID ro'yxatlari
[uzudt_r217_r218_idmap.csv](../results/uzudt_r217_r218_idmap.csv)
faylida saqlangan; to'liq gap matnlari CSV'ga kiritilmagan.

Shu sababli oldingi "bir xil 480 train va 198 test ID uchun matn
o'zgargan" xulosasi bekor qilinadi: u qayta raqamlangan `sent_id`larni
gap identifikatori deb noto'g'ri qabul qilgan. ID to'plamlaridagi farqlar
faqat ID farqi, yangi yoki o'chirilgan gaplar soni emas. Matn bo'yicha
aniq moslik, olib tashlangan va qo'shilgan matnlar yuqorida alohida
hisoblangan.

UDPipe 2 leakage hisobida r2.18 testdan `s132` chiqarilgandan keyin
r2.17 train/dev manba to'plami bilan normallashtirilgan matn kesishuvi
0/200. `s132` testda qolsa, kesishuv 1/201 (`s132` ↔ r2.17 train `s440`).
r2.18 train bilan r2.17 train/dev manba to'plamining kesishuvi 356/483;
bu oxirgi 10% ichki dev bo'linishini ham qamrab olgan manba to'plamidagi
kesishuvdir.

## r2.18 va r2.19: matn va annotation taqqoslash

Rasmiy treebank repolari vaqtinchalik, loyiha tashqarisidagi klonlarda
tekshirildi. Raw klonlar o'zgartirilmadi. `# text` uchun R1/R2
normalizatsiyasi va ketma-ket bo'shliqlarni birlashtirish ishlatildi;
harf registri saqlandi. Gaplar `sent_id` bilan emas, normallashtirilgan
matn bilan juftlandi. Token maydonlari juftlangan gaplardagi integer ID
bo'yicha taqqoslandi.

| Treebank / split | r2.18 tag commit | r2.19 tag commit | r2.18 / r2.19 gap | Matn bo'yicha mos | Olib tashlangan / qo'shilgan | Annotation o'zgargan gap | FORM / LEMMA / UPOS / FEATS / HEAD / DEPREL o'zgargan token |
|---|---|---|---:|---:|---:|---:|---|
| UzUDT train | `170a1b303619b58273b4bc84fe45c241a039101f` | `170a1b303619b58273b4bc84fe45c241a039101f` | 483 / 483 | 483 | 0 / 0 | 0 | 0 / 0 / 0 / 0 / 0 / 0 |
| UzUDT test | `170a1b303619b58273b4bc84fe45c241a039101f` | `170a1b303619b58273b4bc84fe45c241a039101f` | 201 / 201 | 201 | 0 / 0 | 0 | 0 / 0 / 0 / 0 / 0 / 0 |
| UT test | `7e326ddd6e911273d0d477eb222a3a584bd8e7f2` | `95d31e8a28d999365c5f241d6a2731745ce70234` | 500 / 500 | 500 | 0 / 0 | 44 | 0 / 0 / 0 / 0 / 0 / 47 |

UzUDT uchun r2.19 tagi r2.18 bilan ayni commitga ishora qiladi; ikkala
splitda gap yoki token annotation farqi topilmadi. UT'da 44 gapning 47
tokenida `DEPREL` o'zgargan: 45 ta `obl` → `nmod` va 2 ta
`obl` → `advcl` (sent_id `10`, token `11`; sent_id `39`, token `5`).
Oldingi hisobotdagi 47 ta `obl` → `nmod` xulosasi noto'g'ri edi.
`FORM`, `LEMMA`,
`UPOS`, `FEATS` va `HEAD` farqi topilmadi. Bu upstream r2.19 farqi;
lokal raw fayllarga tuzatish kiritilmagan.

## r2.17/r2.18 mos kelmagan matnlarning yaqin juftlari

R1/R2 normalizatsiyasi va whitespace collapse'dan so'ng matn bo'yicha
aniq mos kelmagan noyob gaplar 138 ta r2.17 va 141 ta r2.18 matnidan
iborat. Har bir reliz ichidagi takror matnlar bitta noyob matn sifatida
qaraldi. Harf registrini saqlagan character 3-gram Jaccard similarity
hisoblanib, global Hungarian maximum-weight one-to-one pairing
qo'llandi. `Jaccard >= 0.85` bo'lgan 108 juft qabul qilindi; 30 ta
r2.17 va 33 ta r2.18 matniga chegaradan yuqori juft topilmadi. Bu
30/33 ta matn tasdiqlangan qo'shilish yoki olib tashlash emas; ular
tanlangan matching chegarasida juftlanmay qoldi.
Barcha ID'lar, 108 qabul qilingan juft va 63 ta unpaired matnning
threshold ostidagi eng yaqin counterpart'i
[CSV'da](../results/uzudt_r217_r218_nearest_pairs.csv) berilgan.
Unpaired qatorlardagi counterpart one-to-one match emas; CSV to'liq
gap matnini saqlamaydi. R2.17 va r2.18 noyob matnlar orasidagi shared
key'larda multiplicity farqi topilmadi.

Quyidagi tur tasnifi juft darajasidagi automatic pre-classification;
`imlo tuzatishi` va `so'z almashtirish` farqi leksik jihatdan alohida
adjudikatsiya qilinmagan.

| Farq turi | Juftlar soni | Izoh |
|---|---:|---|
| Apostrof/belgi | 8 | Apostrofga o'xshash belgi qo'shilishi yoki o'rni almashishi |
| Bo'shliq | 0 | Bo'shliqlar matchingdan oldin birlashtirilgani sababli sof whitespace farqi unmatched guruhga kirmaydi |
| Bosh/kichik harf | 0 | Sof registr farqi topilmadi |
| Tinish belgisi | 4 | Quote placeholder yoki punctuation o'zgarishi |
| Imlo tuzatishi (heuristic) | 89 | O'xshash token shakllaridagi kichik belgi o'zgarishi |
| So'z almashtirish | 4 | Bir yoki bir nechta tokenning boshqa shaklga almashishi |
| Boshqa | 3 | Token ajratilishi yoki bir nechta farq turi qo'shilgan holat |
| **Jami juft** | **108** |  |

Misollar (oldin → keyin):

| Tur | r2.17 → r2.18 `sent_id` | Farq parchasi |
|---|---|---|
| Apostrof/belgi | train `s344` → train `s347` | `qoygan` → `qoʻygan` |
| Apostrof/belgi | train `s519` → train `s522` | `boyogʻlining` → `boyoʻgʻlining` |
| Apostrof/belgi | train `s523` → train `s526` | `boyogʻli` → `boyoʻgʻli` |
| Apostrof/belgi | train `s524` → train `s527` | `boyogʻlining` → `boyoʻgʻlining` |
| Apostrof/belgi | train `s535` → train `s538` | `boyogʻlining` → `boyoʻgʻlining` |
| Tinish belgisi | train `s385` → train `s388` | `_ _` → `< <`; closing marker `_ _` → `> >` |
| Tinish belgisi | train `s395` → train `s398` | `_ _` → `< <` |
| Tinish belgisi | train `s411` → train `s414` | `_ _` → `< <` |
| Tinish belgisi | train `s468` → train `s471` | `shunday_` → `shunday` |
| Imlo tuzatishi | train `s224` → train `s227` | `manggu` → `mangu` |
| Imlo tuzatishi | train `s228` → train `s231` | `qiganlarga` → `qilganlarga` |
| Imlo tuzatishi | train `s230` → train `s233` | `ona` → `ana` |
| Imlo tuzatishi | train `s231` → train `s234` | `goʻya` → `goʻyo` |
| Imlo tuzatishi | train `s233` → train `s236` | `zabardas palvonlarga` → `zabardast polvonlarga` |
| So'z almashtirish | train `s306` → train `s309` | `namli` → `nomli`; `bola` → `balo` |
| So'z almashtirish | train `s314` → train `s317` | `as` → `es` |
| So'z almashtirish | train `s518` → train `s521` | `boʻpti` → `boʻlibdi` |
| So'z almashtirish | train `s544` → train `s547` | `boʻpti` → `boʻlibdi` |
| Boshqa | train `s350` → train `s353` | `oborib` → `olib borib` |
| Boshqa | train `s356` → train `s359` | `yigʻip=b` → `yigʻib` |
| Boshqa | train `s580` → train `s583` | `tazim` → `ta \` zim`; `oqsaqol` → `oqsoqol` |

## Dalil manbalari

- Rasmiy UD reliz ro'yxati: https://universaldependencies.org/download.html
  (2026-11-19 tekshirildi).
- Treebank README va Git `r2.17` / `r2.18` tags; yuqoridagi pinned
  local commitlar va blob qiymatlari.
- R2.19 treebank tags:
  https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/tree/r2.19
  and https://github.com/UniversalDependencies/UD_Uzbek-UT/tree/r2.19;
  tag commits are listed above.
- Matn taqqoslash natijasi: [ID mapping CSV](../results/uzudt_r217_r218_idmap.csv);
  raw fayllar o'qildi, lekin o'zgartirilmadi.
