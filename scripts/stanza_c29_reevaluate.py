"""C29: root DEPREL nomuvofiqligi tufayli failed bo'lgan Stanza fitlarini qayta baholash.

Qayta o'qitish yo'q, bashoratga post-processing yo'q. Saqlangan
``heldout_prediction.conllu`` fayllari C29 validatori va rasmiy evaluator bilan
baholanadi; manifest tarixidagi eski xatolar saqlanadi.
"""

import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import stanza_cv_runner as cv
from make_inner_splits import sha256
from tier23_common import evaluate_saved_predictions, write_json_exclusive
from tier23_udpipe_cv_v2 import _write_manifest

FITS = (
    "fold3-gold_upos_feats-cfg05-seed42",
    "fold1-gold_upos-cfg01-seed42",
    "fold3-gold_upos-cfg01-seed42",
)
CANONICAL_ATTEMPT = 1
NOTE = "re-evaluated under C29, no retraining"
EXPECTED_ERROR = "FitFailedError: Held-out bashoratda noto'g'ri daraxt mavjud."


def parse_fit_id(fit_id):
    fold, condition, config, seed = fit_id.split("-")
    return int(fold.removeprefix("fold")), condition, int(config.removeprefix("cfg")), int(
        seed.removeprefix("seed"))


def main():
    policy, loader, _ = cv.check_inputs()
    cv.OUTPUT = cv.CV_OUTPUT
    identity = {**cv.IDENTITY, "run_id": "tier23-stanza-cv-v2", "selection_use": True}
    manifest_path = cv.OUTPUT / "manifest.json"
    report = []
    with cv.run_lock():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if any(manifest.get(key) != value for key, value in identity.items()):
            raise ValueError("Manifest identifikatori mos emas.")
        for fit_id in FITS:
            entry = manifest["fits"][fit_id]
            failures = [item for item in entry["history"] if item["status"] == "failed"]
            if entry["status"] != "failed" or len(failures) != 2 or any(
                    item.get("error") != EXPECTED_ERROR for item in failures):
                raise ValueError(f"Kutilmagan manifest holati: {fit_id}")
            fold, condition, config_index, seed = parse_fit_id(fit_id)
            fit_dir = cv.OUTPUT / "fits" / fit_id
            predictions = {
                number: sha256(fit_dir / f"attempt{number:03d}" / "heldout_prediction.conllu")
                for number in range(1, entry["attempts"] + 1)
            }
            if len(set(predictions.values())) != 1:
                raise ValueError(f"Urinishlar bashoratlari farq qiladi: {fit_id}")
            attempt = fit_dir / f"attempt{CANONICAL_ATTEMPT:03d}"
            prediction = attempt / "heldout_prediction.conllu"
            inputs = {name: sha256(attempt / f"{name}.conllu") for name in ("train", "dev")}
            if inputs != failures[CANONICAL_ATTEMPT - 1]["input_sha256"]:
                raise ValueError(f"Kirish SHA-256 mos emas: {fit_id}")
            gold_name = f"fold{fold}_valid.conllu"
            gold = loader.split_dir / gold_name
            if sha256(gold) != loader.manifest["files"][gold_name]["sha256"]:
                raise ValueError("Tashqi validation SHA-256 mos emas.")
            model = cv.model_info(attempt / "model.pt")["model"]
            if model != failures[CANONICAL_ATTEMPT - 1]["checkpoint_info"]["model"]:
                raise ValueError(f"Model metama'lumoti manifestga mos emas: {fit_id}")

            evaluation = evaluate_saved_predictions(gold, prediction, run_id=fit_id)
            after = sha256(prediction)
            if after != predictions[CANONICAL_ATTEMPT]:
                raise ValueError(f"Bashorat fayli o'zgardi: {fit_id}")
            config = {**cv.configurations(policy)[config_index - 1], "index": config_index}
            result = {
                "fit_id": fit_id, "fold": fold, "condition": condition, "seed": seed,
                "selection_use": True, "configuration": config,
                "timing": None, "model": model, "resumed_from": None,
                "train_sha256": inputs["train"], "dev_sha256": inputs["dev"],
                "outer_validation_sha256": sha256(gold),
                "prediction_sha256": after,
                "root_label_mismatch_tokens": evaluation["root_label_mismatch_tokens"],
                "fit_wall_seconds": None,
                "c29_reevaluation": {
                    "note": NOTE,
                    "canonical_attempt": CANONICAL_ATTEMPT,
                    "prediction_sha256_by_attempt": {str(k): v for k, v in predictions.items()},
                    "evaluated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                },
                "evaluation": evaluation,
            }
            result_path = write_json_exclusive(attempt / "result.json", result)
            relative = str(result_path.relative_to(ROOT))
            result_hash = sha256(result_path)
            entry["history"].append({
                "attempt": CANONICAL_ATTEMPT, "status": "completed", "note": NOTE,
                "result": relative, "result_sha256": result_hash,
            })
            entry.update(status="completed", result=relative, result_sha256=result_hash,
                         c29_reevaluated=True)
            entry.pop("error", None)
            _write_manifest(manifest_path, manifest)
            metrics = evaluation["primary_official_punct_included"]
            report.append({
                "fit_id": fit_id, "result": relative,
                "prediction_sha256": after,
                "root_label_mismatch_tokens": evaluation["root_label_mismatch_tokens"],
                "UAS": metrics["UAS"]["f1"], "LAS": metrics["LAS"]["f1"],
            })
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
