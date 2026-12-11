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
