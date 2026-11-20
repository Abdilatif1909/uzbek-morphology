# UDPipe 1 pipeline sinovi

- Paket: `ufal.udpipe==1.4.0.1`.
- Siyosat SHA-256: `bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`.
- Python: `3.12.10`; qurilma: CPU.
- Fold 1 validation: 97 gap.
- Test to'plamlari ochilmadi; natijalar konfiguratsiya tanlashda ishlatilmadi.

| Kirish sharoiti | O'qitish vaqti, soniya | Round-trip |
|---|---:|---|
| form_only | 36.011 | passed |
| gold_upos | 46.887 | passed |
| gold_upos_feats | 54.067, 53.739 | passed |
| predicted_morphology | 63.389 | passed |

Determinism: `True`; takrorlangan sharoit: `gold_upos_feats`. Tekshiruvdagi fitlar: 2. Pooled UAS/LAS hisoblanmadi.
