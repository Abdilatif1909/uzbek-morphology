# C34 post-hoc: FEATS kodlanishi va UDPipe registr bo'yicha manba dalillari

Post-hoc, tadqiqiy (C34). Talqin yo'q: faqat manba kodi qatorlari, ishlatilgan
parametrlar va saqlangan fayllardan olingan sanoqlar. Tekshirilgan sana: 2026-12-21.

## 1. UDPipe 1 (Parsito): FEATS kodlanishi

Manba: UDPipe `v1.4.0` tegi, commit `a0e72fcb1ba0d36998dc671db4350bbd159861b5`
(https://github.com/ufal/udpipe/tree/a0e72fcb1ba0d36998dc671db4350bbd159861b5).
O'rnatilgan paket `ufal.udpipe 1.4.0.1`; worker kutubxona versiyasini `1.4.0` deb
tekshiradi (`src/tier23_udpipe_v2_worker.py`, `main`). Paket binari bu teg bilan
baytma-bayt solishtirilmagan.

- [src/trainer/trainer_morphodita_parsito.cpp#L298](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/trainer/trainer_morphodita_parsito.cpp#L298):
  `int embedding_feats = 20; if (!option_int(parser, "embedding_feats", embedding_feats, error)) return false;`
- [#L307](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/trainer/trainer_morphodita_parsito.cpp#L307):
  `if (embedding_feats) embeddings.append("feats ").append(to_string(embedding_feats)).append(" 1\n");`
  — `feats` embedding: o'lcham 20, min_count 1.
- [src/parsito/configuration/value_extractor.cpp#L49-L50](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/configuration/value_extractor.cpp#L49-L50):
  `case FEATS:` / `value.assign(n.feats);` — qiymat butun FEATS satri.
- [src/parsito/parser/parser_nn.cpp#L115-L116](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/parser/parser_nn.cpp#L115-L116):
  `values[j].extract(t.nodes[i], w->embeddings_values[i][j]);` /
  `w->embeddings[i][j] = embeddings[j].lookup_word(w->embeddings_values[i][j], w->word_buffer);`
  — har token uchun FEATS satri lug'atdan bitta ID sifatida izlanadi.
- [src/parsito/parser/parser_nn_trainer.cpp#L214-L215](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/parser/parser_nn_trainer.cpp#L214-L215):
  `vector<float> unknown_weights(dimension);` / `if (min_count > 1) {` — noma'lum qiymat
  vektori faqat `min_count > 1` bo'lsa tasodifiy qiymat bilan to'ldiriladi; aks holda nol bilan qoladi.
- [src/parsito/embedding/embedding.cpp#L68](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/embedding/embedding.cpp#L68):
  `return unknown_index;` — lug'atda topilmagan satr.

Ishlatilgan parametrlar (`src/tier23_worker.py` `_parse_options`, `FIXED_SETTINGS`;
`results/tier23/final_c33/models_manifest.json`):

| Model | Parser opsiyalari |
|---|---|
| udpipe-gold_upos_feats-cfg08 | use_gold_tags=1; iterations=10; hidden_layer=200; batch_size=10; learning_rate_final=0.001; early_stopping=1; structured_interval=8; learning_rate=0.03; l2=0.55; embedding_upostag va embedding_feats berilmagan (standart 20) |
| udpipe-gold_upos-cfg07 | xuddi shu, l2=0.25; embedding_feats=0 |
| udpipe-form_only-cfg07 | l2=0.25; embedding_upostag=0; embedding_feats=0 |

O'qitish logi (`results/_final_c33/fits/udpipe-gold_upos_feats-cfg08/attempt001/train.log`, gitignored):
`Initialized 'feats' embedding with 0,204 words and 0.0%,100.0% coverage.` —
final_train dagi 204 ta farqli FEATS satri (`_` bilan), `feats_coverage.json` dagi
`inventory.feats_strings = 204` bilan teng.

Test tokenlarining FEATS satri final_train lug'atida yo'qligi (xom satr; kalitlar
tartiblanganda ham son o'zgarmaydi, tartiblanmagan satrlar 0):

| Dataset | Token | Lug'atda yo'q FEATS satri |
|---|---:|---:|
| UT-500 | 5930 | 1170 |
| UzUDT-197 | 2112 | 127 |

## 2. Stanza: ufeats embedding

Manba: Stanza commit `53d604d067c507837471354bbee16938585c164b` (siyosatda pinlangan),
o'rnatilgan nusxa `venv-stanza/Lib/site-packages/stanza/`. `depparse/model.py` C28
backport (`patches/stanza-1753.diff`, commit `56f8ab7`) bilan o'zgargan, shuning uchun
qator raqamlari o'rnatilgan fayldan olingan.

- `stanza/models/pos/vocab.py` L50–51:
  `class FeatureVocab(CompositeVocab):` / `def __init__(self, data=None, lang="", idx=0, sep="|", keyed=True):`
- `stanza/models/depparse/data.py` L283: `featsvocab = FeatureVocab(data, self.args['shorthand'], idx=3)`
- `stanza/models/common/vocab.py` L153: `parts = unit.split(self.sep)`; L171:
  `return [self._unit2id[k].get(parts[k], UNK_ID) if k in parts else EMPTY_ID for k in self._unit2id]`
  — FEATS kalitlarga ajratiladi; har kalit uchun alohida ID; lug'atda yo'q qiymat — `UNK_ID` (1),
  token'da yo'q kalit — `EMPTY_ID` (2); lug'atda yo'q kalit ro'yxatga kirmaydi.
- `stanza/models/depparse/model.py` L102–103:
  `for l in vocab['feats'].lens():` / `self.ufeats_emb.append(nn.Embedding(l, self.args['tag_emb_dim'], padding_idx=0))`
  — har kalit uchun alohida embedding jadvali.
- L196–197: `for i in range(len(self.vocab['feats'])):` / `feats_emb += self.ufeats_emb[i](ufeats[:, :, i])` — yig'indi.
- L200–201: `if self.args.get('ufeats_embedding_fixed', False):` / `inputs += [feats_emb]` (C28 backport).

Saqlangan model (`results/_final_c33/fits/stanza-gold_upos_feats-cfg03-seed42/attempt001/model.pt`):
`use_ufeats=True`, `ufeats_embedding_fixed=True`, `tag_emb_dim=50`; FEATS lug'atida 17 kalit
(Aspect, Case, Evident, ExtPos, Mood, NumType, Number, Number[psor], Person, Person[psor],
Polarity, Poss, PronType, Reflex, Tense, VerbForm, Voice).

## 3. UDPipe gold sharoitlarida lower va cased natijalari

Manba (UDPipe v1.4.0, yuqoridagi commit):

- [src/parsito/configuration/value_extractor.cpp#L20](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/configuration/value_extractor.cpp#L20):
  `value.assign(n.form);` — FORM o'zgartirilmasdan olinadi.
- [src/parsito/embedding/embedding.cpp#L25](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/embedding/embedding.cpp#L25):
  `auto it = dictionary.find(word);` — avval aynan shakl izlanadi.
- [#L38-L49](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/embedding/embedding.cpp#L38-L49):
  birinchi va boshqa harflarda bosh harf bo'lsa, birinchisidan boshqasi kichik harfga o'tkazilib izlanadi.
- [#L51-L55](https://github.com/ufal/udpipe/blob/a0e72fcb1ba0d36998dc671db4350bbd159861b5/src/parsito/embedding/embedding.cpp#L51-L55):
  `utf8::map(unicode::lowercase, word, buffer);` — topilmasa va bosh harf bo'lsa, butun shakl kichik
  harfga o'tkazilib qayta izlanadi.

Bu qidiruv parser kirishidagi barcha embeddinglarga (shu jumladan `form`) qo'llanadi
(`parser_nn.cpp` L116). Bu manba kodi ichki "kichik harfga keltirish" emas, balki lug'atda
topilmagan shakl uchun zaxira qidiruvdir.

Sanoqlar (saqlangan fayllardan):

- UDPipe o'qitish kirishi (`.../udpipe-gold_upos_feats-cfg08/attempt001/train.conllu`) da bosh harfli
  FORM: 0 (`normalize_form` `lower()` qo'llaydi).
- UT-500 gold'da bosh harfli FORM: 775 / 5930 token.
- UT `ut_lower` va `ut_cased` bashoratlari orasida HEAD/DEPREL farq qilgan tokenlar:

| Model | Farqli token |
|---|---:|
| udpipe-form_only-cfg07 | 0 |
| udpipe-gold_upos-cfg07 | 0 |
| udpipe-gold_upos_feats-cfg08 | 0 |
| udpipe-predicted_morphology-cfg11 | 546 |
| stanza-gold_upos_feats-cfg03-seed42 (taqqoslash uchun) | 75 |

Tekshirilmagan: predicted_morphology dagi MorphoDiTa tagger'ning registrga munosabati
(manba kodi o'qilmadi); Stanza'ning so'z embeddingida registr bilan ishlash.

## 4. Konfiguratsiya farqi (UDPipe)

UDPipe gold_upos (cfg07: structured_interval=8, learning_rate=0.03, l2=0.25) va
gold_upos_feats (cfg08: structured_interval=8, learning_rate=0.03, l2=0.55)
konfiguratsiyalari farq qiladi (`results/tier23/final_c33/models_manifest.json`;
tanlov C30/C31, `results/tier23/udpipe1/cv_v2/summary.json`). Shuning uchun UDPipe'dagi
gold_upos → gold_upos_feats farqi konfiguratsiya (l2) ta'siridan ajratilmagan.
Stanza'da uchala sharoit bir xil cfg03 (hidden_dim=200, dropout=0.5,
max_steps_before_stop=1000), seed 42–46.
