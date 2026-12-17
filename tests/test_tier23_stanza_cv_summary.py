import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_stanza_cv_summary as summary


POLICY = {"tools": {"stanza": {"grid": {
    "hidden_dim": [200, 400], "dropout": [0.33, 0.5], "max_steps_before_stop": [1000, 2000]}}}}


def evaluation(las_correct, tokens=10):
    return {
        "corpus": {"sentences": 1, "tokens": tokens, "punct_tokens": 0},
        "primary_official_punct_included": {"UAS": {"correct": tokens}, "LAS": {"correct": las_correct}},
        "secondary_without_punct": {"UAS": {"total": tokens, "correct": tokens},
                                    "LAS": {"total": tokens, "correct": las_correct}},
        "invalid_tree_count": 0, "root_label_mismatch_tokens": 0,
    }


def make_results(score):
    results = {}
    for condition in summary.CONDITIONS:
        for index in range(1, 9):
            for seed in summary.SEEDS:
                for fold in summary.FOLDS:
                    fit_id = f"fold{fold}-{condition}-cfg{index:02d}-seed{seed}"
                    results[fit_id] = {"evaluation": evaluation(score(index, seed, fold)),
                                       "fit_wall_seconds": 100.0}
    return results


UDPIPE = {"selected_configurations": [
    {"condition": condition, "configuration_id": "cfg01", "configuration": {}, "pooled": {}}
    for condition in summary.CONDITIONS]}


def test_grid_order_matches_runner():
    grid = summary.configurations(POLICY)
    assert grid[0] == {"hidden_dim": 200, "dropout": 0.33, "max_steps_before_stop": 1000}
    assert grid[2] == {"hidden_dim": 200, "dropout": 0.5, "max_steps_before_stop": 1000}
    assert grid[7] == {"hidden_dim": 400, "dropout": 0.5, "max_steps_before_stop": 2000}


def test_selection_uses_mean_of_per_seed_pooled_las():
    # cfg05: seed 42 eng yaxshi, lekin seed o'rtachasi bo'yicha cfg02 yuqori.
    def score(index, seed, fold):
        if index == 5:
            return 10 if seed == 42 else 2
        if index == 2:
            return 7
        return 5
    _, selected = summary.summarize(make_results(score), POLICY, UDPIPE)
    for row in selected:
        assert row["configuration_id"] == "cfg02"
        assert row["per_seed_pooled_las_configuration_id"]["42"] == "cfg05"
        assert row["tie_break_used"] is False


def test_tie_prefers_smaller_hidden_dim_then_lexicographic():
    def score(index, seed, fold):
        return 8 if index in (3, 6) else 4
    _, selected = summary.summarize(make_results(score), POLICY, UDPIPE)
    for row in selected:
        assert row["configuration_id"] == "cfg03"
        assert row["tie_break_used"] is True
