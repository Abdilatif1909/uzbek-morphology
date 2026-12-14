"""Stanza CV'ni qayta ishga tushirishdan oldin uzilgan fitlarni belgilash.

``run.lock`` ushlab turilgan holda manifestdagi ``running`` (eskirgan) va
``interrupted`` fitlarga ``restart_from_scratch`` qo'yiladi: keyingi urinish
checkpointdan emas, noldan boshlanadi. Qisman urinish papkalari o'zgarmaydi.

Chiqish kodi: 0 — tayyor (JSON xulosa stdout'da), 3 — boshqa runner lockni
ushlab turibdi, 4 — manifest yoki xarajat qaydi topilmadi.
"""

import argparse
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import stanza_cv_runner as cv
from tier23_udpipe_cv_v2 import _write_manifest

LOCK_BUSY = 3
MISSING = 4


def mark_interrupted(manifest, reason):
    marked = []
    for fit_id, entry in manifest.get("fits", {}).items():
        if entry.get("status") not in ("running", "interrupted"):
            continue
        history = entry.get("history") or []
        if history and history[-1].get("status") == "running":
            history[-1]["status"] = "interrupted"
            history[-1].setdefault("reason", reason)
        entry["status"] = "interrupted"
        if not entry.get("restart_from_scratch"):
            entry["restart_from_scratch"] = True
            marked.append(fit_id)
    return marked


def summarize(manifest, planned):
    fits = manifest.get("fits", {})
    completed = sum(entry.get("status") == "completed" for entry in fits.values())
    final_failed = sum(
        entry.get("status") == "failed"
        and sum(item.get("status") == "failed" for item in entry.get("history", [])) >= 2
        for entry in fits.values())
    return {"planned": planned, "completed": completed, "final_failed": final_failed,
            "remaining": planned - completed - final_failed}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=cv.CV_OUTPUT)
    parser.add_argument("--reason", default="runner to'xtagan; watchdog qayta ishga tushirishi")
    args = parser.parse_args(argv)
    manifest_path = args.output / "manifest.json"
    budget_path = args.output / "budget.json"
    if not manifest_path.is_file() or not budget_path.is_file():
        print(json.dumps({"error": "manifest yoki budget.json topilmadi"}))
        return MISSING
    cv.OUTPUT = args.output
    stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    try:
        with cv.run_lock():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            marked = mark_interrupted(manifest, f"{stamp}: {args.reason}")
            if marked:
                _write_manifest(manifest_path, manifest)
    except RuntimeError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return LOCK_BUSY
    planned = json.loads(budget_path.read_text(encoding="utf-8"))["planned_fit_count"]
    print(json.dumps({**summarize(manifest, planned), "marked": marked}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
