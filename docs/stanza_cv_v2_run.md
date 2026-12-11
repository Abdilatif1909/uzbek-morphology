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
