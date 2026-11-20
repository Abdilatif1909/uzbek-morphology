# UDPipe 1 V4 CV natijalari

- Run ID: `tier23-udpipe1-cv-v1`.
- Siyosat SHA-256: `bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63`.
- Qurilma: CPU; seed: No seed argument; fold-1 determinism confirmed, one run per fold/configuration.
- Faqat validation ishlatildi; final test ochilmadi.
- Noto'g'ri daraxtlar jami: 0.

| Kirish sharoiti | Tanlangan konfiguratsiya | Pooled UAS | Pooled LAS | PUNCTsiz UAS | PUNCTsiz LAS | Noto'g'ri daraxt |
|---|---|---:|---:|---:|---:|---:|
| form_only | {'structured_interval': 8, 'learning_rate': 0.03, 'l2': 0.25} | 62.50% | 41.49% | 58.54% | 32.08% | 0 |
| gold_upos | {'structured_interval': 8, 'learning_rate': 0.03, 'l2': 0.55} | 67.48% | 51.40% | 64.23% | 43.92% | 0 |
| gold_upos_feats | {'structured_interval': 10, 'learning_rate': 0.03, 'l2': 0.55} | 69.28% | 56.32% | 66.81% | 50.44% | 0 |
| predicted_morphology | {'structured_interval': 0, 'learning_rate': 0.03, 'l2': 0.55} | 66.91% | 50.15% | 64.14% | 42.97% | 0 |

Har bir fold/configuration bashorati alohida CoNLL-U faylida saqlandi; to'liq run ma'lumotlari JSON hisobotida.
