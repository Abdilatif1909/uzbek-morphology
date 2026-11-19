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

## Dalil manbalari

- Rasmiy UD reliz ro'yxati: https://universaldependencies.org/download.html
  (2026-11-19 tekshirildi).
- Treebank README va Git `r2.17` / `r2.18` tags; yuqoridagi pinned
  local commitlar va blob qiymatlari.
- Matn taqqoslash natijasi: [ID mapping CSV](../results/uzudt_r217_r218_idmap.csv);
  raw fayllar o'qildi, lekin o'zgartirilmadi.
