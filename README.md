# Morphological features in low-resource Uzbek dependency parsing

Code, frozen experimental policy, split manifests, result summaries and paper
tables for the paper *Morphological Features in Low-Resource Uzbek Dependency
Parsing: A Controlled Comparison of Statistical and Neural Parsers* (in
preparation).

The study compares UDPipe 1 (`ufal.udpipe` 1.4.0.1) and Stanza 1.15.1 (with a
backported FEATS-embedding fix) under three gold-input conditions (form only,
gold UPOS, gold UPOS+FEATS). Models are trained on the UzUDT training data and
evaluated once on the UzUDT and UT test sets of Universal Dependencies
release 2.19. UDPipe 1 with predicted morphology and a statistical baseline are
reported descriptively.

## Data partitions

From `paper/tables/data.tex` (V4 split, UD release 2.19):

| Partition | Sentences | Tokens | Use |
|---|---:|---:|---|
| UzUDT train (CV, 5 folds) | 483 | 5442 | model selection (CV) |
| final train | 435 | – | final models |
| internal dev | 48 | – | early stopping only |
| UzUDT test | 197 | 2112 | final test |
| UT test | 500 | 5930 | final test |

UzUDT test sentences s117, s129, s130 and s132 are excluded from the primary
test view (leakage audit; see `docs/decisions.md`). Results are in
`paper/tables/` and `results/tier23/`.

## Repository layout

| Path | Content |
|---|---|
| `src/` | Normalization, splits, evaluation, training/evaluation workers, analyses |
| `scripts/` | Setup, final training and the single final-test script (`final_test_c33.py`); `fold1_*`, `*_trial*` files are early pipeline trials |
| `tests/` | Unit tests (`pytest tests`) |
| `docs/` | Decision log (`decisions.md`), frozen policies (`tier1_policy.json`, `tier23_policy.json`), audits and plans (mostly in Uzbek) |
| `data/splits/` | Split manifests with sentence IDs and SHA-256 hashes (CoNLL-U files are rebuilt locally) |
| `results/` | Cross-validation, final-test and post-hoc summaries (JSON/Markdown) |
| `paper/` | LaTeX source (`main.tex`, `refs.bib`) and `make_tables.py` |
| `patches/` | Stanza pull request 1753 backport |

Not included: the source treebanks (`data/raw/`), derived CoNLL-U files,
trained models and checkpoints, test-set predictions with gold columns
(`results/tier23/final_test/predictions/`, `evaluations/`), and local logs.

## Getting the data

The treebanks are cloned from their pinned commits and the splits are rebuilt
and checked against the committed manifests:

- UD_Uzbek-UzUDT, commit `170a1b303619b58273b4bc84fe45c241a039101f`
- UD_Uzbek-UT, commit `95d31e8a28d999365c5f241d6a2731745ce70234`

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

`scripts/setup.ps1` creates `venv`, installs `requirements.txt`, clones the
treebanks, runs apostrophe normalization and rebuilds the V4 split, comparing
every output hash with `data/splits/v4/manifest.json`. Parser environments
(`venv-udpipe`, `venv-stanza`) and GPU setup are described in `README_RUN.md`
(in Uzbek). The CoNLL 2018 evaluation script is downloaded to
`data/external/conll18_ud_eval.py` and checked by SHA-256
(`src/evaluation.py`).

## Tests and tables

```powershell
.\venv\Scripts\python.exe -m pytest tests
.\venv\Scripts\python.exe paper\make_tables.py
```

`paper/make_tables.py` regenerates all tables in `paper/tables/` from the saved
result JSON files and records their SHA-256 hashes in `paper/tables/sources.json`.
Compiling the paper requires a TeX distribution with the `acmart` class.

## Licenses

- Code: MIT License (`LICENSE`).
- Files derived from the UD treebanks (manifests, result reports, examples):
  CC BY-SA 4.0 (`LICENSE-DATA`), with attribution to UD_Uzbek-UzUDT and
  UD_Uzbek-UT.
- Third-party components: `THIRD_PARTY.md`.

## Citation

See `CITATION.cff`. TODO: DOI after publication.
