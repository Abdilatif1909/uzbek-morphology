import json
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import stanza_cv_runner as cv


SENTENCE = (
    "# sent_id = synthetic\n"
    "1\tbola\tbola\tNOUN\tN\tCase=Nom\t2\tnsubj\t_\t_\n"
    "2\tyugurdi\tyugurmoq\tVERB\tV\tTense=Past\t0\troot\t_\t_\n\n"
)


@pytest.mark.parametrize("condition", cv.CONDITIONS)
def test_training_uses_fresh_inner_inputs_before_outer(monkeypatch, tmp_path, condition):
    inner = tmp_path / "inner"
    inner.mkdir()
    for name in ("train", "dev"):
        (inner / f"{name}.conllu").write_text(SENTENCE, encoding="utf-8")
    attempt = tmp_path / "attempt"
    attempt.mkdir()
    outer = tmp_path / "not-yet-opened"
    loader = SimpleNamespace(split_dir=outer)
    split = {"folds": [{"train": {"filename": "train.conllu"},
                        "dev": {"filename": "dev.conllu"}}]}
    monkeypatch.setattr(cv, "INNER", inner)
    cfg = {"hidden_dim": 200, "dropout": 0.33, "max_steps_before_stop": 1000, "index": 1}
    fixed = {"eval_interval": 100, "max_steps": 50000, "batch_size": 5000}

    def fake_train(command, log):
        assert not outer.exists()
        assert str(outer) not in " ".join(command)
        assert str(attempt / "train.conllu") in command
        assert str(attempt / "dev.conllu") in command
        for name in ("train", "dev"):
            rows = (attempt / f"{name}.conllu").read_text(encoding="utf-8").splitlines()
            tokens = [line.split("\t") for line in rows if line and not line.startswith("#")]
            assert [(row[6], row[7]) for row in tokens] == [("2", "nsubj"), ("0", "root")]
            assert all(row[4] == "_" for row in tokens)
        raise RuntimeError("train gate")

    monkeypatch.setattr(cv, "train", fake_train)
    with pytest.raises(RuntimeError, match="train gate"):
        cv.fit(loader, split, 1, condition, cfg, 42, fixed, attempt)
    predict = attempt / "predict.conllu"
    cv.prepare_predict_input(inner / "dev.conllu", predict, condition)
    rows = predict.read_text(encoding="utf-8").splitlines()
    tokens = [line.split("\t") for line in rows if line and not line.startswith("#")]
    assert all(row[6:8] == ["_", "_"] for row in tokens)


def test_predicted_morphology_is_blocked(tmp_path):
    with pytest.raises(ValueError, match="Qo'llab-quvvatlanmagan"):
        cv.fit(None, None, 1, "predicted_morphology", {}, 42, {}, tmp_path)


def test_group_leakage_is_rejected():
    pairs = [{"left": "a", "right": "b"}]
    with pytest.raises(ValueError, match="group crosses inner"):
        cv.verify_partition(["a"], ["b"], ["a", "b"], pairs)


def test_resume_copies_verified_checkpoint_and_rejects_changed_hash(monkeypatch, tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    (old / "model.pt").write_bytes(b"model")
    (old / "model_checkpoint.pt").write_bytes(b"checkpoint")
    (old / "train.conllu").write_bytes(b"train")
    (old / "dev.conllu").write_bytes(b"dev")
    monkeypatch.setattr(cv, "model_info", lambda model, checkpoint: {
        "model": {"sha256": cv.sha256(model)},
        "checkpoint": {"sha256": cv.sha256(checkpoint)},
    })
    recorded = cv.model_info(old / "model.pt", old / "model_checkpoint.pt")
    inputs = {name: cv.sha256(old / f"{name}.conllu") for name in ("train", "dev")}
    entry = {"checkpoint_info": recorded, "input_sha256": inputs}
    assert cv.prepare_resume(old, entry, new)["checkpoint_info"] == recorded
    assert cv.sha256(new / "model_checkpoint.pt") == recorded["checkpoint"]["sha256"]
    (old / "model_checkpoint.pt").write_bytes(b"changed")
    another = tmp_path / "another"
    another.mkdir()
    with pytest.raises(ValueError, match="SHA-256"):
        cv.prepare_resume(old, entry, another)
    assert not list(another.iterdir())


def test_restart_from_scratch_ignores_partial_attempt(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    (old / "model.pt").write_bytes(b"partial")
    entry = {"restart_from_scratch": True, "input_sha256": {}}
    assert cv.prepare_resume(old, entry, new) is None
    assert not list(new.iterdir())
    assert (old / "model.pt").read_bytes() == b"partial"


def test_failed_attempt_is_not_skipped(monkeypatch, tmp_path):
    output = tmp_path / "output"
    output.mkdir()
    monkeypatch.setattr(cv, "OUTPUT", output)
    monkeypatch.setattr(cv, "ROOT", tmp_path)
    monkeypatch.setattr(cv, "prevent_sleep", lambda _: nullcontext())
    monkeypatch.setattr(cv, "ensure_previous_parser_stopped", lambda _: None)
    calls = []

    def fake_fit(loader, inner, fold, condition, config, seed, fixed, attempt, resume, on_inputs):
        calls.append(attempt.name)
        if len(calls) == 1:
            raise RuntimeError("simulated failure")
        prediction = attempt / "heldout_prediction.conllu"
        prediction.write_text("prediction", encoding="utf-8")
        result = attempt / "result.json"
        result.write_text(json.dumps({"prediction_sha256": cv.sha256(prediction)}), encoding="utf-8")
        return result

    monkeypatch.setattr(cv, "fit", fake_fit)
    args = SimpleNamespace(fold=1, condition="gold_upos_feats", seed=42)
    fit_id = "fold1-gold_upos_feats-cfg01-seed42"
    with pytest.raises(RuntimeError, match="simulated failure"):
        cv.run_fit(args, None, None, {}, {}, fit_id)
    cv.run_fit(args, None, None, {}, {}, fit_id)
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    entry = manifest["fits"][fit_id]
    assert calls == ["attempt001", "attempt002"]
    assert [item["status"] for item in entry["history"]] == ["failed", "completed"]
    assert entry["status"] == "completed"


def test_cv_seed_and_condition_order():
    policy = {
        "data": {"folds": 5},
        "tools": {"stanza": {"grid": {
            "hidden_dim": [200, 400], "dropout": [0.33, 0.5],
            "max_steps_before_stop": [1000, 2000],
        }}},
    }
    jobs = list(cv.cv_jobs(policy, {"search_seeds": [42, 43]}))
    assert len(jobs) == 240
    assert jobs[0] == (42, "gold_upos_feats", 1, 1)
    assert jobs[39] == (42, "gold_upos_feats", 8, 5)
    assert jobs[40] == (42, "gold_upos", 1, 1)
    assert jobs[80] == (42, "form_only", 1, 1)
    assert jobs[120] == (43, "gold_upos_feats", 1, 1)
    assert jobs[-1] == (43, "form_only", 8, 5)


@pytest.mark.parametrize(("failures", "expected_status", "attempts"), [
    (1, "completed", 2),
    (2, "failed", 2),
])
def test_cv_retries_once_and_preserves_history(
        monkeypatch, tmp_path, failures, expected_status, attempts):
    output = tmp_path / "output"
    output.mkdir()
    monkeypatch.setattr(cv, "OUTPUT", output)
    monkeypatch.setattr(cv, "ROOT", tmp_path)
    monkeypatch.setattr(cv, "prevent_sleep", lambda _: nullcontext())
    monkeypatch.setattr(cv, "ensure_previous_parser_stopped", lambda _: None)
    calls = []

    def fake_fit(loader, inner, fold, condition, config, seed, fixed, attempt, resume, on_inputs):
        calls.append(attempt.name)
        if len(calls) <= failures:
            raise cv.FitFailedError("simulated parser failure")
        prediction = attempt / "heldout_prediction.conllu"
        prediction.write_text("prediction", encoding="utf-8")
        result = attempt / "result.json"
        result.write_text(json.dumps({"prediction_sha256": cv.sha256(prediction)}), encoding="utf-8")
        return result

    monkeypatch.setattr(cv, "fit", fake_fit)
    args = SimpleNamespace(fold=1, condition="gold_upos_feats", seed=42)
    fit_id = "fold1-gold_upos_feats-cfg01-seed42"
    cv.run_cv_fit(args, None, None, {}, {}, fit_id)
    cv.run_cv_fit(args, None, None, {}, {}, fit_id)
    entry = json.loads((output / "manifest.json").read_text(encoding="utf-8"))["fits"][fit_id]
    assert entry["status"] == expected_status
    assert entry["attempts"] == attempts
    assert [item["status"] for item in entry["history"]] == (
        ["failed"] * failures + (["completed"] if expected_status == "completed" else []))
    assert calls == ["attempt001", "attempt002"]
    if failures == 2:
        next_args = SimpleNamespace(fold=2, condition="gold_upos_feats", seed=42)
        next_id = "fold2-gold_upos_feats-cfg01-seed42"
        cv.run_cv_fit(next_args, None, None, {}, {}, next_id)
        manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["fits"][next_id]["status"] == "completed"


def test_cv_does_not_hide_integrity_errors(monkeypatch, tmp_path):
    monkeypatch.setattr(cv, "OUTPUT", tmp_path)
    monkeypatch.setattr(cv, "run_fit", lambda *args: (_ for _ in ()).throw(ValueError("SHA-256")))
    with pytest.raises(ValueError, match="SHA-256"):
        cv.run_cv_fit(None, None, None, None, None, "fit")


@pytest.mark.parametrize(("seconds", "seeds", "fits"), [
    (10, [42, 43, 44, 45, 46], 600),
    (100, [42, 43], 240),
])
def test_cv_budget_uses_five_seed_estimate_and_excludes_trial(
        monkeypatch, tmp_path, seconds, seeds, fits):
    trial = tmp_path / "trial"
    trial.mkdir()
    result = trial / "result.json"
    result.write_text(json.dumps({
        "selection_use": False, "fit_wall_seconds": seconds,
        "timing": {"training_seconds": seconds - 1},
    }), encoding="utf-8")
    (trial / "manifest.json").write_text(json.dumps({
        "selection_use": False,
        "fits": {"fold1-gold_upos_feats-cfg01-seed42": {
            "status": "completed", "result": str(result.relative_to(tmp_path)),
            "result_sha256": cv.sha256(result),
        }},
    }), encoding="utf-8")
    monkeypatch.setattr(cv, "TRIAL_OUTPUT", trial)
    monkeypatch.setattr(cv, "ROOT", tmp_path)
    policy = {
        "data": {"folds": 5},
        "tools": {"stanza": {"grid": {
            "hidden_dim": [200, 400], "dropout": [0.33, 0.5],
            "max_steps_before_stop": [1000, 2000],
        }}},
        "search_budget": {
            "threshold_hours": 12,
            "at_or_below_threshold": {"search_seeds": [42, 43, 44, 45, 46]},
            "above_threshold": {"search_seeds": [42, 43]},
        },
    }
    budget = cv.cv_budget(policy)
    assert budget["search_seeds"] == seeds
    assert budget["planned_fit_count"] == fits
    assert budget["trial_selection_use"] is False


def test_selected_seed_plan_uses_committed_selection(tmp_path):
    policy = json.loads(cv.POLICY_PATH.read_text(encoding="utf-8"))
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    grid = cv.configurations(policy)
    rows = [{"condition": condition, "configuration_id": "cfg03", "configuration": grid[2],
             "fit_wall_seconds_mean": 100.0} for condition in cv.CONDITIONS]
    summary = cv.ROOT / "results" / "_pytest_selection_summary.json"
    payload = {"policy_sha256": cv.POLICY_SHA256, "run_id": "tier23-stanza-cv-v2",
               "inputs": {"cv_manifest_sha256": cv.sha256(manifest)}, "fit_count": 240,
               "failed_fit_count": 0, "budget_branch": "above_threshold",
               "selected_configurations": rows}
    summary.write_text(json.dumps(payload), encoding="utf-8")
    try:
        plan = cv.selected_seed_plan(policy, summary, manifest)
        assert plan["seeds"] == [44, 45, 46]
        assert plan["planned_fit_count"] == 45
        assert plan["selected_configurations"] == {c: 3 for c in cv.CONDITIONS}
        jobs = cv.selected_seed_jobs(plan)
        assert len(jobs) == 45 and jobs[0] == (44, "gold_upos_feats", 3, 1)
        manifest.write_text('{"changed": true}', encoding="utf-8")
        with pytest.raises(ValueError, match="CV manifestiga mos emas"):
            cv.selected_seed_plan(policy, summary, manifest)
    finally:
        summary.unlink()
