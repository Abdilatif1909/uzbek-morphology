#!/usr/bin/env python3
"""CV time estimate for Stanza and SuPar (12-hour rule)."""

import json

policy = json.load(open('docs/tier23_policy.json'))

# Stanza grid size
stanza_grid = policy['tools']['stanza']['grid']
stanza_configs = 1
for v in stanza_grid.values():
    stanza_configs *= len(v)

fold1_time_min = 20  # measured from fold-1 training
conditions = 4
folds = 5

print("[STANZA CV TIME ESTIMATE]")
print(f"Grid configurations: {stanza_configs}")
for k, v in stanza_grid.items():
    print(f"  {k}: {v}")

# Search phase with all seeds
search_seeds_full = 5
search_total = stanza_configs * conditions * folds * search_seeds_full
search_hours_full = (search_total * fold1_time_min) / 60

print(f"\nIf using 5 seeds for search:")
print(f"  Total fits: {search_total}")
print(f"  Hours: {search_hours_full:.0f}")

threshold = 12
if search_hours_full <= threshold:
    print(f"  WITHIN threshold ({search_hours_full:.0f} <= {threshold}) -> proceed with 5 seeds")
    search_seeds = 5
    search_hours = search_hours_full
else:
    print(f"  EXCEEDS threshold ({search_hours_full:.0f} > {threshold}) -> reduce to 2 seeds")
    search_seeds = 2
    search_total = stanza_configs * conditions * folds * search_seeds
    search_hours = (search_total * fold1_time_min) / 60
    print(f"  Reduced search: {search_total} fits = {search_hours:.0f} hours")

# CV phase: best config, all folds, 5 seeds (always)
cv_total = 1 * conditions * folds * 5
cv_hours = (cv_total * fold1_time_min) / 60

print(f"\nCV phase (best config, 5 seeds):")
print(f"  Total fits: {cv_total}")
print(f"  Hours: {cv_hours:.0f}")

print(f"\nStanza total: {search_hours + cv_hours:.0f} hours")
print(f"Search seeds: [{', '.join(map(str, range(42, 42+search_seeds)))}]")
print(f"CV seeds: [42, 43, 44, 45, 46]")

# SuPar
supar_grid = policy['tools']['supar']['grid']
supar_configs = 1
for v in supar_grid.values():
    supar_configs *= len(v)

print(f"\n[SUPAR CV TIME ESTIMATE]")
print(f"Grid configurations: {supar_configs}")
for k, v in supar_grid.items():
    print(f"  {k}: {v}")

supar_search = supar_configs * conditions * folds * search_seeds
supar_search_hours = (supar_search * fold1_time_min) / 60
supar_cv = 1 * conditions * folds * 5
supar_cv_hours = (supar_cv * fold1_time_min) / 60

print(f"\nSearch: {supar_search} fits = {supar_search_hours:.0f} hours")
print(f"CV: {supar_cv} fits = {supar_cv_hours:.0f} hours")
print(f"SuPar total: {supar_search_hours + supar_cv_hours:.0f} hours")

print(f"\n[TOTAL SEQUENTIAL GPU TIME]")
total_hours = (search_hours + cv_hours) + (supar_search_hours + supar_cv_hours)
print(f"Stanza: {search_hours + cv_hours:.0f} hours")
print(f"SuPar:  {supar_search_hours + supar_cv_hours:.0f} hours")
print(f"Total:  {total_hours:.0f} hours")
print(f"\nNote: This is conservative (no parallelization, no model reuse)")
print(f"      With GPU available 24/7, practical time ~{total_hours / 24:.1f} days")
