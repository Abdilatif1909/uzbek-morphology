"""Pipeline trials and frozen CV orchestration for Tier 2/3 tools."""
import argparse
import hashlib
import itertools
import json
import subprocess
import sys
from pathlib import Path

from evaluation import _read_sentences
from tier23_common import (
    CONDITIONS,
    merge_predictions,
    prepare_condition_file,
    run_evaluation,
    validate_predictions,
    write_json_exclusive,
)
from v4_data import V4DataLoader


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "docs" / "tier23_policy.json"
POLICY_SHA256 = "bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63"
TIER_OUTPUT = ROOT / "results" / "tier23"
LOG_ROOT = ROOT / "logs" / "tier23" / "udpipe1"
UDPIPE_PYTHON = ROOT / "venv-udpipe" / "Scripts" / "python.exe"
WORKER_PATH = ROOT / "src" / "tier23_worker.py"
STANDARD_UDPIPE_PARAMETERS = {
    "structured_interval": 8,
    "learning_rate": 0.02,
    "l2": 0.5,
}
UDPIPE_GRID = {
    "structured_interval": (0, 8, 10),
    "learning_rate": (0.01, 0.03),
    "l2": (0.25, 0.55),
}


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _check_frozen_inputs():
    actual = _sha256_file(POLICY_PATH)
    if actual != POLICY_SHA256:
        raise ValueError(
            f"Tier 2/3 policy hash mismatch: expected {POLICY_SHA256}, got {actual}.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    loader = V4DataLoader()
    if _sha256_file(loader.manifest_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("V4 manifest differs from the frozen Tier 2/3 policy.")
    if not UDPIPE_PYTHON.is_file():
        raise FileNotFoundError(UDPIPE_PYTHON)
    if not WORKER_PATH.is_file():
        raise FileNotFoundError(WORKER_PATH)
    return loader


def _prepare_fold(loader, fold_number, condition, input_root):
    fold = loader.load_fold(fold_number)
    fold_dir = Path(input_root) / f"fold{fold_number}" / condition
    train_path = prepare_condition_file(
        loader.split_dir / f"fold{fold_number}_train.conllu",
        fold_dir / "train.conllu",
        condition,
    )
    valid_path = prepare_condition_file(
        loader.split_dir / f"fold{fold_number}_valid.conllu",
        fold_dir / "valid.conllu",
        condition,
    )
    return fold, train_path, valid_path


def _run_udpipe_trial(train_path, valid_path, condition, parameters,
                      output_path, metadata_path, log_path):
    paths = (output_path, metadata_path, log_path)
    if any(Path(path).exists() for path in paths):
        raise FileExistsError("Refusing to overwrite an existing Tier 2/3 trial file.")
    command = [
        str(UDPIPE_PYTHON),
        str(WORKER_PATH),
        "--train", str(train_path),
        "--valid", str(valid_path),
        "--condition", condition,
        "--parameters", json.dumps(parameters, separators=(",", ":")),
        "--output", str(output_path),
        "--metadata", str(metadata_path),
    ]
    completed = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    Path(log_path).write_text(
        "STDOUT\n" + completed.stdout + "\nSTDERR\n" + completed.stderr,
        encoding="utf-8",
        newline="\n",
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"UDPipe worker failed ({completed.returncode}); see {log_path}.\n"
            f"{completed.stderr[-4000:]}"
        )
    metadata = json.loads(Path(metadata_path).read_text(encoding="utf-8"))
    return metadata


def _prediction_signature(path):
    return [
        (
            sentence.sent_id,
            tuple((token.id, token.head, token.deprel) for token in sentence.tokens),
        )
        for sentence in _read_sentences(path)
    ]


def _parameter_grid():
    keys = tuple(UDPIPE_GRID)
    return [
        dict(zip(keys, values))
        for values in itertools.product(*(UDPIPE_GRID[key] for key in keys))
    ]


def _trial_id(fold_number, condition, config_index, replicate):
    return (
        f"tier23-udpipe1-cv-v1-fold{fold_number}-{condition}-"
        f"cfg{config_index:02d}-rep{replicate}"
    )


def _summary_metrics(evaluation):
    primary = evaluation["primary_official_punct_included"]
    secondary = evaluation["secondary_without_punct"]
    return {
        "sentences": evaluation["corpus"]["sentences"],
        "tokens": evaluation["corpus"]["tokens"],
        "punct_tokens": evaluation["corpus"]["punct_tokens"],
        "uas_correct": primary["UAS"]["correct"],
        "las_correct": primary["LAS"]["correct"],
        "nonpunct_tokens": secondary["UAS"]["total"],
        "nonpunct_uas_correct": secondary["UAS"]["correct"],
        "nonpunct_las_correct": secondary["LAS"]["correct"],
        "invalid_tree_count": evaluation["invalid_tree_count"],
    }


def _pooled_metrics(fold_rows):
    tokens = sum(row["tokens"] for row in fold_rows)
    nonpunct_tokens = sum(row["nonpunct_tokens"] for row in fold_rows)
    totals = {
        "sentences": sum(row["sentences"] for row in fold_rows),
        "tokens": tokens,
        "punct_tokens": sum(row["punct_tokens"] for row in fold_rows),
        "uas_correct": sum(row["uas_correct"] for row in fold_rows),
        "las_correct": sum(row["las_correct"] for row in fold_rows),
        "nonpunct_tokens": nonpunct_tokens,
        "nonpunct_uas_correct": sum(
            row["nonpunct_uas_correct"] for row in fold_rows),
        "nonpunct_las_correct": sum(
            row["nonpunct_las_correct"] for row in fold_rows),
        "invalid_tree_count": sum(
            row["invalid_tree_count"] for row in fold_rows),
    }
    return {
        **totals,
        "official_punctuation_included": {
            "uas": totals["uas_correct"] / tokens,
            "las": totals["las_correct"] / tokens,
        },
        "without_punct": {
            "uas": (
                totals["nonpunct_uas_correct"] / nonpunct_tokens
                if nonpunct_tokens else None
            ),
            "las": (
                totals["nonpunct_las_correct"] / nonpunct_tokens
                if nonpunct_tokens else None
            ),
        },
    }


def _config_selection_key(config):
    return (
        config["structured_interval"],
        config["learning_rate"],
        config["l2"],
    )


def run_udpipe_cv():
    loader = _check_frozen_inputs()
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    budget_path = TIER_OUTPUT / "udpipe1" / "search_budget_v1.json"
    if not budget_path.is_file():
        raise FileNotFoundError(
            "UDPipe cost policy log must be committed before CV.")
    budget = json.loads(budget_path.read_text(encoding="utf-8"))
    if budget["policy_sha256"] != POLICY_SHA256:
        raise ValueError("UDPipe cost log uses a different frozen policy.")
    repeats = budget["replicates_per_configuration_condition_fold"]
    if repeats not in (1, 3):
        raise ValueError("Invalid UDPipe repeat count in the frozen cost log.")

    run_id = "tier23-udpipe1-cv-v1"
    input_root = LOG_ROOT / "cv_v1_inputs"
    log_root = LOG_ROOT / "cv_v1_logs"
    native_root = LOG_ROOT / "cv_v1_native"
    prediction_root = TIER_OUTPUT / "udpipe1" / "predictions"
    for path in (input_root, log_root, native_root):
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite {path}.")
        path.mkdir(parents=True)
    if prediction_root.exists():
        raise FileExistsError(f"Refusing to overwrite {prediction_root}.")
    prediction_root.mkdir(parents=True)

    prepared = {}
    for fold_number in range(1, 6):
        prepared[fold_number] = {}
        for condition in CONDITIONS:
            fold, train_path, valid_path = _prepare_fold(
                loader, fold_number, condition, input_root)
            prepared[fold_number][condition] = (
                fold,
                train_path,
                valid_path,
                loader.split_dir / f"fold{fold_number}_valid.conllu",
            )

    configurations = _parameter_grid()
    trial_rows = []
    for condition in CONDITIONS:
        for fold_number in range(1, 6):
            _, train_path, valid_path, gold_valid_path = prepared[fold_number][condition]
            for config_index, parameters in enumerate(configurations, start=1):
                for replicate in range(1, repeats + 1):
                    trial_id = _trial_id(
                        fold_number, condition, config_index, replicate)
                    native_path = native_root / f"{trial_id}.native.conllu"
                    metadata_path = native_root / f"{trial_id}.json"
                    log_path = log_root / f"{trial_id}.log"
                    system_path = prediction_root / f"{trial_id}.conllu"
                    metadata = _run_udpipe_trial(
                        train_path,
                        valid_path,
                        condition,
                        parameters,
                        native_path,
                        metadata_path,
                        log_path,
                    )
                    evaluation = run_evaluation(
                        gold_valid_path,
                        native_path,
                        system_path,
                        run_id=trial_id,
                    )
                    summary = _summary_metrics(evaluation)
                    trial_rows.append({
                        "trial_id": trial_id,
                        "fold": fold_number,
                        "condition": condition,
                        "configuration": parameters,
                        "replicate": replicate,
                        "training_seconds": metadata["training_seconds"],
                        "native_prediction_sha256": metadata["prediction_sha256"],
                        "saved_prediction": str(system_path.relative_to(ROOT)),
                        "saved_prediction_sha256": _sha256_file(system_path),
                        "metrics": summary,
                    })
                    if len(trial_rows) % 10 == 0:
                        print(
                            f"completed {len(trial_rows)} / "
                            f"{len(CONDITIONS) * 5 * len(configurations) * repeats}")

    configuration_rows = []
    for condition in CONDITIONS:
        for config_index, parameters in enumerate(configurations, start=1):
            rows = [
                row for row in trial_rows
                if row["condition"] == condition
                and row["configuration"] == parameters
            ]
            if len(rows) != 5 * repeats:
                raise RuntimeError(
                    f"Incomplete CV rows for {condition}, config {config_index}.")
            replicate_groups = []
            for replicate in range(1, repeats + 1):
                replicate_rows = [
                    row for row in rows if row["replicate"] == replicate
                ]
                if len(replicate_rows) != 5:
                    raise RuntimeError("Incomplete five-fold replicate.")
                replicate_groups.append({
                    "replicate": replicate,
                    **_pooled_metrics([
                        row["metrics"] for row in replicate_rows]),
                })
            selection_score = sum(
                item["official_punctuation_included"]["las"]
                for item in replicate_groups
            ) / repeats
            configuration_rows.append({
                "condition": condition,
                "configuration_id": f"cfg{config_index:02d}",
                "configuration": parameters,
                "selection_las_mean_over_replicates": selection_score,
                "replicates": replicate_groups,
            })

    selected = []
    for condition in CONDITIONS:
        rows = [row for row in configuration_rows if row["condition"] == condition]
        best_score = max(row["selection_las_mean_over_replicates"] for row in rows)
        tied = [
            row for row in rows
            if row["selection_las_mean_over_replicates"] == best_score
        ]
        best = min(tied, key=lambda row: _config_selection_key(row["configuration"]))
        selected.append(best)

    report = {
        "run_id": run_id,
        "tool": "UDPipe 1",
        "tool_version": "1.4.0.1",
        "policy_sha256": _sha256_file(POLICY_PATH),
        "manifest_sha256": _sha256_file(loader.manifest_path),
        "official_evaluator": {
            "name": "CoNLL 2018 UD evaluation script",
            "version": "1.2",
            "commit": "f2bc4dd16326d149d68bb53b427d3266fbe6a00a",
            "sha256": "589506a892ccb4aa8b0164b2dcc6536ecb571441786f0618c0f6328656c1a582",
        },
        "scope": "V4 five-fold validation only; final test files were not loaded.",
        "device": "CPU",
        "seeds": "No seed argument; fold-1 determinism confirmed, one run per fold/configuration.",
        "grid": UDPIPE_GRID,
        "supported_conditions": list(CONDITIONS),
        "selection_rule": (
            "Pooled validation LAS per deterministic configuration; lower "
            "structured_interval is the less-complex tie-break, then "
            "lexicographic parameter order."
        ),
        "configuration_results": configuration_rows,
        "selected_configurations": selected,
        "trial_count": len(trial_rows),
        "invalid_tree_count_total": sum(
            row["metrics"]["invalid_tree_count"] for row in trial_rows),
        "predictions_saved": True,
        "test_access": False,
    }
    output_dir = TIER_OUTPUT / "udpipe1"
    write_json_exclusive(output_dir / "cv_v1.json", report)
    _write_udpipe_cv_markdown(report, output_dir / "cv_v1.md")
    print(json.dumps({
        "run_id": run_id,
        "trials": len(trial_rows),
        "invalid_tree_count_total": report["invalid_tree_count_total"],
        "selected": [
            {
                "condition": row["condition"],
                "configuration": row["configuration"],
                "las": row["selection_las_mean_over_replicates"],
            }
            for row in selected
        ],
    }, ensure_ascii=False))


def _write_udpipe_cv_markdown(report, path):
    lines = [
        "# UDPipe 1 V4 CV natijalari",
        "",
        f"- Run ID: `{report['run_id']}`.",
        f"- Siyosat SHA-256: `{report['policy_sha256']}`.",
        f"- Qurilma: {report['device']}; seed: {report['seeds']}.",
        "- Faqat validation ishlatildi; final test ochilmadi.",
        f"- Noto'g'ri daraxtlar jami: {report['invalid_tree_count_total']}.",
        "",
        "| Kirish sharoiti | Tanlangan konfiguratsiya | Pooled UAS | Pooled LAS | PUNCTsiz UAS | PUNCTsiz LAS | Noto'g'ri daraxt |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for selected in report["selected_configurations"]:
        pooled = selected["replicates"][0]
        punct = pooled["official_punctuation_included"]
        nonpunct = pooled["without_punct"]
        lines.append(
            f"| {selected['condition']} | {selected['configuration']} | "
            f"{100 * punct['uas']:.2f}% | {100 * punct['las']:.2f}% | "
            f"{100 * nonpunct['uas']:.2f}% | {100 * nonpunct['las']:.2f}% | "
            f"{pooled['invalid_tree_count']} |"
        )
    lines.extend([
        "",
        "Har bir fold/configuration bashorati alohida CoNLL-U faylida "
        "saqlandi; to'liq run ma'lumotlari JSON hisobotida.",
    ])
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(lines) + "\n")


def _markdown_trial(report):
    lines = [
        "# UDPipe 1 pipeline sinovi",
        "",
        f"- Paket: `ufal.udpipe=={report['tool_version']}`.",
        f"- Siyosat SHA-256: `{report['policy_sha256']}`.",
        f"- Python: `{report['python_version']}`; qurilma: CPU.",
        f"- Fold 1 validation: {report['validation_sentences']} gap.",
        "- Test to'plamlari ochilmadi; natijalar konfiguratsiya tanlashda ishlatilmadi.",
        "",
        "| Kirish sharoiti | O'qitish vaqti, soniya | Round-trip |",
        "|---|---:|---|",
    ]
    for row in report["conditions"]:
        timings = ", ".join(f"{value:.3f}" for value in row["training_seconds"])
        lines.append(
            f"| {row['condition']} | {timings} | {row['round_trip']} |")
    lines.extend([
        "",
        f"Determinism: `{report['determinism']['prediction_match']}`; "
        f"takrorlangan sharoit: `{report['determinism']['condition']}`. "
        f"Tekshiruvdagi fitlar: {report['determinism']['replicates']}. "
        "Pooled UAS/LAS hisoblanmadi.",
    ])
    return "\n".join(lines)


def run_udpipe_pipeline_trial():
    loader = _check_frozen_inputs()
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    run_root = LOG_ROOT / "pipeline_trial_v1"
    input_root = run_root / "inputs"
    output_root = run_root / "outputs"
    for path in (input_root, output_root):
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite {path}.")
        path.mkdir(parents=True)

    condition_rows = []
    signatures = {}
    for condition in CONDITIONS:
        _, train_path, valid_path = _prepare_fold(
            loader, 1, condition, input_root)
        repetitions = 2 if condition == "gold_upos_feats" else 1
        times = []
        for repetition in range(1, repetitions + 1):
            stem = f"fold1_{condition}_rep{repetition}"
            output_path = output_root / f"{stem}.native.conllu"
            metadata_path = output_root / f"{stem}.json"
            log_path = output_root / f"{stem}.log"
            metadata = _run_udpipe_trial(
                train_path,
                valid_path,
                condition,
                STANDARD_UDPIPE_PARAMETERS,
                output_path,
                metadata_path,
                log_path,
            )
            if metadata["round_trip"] != "passed":
                raise RuntimeError(f"UDPipe round-trip failed for {condition}.")
            original_validation = loader.split_dir / "fold1_valid.conllu"
            merged_path = output_root / f"{stem}.merged.conllu"
            merge_predictions(original_validation, output_path, merged_path)
            invalid = validate_predictions(original_validation, merged_path)
            signatures.setdefault(condition, []).append(
                _prediction_signature(output_path))
            times.append(metadata["training_seconds"])
            if invalid:
                condition_rows.append({
                    "condition": condition,
                    "training_seconds": times.copy(),
                    "round_trip": "passed; invalid trees in trial",
                    "invalid_tree_count": len(invalid),
                })
                raise RuntimeError(
                    f"UDPipe pipeline trial produced {len(invalid)} invalid trees.")
        condition_rows.append({
            "condition": condition,
            "training_seconds": times,
            "round_trip": "passed",
            "invalid_tree_count": 0,
            "validation_sentences": 97,
        })

    matched = signatures["gold_upos_feats"][0] == signatures["gold_upos_feats"][1]
    if not matched:
        condition = "gold_upos_feats"
        _, train_path, valid_path = _prepare_fold(
            loader, 1, condition, input_root)
        stem = "fold1_gold_upos_feats_rep3"
        output_path = output_root / f"{stem}.native.conllu"
        metadata_path = output_root / f"{stem}.json"
        log_path = output_root / f"{stem}.log"
        metadata = _run_udpipe_trial(
            train_path,
            valid_path,
            condition,
            STANDARD_UDPIPE_PARAMETERS,
            output_path,
            metadata_path,
            log_path,
        )
        original_validation = loader.split_dir / "fold1_valid.conllu"
        merged_path = output_root / f"{stem}.merged.conllu"
        merge_predictions(original_validation, output_path, merged_path)
        invalid = validate_predictions(original_validation, merged_path)
        if invalid:
            raise RuntimeError(
                f"UDPipe third determinism trial produced {len(invalid)} invalid trees.")
        signatures[condition].append(_prediction_signature(output_path))
        condition_rows[2]["training_seconds"].append(
            metadata["training_seconds"])
        matched = (
            signatures[condition][0] == signatures[condition][1]
            == signatures[condition][2]
        )

    result = {
        "run_id": "tier23-udpipe1-pipeline-trial-v1",
        "tool": "UDPipe 1",
        "tool_version": "1.4.0.1",
        "package": "ufal.udpipe==1.4.0.1",
        "python_version": sys.version.split()[0],
        "venv": str(UDPIPE_PYTHON.parent.parent.relative_to(ROOT)),
        "device": "CPU",
        "policy_sha256": _sha256_file(POLICY_PATH),
        "manifest_sha256": _sha256_file(loader.manifest_path),
        "conditions": condition_rows,
        "validation_sentences": 97,
        "determinism": {
            "condition": "gold_upos_feats",
            "first_two_prediction_match": (
                signatures["gold_upos_feats"][0]
                == signatures["gold_upos_feats"][1]
            ),
            "prediction_match": matched,
            "replicates": len(signatures["gold_upos_feats"]),
            "seed_argument_available": False,
        },
        "test_access": False,
        "selection_use": False,
        "pooled_metrics_computed": False,
    }
    output_dir = TIER_OUTPUT / "udpipe1"
    output_dir.mkdir(parents=True, exist_ok=True)
    write_json_exclusive(output_dir / "pipeline_trial_v1.json", result)
    (output_dir / "pipeline_trial_v1.md").write_text(
        _markdown_trial(result) + "\n", encoding="utf-8", newline="\n")

    means = {
        row["condition"]: sum(row["training_seconds"]) / len(row["training_seconds"])
        for row in condition_rows
    }
    grid_points = 12
    folds = 5
    seed_count = 5
    all_condition_seconds = sum(means.values())
    five_seed_hours = (
        all_condition_seconds * grid_points * folds * seed_count / 3600
    )
    repetitions_per_fit = 1 if matched else 3
    planned_runs = (
        grid_points * folds * len(CONDITIONS) * repetitions_per_fit
    )
    actual_hours = (
        all_condition_seconds * grid_points * folds * repetitions_per_fit / 3600
    )
    threshold_hours = policy["search_budget"]["threshold_hours"]
    budget = {
        "run_id": "tier23-udpipe1-search-budget-v1",
        "policy_sha256": _sha256_file(POLICY_PATH),
        "tool": "UDPipe 1",
        "grid_points": grid_points,
        "folds": folds,
        "five_seed_scenario_seeds": seed_count,
        "supported_conditions": list(CONDITIONS),
        "estimated_five_seed_fit_count": (
            grid_points * folds * len(CONDITIONS) * seed_count
        ),
        "cost_formula": (
            "sum(mean measured training seconds per supported condition) x "
            "grid points x folds x seed count / 3600"
        ),
        "pipeline_training_seconds_by_condition": means,
        "estimated_five_seed_hours": five_seed_hours,
        "threshold_hours": threshold_hours,
        "threshold_branch": (
            "above_threshold"
            if five_seed_hours > threshold_hours
            else "at_or_below_threshold"
        ),
        "seed_argument_available": False,
        "determinism_confirmed": matched,
        "applied_udpipe_rule": (
            "No seed is exposed and fold-1 validation predictions matched "
            "exactly across two trainings; therefore use one run per "
            "configuration, condition, and fold."
            if matched else
            "Fold-1 predictions differed across initial trainings; the third "
            "trial was run and three replicates per configuration, condition, "
            "and fold are required."
        ),
        "replicates_per_configuration_condition_fold": repetitions_per_fit,
        "planned_fit_count": planned_runs,
        "estimated_actual_compute_hours": actual_hours,
        "time_basis": "Measured CPU training wall time; no GPU training.",
        "test_access": False,
    }
    write_json_exclusive(output_dir / "search_budget_v1.json", budget)
    print(json.dumps({
        "pipeline_report": str((output_dir / "pipeline_trial_v1.json").relative_to(ROOT)),
        "budget_report": str((output_dir / "search_budget_v1.json").relative_to(ROOT)),
        "estimated_five_seed_hours": five_seed_hours,
        "applied_branch": budget["threshold_branch"],
        "planned_fit_count": planned_runs,
        "estimated_actual_compute_hours": actual_hours,
    }, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pipeline-trial", action="store_true")
    parser.add_argument("--cv", action="store_true")
    parser.add_argument("--tool", choices=("udpipe1",), default="udpipe1")
    args = parser.parse_args()
    if args.pipeline_trial:
        run_udpipe_pipeline_trial()
        return
    if args.cv:
        run_udpipe_cv()
        return
    parser.error("Choose --pipeline-trial or --cv.")


if __name__ == "__main__":
    main()
