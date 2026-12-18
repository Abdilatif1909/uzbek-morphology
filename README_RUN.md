# Loyiha zanjirini qayta yaratish

Bu hujjat ko'chirish, o'rnatish va lokal ma'lumotni qayta hosil qilish
buyruqlarini beradi. Parser o'rnatish yoki o'qitish bu bosqichga kirmaydi.

## 1. Loyihani olish

Eng xavfsiz variant — repositoryni shaxsiy yopiq Git remote orqali nusxalash.
Kod, hujjat va manifestlarni `git clone` bilan oling. Private remote tanlovi
foydalanuvchiga tegishli; token yoki credential repositoryga yozilmaydi.

Alternativa: butun papkani `venv` va lokal `data` chiqishlarisiz nusxalash,
so'ng `scripts\setup.ps1` ni ishlatish.

```powershell
git clone <private-repository-url> uzbek-morphology
Set-Location .\uzbek-morphology
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

Setup quyidagilarni qiladi:

1. Python 3.12 `venv` yaratadi va pinlangan `requirements.txt` ni o'rnatadi.
2. UzUDT `170a1b303619b58273b4bc84fe45c241a039101f`, UT
   `95d31e8a28d999365c5f241d6a2731745ce70234` va UD tools
   `c616a8ce0e2a54af6864157bd747db640cbb281e` commitlarini klonlaydi.
3. Har klonda `core.autocrlf=false` o'rnatadi.
4. HF korpusining faqat `train-00025-of-00136.parquet` faylini
   `ba08f75ce2680c5fe35921ff45905f8c709db534` reviziyasidan yuklaydi va
   SHA-256 tekshiradi.
5. Apostrof normalizatsiyasini ishga tushirib hashni tekshiradi.
6. `src\make_splits.py` ni vaqtinchalik papkada ishga tushiradi va har
   V4 chiqish hashini hamda butun manifestni Gitdagi manifestga solishtiradi.

Setup PyTorch o'rnatmaydi. NVIDIA GPU uchun tekshirilgan pinlar:
PyTorch `2.15.0+cu134`, torchvision `0.29.2+cu134` (CUDA 13.4).
Tanlov Windows, pip va Python 3.12 uchun PyTorch rasmiy selectorida
2026-11-20 kuni tekshirildi:
https://pytorch.org/get-started/locally/. GPU wheel indeksi:
https://download.pytorch.org/whl/cu134. Ushbu konfiguratsiya faqat loyiha
`venv` iga o'rnatiladi; asosiy `requirements.txt` o'zgarmaydi.

`scripts\setup.ps1` tugagach, venv Python'i bilan o'rnating va tekshiring:

```powershell
.\venv\Scripts\python.exe -m pip install -r .\requirements-gpu.txt
.\venv\Scripts\python.exe -B .\scripts\check_gpu.py
```

2026-11-20 dagi RTX 5070 tekshiruvida `sm_120` arxitekturasi build
ro'yxatida borligi va CUDA matritsa ko'paytirishi ishlagani qayd etildi.

## 2. Testlar

```powershell
.\venv\Scripts\python.exe -m pytest tests
.\venv\Scripts\python.exe -B .\tests\smoke_test.py
```

Test yo'lini aniq `tests` deb bering: ildizdan `pytest` chaqiruvi tashqi
UD-tools testlarini ham yig'ib, loyiha tashqarisidagi import xatosiga olib
kelishi mumkin. `pytest.ini` standart test qidiruvini `tests` bilan
cheklaydi.

## 2.1. Alohida qayta yaratish tekshiruvi

Ko'chirilgan hosilalarni ustidan yozmasdan tekshirish uchun yangi, bo'sh
chiqish papkasidan foydalaning. `make_splits.py` ning
`--normalized-root` parametri normallashtirilgan kirishni alohida joydan
oladi; skript mavjud chiqish papkasini ustidan yozmaydi.

```powershell
$verify = ".\data\external\_verify"
.\venv\Scripts\python.exe -B .\src\normalize_apostrophes.py `
  --output-root "$verify\normalized\r2.19" `
  --csv "$verify\normalization_changes.csv" `
  --report "$verify\normalization_report.json"
.\venv\Scripts\python.exe -B .\src\make_splits.py `
  --output "$verify\v4" `
  --normalized-root "$verify\normalized\r2.19"
```

## 2.2. V4 ichki dev bo'linishini yaratish

Pinlangan V4 fold fayllari mavjud bo'lsa, Stanza va SuPar uchun bir xil
ichki train/dev fayllari quyidagi buyruq bilan yaratiladi:

```powershell
.\venv\Scripts\python.exe -B .\src\make_inner_splits.py
```

Skript siyosat, V4 manifest va fold fayllarining hashlarini tekshiradi.
Natija `data\splits\v4_internal_dev` ichida: CoNLL-U fayllar lokal,
IDlar va SHA-256 qiymatlari manifestda. Mavjud manifest va fayllar
taqqoslanadi; mos bo'lsa, faqat yetishmagan fayllar yaratiladi, mos
bo'lmasa skript to'xtaydi. Qaror va yaxlitlash qoidasi
[qarorlar jurnalida](docs/decisions.md).

## 3. Qaysi ma'lumot qayerda

Git'da:

- `src`, `tests`, `scripts`, hujjatlar;
- `data\splits\v4\manifest.json` va oldingi manifestlar;
- `results` ichidagi audit JSON/Markdown/CSV.

Git'dan tashqarida:

- `data\raw\UD_Uzbek-*`: pinlangan treebank klonlari;
- `data\normalized\r2.19`: apostrof normalizatsiyalangan CoNLL-U;
- `data\splits\v4\*.conllu`: V4 train, test va fold fayllari;
- `data\external\v3`: Wikipedia/Digital V3 namuna;
- `data\external\hf`: HF Parquet shard;
- `venv`: lokal Python environment.

Raw, normalized, V3 sample va split CoNLL-U ni qo'lda tahrir qilmang.
Ular commit, hash va setup buyruqlari orqali qayta yaratiladi. Raw
treebanklar va V3 korpus litsenziya/attribution shartlari saqlanishi kerak.

## Stanza CVni qayta davom ettirish

Kompyuter qayta yuklangach, loyiha ildizidagi PowerShell oynasida avval
uzilgan fitlarni noldan boshlashga belgilang, so'ng runnerni oynaga
bog'lanmagan holda ishga tushiring:

```powershell
.\venv\Scripts\python.exe -B .\scripts\stanza_prepare_restart.py --output .\results\_stanza_cv_search_v2
.\scripts\stanza_launch_detached.ps1 -ResultsRoot .\results\_stanza_cv_search_v2 -RunnerMode full-cv
```

`stanza_launch_detached.ps1` runnerni `Win32_Process.Create` orqali
oynasiz (`conhost.exe --headless`) alohida jarayon sifatida ishga
tushiradi: u ishga tushirgan PowerShell, VS Code yoki Task Scheduler
jarayon daraxtiga bog'lanmaydi. stdout/stderr
`<ResultsRoot>\restart-detached-<vaqt>.log` va `.err.log` ga yoziladi.
Ko'rinadigan "Ilmiy hisob — log (yopish ishni to'xtatmaydi)" oynasi faqat
logni `Get-Content -Wait` bilan ko'rsatadi; uni yopish runnerga ta'sir
qilmaydi (`-NoLogWindow` bilan umuman ochilmaydi). Skript oxirida
`runner_pid`, `cmd_pid`, `log_window_pid` va log yo'llari JSON ko'rinishida
chiqadi. Runnerni to'xtatish kerak bo'lsa, faqat shu `runner_pid` bo'yicha
to'xtating.

`stanza_prepare_restart.py` `run.lock` band bo'lsa (boshqa runner
ishlayotgan bo'lsa) 3 kodi bilan chiqadi; u holda runnerni ishga
tushirmang. Uzilgan fitlar checkpointdan emas, har doim noldan boshlanadi;
qisman urinish papkalari o'chirilmaydi.

Ikki runner bir vaqtda ishlay olmaydi: runner butun ish davomida `run.lock`
ni eksklyuziv ushlaydi, ikkinchisi darhol "Boshqa Stanza runner ishlayapti"
xatosi bilan to'xtaydi.

### Watchdog

`scripts\stanza_watchdog.ps1` `run.lock` bo'sh, runner jarayoni yo'q va
tugallanmagan fitlar qolgan bo'lsa, yuqoridagi tartibni bajarib CVni
`stanza_launch_detached.ps1` orqali oynasiz qayta ishga tushiradi va
"Ilmiy hisob — log (yopish ishni to'xtatmaydi)" log oynasini ochadi. Har tekshiruv `results\_stanza_cv_search_v2\watchdog.log` ga
yoziladi. Oxirgi qayta ishga tushirishdan beri completed soni oshmasa,
qayta ishga tushirishlar ketma-ket hisoblanadi; 3 tadan ko'p kerak bo'lsa,
watchdog to'xtaydi va logga `OGOHLANTIRISH` yozadi. Sababni tekshirgach,
`.\scripts\stanza_watchdog.ps1 -Reset` bilan qayta yoqiladi.

Task Scheduler vazifasi (tizimga kirishda va har 10 daqiqada, faqat
foydalanuvchi tizimda bo'lganda):

```powershell
.\scripts\register_stanza_watchdog.ps1              # ro'yxatdan o'tkazish
Unregister-ScheduledTask -TaskName 'StanzaCvWatchdog' -Confirm:$false  # o'chirish
```

### Tanlangan cfg uchun qo'shimcha seedlar (C30)

Tanlov xulosasi (`results\tier23\stanza\cv_v2\summary.json`) tayyor
bo'lgach, siyosatdagi `selected_configuration_seeds` bo'yicha 44–46
seedlari (45 fit) alohida papkada bajariladi:
`results\_stanza_cv_selected_seeds`, run_id
`tier23-stanza-selected-seeds-v2`. Runner rejimi `--selected-seeds`;
resume va watchdog yuqoridagidek, faqat papka va rejim boshqa:

```powershell
.\scripts\register_stanza_watchdog.ps1 -ResultsRoot .\results\_stanza_cv_selected_seeds -RunnerMode selected-seeds
.\scripts\stanza_status.ps1 -ResultsRoot .\results\_stanza_cv_selected_seeds
```

Holatni tekshirish: `.\scripts\stanza_status.ps1`. Lock faol bo'lmasa,
manifestdagi `running` fit `interrupted` deb ko'rsatiladi. Taxminiy tugash
vaqti tugallangan fitlar o'rtachasiga, ular bo'lmasa alohida sinov vaqtiga
asoslanadi va ish tezligi o'zgarishi sababli aniq emas.

## 4. Tahdid nazorati

Gitga credential, private manzil, API token, model checkpoint, xom HF shard
va lokal yopiq annotatsiya yuklanmaydi. `venv` da ko'chirmang. Setup hash
nomuvofiqligida to'xtaydi; muvaffaqiyatsizligini e'tiborsiz qoldirish va
faylni qo'lda almashtirish mumkin emas.

Muammoli ko'chirishda `git status`, pinlangan commitlar va V4 manifest
hashlari oldin taqqoslanadi; parser stage esa foydalanuvchi tasdig'idan
keyingina boshlanadi.
