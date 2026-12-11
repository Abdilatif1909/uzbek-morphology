# Stanza ichki dev runneri

Runner uchta sharoitni qabul qiladi: `form_only`, `gold_upos` va
`gold_upos_feats`. `predicted_morphology` bloklangan. Train va ichki dev
har urinishda pinlangan ichki splitdan yangidan tayyorlanadi; tashqi fold
faqat trening tugagach bashorat va baholash uchun ochiladi.

Tasdiqlangan alohida sinov:

```powershell
.\venv\Scripts\python.exe -B .\scripts\stanza_cv_runner.py `
  --fold 1 --condition gold_upos_feats --config 1 --seed 42
```

Sinov natijasi lokal `results/_stanza_cv_trial_v2` ichida va
`selection_use: false` bilan belgilanadi. U CV model tanloviga kiritilmaydi.
Yangi urinishlar alohida papkada; failed va uzilgan urinish tarixi manifestda
saqlanadi. Checkpoint va eng yaxshi model juftligi tekshiriladi, hashlar
qayd qilinadi, yangi train/dev hashlariga mos kelgandagina davom ettiriladi.
Stanza checkpointida tasodifiy generator holati saqlanishi bu runnerda
tasdiqlanmagan: davom ettirish bitma-bit bir xil natijani kafolatlamaydi.

GPU xotira qiymati `nvidia-smi` bilan ikki soniya oralig'ida o'lchanadigan
butun GPU bandligining namunaviy maksimumidir; u bitta jarayonning aniq
VRAM maksimumi emas. Windows uyqu himoyasi faqat ish davomida qo'llanadi.

To'liq CV **faqat alohida foydalanuvchi tasdig'idan keyin**:

```powershell
.\venv\Scripts\python.exe -B .\scripts\stanza_cv_runner.py --full-cv
```

CV alohida `results/_stanza_cv_search_v2` papkasidan foydalanadi. Xarajat
qaydi sinovning to'liq wall vaqtidan besh seed uchun hisoblanadi; muzlatilgan
12 soatlik chegaraga ko'ra siyosatdagi seedlar tanlanadi. Natijalar, loglar,
modellar va bashoratlar lokal bo'lib, yakuniy testlar o'qilmaydi.

Tasdiqlangan qidiruv 240 fit va bitta worker bilan cheklangan: avval seed 42,
keyin 43; har birida `gold_upos_feats`, `gold_upos`, `form_only` tartibi.
Parser yoki bashorat xatosida bir marta avtomatik qayta uriniladi; ikki
xatodan keyin fit `failed` qoladi va keyingi fit bajariladi. Hash yoki
checkpoint nomuvofiqligi esa ishni to'xtatadi. Oldingi parser hali ishlab
turgan bo'lsa, shu fitning yangi urinishi boshlanmaydi.

Qidiruv tugamaguncha konfiguratsiya tanlanmaydi; runner tanlovni avtomatik
bajarmaydi. Siyosatda tanlangan konfiguratsiya uchun qo'shimcha seedlar ham
ko'rsatilgan; ular ushbu 240 fitlik ishga kirmaydi va avtomatik boshlanmaydi.
Qayta ishga tushirish va holat buyrug'i [README_RUN.md](../README_RUN.md) da.
