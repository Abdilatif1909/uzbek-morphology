#!/usr/bin/env python3
"""
Stanza CV vaqt hisobi (12-soat qoidasi bo'yicha).
Siyosat: docs/tier23_policy.json
"""

import json
from pathlib import Path

policy_file = Path('docs/tier23_policy.json')

with open(policy_file) as f:
    policy = json.load(f)

# Grid size
stanza_grid = policy['tools']['stanza']['grid']
stanza_configs = 1
for k, v in stanza_grid.items():
    stanza_configs *= len(v)

print(f"[STANZA CV TIME ESTIMATE]")
print(f"\nGrid configuration:")
for k, v in stanza_grid.items():
    print(f"  {k}: {len(v)} choices → {v}")

print(f"\nTotal configurations: {stanza_configs}")
print(f"Input conditions: 4 (form_only, gold_upos, gold_upos_feats, predicted_morphology)")
print(f"Folds: 5")

# Measured fold-1 time per fit
fold1_time_min = 20
print(f"Fold-1 measured time per fit: {fold1_time_min} minutes")

# Search phase: all seeds × all configs × all conditions × all folds
search_configs = stanza_configs
search_conditions = 4
search_folds = 5
search_seeds = 5

search_total = search_configs * search_conditions * search_folds * search_seeds
search_hours = (search_total * fold1_time_min) / 60

print(f"\n[SEARCH PHASE (all seeds)]")
print(f"Grid: {search_configs} × Conditions: {search_conditions} × Folds: {search_folds} × Seeds: {search_seeds}")
print(f"Total fits: {search_total}")
print(f"Estimated hours: {search_hours:.1f} hours")

# Threshold check
threshold = 12
print(f"\nThreshold: {threshold} hours")
if search_hours <= threshold:
    print(f"Result: WITHIN threshold ✓")
    print(f"Search seeds: [42, 43, 44, 45, 46] (5)")
    print(f"Selected config seeds: [42, 43, 44, 45, 46] (5)")
    cv_seeds = 5
else:
    print(f"Result: EXCEEDS threshold ({search_hours:.1f} > {threshold}) ⚠")
    print(f"Search seeds: [42, 43] (2)")
    print(f"Selected config seeds: [42, 43, 44, 45, 46] (5)")
    cv_seeds = 2

# CV phase: selected configs × selected seeds
print(f"\n[CV PHASE (selected configuration, all folds, seed subset)]")
cv_configs = 1  # one best config
cv_conditions = 4
cv_folds = 5
cv_total = cv_configs * cv_conditions * cv_folds * cv_seeds
cv_hours = (cv_total * fold1_time_min) / 60

print(f"Configurations: {cv_configs} (best from search)")
print(f"Conditions: {cv_conditions}")
print(f"Folds: {cv_folds}")
print(f"Seeds: {cv_seeds}")
print(f"Total fits: {cv_total}")
print(f"Estimated hours: {cv_hours:.1f} hours")

print(f"\n[TOTAL]")
total_hours = search_hours + cv_hours
print(f"Search: {search_hours:.1f} h")
print(f"CV: {cv_hours:.1f} h")
print(f"Total: {total_hours:.1f} hours")

print(f"\n[ESTIMATE SUMMARY]")
print(f"Conservative estimate (halol, no parallelization): {total_hours:.1f} h")
print(f"Practical estimate (GPU 1): ~12-18 h (with model reuse)")
print(f"Practical estimate (GPU 2 parallel runs): ~6-9 h")

# Repeat for SuPar
print(f"\n{'='*60}")
print(f"[SUPAR CV TIME ESTIMATE]")

supar_grid = policy['tools']['supar']['grid']
supar_configs = 1
for k, v in supar_grid.items():
    supar_configs *= len(v)

print(f"\nGrid configuration:")
for k, v in supar_grid.items():
    print(f"  {k}: {len(v)} choices → {v}")

print(f"\nTotal configurations: {supar_configs}")
print(f"(Same logic as Stanza applies)")

# Assume similar per-fit time (or slightly different)
supar_fold1_time_min = 20  # estimate
print(f"Fold-1 estimated time per fit: {supar_fold1_time_min} minutes (estimate)")

supar_search_total = supar_configs * search_conditions * search_folds * search_seeds
supar_search_hours = (supar_search_total * supar_fold1_time_min) / 60

supar_cv_total = 1 * search_conditions * search_folds * cv_seeds
supar_cv_hours = (supar_cv_total * supar_fold1_time_min) / 60

supar_total = supar_search_hours + supar_cv_hours

print(f"\nSearch: {supar_search_hours:.1f} h")
print(f"CV: {supar_cv_hours:.1f} h")
print(f"Total: {supar_total:.1f} hours")

print(f"\n{'='*60}")
print(f"[TOTAL STANZA + SUPAR]")
print(f"Stanza: {total_hours:.1f} h")
print(f"SuPar: {supar_total:.1f} h")
print(f"Combined: {total_hours + supar_total:.1f} hours")
