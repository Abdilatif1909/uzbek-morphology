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
| `scripts/` | Setup, final training and the single final-test script (`final_test_c33.py`) |
| `tests/` | Unit tests (`pytest tests`) |
| `docs/` | Decision log (`decisions.md`), frozen policies (`tier1_policy.json`, `tier23_policy.json`), audits and plans (mostly in Uzbek) |
| `data/splits/` | Split manifests with sentence IDs and SHA-256 hashes (CoNLL-U files are rebuilt locally) |
| `results/` | Cross-validation, final-test and post-hoc summaries (JSON/Markdown) |
| `paper/` | `make_tables.py` and the generated tables (`paper/tables/`) |
| `patches/` | Stanza pull request 1753 backport |

Not included: the source treebanks (`data/raw/`), CoNLL-U files, trained
models and checkpoints, test-set predictions with gold columns
(`results/tier23/final_test/predictions/`, `evaluations/`), local logs, early
pipeline-trial scripts, internal working notes and the LaTeX source of the
paper.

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

In a copy made from the release archive, some tests fail until the CoNLL 2018
evaluation script (`data/external/conll18_ud_eval.py`), the rebuilt split
files (`data/splits/v4/*.conllu`, created by `scripts/setup.ps1`) and the
parser environments (`venv`, `venv-stanza`) have been restored. The tests that
do not need these files, and `paper/make_tables.py`, run without them.

## Licenses

- Project code (`src/`, `scripts/`, `tests/`, `paper/make_tables.py` and
  similar files written for this project): The Unlicense (`LICENSE`).
  The Unlicense applies only to this project code. It does not apply to data
  derived from the treebanks or to third-party code.
- Data derived from the UD treebanks: CC BY-SA 4.0 (`LICENSE-DATA`), with
  attribution to UD_Uzbek-UzUDT and UD_Uzbek-UT. This includes split
  manifests with sentence IDs and every result file that contains treebank
  text, such as example sentences, word forms, tokens, label counts and
  evaluation reports in `results/`.
- Third-party code (the Stanza patch in `patches/`, the downloaded CoNLL 2018
  evaluation script, pip packages): under its own license, see
  `THIRD_PARTY.md`.

## Citation

See `CITATION.cff`. Zenodo DOI: [10.5281/zenodo.25558739](https://doi.org/10.5281/zenodo.25558739)
