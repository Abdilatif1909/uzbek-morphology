@echo off
cd /d D:\Maqolar\uzbek-morphology
call venv-supar\Scripts\activate.bat
python -m supar.cmds.biaffine_dep train ^
  --train results\tier4_supar\fold1\gold_upos_feats\train.conllu ^
  --dev results\tier4_supar\fold1\gold_upos_feats\valid.conllu ^
  --test results\tier4_supar\fold1\gold_upos_feats\valid.conllu ^
  --path results\_supar_cv_v2\fold1_gold_upos_feats_s42\model ^
  --epochs 2 ^
  --batch-size 1000 ^
  --seed 42 ^
  --build
