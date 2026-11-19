# Annotatsiya qo'llanmasi v0: pilot uchun dalil indeksi

Bu normativ qoidalar ro'yxati emas: faqat UzUDT r2.19 train
manbasida kuzatilgan annotation qiymatlari va misollar. Test gaplari
qo'llanma yaratishda ishlatilmagan. Biror qiymat kuzatilgani uni
yangi gapda avtomatik qo'llash uchun yetarli qoida emas. Testga xos
qiymatlar ushbu train indeksida bo'lmasligi mumkin.

Manba: [UzUDT](https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/tree/170a1b303619b58273b4bc84fe45c241a039101f),
CC BY-SA 4.0; matnlar R1/R2 normalizatsiyalangan. Har bir son
integer-ID tokenlar soni, misol esa `sent_id:token_id`. Bir gapda
bir nechta token bo'lsa, shu gap faqat bir marta ko'rsatilgan.
Birgina misol ko'rsatilgan qiymat uchun train'da ikkinchi alohida
gap topilmadi. Test gapidan misol olinmadi.

FORM registri bo'yicha yangi gold qarori: **UzUDT FORM kichik harfda,
yangi gold FORM asl registrda**. Faqat model kirishi
`NFC → R1/R2 → lower()` preprocessingdan o'tadi; gold fayl o'zgarmaydi.

Rasmiy UD r2.19 manbalari (2026-11-19 tekshirildi):
[UPOS](https://github.com/UniversalDependencies/docs/tree/r2.19/_u-pos),
[DEPREL](https://github.com/UniversalDependencies/docs/tree/r2.19/_u-dep),
[FEATS](https://github.com/UniversalDependencies/docs/tree/r2.19/_u-feat),
[tokenization](https://github.com/UniversalDependencies/docs/blob/r2.19/_u-overview/tokenization.md).
Tag commit: `c79f48f3047f7782a3203e139c1163077364dd15`.

## UPOS

| Qiymat | Token soni | Misollar |
|---|---:|---|
| `ADJ` | 363 | [s202:3](#s202), [s204:11](#s204) |
| `ADP` | 76 | [s204:4](#s204), [s205:5](#s205) |
| `ADV` | 158 | [s205:1](#s205), [s207:7](#s207) |
| `AUX` | 69 | [s205:11](#s205), [s235:4](#s235) |
| `CCONJ` | 62 | [s202:7](#s202), [s203:15](#s203) |
| `DET` | 71 | [s203:4](#s203), [s204:1](#s204) |
| `INTJ` | 14 | [s202:5](#s202), [s239:3](#s239) |
| `NOUN` | 1808 | [s202:2](#s202), [s203:3](#s203) |
| `NUM` | 143 | [s204:2](#s204), [s209:6](#s209) |
| `PART` | 33 | [s219:3](#s219), [s230:5](#s230) |
| `PRON` | 331 | [s202:1](#s202), [s203:1](#s203) |
| `PROPN` | 15 | [s332:2](#s332), [s457:11](#s457) |
| `PUNCT` | 1134 | [s202:9](#s202), [s203:9](#s203) |
| `SCONJ` | 8 | [s209:5](#s209), [s247:1](#s247) |
| `VERB` | 1151 | [s202:11](#s202), [s203:8](#s203) |
| `X` | 6 | [s253:6](#s253), [s404:8](#s404) |

## DEPREL

| Qiymat | Token soni | Misollar |
|---|---:|---|
| `acl` | 102 | [s203:13](#s203), [s204:5](#s204) |
| `advcl` | 317 | [s203:8](#s203), [s204:8](#s204) |
| `advmod` | 162 | [s205:1](#s205), [s206:13](#s206) |
| `advmod:emph` | 6 | [s582:8](#s582), [s654:4](#s654) |
| `amod` | 310 | [s202:3](#s202), [s205:2](#s205) |
| `appos` | 27 | [s240:2](#s240), [s242:9](#s242) |
| `aux` | 20 | [s205:11](#s205), [s235:4](#s235) |
| `case` | 69 | [s204:4](#s204), [s205:5](#s205) |
| `cc` | 80 | [s202:7](#s202), [s203:15](#s203) |
| `ccomp` | 68 | [s231:4](#s231), [s300:3](#s300) |
| `compound` | 206 | [s203:7](#s203), [s206:3](#s206) |
| `compound:lvc` | 20 | [s231:5](#s231), [s237:3](#s237) |
| `compound:redup` | 56 | [s202:8](#s202), [s209:21](#s209) |
| `compound:svc` | 5 | [s205:9](#s205), [s236:35](#s236) |
| `conj` | 134 | [s202:10](#s202), [s203:16](#s203) |
| `cop` | 39 | [s240:13](#s240), [s243:4](#s243) |
| `csubj` | 11 | [s204:13](#s204), [s205:10](#s205) |
| `dep` | 23 | [s214:13](#s214), [s215:8](#s215) |
| `det` | 124 | [s203:2](#s203), [s204:1](#s204) |
| `discourse` | 42 | [s239:3](#s239), [s303:3](#s303) |
| `dislocated` | 1 | [s253:6](#s253) |
| `fixed` | 8 | [s403:4](#s403), [s437:2](#s437) |
| `flat` | 6 | [s450:3](#s450), [s477:7](#s477) |
| `iobj` | 2 | [s205:6](#s205), [s225:1](#s225) |
| `mark` | 27 | [s219:3](#s219), [s234:7](#s234) |
| `nmod` | 182 | [s203:5](#s203), [s209:19](#s209) |
| `nmod:part` | 2 | [s481:4](#s481), [s639:5](#s639) |
| `nmod:poss` | 188 | [s202:4](#s202), [s206:5](#s206) |
| `nsubj` | 509 | [s202:1](#s202), [s203:1](#s203) |
| `nummod` | 94 | [s204:2](#s204), [s209:6](#s209) |
| `obj` | 296 | [s202:6](#s202), [s203:6](#s203) |
| `obl` | 506 | [s202:2](#s202), [s203:3](#s203) |
| `orphan` | 5 | [s317:16](#s317), [s478:17](#s478) |
| `parataxis` | 47 | [s215:12](#s215), [s224:6](#s224) |
| `punct` | 1134 | [s202:9](#s202), [s203:9](#s203) |
| `root` | 483 | [s202:12](#s202), [s203:17](#s203) |
| `vocative` | 20 | [s294:2](#s294), [s450:5](#s450) |
| `xcomp` | 111 | [s202:11](#s202), [s214:14](#s214) |

## FEATS

| Qiymat | Token soni | Misollar |
|---|---:|---|
| `Aspect=Hab` | 46 | [s202:12](#s202), [s206:21](#s206) |
| `Aspect=Imp` | 2 | [s401:17](#s401), [s604:17](#s604) |
| `Aspect=Perf` | 203 | [s204:8](#s204), [s209:16](#s209) |
| `Aspect=Prog` | 5 | [s207:8](#s207), [s317:37](#s317) |
| `Case=Abl` | 67 | [s205:8](#s205), [s209:2](#s209) |
| `Case=Acc` | 182 | [s202:10](#s202), [s203:6](#s203) |
| `Case=Dat` | 148 | [s203:10](#s203), [s204:7](#s204) |
| `Case=Gen` | 101 | [s202:4](#s202), [s212:4](#s212) |
| `Case=Loc` | 93 | [s203:3](#s203), [s204:12](#s204) |
| `Case=Nom` | 1113 | [s202:1](#s202), [s203:1](#s203) |
| `Evident=Fh` | 1 | [s668:13](#s668) |
| `ExtPos=ADP` | 8 | [s403:3](#s403), [s437:1](#s437) |
| `Mood=Cnd` | 26 | [s209:10](#s209), [s226:7](#s226) |
| `Mood=Des` | 3 | [s485:18](#s485), [s509:9](#s509) |
| `Mood=Imp` | 29 | [s245:6](#s245), [s256:7](#s256) |
| `Mood=Ind` | 272 | [s202:12](#s202), [s205:14](#s205) |
| `Mood=Int` | 3 | [s551:26](#s551), [s626:7](#s626) |
| `Mood=Opt` | 1 | [s498:11](#s498) |
| `Mood=Pot` | 2 | [s557:5](#s557), [s589:7](#s589) |
| `NumType=Card` | 14 | [s235:7](#s235), [s303:2](#s303) |
| `NumType=Ord` | 44 | [s232:1](#s232), [s244:19](#s244) |
| `Number=Plur` | 251 | [s203:6](#s203), [s204:10](#s204) |
| `Number=Sing` | 423 | [s202:1](#s202), [s203:1](#s203) |
| `Number[psor]=Plur` | 4 | [s317:36](#s317), [s403:2](#s403) |
| `Number[psor]=Plur,Sing` | 272 | [s202:10](#s202), [s206:12](#s206) |
| `Number[psor]=Sing` | 34 | [s203:3](#s203), [s205:8](#s205) |
| `Person=1` | 63 | [s213:1](#s213), [s300:3](#s300) |
| `Person=2` | 64 | [s202:1](#s202), [s203:1](#s203) |
| `Person=3` | 343 | [s203:10](#s203), [s204:10](#s204) |
| `Person[psor]=1` | 8 | [s384:5](#s384), [s387:3](#s387) |
| `Person[psor]=2` | 4 | [s203:3](#s203), [s223:6](#s223) |
| `Person[psor]=3` | 306 | [s202:10](#s202), [s205:8](#s205) |
| `Polarity=Neg` | 23 | [s220:12](#s220), [s227:9](#s227) |
| `Polarity=Pos` | 1 | [s460:7](#s460) |
| `Poss=Yes` | 1 | [s467:3](#s467) |
| `PronType=Dem` | 96 | [s209:14](#s209), [s218:1](#s218) |
| `PronType=Ind` | 30 | [s203:4](#s203), [s220:11](#s220) |
| `PronType=Int` | 38 | [s204:1](#s204), [s230:6](#s230) |
| `PronType=Neg` | 8 | [s220:10](#s220), [s221:1](#s221) |
| `PronType=Prs` | 219 | [s202:1](#s202), [s203:1](#s203) |
| `PronType=Rcp` | 2 | [s237:18](#s237) |
| `PronType=Rel` | 1 | [s226:1](#s226) |
| `PronType=Tot` | 20 | [s234:9](#s234), [s235:6](#s235) |
| `Reflex=Yes` | 28 | [s203:2](#s203), [s223:6](#s223) |
| `Tense=Fut` | 1 | [s430:21](#s430) |
| `Tense=Past` | 273 | [s205:12](#s205), [s209:3](#s209) |
| `Tense=Pres` | 71 | [s202:12](#s202), [s205:14](#s205) |
| `VerbForm=Conv` | 231 | [s204:8](#s204), [s205:9](#s205) |
| `VerbForm=Fin` | 308 | [s202:12](#s202), [s205:14](#s205) |
| `VerbForm=Inf` | 45 | [s224:6](#s224), [s233:21](#s233) |
| `VerbForm=Part` | 62 | [s205:12](#s205), [s207:8](#s207) |
| `VerbForm=Vnoun` | 16 | [s205:4](#s205), [s231:4](#s231) |
| `Voice=Act` | 2 | [s372:6](#s372), [s498:6](#s498) |
| `Voice=Pass` | 8 | [s209:10](#s209), [s233:21](#s233) |

## UzUDT'da kuzatilgan holatlar

- `dep`: 23 token; aniq relation tanlash mezoni ochiq.
- `compound:lvc`: 20; `compound:svc`: 5. Farq va yangi misollarga tatbiq qilish annotator qarorini talab qiladi.
- `Person[psor]` va `Number[psor]` qiymatlari FEATS jadvalida;
  boshqa treebank sxemasiga avtomatik mapping qilinmaydi.
- Bitta gapda turli yorliqlar uchrashi mumkin; misol labelni
  ta'riflash emas, mavjud annotationni ko'rsatish uchundir.

## Ochiq masalalar

- `dep` o'rniga aniq relation tanlash shartlari.
- `compound:lvc` / `compound:svc` va boshqa compound chegaralari.
- Possessor person/number qiymatlarini yangi gaplarda belgilash.
- Kam uchraydigan label va singleton misollar uchun qo'shimcha dalil.
- Tokenization, lemma va noaniq HEAD qarorlarini pilot jurnalida qayd etish.

## Misol gaplar

<a id="s202"></a>
- `s202`: sen kishilarga kishilik hayotining naqadar rango-rang va egri - toʻgʻriligini aytib berasan .
<a id="s203"></a>
- `s203`: sen oʻz sahnangda har xil odamlarni rol oʻynatib , ularga yurakni larzaga soladigan komediya va tragediyilarni oʻynatasan .
<a id="s204"></a>
- `s204`: necha ming yil burun yashagan kishilarni tilga kirgizib , ularning hissiyotli holda suratlarini chizasan .
<a id="s205"></a>
- `s205`: eng tanish zamondoshlaringni tasvirlash orqali ularga odam boshidan oʻtkazib kelishi mumkin boʻlgan qiyinchiliklarni soʻzlatasan .
<a id="s206"></a>
- `s206`: odamlar senda aks etgan quvonch va qaygʻu , baxt va qaygʻularning tasirida baʼzan shodlanib kulsa , baʼzan azoblanib achchiq yosh toʻkadi .
<a id="s207"></a>
- `s207`: sen — uzoq oʻtmish , shuningdek odmillab oʻtayotgan tunu kun .
<a id="s209"></a>
- `s209`: nafis varaqlardan bitilgan kitob agar bir yelkanli kemaga yelkan qilinsa , sen oʻqurmanlaringni shu kemaga solib , cheksiz vaqt oqimlarida erta-yu - kech sayr qildirasan .
<a id="s212"></a>
- `s212`: sen orzu - armonning pallada chaqnashi .
<a id="s213"></a>
- `s213`: biz koʻrib turgan odatdagi turmush bilan yuksak gʻoyaviy dunyo sening quchogʻingda birlashadi .
<a id="s214"></a>
- `s214`: sen baʼzan uzoq bir tarixni aks ettirsang , baʼzan unutilmas kichik bir daqiqani tasvirlab berasan .
<a id="s215"></a>
- `s215`: navobaxsh sen rostgoʻy , samimiy boʻlib , turmushni haqiqiyligi bilan aks ettirsang , oʻzgaruvchan  taqdirning suratini chizib berasan , kishilar qudratingdan hayajonga choʻmib , ixtiyorsiz oh urishadi .
<a id="s218"></a>
- `s218`: bu dunyodagi eng taʼsirchan ovoz .
<a id="s219"></a>
- `s219`: inson qalbi goʻyo bir dengiz ,
<a id="s220"></a>
- `s220`: bu dengizning ovozi shu qadar kuchli va ulugʻvorki , hech kim toʻsolmaydi ,
<a id="s221"></a>
- `s221`: hech qanday ovoz unga  teng kelolmaydi
<a id="s223"></a>
- `s223`: seni soʻyganlarga un - sadosiz oʻzingni taqdim qilasan .
<a id="s224"></a>
- `s224`: ularni bepoyon goʻzal dunyoga boshlab kirib , dunyoning eng jozibali manzillarini koʻrsatasan ,
<a id="s225"></a>
- `s225`: ularga kishilik hayotining haqiqatini tanitasan .
<a id="s226"></a>
- `s226`: kimki sen bilan doʻst boʻlishni orzu qilsa , qalbingning darvozasini unga keng ochib berasan .
<a id="s227"></a>
- `s227`: ular seni tashlab ketmasalar , ularga mangu asiylik qilasan .
<a id="s230"></a>
- `s230`: seni ochishni niyat qilganlarning hech qaysisini noumid qoldirmaysan .
<a id="s231"></a>
- `s231`: seni shuhratparaslikning qalami  qilishni xayol qilganlarga hargiz ochilmaysan .
<a id="s232"></a>
- `s232`: bir - biriga mingashib , irmash - chirmash boʻlib ketgan togʻlar orasida ketyapmiz .
<a id="s233"></a>
- `s233`: qadimgi karvonlarning naylarida kuylangan ana shu oliy choʻqqilar oʻz bagʻrini yorib mokidek oʻtishib yurgan zamonaviy mashina - avtobuslarga sukut ichida tikilib turishadi .
<a id="s234"></a>
- `s234`: boshingiz ustida haybatlanib turgan bu togʻlar goʻyo jahonning barcha oʻy - hayosini , ajoyib - gʻaroyib rang va koʻrinishlarini oʻzida mujassamlashtirgandek .
<a id="s235"></a>
- `s235`: razm solib qaraydigan boʻlsangiz , har bir choʻqqida bir tanish obrazni koʻrasiz .
<a id="s236"></a>
- `s236`: birlari boshini quyi solib , koʻzlarini yumib , hasrat ichida mungli turgan qari boboga oʻxshasa , gohi birlari boshiga toj taqqan , ustiga oltin jilvali uzun koʻylak kiygan qizga , yana birlari yoʻgʻon chopon kiyib olgan zabardast polvonlarga oʻxshaydi .
<a id="s237"></a>
- `s237`: yaxshilab uzoqqa nazar soladigan boʻlsangiz , koʻkka talpinuvchi burgut , bolasini bagʻrigʻa bosib yotgan ona , qatorlashib bir - biriga oʻralashib yotgan ilon - ilon ajdaho , sher , yoʻlbarslar koʻz oldingizga keladi . …
<a id="s239"></a>
- `s239`: ‹ ‹ uh , ajabo qattiq uxlabman ! › ›
<a id="s240"></a>
- `s240`: kapitan xarver har doimgidak janubiy dengizdan gʻarbiy sohillar oraligʻiga qarab yoʻlga chiqqan edi .
<a id="s242"></a>
- `s242`: kapitan ‹ ‹ normandi › › nomli bu paraxotni ehtiyot bilan haydab ketayotgandi ,
<a id="s243"></a>
- `s243`: yoʻlovchilar shirin uyquda edi .
<a id="s244"></a>
- `s244`: ‹ ‹ normandi › › namliq bu kema egʻiz dengizi bogʻozidagi eng katta hamda eng chiroyli pochta paraxotlarining biri boʻlib , olti yuz tonna yuk koʻtaroladi .
<a id="s245"></a>
- `s245`: uning uzunligi ikki yuz yigirma metr , kengligi yigirma besh metr keladi .
<a id="s247"></a>
- `s247`: chunki u 1863 – yili qilingan boʻlib , endigina yetti yoshga kirgandi .
<a id="s253"></a>
- `s253`: ‹ ‹ normandi › › ga oʻxshash bu xildaki angliya paraxotlarining tunda yurushidan xavotirlanishning hojati yoʻq edi .
<a id="s256"></a>
- `s256`: u charxpalak bilan harakatlanadigan ‹ ‹ mari › › nomli katta kema boʻlib , odessadan besh yuz tonna bugʻdoy bosib yoʻlga chiqqandi .
<a id="s294"></a>
- `s294`: - kapitan , meni chaqirdingizmi ?
<a id="s300"></a>
- `s300`: - mana men ! - deb javob berdi besh yordamchi .
<a id="s303"></a>
- `s303`: - bitta ham odam qolmay hamma qutqarish qayigʻiga chiqsin .
<a id="s317"></a>
- `s317`: es – hushini yoʻqutib nima qilarini bilmayotgan odamlar oldida u oʻzini shunchilik savlatli tutardiki , xuddi balo – qazoga uchragan odamlariga  emas , balki balo – qazoga buyruq berayotgandek , hatto halokatga uchrgan kema uning koʻrsatmalariga boʻysunayotgandek boʻlardi .
<a id="s332"></a>
- `s332`: kapitan Xarverning hayoti mana shunday nihoyladi .
<a id="s372"></a>
- `s372`: uzoq joylardan uchib kelgan qushlar qoraygan qoraqaragʻay yerlardan ozuqa izlashni boshladi .
<a id="s384"></a>
- `s384`: bir kuni tongda mehribon ayol mashinamizni yuvishga yordamlashdi .
<a id="s387"></a>
- `s387`: men bor kuchim bilan ishladim.
<a id="s401"></a>
- `s401`: ayni vaqtda ishlayapmanku, dedim men soʻzimni takrorlab, kishilar otga minib olganda, otning yurishi qarimaydida.
<a id="s403"></a>
- `s403`: bizning suhbatimiz shuning bilan tamom boʻldi .
<a id="s404"></a>
- `s404`: u oʻylangan holda oʻziga - oʻzi : qayta qayta; odam degan uzoqroq yashasam deydi - da uzoq; uzoq; deb qoʻydi .
<a id="s430"></a>
- `s430`: qayinzor har kuni tongdan uchib ufq shafaq qiziliga choʻmgangacha , shoxdan – shoxga qoʻnib yurgan qushlarning shoʻx sayrashlari bilan jonlanib ketadigan boʻldi .
<a id="s437"></a>
- `s437`: shuning bilan , u xalq bilan kengash oʻtkazib : « bizga bu tarixni aniqlashda qanday yanglishgan boʻlsak , kelajak avlodlarimizda shunday yanglishadi . shunga , bizga 12 oyga osmonning burjiga asoslanib , har bir yilga nom qoʻyaylik , bundan keyin yil hisobi shu yillarning aylanishi bilan hisoblanadigan boʻlsin » debdi .
<a id="s450"></a>
- `s450`: « assalamu alaykum , buvi , yaxshi yuribsizmi ?
<a id="s457"></a>
- `s457`: xoʻsh , buvi , sal turib koʻrishaylik ! - dedi odiljon ,
<a id="s460"></a>
- `s460`: men quyosh energiyasi manbayidan birini sotib olmoqchiydim ,
<a id="s467"></a>
- `s467`: keyin : tushim ekan - da dedi .
<a id="s477"></a>
- `s477`: - qaq – qaq ! maymun aka , maymun aka , nok koʻchati ekkaning nimasi ?
<a id="s478"></a>
- `s478`: osmonni koʻm-koʻk , daryo , koʻl suvlarini tiniq turishga , dov - daraxtlarni yashil - baquvvat boʻlishiga , hayvonlarni erkin holatda yashashga ega qilish . . . bizning umumiy orzuyimiz .
<a id="s481"></a>
- `s481`: bir yili bahor kunlarining birida , shvetsariyaning bir vokzalida havo regulyator oʻrnatilgan chiroyli , bahaybat bir poyezd qozgʻalish arafasida turardi .
<a id="s485"></a>
- `s485`: qaldirgʻoch degan mavsum qushi , u uzoqlarga uchib boroladigan boʻlsa , nimaga bu qaldirgʻochlarni poyezd bilan oborib qoʻymoqchi boʻlishgandi ?
<a id="s498"></a>
- `s498`: uning yuzi qotib qip-qizil boʻlib ketgan , qoʻllari sovuqda qotib qolay degandi .
<a id="s509"></a>
- `s509`: qaysi oila uy qurmoqchi , qaysi oila supa yasamoqchi boʻlsa , shu oilalar bolta koʻtarib togʻga chiqib daraxtlarni kesar ekan .
<a id="s551"></a>
- `s551`: siz « yetti oʻlchab bir kes » , « yaxshi chora ishning yarmi » , « savob qilsang savatda suv toʻxtaydi » degan maqollarni tushunib olganmisiz ?
<a id="s557"></a>
- `s557`: u ish qilganda aqlini ishlatmas ekan ,
<a id="s582"></a>
- `s582`: yigit : « mening ustoz tutmoqchi boʻlganim aynan shu kishi boʻladi ! » deb oʻylaydi - da ,
<a id="s589"></a>
- `s589`: ilm tahsil qilishda , siz mendan qolishmas ekansiz .
<a id="s604"></a>
- `s604`: gohi chogʻlarda , esida qolgan misralarni yarim - yorti holatta chuchuk tili bilan dadasiga kuyga solib aytardi.
<a id="s626"></a>
- `s626`: lekin , oradan bir qumgʻon choy qaynami vaqt oʻtar - oʻtmasdan , omonniso chuldirab gapirgancha kirib keldi :
<a id="s639"></a>
- `s639`: oʻz davridagi qoraxoniylarning madaniyat markazlaridan biri boʻlgan bolasagʻun shahrining atrofidagi bir daryo sohilida , olti - yetti yoshlar chamasidagi bir toʻp bola merganlik oʻyinini oʻynayapti .
<a id="s654"></a>
- `s654`: boshlovchi bola oʻzini shuncha erkin va xushxol his qiladi .
<a id="s668"></a>
- `s668`: - siz soʻragan tuyaning chap oyogʻi sal oqsoq edi ? - deb soʻrabdi chol .
