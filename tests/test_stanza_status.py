import json
import os
import subprocess
from pathlib import Path

import pytest

msvcrt = pytest.importorskip("msvcrt")
ROOT = Path(__file__).resolve().parents[1]
STATUS = ROOT / "scripts" / "stanza_status.ps1"


def test_status_distinguishes_active_and_interrupted(tmp_path):
    results = tmp_path / "cv"
    results.mkdir()
    result = tmp_path / "result.json"
    result.write_text(json.dumps({"fit_wall_seconds": 60}), encoding="utf-8")
    unknown = tmp_path / "unknown.json"
    unknown.write_text(json.dumps({"fit_wall_seconds": None}), encoding="utf-8")
    (results / "budget.json").write_text(json.dumps({
        "planned_fit_count": 5, "fit_wall_seconds": 100,
    }), encoding="utf-8")
    (results / "manifest.json").write_text(json.dumps({"fits": {
        "done": {"status": "completed", "result": str(result)},
        "unknown": {"status": "completed", "result": str(unknown)},
        "broken": {"status": "failed"},
        "stopped": {"status": "interrupted"},
        "current": {"status": "running"},
    }}), encoding="utf-8")

    def status():
        return subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-File", str(STATUS),
             "-ResultsRoot", str(results)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout

    inactive = status()
    assert "completed=2 failed=1 running=0 interrupted=2 jami=5 oxirgi=current" in inactive
    assert "jarayon ishlamayapti" in inactive

    with (results / "run.lock").open("w+b") as lock:
        lock.write(b"\0")
        lock.flush()
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = status()
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
    assert "completed=2 failed=1 running=1 interrupted=1 jami=5 oxirgi=current" in active
    assert "tugallangan fitlar o'rtachasi" in active
    assert "jarayon ishlamayapti" not in active
