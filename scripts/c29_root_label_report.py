"""C29 hisoboti: tugallangan CV fitlarida root DEPREL nomuvofiqliklarini sanash.

Faqat hisobot: bashoratlar, natijalar va manifestlar o'zgartirilmaydi.
Har fit uchun result va bashorat SHA-256 manifest/natijaga solishtiriladi.
"""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from make_inner_splits import sha256
from tier23_common import inspect_predictions
from v4_data import V4DataLoader

RUNS = {
    "stanza_cv_v2": ROOT / "results" / "_stanza_cv_search_v2" / "manifest.json",
    "udpipe1_cv_v2": ROOT / "results" / "tier23" / "udpipe1" / "cv_v2" / "manifest.json",
}
OUTPUT = ROOT / "results" / "tier23" / "c29_root_label_mismatch"


def main():
    loader = V4DataLoader()
    gold_hashes = {}
    for fold in range(1, 6):
        name = f"fold{fold}_valid.conllu"
        if sha256(loader.split_dir / name) != loader.manifest["files"][name]["sha256"]:
            raise ValueError(f"{name} SHA-256 mos emas.")
        gold_hashes[fold] = loader.manifest["files"][name]["sha256"]
    summary = {}
    for run, manifest_path in RUNS.items():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        rows = []
        for fit_id, entry in manifest["fits"].items():
            if entry["status"] != "completed":
                continue
            result_path = ROOT / entry["result"]
            if sha256(result_path) != entry["result_sha256"]:
                raise ValueError(f"Result SHA-256 mos emas: {fit_id}")
            result = json.loads(result_path.read_text(encoding="utf-8"))
            prediction = result_path.parent / "heldout_prediction.conllu"
            if sha256(prediction) != result["prediction_sha256"]:
                raise ValueError(f"Bashorat SHA-256 mos emas: {fit_id}")
            if result["outer_validation_sha256"] != gold_hashes[result["fold"]]:
                raise ValueError(f"Gold SHA-256 mos emas: {fit_id}")
            gold = loader.split_dir / f"fold{result['fold']}_valid.conllu"
            invalid, mismatches = inspect_predictions(gold, prediction)
            rows.append({"fit_id": fit_id, "condition": result["condition"],
                         "invalid_tree_count": len(invalid),
                         "root_label_mismatch_tokens": mismatches})
        by_condition = Counter()
        fits_with = Counter()
        for row in rows:
            by_condition[row["condition"]] += row["root_label_mismatch_tokens"]
            fits_with[row["condition"]] += bool(row["root_label_mismatch_tokens"])
        summary[run] = {
            "manifest": str(manifest_path.relative_to(ROOT)),
            "manifest_sha256": sha256(manifest_path),
            "completed_fits": len(rows),
            "invalid_tree_fits": sum(bool(row["invalid_tree_count"]) for row in rows),
            "fits_with_mismatch": sum(bool(row["root_label_mismatch_tokens"]) for row in rows),
            "root_label_mismatch_tokens_total": sum(
                row["root_label_mismatch_tokens"] for row in rows),
            "mismatch_tokens_by_condition": dict(sorted(by_condition.items())),
            "fits_with_mismatch_by_condition": dict(sorted(fits_with.items())),
            "fits": [row for row in rows if row["root_label_mismatch_tokens"]],
        }
    payload = {"decision": "C29", "note": "Faqat hisobot; post-processing yo'q.", "runs": summary}
    OUTPUT.with_suffix(".json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    lines = ["# C29: root DEPREL nomuvofiqliklari", "",
             "Faqat hisobot. Manba: `scripts/c29_root_label_report.py`.", "",
             "| Run | Tugallangan fit | Nomuvofiqlikli fit | Token jami | Noto'g'ri daraxtli fit |",
             "|---|---:|---:|---:|---:|"]
    for run, item in summary.items():
        lines.append(f"| `{run}` | {item['completed_fits']} | {item['fits_with_mismatch']} | "
                     f"{item['root_label_mismatch_tokens_total']} | {item['invalid_tree_fits']} |")
    lines.append("")
    for run, item in summary.items():
        for row in item["fits"]:
            lines.append(f"- `{run}` / `{row['fit_id']}`: {row['root_label_mismatch_tokens']} token")
    OUTPUT.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({run: {k: v for k, v in item.items() if k != "fits"}
                      for run, item in summary.items()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
