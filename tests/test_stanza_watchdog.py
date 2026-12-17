import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("msvcrt")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import stanza_cv_runner as cv
import stanza_prepare_restart as prepare

WATCHDOG = ROOT / "scripts" / "stanza_watchdog.ps1"
NO_MATCH = "*no-such-runner-for-tests*"


def make_results(tmp_path, statuses, planned=3):
    results = tmp_path / "cv"
    results.mkdir()
    fits = {}
    for index, status in enumerate(statuses, 1):
        fits[f"fit{index}"] = {"status": status, "attempts": 1,
                               "history": [{"attempt": 1, "status": status}]}
    (results / "manifest.json").write_text(json.dumps({"fits": fits}), encoding="utf-8")
    (results / "budget.json").write_text(json.dumps({"planned_fit_count": planned}),
                                         encoding="utf-8")
    return results


def watchdog(results, *extra):
    return subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(WATCHDOG),
         "-ResultsRoot", str(results), "-RunnerPattern", NO_MATCH, "-NoLaunch", *extra],
        cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8")


def log_lines(results):
    path = results / "watchdog.log"
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


@pytest.fixture
def locked(monkeypatch):
    def hold(results):
        monkeypatch.setattr(cv, "OUTPUT", results)
        return cv.run_lock()
    return hold


def test_second_runner_process_is_rejected_by_run_lock(tmp_path, locked):
    results = make_results(tmp_path, [])
    code = (
        "import sys; sys.path[:0] = [r'%s', r'%s']\n"
        "import stanza_cv_runner as cv; from pathlib import Path\n"
        "cv.OUTPUT = Path(r'%s')\n"
        "try:\n"
        "    with cv.run_lock(): print('ACQUIRED')\n"
        "except RuntimeError as exc: print('REJECTED', exc)\n"
    ) % (ROOT / "scripts", ROOT / "src", results)
    with locked(results):
        held = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout
    free = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", check=True).stdout
    assert "REJECTED" in held and "ACQUIRED" not in held
    assert "ACQUIRED" in free


def test_prepare_marks_interrupted_fits_from_scratch_and_respects_lock(tmp_path, locked):
    results = make_results(tmp_path, ["completed", "running", "interrupted"], planned=5)
    with locked(results):
        assert prepare.main(["--output", str(results)]) == prepare.LOCK_BUSY
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["fits"]["fit2"]["status"] == "running"

    assert prepare.main(["--output", str(results), "--reason", "test"]) == 0
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    for fit_id in ("fit2", "fit3"):
        entry = manifest["fits"][fit_id]
        assert entry["status"] == "interrupted"
        assert entry["restart_from_scratch"] is True
        assert entry["history"][-1]["status"] == "interrupted"
    assert manifest["fits"]["fit1"]["status"] == "completed"
    assert prepare.summarize(manifest, 5)["remaining"] == 4


def test_watchdog_does_nothing_while_lock_is_held(tmp_path, locked):
    results = make_results(tmp_path, ["running"])
    with locked(results):
        watchdog(results)
    assert "OK: run.lock band" in log_lines(results)[-1]
    assert not (results / "watchdog_state.json").exists()
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["fits"]["fit1"]["status"] == "running"


def test_watchdog_restarts_then_halts_after_three_without_progress(tmp_path):
    results = make_results(tmp_path, ["completed", "running"])
    for _ in range(3):
        watchdog(results)
    lines = log_lines(results)
    assert [line for line in lines if "NOLAUNCH" in line][-1].count("3/3") == 1
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["fits"]["fit2"]["restart_from_scratch"] is True

    watchdog(results)
    assert "OGOHLANTIRISH: ketma-ket 3" in log_lines(results)[-1]
    state = json.loads((results / "watchdog_state.json").read_text(encoding="utf-8-sig"))
    assert state["halted"] is True
    count = len(log_lines(results))
    watchdog(results)
    assert len(log_lines(results)) == count

    watchdog(results, "-Reset")
    assert "NOLAUNCH" in log_lines(results)[-1] and "1/3" in log_lines(results)[-1]


def test_progress_resets_consecutive_counter(tmp_path):
    results = make_results(tmp_path, ["completed", "running"], planned=4)
    for _ in range(3):
        watchdog(results)
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    manifest["fits"]["fit2"]["status"] = "completed"
    (results / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    watchdog(results)
    assert "NOLAUNCH" in log_lines(results)[-1] and "1/3" in log_lines(results)[-1]


def test_watchdog_stops_when_cv_is_finished(tmp_path):
    results = make_results(tmp_path, ["completed", "completed"], planned=2)
    watchdog(results)
    assert "TUGAGAN" in log_lines(results)[-1]
    assert not (results / "watchdog_state.json").exists()


def test_watchdog_starts_new_run_without_manifest(tmp_path):
    results = tmp_path / "new-run"
    watchdog(results, "-RunnerMode", "selected-seeds")
    lines = log_lines(results)
    assert "BOSHLANMAGAN" in lines[-2]
    assert "NOLAUNCH" in lines[-1] and "1/3" in lines[-1]
