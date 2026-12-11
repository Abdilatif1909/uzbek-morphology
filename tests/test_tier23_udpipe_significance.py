import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_udpipe_significance as significance
from evaluation import SentenceCounts


def test_statistics_use_new_minus_old_and_one_holm_family(monkeypatch):
    rows = {
        "form_only": [SentenceCounts("s", 10, 2, 1, 10, 2, 1)],
        "gold_upos": [SentenceCounts("s", 10, 4, 3, 10, 4, 3)],
        "gold_upos_feats": [SentenceCounts("s", 10, 6, 5, 10, 6, 5)],
        "predicted_morphology": [SentenceCounts("s", 10, 3, 2, 10, 3, 2)],
    }

    def fake_bootstrap(new, old, **kwargs):
        assert kwargs["n_resamples"] == 10_000 and kwargs["seed"] == 42
        metric = kwargs["metric"]
        difference = (getattr(new[0], metric + "_correct")
                      - getattr(old[0], metric + "_correct")) / 10
        return {
            "system_a_minus_b": difference, "ci_low": difference - 0.1,
            "ci_high": difference + 0.1, "n_sentences": 1,
        }

    def fake_randomization(new, old, **kwargs):
        difference = fake_bootstrap(new, old, **kwargs)["system_a_minus_b"]
        return {"system_a_minus_b": difference, "p_value_two_sided": 0.01}

    monkeypatch.setattr(significance, "paired_bootstrap_ci", fake_bootstrap)
    monkeypatch.setattr(significance, "paired_randomization_test", fake_randomization)
    result = significance.calculate_statistics(rows)
    assert len(result) == 8
    assert result[0]["from"] == "form_only"
    assert result[0]["to"] == "gold_upos"
    assert result[0]["difference"] == pytest.approx(0.2)
    assert all(row["p_holm"] == pytest.approx(0.08) for row in result)


def test_deprel_ranking_and_fold_token_mismatch():
    def relation(total, correct):
        return {"tokens": total, "las": {"correct": correct}}

    breakdowns = {
        "gold_upos": {i: {"nsubj": relation(10, 4), "obj": relation(2, 0)}
                      for i in range(1, 6)},
        "gold_upos_feats": {i: {"nsubj": relation(10, 6), "obj": relation(2, 1)}
                            for i in range(1, 6)},
    }
    rows = significance.deprel_differences(breakdowns)
    assert [row["deprel"] for row in rows] == ["obj", "nsubj"]
    assert rows[0]["tokens"] == 10
    assert rows[0]["difference"] == pytest.approx(0.5)
    assert rows[1]["difference"] == pytest.approx(0.2)
    breakdowns["gold_upos_feats"][2]["obj"]["tokens"] = 3
    with pytest.raises(ValueError, match="token count mismatch"):
        significance.deprel_differences(breakdowns)


def test_selection_rejects_non_pooled_winner(monkeypatch):
    monkeypatch.setattr(significance, "CONDITIONS", ("form_only",))
    grid = [
        {"structured_interval": 0, "learning_rate": 0.01, "l2": 0.25},
        {"structured_interval": 8, "learning_rate": 0.01, "l2": 0.25},
    ]
    monkeypatch.setattr(significance, "_parameter_grid", lambda: grid)
    rows = [{
        "condition": "form_only", "configuration_id": f"cfg{i:02d}", "configuration": config,
        "pooled": {"official_punctuation_included": {"las": score}},
    } for i, (config, score) in enumerate(zip(grid, (0.6, 0.5)), 1)]
    summary = {
        "run_id": "tier23-udpipe1-cv-v2", "policy_sha256": significance.POLICY_SHA256,
        "inner_manifest_sha256": significance.INNER_MANIFEST_SHA256,
        "planned_fit_count": 10, "fit_count": 10, "failed_fit_count": 0,
        "configuration_results": rows, "selected_configurations": [{**rows[1], "status": "complete"}],
    }
    with pytest.raises(ValueError, match="pooled LAS configuration mismatch"):
        significance.select_configurations(summary)
    summary["selected_configurations"] = [{**rows[0], "status": "complete"}]
    assert significance.select_configurations(summary)["form_only"]["configuration_id"] == "cfg01"
