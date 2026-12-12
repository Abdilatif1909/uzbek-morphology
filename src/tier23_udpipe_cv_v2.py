"""UDPipe CV with grouped inner dev and separately evaluated outer folds."""

import argparse
import csv
import ctypes
import json
import os
import statistics
import subprocess
import time
import uuid
from contextlib import contextmanager
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

from evaluation import OFFICIAL_EVALUATOR_PATH, OFFICIAL_EVALUATOR_SHA256
from make_inner_splits import OUTPUT as INNER, sha256
from tier23_common import CONDITIONS, prepare_condition_file, prepare_predict_input, run_evaluation
from tier23_cv import (
    POLICY_PATH, POLICY_SHA256, ROOT, UDPIPE_PYTHON, _check_frozen_inputs,
    _config_selection_key, _parameter_grid, _pooled_metrics, _summary_metrics,
)


OUTPUT = ROOT / "results" / "tier23" / "udpipe1" / "cv_v2"
WORKER = ROOT / "src" / "tier23_udpipe_v2_worker.py"
INNER_MANIFEST_SHA256 = "53b873dd44ecf08fb24663c4e172e37546eee5fd6383450c77e3ef0ebd7f8c25"


class IntegrityError(RuntimeError):
    pass


@contextmanager
def prevent_sleep(enabled):
    if not enabled:
        yield
        return
    if os.name != "nt":
        raise RuntimeError("Sleep protection requires Windows.")
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    set_state = kernel32.SetThreadExecutionState
    set_state.argtypes = [ctypes.c_ulong]
    set_state.restype = ctypes.c_ulong
    previous = set_state(0x80000001)
    if not previous:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        print("Uyqu himoyasi yoqildi.", flush=True)
        yield
    finally:
        if not set_state(previous | 0x80000000):
            raise ctypes.WinError(ctypes.get_last_error())
        print("Uyqu himoyasi tiklandi.", flush=True)


@contextmanager
def run_lock():
    import msvcrt

    path = OUTPUT / "run.lock"
    with path.open("a+b") as stream:
        if path.stat().st_size == 0:
            stream.write(b"\0")
            stream.flush()
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise RuntimeError("Another CV v2 process holds the run lock.") from exc
        try:
            yield
        finally:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def verify_partition(train_ids, dev_ids, outer_train_ids, pairs):
    train, dev, outer = set(train_ids), set(dev_ids), set(outer_train_ids)
    if len(train) != len(train_ids) or len(dev) != len(dev_ids):
        raise ValueError("Duplicate ID in inner train or dev.")
    if train & dev or train | dev != outer:
        raise ValueError("Inner train/dev do not partition outer train.")
    for pair in pairs:
        left, right = pair["left"], pair["right"]
        if (left in train and right in dev) or (left in dev and right in train):
            raise ValueError(f"V4 group crosses inner train/dev: {left}, {right}")
        if (left in outer) != (right in outer):
            raise ValueError(f"V4 group crosses outer fold: {left}, {right}")


def training_command(train_path, dev_path, model_path, metadata_path, condition, parameters):
    return [
        str(UDPIPE_PYTHON), str(WORKER), "train",
        "--train", str(train_path), "--dev", str(dev_path),
        "--model", str(model_path), "--metadata", str(metadata_path),
        "--condition", condition,
        "--parameters", json.dumps(parameters, separators=(",", ":")),
    ]


def _check_inputs():
    loader = _check_frozen_inputs()
    if sha256(OFFICIAL_EVALUATOR_PATH) != OFFICIAL_EVALUATOR_SHA256:
        raise IntegrityError("Official evaluator SHA-256 mismatch.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    inner_path = INNER / "manifest.json"
    if sha256(inner_path) != INNER_MANIFEST_SHA256:
        raise ValueError("Frozen inner dev manifest SHA-256 mismatch.")
    inner = json.loads(inner_path.read_text(encoding="utf-8"))
    if inner["policy_sha256"] != POLICY_SHA256 or inner["v4_manifest_sha256"] != policy["data"]["manifest_sha256"]:
        raise ValueError("Inner dev manifest does not match frozen policy or V4.")
    budget = json.loads((OUTPUT.parent / "search_budget_v1.json").read_text(encoding="utf-8"))
    if budget["policy_sha256"] != POLICY_SHA256 or budget["replicates_per_configuration_condition_fold"] != 1:
        raise ValueError("Unexpected frozen UDPipe budget or replicate count.")
    if list(CONDITIONS) != budget["supported_conditions"]:
        raise ValueError("UDPipe conditions differ from the frozen budget.")
    if not WORKER.is_file():
        raise FileNotFoundError(WORKER)
    for number in range(1, policy["data"]["folds"] + 1):
        fold = inner["folds"][number - 1]
        if fold["fold"] != number:
            raise ValueError("Inner dev fold order mismatch.")
        name = f"fold{number}_train.conllu"
        outer = loader.manifest["files"][name]
        if fold["source"] != name or fold["source_sha256"] != outer["sha256"]:
            raise ValueError(f"Outer train manifest mismatch: fold {number}.")
        if sha256(loader.split_dir / name) != outer["sha256"]:
            raise ValueError(f"Outer train SHA-256 mismatch: fold {number}.")
        for partition in ("train", "dev"):
            part = fold[partition]
            if sha256(INNER / part["filename"]) != part["sha256"]:
                raise ValueError(f"Inner {partition} SHA-256 mismatch: fold {number}.")
            if len(part["sent_ids"]) != part["sentences"]:
                raise ValueError(f"Inner {partition} count mismatch: fold {number}.")
        verify_partition(
            fold["train"]["sent_ids"], fold["dev"]["sent_ids"],
            outer["sent_ids"], loader.manifest["train_grouping_pairs"],
        )
    return loader, inner, budget


def _write_manifest(path, manifest):
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _load_manifest(path):
    identity = {
        "run_id": "tier23-udpipe1-cv-v2",
        "policy_sha256": POLICY_SHA256,
        "inner_manifest_sha256": INNER_MANIFEST_SHA256,
    }
    if not path.exists():
        return {**identity, "fits": {}}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if any(manifest.get(key) != value for key, value in identity.items()):
        raise ValueError("Existing CV v2 manifest has incompatible identity.")
    return manifest


def _start_attempt(entry):
    history = list(entry.get("history", []))
    count = entry.get("attempts", 0)
    if count and not any(item["attempt"] == count for item in history):
        previous = {"attempt": count, "status": entry["status"]}
        for key in ("error", "result", "result_sha256"):
            if key in entry:
                previous[key] = entry[key]
        history.append(previous)
    if history and history[-1]["status"] == "running":
        history[-1] = {**history[-1], "status": "interrupted"}
    attempt = count + 1
    history.append({"attempt": attempt, "status": "running"})
    return {"status": "running", "attempts": attempt, "history": history}


def _execute(command, log_path):
    completed = subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        errors="replace", check=False,
    )
    with log_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("COMMAND\n" + json.dumps(command, ensure_ascii=False) +
                     "\nSTDOUT\n" + completed.stdout + "\nSTDERR\n" + completed.stderr)
    if completed.returncode:
        raise RuntimeError(
            f"Worker failed with exit code {completed.returncode}; see {log_path}.\n"
            f"{completed.stderr[-4000:]}"
        )


def _fit(loader, inner, fold_number, condition, config_index, attempt_dir):
    started = time.perf_counter()
    partition = inner["folds"][fold_number - 1]
    parameters = _parameter_grid()[config_index - 1]
    train_path = attempt_dir / "train.conllu"
    dev_path = attempt_dir / "dev.conllu"
    model_path = attempt_dir / "model.bin"
    metadata_path = attempt_dir / "training.json"
    prepare_condition_file(INNER / partition["train"]["filename"], train_path, condition)
    prepare_condition_file(INNER / partition["dev"]["filename"], dev_path, condition)
    command = training_command(train_path, dev_path, model_path, metadata_path, condition, parameters)
    _execute(command, attempt_dir / "train.log")

    gold_name = f"fold{fold_number}_valid.conllu"
    gold_path = loader.split_dir / gold_name
    expected_hash = loader.manifest["files"][gold_name]["sha256"]
    if sha256(gold_path) != expected_hash:
        raise IntegrityError(f"Outer validation SHA-256 mismatch: fold {fold_number}.")
    predict_input = attempt_dir / "heldout_input.conllu"
    native = attempt_dir / "heldout_native.conllu"
    prediction = attempt_dir / "heldout_prediction.conllu"
    prepare_predict_input(gold_path, predict_input, condition)
    _execute([
        str(UDPIPE_PYTHON), str(WORKER), "predict", "--model", str(model_path),
        "--input", str(predict_input), "--condition", condition, "--output", str(native),
    ], attempt_dir / "predict.log")
    fit_id = f"fold{fold_number}-{condition}-cfg{config_index:02d}-rep1"
    if sha256(OFFICIAL_EVALUATOR_PATH) != OFFICIAL_EVALUATOR_SHA256:
        raise IntegrityError("Official evaluator SHA-256 mismatch.")
    evaluation = run_evaluation(gold_path, native, prediction, run_id=fit_id)
    if evaluation["invalid_tree_count"]:
        raise ValueError(f"Invalid prediction trees for {fit_id}.")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    result = {
        "fit_id": fit_id,
        "fold": fold_number,
        "condition": condition,
        "configuration_id": f"cfg{config_index:02d}",
        "configuration": parameters,
        "replicate": 1,
        "requested_seed": 42,
        "seed_argument_available": False,
        "training_seconds": metadata["training_seconds"],
        "fit_wall_seconds": time.perf_counter() - started,
        "inner_train_sha256": partition["train"]["sha256"],
        "inner_dev_sha256": partition["dev"]["sha256"],
        "outer_validation_sha256": expected_hash,
        "prediction_sha256": sha256(prediction),
        "root_label_mismatch_tokens": evaluation["root_label_mismatch_tokens"],
        "metrics": _summary_metrics(evaluation),
        "evaluation": evaluation,
    }
    result_path = attempt_dir / "result.json"
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    return result_path


def _read_completed(entry):
    result_path = ROOT / entry["result"]
    if sha256(result_path) != entry["result_sha256"]:
        raise ValueError(f"Completed result hash mismatch: {result_path}")
    result = json.loads(result_path.read_text(encoding="utf-8"))
    prediction = result_path.parent / "heldout_prediction.conllu"
    if sha256(prediction) != result["prediction_sha256"]:
        raise ValueError(f"Completed prediction hash mismatch: {prediction}")
    return result


def _summarize(manifest):
    results = [_read_completed(entry) for entry in manifest["fits"].values()
               if entry["status"] == "completed"]
    grid = _parameter_grid()
    configurations = []
    for condition in CONDITIONS:
        for index, parameters in enumerate(grid, 1):
            rows = [row for row in results if row["condition"] == condition
                    and row["configuration_id"] == f"cfg{index:02d}"]
            folds = {row["fold"] for row in rows}
            if len(rows) != len(folds):
                raise ValueError(f"Duplicate fold results for {condition}, cfg{index:02d}.")
            if folds != set(range(1, 6)):
                configurations.append({
                    "condition": condition, "configuration_id": f"cfg{index:02d}",
                    "configuration": parameters, "missing_folds": sorted(set(range(1, 6)) - folds),
                })
                continue
            pooled = _pooled_metrics([row["metrics"] for row in rows])
            scores = {
                "uas": [row["metrics"]["uas_correct"] / row["metrics"]["tokens"] for row in rows],
                "las": [row["metrics"]["las_correct"] / row["metrics"]["tokens"] for row in rows],
                "uas_without_punct": [row["metrics"]["nonpunct_uas_correct"] / row["metrics"]["nonpunct_tokens"] for row in rows],
                "las_without_punct": [row["metrics"]["nonpunct_las_correct"] / row["metrics"]["nonpunct_tokens"] for row in rows],
            }
            configurations.append({
                "condition": condition, "configuration_id": f"cfg{index:02d}",
                "configuration": parameters, "pooled": pooled,
                "fold_mean_sd": {
                    key: {"mean": statistics.mean(values), "sd": statistics.stdev(values)}
                    for key, values in scores.items()
                },
            })
    selected = []
    previous = json.loads((OUTPUT.parent / "cv_v1.json").read_text(encoding="utf-8"))
    if previous["policy_sha256"] != POLICY_SHA256:
        raise IntegrityError("cv_v1 policy SHA-256 mismatch.")
    for condition in CONDITIONS:
        rows = [row for row in configurations if row["condition"] == condition]
        if any("missing_folds" in row for row in rows):
            selected.append({"condition": condition, "status": "incomplete"})
            continue
        best = max(row["pooled"]["official_punctuation_included"]["las"] for row in rows)
        chosen = min(
            (row for row in rows if row["pooled"]["official_punctuation_included"]["las"] == best),
            key=lambda row: _config_selection_key(row["configuration"]),
        )
        mean_best = max(row["fold_mean_sd"]["las"]["mean"] for row in rows)
        mean_choice = min(
            (row for row in rows if row["fold_mean_sd"]["las"]["mean"] == mean_best),
            key=lambda row: _config_selection_key(row["configuration"]),
        )
        previous_choice = next(row for row in previous["selected_configurations"]
                               if row["condition"] == condition)
        selected.append({
            **chosen, "status": "complete",
            "mean_las_configuration_id": mean_choice["configuration_id"],
            "cv_v1_configuration_id": previous_choice["configuration_id"],
            "cv_v1_pooled_las": previous_choice["replicates"][0]["official_punctuation_included"]["las"],
            "pooled_las_difference": best - previous_choice["replicates"][0]["official_punctuation_included"]["las"],
        })
    return {
        "run_id": manifest["run_id"], "policy_sha256": POLICY_SHA256,
        "inner_manifest_sha256": INNER_MANIFEST_SHA256,
        "planned_fit_count": len(CONDITIONS) * 5 * len(grid),
        "fit_count": len(results),
        "failed_fit_count": sum(entry["status"] == "failed" for entry in manifest["fits"].values()),
        "sample_sd_ddof": 1, "parallel_timing": manifest.get("parallel_timing"),
        "configuration_results": configurations, "selected_configurations": selected,
        "final_test_access": False,
    }


def _atomic_text(path, text):
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _write_reports(manifest, summary):
    import io

    fields = [
        "fit_id", "condition", "fold", "configuration_id", "status", "attempts",
        "training_seconds", "fit_wall_seconds", "tokens", "uas_correct", "las_correct",
        "nonpunct_tokens", "nonpunct_uas_correct", "nonpunct_las_correct", "invalid_tree_count",
    ]
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for condition in CONDITIONS:
        for fold in range(1, 6):
            for index in range(1, len(_parameter_grid()) + 1):
                fit_id = f"fold{fold}-{condition}-cfg{index:02d}-rep1"
                entry = manifest["fits"].get(fit_id, {})
                row = {
                    "fit_id": fit_id, "condition": condition, "fold": fold,
                    "configuration_id": f"cfg{index:02d}",
                    "status": entry.get("status", "pending"), "attempts": entry.get("attempts", 0),
                }
                if entry.get("status") == "completed":
                    result = _read_completed(entry)
                    row.update({key: result[key] for key in ("training_seconds", "fit_wall_seconds")})
                    row.update({key: result["metrics"][key] for key in fields if key in result["metrics"]})
                writer.writerow(row)
    _atomic_text(OUTPUT / "fit_metrics.csv", buffer.getvalue())
    _atomic_text(OUTPUT / "summary.json", json.dumps(
        summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n")

    def percent(value):
        return f"{100 * value:.2f}"

    def mean_sd(row, key):
        metric = row["fold_mean_sd"][key]
        return f"{percent(metric['mean'])} +/- {percent(metric['sd'])}"

    lines = [
        "# UDPipe cv_v2 natijalari",
        "",
        f"- Tugagan fitlar: {summary['fit_count']}/{summary['planned_fit_count']}.",
        f"- Yakuniy failed fitlar: {summary['failed_fit_count']}.",
        "- Tanlash: PUNCT bilan pooled LAS; SD: besh fold uchun namunaviy SD (ddof=1).",
        "- Yakuniy UzUDT va UT test fayllari ochilmadi.",
        "",
        "| Sharoit | cfg | Pooled UAS/LAS | PUNCTsiz pooled UAS/LAS | Fold UAS mean +/- SD | Fold LAS mean +/- SD | PUNCTsiz UAS mean +/- SD | PUNCTsiz LAS mean +/- SD | cv_v1 cfg/LAS | LAS farqi (pp) | Mean LAS bo'yicha cfg |",
        "|---|---|---|---|---|---|---|---|---|---:|---|",
    ]
    for row in summary["selected_configurations"]:
        if row["status"] != "complete":
            lines.append(f"| {row['condition']} | Tugallanmagan | - | - | - | - | - | - | - | - | - |")
            continue
        pooled = row["pooled"]["official_punctuation_included"]
        nonpunct = row["pooled"]["without_punct"]
        lines.append(
            f"| {row['condition']} | {row['configuration_id']} | "
            f"{percent(pooled['uas'])}/{percent(pooled['las'])} | "
            f"{percent(nonpunct['uas'])}/{percent(nonpunct['las'])} | "
            f"{mean_sd(row, 'uas')} | {mean_sd(row, 'las')} | "
            f"{mean_sd(row, 'uas_without_punct')} | {mean_sd(row, 'las_without_punct')} | "
            f"{row['cv_v1_configuration_id']}/{percent(row['cv_v1_pooled_las'])} | "
            f"{percent(row['pooled_las_difference'])} | {row['mean_las_configuration_id']} |"
        )
    _atomic_text(OUTPUT / "summary.md", "\n".join(lines) + "\n")


def _run_jobs(args, loader, inner, jobs, budget):
    manifest_path = OUTPUT / "manifest.json"
    manifest = _load_manifest(manifest_path)
    pending = []
    for fold, condition, config in jobs:
        fit_id = f"fold{fold}-{condition}-cfg{config:02d}-rep1"
        entry = manifest["fits"].get(fit_id)
        if entry and entry["status"] == "completed":
            _read_completed(entry)
        else:
            retries = 1 if args.full_cv else 0
            if entry and entry["status"] == "running":
                retries = entry.get("remaining_automatic_retries", retries)
            elif entry and entry.get("retry_pending"):
                retries = entry["remaining_automatic_retries"]
            pending.append((fold, condition, config, fit_id, retries))
    failures = []
    active = {}
    fatal = None
    started = time.perf_counter()
    newly_completed = 0
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        while pending or active:
            while pending and len(active) < args.workers and fatal is None:
                fold, condition, config, fit_id, retries = pending.pop(0)
                entry = _start_attempt(manifest["fits"].get(fit_id, {}))
                entry["remaining_automatic_retries"] = retries
                attempt = entry["attempts"]
                attempt_dir = OUTPUT / "fits" / fit_id / f"attempt{attempt:03d}"
                manifest["fits"][fit_id] = entry
                _write_manifest(manifest_path, manifest)
                attempt_dir.mkdir(parents=True, exist_ok=False)
                future = executor.submit(_fit, loader, inner, fold, condition, config, attempt_dir)
                active[future] = (fold, condition, config, fit_id, retries)
            if not active:
                break
            done, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in done:
                fold, condition, config, fit_id, retries = active.pop(future)
                entry = manifest["fits"][fit_id]
                try:
                    result_path = future.result()
                except Exception as exc:
                    entry.update(status="failed", error=f"{type(exc).__name__}: {exc}")
                    entry["history"][-1].update(status="failed", error=entry["error"])
                    if isinstance(exc, IntegrityError) or "SHA-256 mismatch" in str(exc):
                        fatal = exc
                    elif retries and fatal is None:
                        entry["remaining_automatic_retries"] = retries - 1
                        entry["retry_pending"] = True
                        pending.insert(0, (fold, condition, config, fit_id, retries - 1))
                    else:
                        failures.append(fit_id)
                else:
                    entry.update(status="completed", result=str(result_path.relative_to(ROOT)),
                                 result_sha256=sha256(result_path))
                    entry["history"][-1].update(
                        status="completed", result=entry["result"],
                        result_sha256=entry["result_sha256"])
                    newly_completed += 1
                    if args.full_cv and newly_completed == 12 and "parallel_timing" not in manifest:
                        elapsed = time.perf_counter() - started
                        manifest["parallel_timing"] = {
                            "new_completed_fits": newly_completed,
                            "workers": args.workers, "wall_seconds": elapsed,
                            "includes": "training, preparation and validation",
                        }
                        print(f"12 yangi fit, {args.workers} worker: {elapsed:.2f} soniya (parallel wall time).", flush=True)
                _write_manifest(manifest_path, manifest)
                print(f"{fit_id}: {entry['status']}", flush=True)
    if fatal is not None:
        raise fatal
    if failures and args.single:
        raise RuntimeError(f"CV fits failed and remain retryable: {', '.join(failures)}")
    if args.single:
        fit_id = f"fold{args.fold}-{args.condition}-cfg{args.config:02d}-rep1"
        result = _read_completed(manifest["fits"][fit_id])
        seconds = result["training_seconds"]
        print(json.dumps({
            "result": manifest["fits"][fit_id]["result"],
            "planned_fit_count": budget["planned_fit_count"],
            "training_seconds": seconds,
            "estimated_cpu_seconds": seconds * budget["planned_fit_count"],
            "ideal_wall_seconds_at_workers": seconds * budget["planned_fit_count"] / args.workers,
            "workers": args.workers,
            "evaluation": result["evaluation"],
        }, ensure_ascii=False, indent=2))
    else:
        summary = _summarize(manifest)
        _write_reports(manifest, summary)
        if failures:
            print(f"Yakuniy failed fitlar: {len(failures)}; manifestda qayd etildi.", flush=True)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--single", action="store_true")
    group.add_argument("--full-cv", action="store_true")
    parser.add_argument("--fold", type=int, choices=range(1, 6))
    parser.add_argument("--condition", choices=CONDITIONS)
    parser.add_argument("--config", type=int, choices=range(1, 13))
    parser.add_argument("--seed", type=int, default=42, choices=[42])
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=1)
    args = parser.parse_args()
    if args.single and (args.fold is None or args.condition is None or args.config is None):
        parser.error("--single requires --fold, --condition and --config.")
    if args.full_cv and (args.fold is not None or args.condition is not None or args.config is not None):
        parser.error("Fold, condition and config selectors are only for --single.")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with run_lock(), prevent_sleep(args.full_cv):
        loader, inner, budget = _check_inputs()
        jobs = ([(args.fold, args.condition, args.config)] if args.single else [
            (fold, condition, config)
            for condition in CONDITIONS for fold in range(1, 6) for config in range(1, 13)
        ])
        _run_jobs(args, loader, inner, jobs, budget)


if __name__ == "__main__":
    main()
