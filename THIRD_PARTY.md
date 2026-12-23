# Third-party components

Licenses were checked against the sources below on 2026-12-23.

## Included in this repository

| File | Origin | License | Source checked |
|---|---|---|---|
| `patches/stanza-1753.diff` | Upstream Stanza pull request 1753 (merge commit `2e0700bbb9e025d19ea5d8e3f8a9e760dfc3c28d`), backported to Stanza 1.15.1 (commit `53d604d067c507837471354bbee16938585c164b`); see `docs/stanza_1753_backport.md` | Apache License 2.0 (Copyright 2019 The Board of Trustees of The Leland Stanford Junior University) | `LICENSE` at https://github.com/stanfordnlp/stanza/blob/53d604d067c507837471354bbee16938585c164b/LICENSE |

## Downloaded at run time, not included

| File | Origin | License | Source checked |
|---|---|---|---|
| `data/external/conll18_ud_eval.py` (CoNLL 2018 evaluation script v1.2, SHA-256 `589506a892ccb4aa8b0164b2dcc6536ecb571441786f0618c0f6328656c1a582`) | https://github.com/ufal/conll2018/blob/f2bc4dd16326d149d68bb53b427d3266fbe6a00a/evaluation_script/conll18_ud_eval.py | Mozilla Public License 2.0 (Copyright 2017, 2018 UFAL, Charles University) | header of the pinned file |
| UD treebanks `UD_Uzbek-UzUDT`, `UD_Uzbek-UT` | see `LICENSE-DATA` | CC BY-SA 4.0 | `LICENSE.txt` of each treebank at the pinned commits |

## Python dependencies (installed with pip, not included)

| Package | Version | License | Source checked |
|---|---|---|---|
| `ufal.udpipe` | 1.4.0.1 | MPL 2.0 | https://pypi.org/project/ufal.udpipe/1.4.0.1/ |
| `stanza` | 1.15.1 (with the patch above) | Apache 2.0 | https://pypi.org/project/stanza/1.15.1/ |
| `supar` | 1.1.4 (pinned in the policy; not used in the paper) | MIT | https://pypi.org/project/supar/1.1.4/ |
| `conllu` | 6.0.0 (`requirements.txt`) | MIT | https://pypi.org/pypi/conllu/6.0.0/json (`license` field: "The MIT License (MIT) Copyright (c) 2016 Emil Stenström") |

Other pinned dependencies (`numpy`, `pandas`, PyTorch and their dependencies)
are listed in `requirements*.txt` and `results/tier23/udpipe1/cv_v2/env_freeze.txt`;
their licenses were not checked individually.
