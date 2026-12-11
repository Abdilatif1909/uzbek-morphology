import csv
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tier23_udpipe_cv_v2 as cv


def test_training_does_not_read_or_receive_heldout(monkeypatch, tmp_path):
    inner = tmp_path / "inner"
    inner.mkdir()
    (inner / "train.conllu").write_text("train", encoding="utf-8")
    (inner / "dev.conllu").write_text("dev", encoding="utf-8")
    outer = tmp_path / "outer"
    loader = SimpleNamespace(split_dir=outer)
    split = {"folds": [{"train": {"filename": "train.conllu"},
                        "dev": {"filename": "dev.conllu"}}]}
    attempt = tmp_path / "attempt"
    attempt.mkdir()
    monkeypatch.setattr(cv, "INNER", inner)
    monkeypatch.setattr(
        cv, "prepare_condition_file",
        lambda source, target, condition: target.write_text(
            source.read_text(encoding="utf-8"), encoding="utf-8"),
    )

    def fake_train(command, log_path):
        assert command[2] == "train"
        assert str(attempt / "train.conllu") in command
        assert str(attempt / "dev.conllu") in command
        assert str(outer / "fold1_valid.conllu") not in command
        assert not outer.exists()
        raise RuntimeError("Training intentionally stopped.")

    monkeypatch.setattr(cv, "_execute", fake_train)
    monkeypatch.setattr(cv, "prepare_predict_input", lambda *args: pytest.fail(
        "Held-out preparation must follow successful training."))
    with pytest.raises(RuntimeError, match="intentionally stopped"):
        cv._fit(loader, split, 1, "gold_upos_feats", 12, attempt)


def test_inner_partition_rejects_group_leakage():
    pairs = [{"left": "a", "right": "b"}, {"left": "b", "right": "c"}]
    cv.verify_partition(["a", "b", "c"], ["d"], ["a", "b", "c", "d"], pairs)
    with pytest.raises(ValueError, match="group crosses inner"):
        cv.verify_partition(["a", "b"], ["c", "d"], ["a", "b", "c", "d"], pairs)
    with pytest.raises(ValueError, match="partition"):
        cv.verify_partition(["a", "b"], ["b", "c"], ["a", "b", "c"], pairs)


def test_failed_fit_is_retried_in_a_new_attempt(monkeypatch, tmp_path):
    monkeypatch.setattr(cv, "ROOT", tmp_path)
    monkeypatch.setattr(cv, "OUTPUT", tmp_path / "output")
    monkeypatch.setattr(cv, "_check_inputs", lambda: (None, None, {"planned_fit_count": 240}))
    monkeypatch.setattr(sys, "argv", [
        "runner", "--single", "--fold", "1", "--condition", "gold_upos_feats",
        "--config", "12",
    ])
    attempts = []

    def fake_fit(loader, inner, fold, condition, config, attempt_dir):
        attempts.append(attempt_dir.name)
        if len(attempts) == 1:
            raise RuntimeError("simulated failure")
        prediction = attempt_dir / "heldout_prediction.conllu"
        prediction.write_text("prediction", encoding="utf-8")
        result = attempt_dir / "result.json"
        result.write_text(json.dumps({
            "training_seconds": 1.0,
            "prediction_sha256": cv.sha256(prediction),
            "evaluation": {},
        }), encoding="utf-8")
        return result

    monkeypatch.setattr(cv, "_fit", fake_fit)
    with pytest.raises(RuntimeError, match="retryable"):
        cv.main()
    manifest_path = cv.OUTPUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entry = manifest["fits"]["fold1-gold_upos_feats-cfg12-rep1"]
    assert entry["status"] == "failed"
    cv.main()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entry = manifest["fits"]["fold1-gold_upos_feats-cfg12-rep1"]
    assert entry["status"] == "completed"
    assert attempts == ["attempt001", "attempt002"]
    assert entry["history"][0] == {
        "attempt": 1, "status": "failed", "error": "RuntimeError: simulated failure",
    }
    assert entry["history"][1]["attempt"] == 2
    assert entry["history"][1]["status"] == "completed"


def test_legacy_failed_attempt_keeps_error_on_retry():
    entry = {
        "status": "failed", "attempts": 1,
        "error": "ModuleNotFoundError: No module named 'ufal'",
    }
    new_entry = cv._start_attempt(entry)
    assert new_entry["attempts"] == 2
    assert new_entry["history"] == [
        {"attempt": 1, "status": "failed", "error": entry["error"]},
        {"attempt": 2, "status": "running"},
    ]


def test_full_cv_retries_once_and_continues_after_final_failure(monkeypatch, tmp_path):
    monkeypatch.setattr(cv, "ROOT", tmp_path)
    monkeypatch.setattr(cv, "OUTPUT", tmp_path / "output")
    cv.OUTPUT.mkdir()
    attempts = {}

    def fake_fit(loader, inner, fold, condition, config, attempt_dir):
        attempts[config] = attempts.get(config, 0) + 1
        if config == 1 or (config == 2 and attempts[config] == 1):
            raise RuntimeError("simulated failure")
        prediction = attempt_dir / "heldout_prediction.conllu"
        prediction.write_text("prediction", encoding="utf-8")
        result = attempt_dir / "result.json"
        result.write_text(json.dumps({"prediction_sha256": cv.sha256(prediction)}), encoding="utf-8")
        return result

    monkeypatch.setattr(cv, "_fit", fake_fit)
    monkeypatch.setattr(cv, "_summarize", lambda manifest: manifest)
    monkeypatch.setattr(cv, "_write_reports", lambda manifest, summary: None)
    args = SimpleNamespace(full_cv=True, single=False, workers=1)
    cv._run_jobs(args, None, None, [(1, "form_only", i) for i in (1, 2, 3)], {})
    manifest = json.loads((cv.OUTPUT / "manifest.json").read_text(encoding="utf-8"))
    assert attempts == {1: 2, 2: 2, 3: 1}
    entries = manifest["fits"]
    failed = entries["fold1-form_only-cfg01-rep1"]
    retried = entries["fold1-form_only-cfg02-rep1"]
    assert failed["status"] == "failed"
    assert [item["status"] for item in failed["history"]] == ["failed", "failed"]
    assert [item["status"] for item in retried["history"]] == ["failed", "completed"]
    assert entries["fold1-form_only-cfg03-rep1"]["status"] == "completed"


def test_integrity_failure_stops_new_jobs_without_retry(monkeypatch, tmp_path):
    monkeypatch.setattr(cv, "OUTPUT", tmp_path / "output")
    cv.OUTPUT.mkdir()
    attempts = []

    def fake_fit(loader, inner, fold, condition, config, attempt_dir):
        attempts.append(config)
        raise cv.IntegrityError("SHA-256 mismatch")

    monkeypatch.setattr(cv, "_fit", fake_fit)
    args = SimpleNamespace(full_cv=True, single=False, workers=1)
    with pytest.raises(cv.IntegrityError, match="SHA-256 mismatch"):
        cv._run_jobs(args, None, None, [(1, "form_only", 1), (1, "form_only", 2)], {})
    assert attempts == [1]


def test_pooled_las_selects_configuration_not_fold_mean(monkeypatch, tmp_path):
    monkeypatch.setattr(cv, "OUTPUT", tmp_path / "output")
    cv.OUTPUT.mkdir()
    monkeypatch.setattr(cv, "CONDITIONS", ["form_only"])
    monkeypatch.setattr(cv, "_parameter_grid", lambda: [{"id": 1}, {"id": 2}])
    monkeypatch.setattr(cv, "_config_selection_key", lambda config: config["id"])
    (tmp_path / "cv_v1.json").write_text(json.dumps({
        "policy_sha256": cv.POLICY_SHA256,
        "selected_configurations": [{
            "condition": "form_only", "configuration_id": "cfg02",
            "replicates": [{"official_punctuation_included": {"las": 0.5}}],
        }],
    }), encoding="utf-8")
    results = {}
    for config in (1, 2):
        for fold in range(1, 6):
            tokens = 1000 if fold == 1 else 10
            correct = (900 if fold == 1 else 0) if config == 1 else tokens // 2
            metrics = {
                "sentences": 1, "tokens": tokens, "punct_tokens": 0,
                "uas_correct": correct, "las_correct": correct,
                "nonpunct_tokens": tokens, "nonpunct_uas_correct": correct,
                "nonpunct_las_correct": correct, "invalid_tree_count": 0,
            }
            results[f"fold{fold}-form_only-cfg{config:02d}-rep1"] = {
                "status": "completed", "result": {
                    "condition": "form_only", "configuration_id": f"cfg{config:02d}",
                    "fold": fold, "metrics": metrics, "training_seconds": 1,
                    "fit_wall_seconds": 2,
                },
            }
    monkeypatch.setattr(cv, "_read_completed", lambda entry: entry["result"])
    manifest = {"run_id": "test", "fits": results}
    summary = cv._summarize(manifest)
    selected = summary["selected_configurations"][0]
    assert selected["configuration_id"] == "cfg01"
    assert selected["mean_las_configuration_id"] == "cfg02"
    assert selected["pooled"]["official_punctuation_included"]["las"] == pytest.approx(900 / 1040)
    assert selected["fold_mean_sd"]["las"]["mean"] == pytest.approx(0.18)
    assert summary["sample_sd_ddof"] == 1
    cv._write_reports(manifest, summary)
    with (cv.OUTPUT / "fit_metrics.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 10
    assert all(row["status"] == "completed" for row in rows)
    assert "cfg01" in (cv.OUTPUT / "summary.md").read_text(encoding="utf-8")


def test_sleep_protection_restores_previous_state(monkeypatch):
    calls = []

    class SetState:
        def __call__(self, value):
            calls.append(value)
            return 0x80000002

    monkeypatch.setattr(cv.ctypes, "WinDLL", lambda *args, **kwargs: SimpleNamespace(
        SetThreadExecutionState=SetState()))
    with pytest.raises(RuntimeError, match="interrupted"):
        with cv.prevent_sleep(True):
            raise RuntimeError("interrupted")
    assert calls == [0x80000001, 0x80000002]
