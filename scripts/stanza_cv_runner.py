"""Stanza: ichki dev bilan alohida fit va xavfsiz qayta urinish."""

import argparse
import datetime
import itertools
import json
import os
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import apply_stanza_1753 as patch
from evaluation import OFFICIAL_EVALUATOR_PATH, OFFICIAL_EVALUATOR_SHA256
from make_inner_splits import OUTPUT as INNER, POLICY_PATH, POLICY_SHA256, sha256
from tier23_common import prepare_condition_file, prepare_predict_input, run_evaluation, write_json_exclusive
from tier23_udpipe_cv_v2 import (
    INNER_MANIFEST_SHA256, _start_attempt, _write_manifest, prevent_sleep, verify_partition,
)
from v4_data import V4DataLoader


OUTPUT = ROOT / "results" / "_stanza_cv_trial_v2"
TRIAL_OUTPUT = OUTPUT
CV_OUTPUT = ROOT / "results" / "_stanza_cv_search_v2"
SELECTED_OUTPUT = ROOT / "results" / "_stanza_cv_selected_seeds"
SELECTION_SUMMARY = ROOT / "results" / "tier23" / "stanza" / "cv_v2" / "summary.json"
SELECTED_RUN_ID = "tier23-stanza-selected-seeds-v2"
STANZA_PYTHON = ROOT / "venv-stanza" / "Scripts" / "python.exe"
INFO_SCRIPT = ROOT / "scripts" / "stanza_checkpoint_info.py"
CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
CV_CONDITIONS = ("gold_upos_feats", "gold_upos", "form_only")
IDENTITY = {
    "run_id": "tier23-stanza-trial-v2",
    "selection_use": False,
    "policy_sha256": POLICY_SHA256,
    "inner_manifest_sha256": INNER_MANIFEST_SHA256,
    "patch_sha256": patch.PATCH_SHA256,
    "model_sha256": patch.EXPECTED["model.py"],
    "trainer_sha256": patch.EXPECTED["trainer.py"],
}


class FitFailedError(RuntimeError):
    """Parser yoki uning bashorati bilan bog'liq fit xatosi."""


def check_inputs():
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Muzlatilgan siyosat SHA-256 mos emas.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    loader = V4DataLoader()
    if sha256(loader.manifest_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("V4 manifest SHA-256 mos emas.")
    if sha256(INNER / "manifest.json") != INNER_MANIFEST_SHA256:
        raise ValueError("Ichki dev manifest SHA-256 mos emas.")
    if sha256(OFFICIAL_EVALUATOR_PATH) != OFFICIAL_EVALUATOR_SHA256:
        raise ValueError("Evaluator SHA-256 mos emas.")
    if patch.sha256(patch.PATCH) != patch.PATCH_SHA256:
        raise ValueError("Stanza patch SHA-256 mos emas.")
    direct = ROOT / patch.SITE / "stanza-1.15.1.dist-info" / "direct_url.json"
    if json.loads(direct.read_text(encoding="utf-8"))["vcs_info"]["commit_id"] != patch.COMMIT:
        raise ValueError("Stanza commit pini mos emas.")
    if {key: patch.sha256(ROOT / path) for key, path in patch.FILES.items()} != patch.EXPECTED:
        raise ValueError("Stanza backport fayllari SHA-256 mos emas.")
    if not STANZA_PYTHON.is_file():
        raise FileNotFoundError(STANZA_PYTHON)
    if tuple(policy["input_conditions"]["required"]) != CONDITIONS:
        raise ValueError("Majburiy sharoitlar siyosatga mos emas.")
    inner = json.loads((INNER / "manifest.json").read_text(encoding="utf-8"))
    if (inner["policy_sha256"] != POLICY_SHA256
            or inner["v4_manifest_sha256"] != policy["data"]["manifest_sha256"]):
        raise ValueError("Ichki dev manifest manbalari mos emas.")
    for number, fold in enumerate(inner["folds"], 1):
        source = f"fold{number}_train.conllu"
        outer = loader.manifest["files"][source]
        if fold["fold"] != number or fold["source"] != source or fold["source_sha256"] != outer["sha256"]:
            raise ValueError(f"Fold {number} manbasi mos emas.")
        if sha256(loader.split_dir / source) != outer["sha256"]:
            raise ValueError(f"Fold {number} train SHA-256 mos emas.")
        for name in ("train", "dev"):
            part = fold[name]
            if sha256(INNER / part["filename"]) != part["sha256"]:
                raise ValueError(f"Fold {number} ichki {name} SHA-256 mos emas.")
        verify_partition(fold["train"]["sent_ids"], fold["dev"]["sent_ids"],
                         outer["sent_ids"], loader.manifest["train_grouping_pairs"])
    return policy, loader, inner


def configurations(policy):
    grid = policy["tools"]["stanza"]["grid"]
    keys = ("hidden_dim", "dropout", "max_steps_before_stop")
    return [dict(zip(keys, values)) for values in itertools.product(*(grid[key] for key in keys))]


def training_command(train, dev, attempt, config, seed, fixed):
    return [
        str(STANZA_PYTHON), "-u", "-m", "stanza.models.parser",
        "--mode", "train", "--train_file", str(train), "--eval_file", str(dev),
        "--lang", "uz", "--save_dir", str(attempt), "--save_name", "model.pt",
        "--hidden_dim", str(config["hidden_dim"]), "--dropout", str(config["dropout"]),
        "--max_steps_before_stop", str(config["max_steps_before_stop"]),
        "--eval_interval", str(fixed["eval_interval"]), "--max_steps", str(fixed["max_steps"]),
        "--batch_size", str(fixed["batch_size"]), "--seed", str(seed),
        "--no_pretrain", "--no_bert_model", "--device", "cuda",
    ]


def model_info(model, checkpoint=None):
    command = [str(STANZA_PYTHON), "-B", str(INFO_SCRIPT), "--model", str(model)]
    if checkpoint is not None:
        command.extend(["--checkpoint", str(checkpoint)])
    result = subprocess.run(command, cwd=ROOT, check=True, capture_output=True,
                            text=True, encoding="utf-8")
    return json.loads(result.stdout)


def gpu_memory():
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    values = result.stdout.strip().splitlines()
    if len(values) != 1:
        raise RuntimeError(f"Bitta GPU kutilgan, topildi: {values}")
    return int(values[0].strip())


def train(command, log_path):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    baseline = gpu_memory()
    peak = baseline
    with log_path.open("x", encoding="utf-8", newline="\n") as log:
        log.write("COMMAND " + json.dumps(command, ensure_ascii=False) + "\n")
        log.flush()
        start = time.monotonic()
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log,
                                   stderr=subprocess.STDOUT)
        log.write(f"RUNNER parser_launcher_pid={process.pid}\n")
        log.flush()
        try:
            while process.poll() is None:
                peak = max(peak, gpu_memory())
                time.sleep(2)
            peak = max(peak, gpu_memory())
        except BaseException:
            process.terminate()
            process.wait()
            raise
        seconds = time.monotonic() - start
    if process.returncode:
        raise FitFailedError(f"Trening xatosi ({process.returncode}); log: {log_path}")
    return {"training_seconds": seconds, "gpu_baseline_mib": baseline,
            "gpu_peak_sampled_mib": peak, "gpu_sample_interval_seconds": 2}


def copy_exclusive(source, destination):
    with source.open("rb") as src, destination.open("xb") as dst:
        shutil.copyfileobj(src, dst)


def ensure_previous_parser_stopped(attempt):
    command = (
        "$ErrorActionPreference = 'Stop'; "
        "$p = @(Get-CimInstance Win32_Process -Filter \"Name = 'python.exe'\" | "
        "Where-Object { $_.CommandLine -and "
        "$_.CommandLine.Contains('stanza.models.parser') -and "
        "$_.CommandLine.Contains($env:STANZA_PREVIOUS_ATTEMPT) }); "
        "if ($p.Count -gt 0) { $p.ProcessId; exit 1 }"
    )
    env = dict(os.environ, STANZA_PREVIOUS_ATTEMPT=str(attempt))
    result = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode:
        raise RuntimeError(
            f"Oldingi parser holatini tekshirish muvaffaqiyatsiz: {result.stdout} {result.stderr}")


@contextmanager
def run_lock():
    import msvcrt

    with (OUTPUT / "run.lock").open("a+b") as stream:
        if stream.seek(0, os.SEEK_END) == 0:
            stream.write(b"\0")
            stream.flush()
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise RuntimeError("Boshqa Stanza runner ishlayapti.") from exc
        try:
            yield
        finally:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def prepare_resume(previous, entry, attempt):
    if entry.get("restart_from_scratch"):
        return None
    checkpoint = previous / "model_checkpoint.pt"
    model = previous / "model.pt"
    if not checkpoint.exists() and not model.exists():
        return None
    if not checkpoint.is_file() or not model.is_file():
        raise ValueError("Oldingi urinishda model/checkpoint jufti to'liq emas.")
    inputs = {name: sha256(previous / f"{name}.conllu") for name in ("train", "dev")}
    if inputs != entry.get("input_sha256"):
        raise ValueError("Oldingi urinish kirishlari SHA-256 mos emas.")
    info = model_info(model, checkpoint)
    old = entry.get("checkpoint_info")
    if old is not None and old != info:
        raise ValueError("Oldingi checkpoint yoki model SHA-256 mos emas.")
    copy_exclusive(model, attempt / "model.pt")
    copy_exclusive(checkpoint, attempt / "model_checkpoint.pt")
    if model_info(attempt / "model.pt", attempt / "model_checkpoint.pt") != info:
        raise ValueError("Nusxalangan checkpoint SHA-256 mos emas.")
    return {"checkpoint_info": info, "input_sha256": inputs}


def fit(loader, inner, fold, condition, config, seed, fixed, attempt, resume_info=None,
        on_inputs=None):
    if condition not in CONDITIONS:
        raise ValueError(f"Qo'llab-quvvatlanmagan sharoit: {condition}")
    fit_started = time.monotonic()
    partition = inner["folds"][fold - 1]
    train_path, dev_path = attempt / "train.conllu", attempt / "dev.conllu"
    prepare_condition_file(INNER / partition["train"]["filename"], train_path, condition)
    prepare_condition_file(INNER / partition["dev"]["filename"], dev_path, condition)
    input_hashes = {"train": sha256(train_path), "dev": sha256(dev_path)}
    if resume_info is not None and input_hashes != resume_info["input_sha256"]:
        raise ValueError("Qayta tayyorlangan kirishlar oldingi urinishga mos emas.")
    if on_inputs is not None:
        on_inputs(input_hashes)
    command = training_command(train_path, dev_path, attempt, config, seed, fixed)
    timing = train(command, attempt / "train.log")
    info = model_info(attempt / "model.pt")
    with (attempt / "train.log").open("a", encoding="utf-8", newline="\n") as log:
        log.write("\nCHECKED_MODEL " + json.dumps(info, allow_nan=False) + "\n")

    gold_name = f"fold{fold}_valid.conllu"
    gold = loader.split_dir / gold_name
    if sha256(gold) != loader.manifest["files"][gold_name]["sha256"]:
        raise ValueError("Tashqi validation SHA-256 mos emas.")
    predict_input = attempt / "heldout_input.conllu"
    prepare_predict_input(gold, predict_input, condition)
    native = attempt / "heldout_native.conllu"
    command = [
        str(STANZA_PYTHON), "-u", "-m", "stanza.models.parser", "--mode", "predict",
        "--eval_file", str(predict_input), "--output_file", str(native), "--no_gold_labels",
        "--save_dir", str(attempt), "--save_name", "model.pt", "--lang", "uz",
        "--device", "cpu", "--no_pretrain", "--no_bert_model",
    ]
    with (attempt / "predict.log").open("x", encoding="utf-8", newline="\n") as log:
        completed = subprocess.run(
            command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=False,
            env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"))
    if completed.returncode:
        raise FitFailedError(f"Bashorat xatosi ({completed.returncode}); log: {attempt / 'predict.log'}")
    fit_id = f"fold{fold}-{condition}-cfg{config['index']:02d}-seed{seed}"
    try:
        report = run_evaluation(gold, native, attempt / "heldout_prediction.conllu", run_id=fit_id)
    except ValueError as exc:
        raise FitFailedError(f"Bashoratni baholash xatosi: {exc}") from exc
    if report["invalid_tree_count"]:
        raise FitFailedError("Held-out bashoratda noto'g'ri daraxt mavjud.")
    result = {
        "fit_id": fit_id, "fold": fold, "condition": condition, "seed": seed,
        "selection_use": IDENTITY["selection_use"],
        "configuration": config, "timing": timing, "model": info["model"],
        "resumed_from": resume_info,
        "train_sha256": sha256(train_path), "dev_sha256": sha256(dev_path),
        "outer_validation_sha256": sha256(gold),
        "prediction_sha256": sha256(attempt / "heldout_prediction.conllu"),
        "root_label_mismatch_tokens": report["root_label_mismatch_tokens"],
        "fit_wall_seconds": time.monotonic() - fit_started,
        "evaluation": report,
    }
    return write_json_exclusive(attempt / "result.json", result)


def main():
    global OUTPUT, IDENTITY

    parser = argparse.ArgumentParser(description="Bitta Stanza CV fitini bajarish.")
    parser.add_argument("--full-cv", action="store_true")
    parser.add_argument("--selected-seeds", action="store_true",
                        help="C30: tanlangan cfg uchun qo'shimcha seedlar (44-46).")
    parser.add_argument("--fold", type=int, choices=range(1, 6))
    parser.add_argument("--condition", choices=CONDITIONS)
    parser.add_argument("--config", type=int, choices=range(1, 9))
    parser.add_argument("--seed", type=int, choices=(42, 43, 44, 45, 46))
    args = parser.parse_args()
    selectors = (args.fold, args.condition, args.config, args.seed)
    batch = args.full_cv or args.selected_seeds
    if args.full_cv and args.selected_seeds:
        parser.error("--full-cv va --selected-seeds birga berilmaydi.")
    if batch and any(value is not None for value in selectors):
        parser.error("--full-cv/--selected-seeds bilan alohida fit parametrlari berilmaydi.")
    if not batch and any(value is None for value in selectors):
        parser.error("Bitta fit uchun --fold, --condition, --config, --seed kerak.")
    policy, loader, inner = check_inputs()
    fixed = policy["tools"]["stanza"]["fixed_settings"]
    if args.full_cv:
        OUTPUT = CV_OUTPUT
        IDENTITY = {**IDENTITY, "run_id": "tier23-stanza-cv-v2", "selection_use": True}
    if args.selected_seeds:
        OUTPUT = SELECTED_OUTPUT
        IDENTITY = {**IDENTITY, "run_id": SELECTED_RUN_ID, "selection_use": False}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with run_lock(), prevent_sleep(True):
        if args.full_cv:
            budget = cv_budget(policy)
            if budget["search_seeds"] != [42, 43] or budget["planned_fit_count"] != 240:
                raise ValueError("Tasdiqlangan CV faqat seed 42, 43 va 240 fit uchun.")
            path = OUTPUT / "budget.json"
            if path.exists():
                if json.loads(path.read_text(encoding="utf-8")) != budget:
                    raise ValueError("Mavjud Stanza CV xarajat qaydi mos emas.")
            else:
                write_json_exclusive(path, budget)
            print(f"CV_START utc={datetime.datetime.now(datetime.timezone.utc).isoformat()} "
                  f"pid={os.getpid()} fits={budget['planned_fit_count']}", flush=True)
            for seed, condition, config_index, fold in cv_jobs(policy, budget):
                job = argparse.Namespace(fold=fold, condition=condition, seed=seed)
                config = {**configurations(policy)[config_index - 1], "index": config_index}
                fit_id = f"fold{fold}-{condition}-cfg{config_index:02d}-seed{seed}"
                run_cv_fit(job, loader, inner, config, fixed, fit_id)
            manifest = json.loads((OUTPUT / "manifest.json").read_text(encoding="utf-8"))
            failed = [key for key, entry in manifest["fits"].items() if entry["status"] == "failed"]
            if failed:
                raise RuntimeError(f"CV tugadi, ammo {len(failed)} fit failed: {', '.join(failed)}")
            print("CV fitlari tugadi; konfiguratsiya tanlovi alohida bajariladi.", flush=True)
        elif args.selected_seeds:
            plan = selected_seed_plan(policy)
            path = OUTPUT / "budget.json"
            if path.exists():
                if json.loads(path.read_text(encoding="utf-8")) != plan:
                    raise ValueError("Mavjud qo'shimcha seed rejasi mos emas.")
            else:
                write_json_exclusive(path, plan)
            print(f"SELECTED_SEEDS_START utc={datetime.datetime.now(datetime.timezone.utc).isoformat()} "
                  f"pid={os.getpid()} fits={plan['planned_fit_count']}", flush=True)
            for seed, condition, config_index, fold in selected_seed_jobs(plan):
                job = argparse.Namespace(fold=fold, condition=condition, seed=seed)
                config = {**configurations(policy)[config_index - 1], "index": config_index}
                fit_id = f"fold{fold}-{condition}-cfg{config_index:02d}-seed{seed}"
                run_cv_fit(job, loader, inner, config, fixed, fit_id)
            manifest = json.loads((OUTPUT / "manifest.json").read_text(encoding="utf-8"))
            failed = [key for key, entry in manifest["fits"].items() if entry["status"] == "failed"]
            if failed:
                raise RuntimeError(f"Qo'shimcha seedlar tugadi, ammo {len(failed)} fit failed: {', '.join(failed)}")
            print("Qo'shimcha seed fitlari tugadi; yakuniy baho alohida hisoblanadi.", flush=True)
        else:
            config = {**configurations(policy)[args.config - 1], "index": args.config}
            fit_id = f"fold{args.fold}-{args.condition}-cfg{args.config:02d}-seed{args.seed}"
            run_fit(args, loader, inner, config, fixed, fit_id)


def selected_seed_plan(policy, summary_path=None, cv_manifest_path=None):
    """C30: tanlangan cfg va siyosatdagi qo'shimcha seedlar rejasi."""
    summary_path = summary_path or SELECTION_SUMMARY
    cv_manifest_path = cv_manifest_path or CV_OUTPUT / "manifest.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary["policy_sha256"] != POLICY_SHA256 or summary["run_id"] != "tier23-stanza-cv-v2":
        raise ValueError("Tanlov xulosasi siyosat yoki run_id bilan mos emas.")
    if summary["inputs"]["cv_manifest_sha256"] != sha256(cv_manifest_path):
        raise ValueError("Tanlov xulosasi joriy CV manifestiga mos emas.")
    if summary["fit_count"] != 240 or summary["failed_fit_count"] != 0:
        raise ValueError("Tanlov to'liq CV asosida qilinmagan.")
    branch = policy["search_budget"][summary["budget_branch"]]
    seeds = [seed for seed in branch["selected_configuration_seeds"]
             if seed not in branch["search_seeds"]]
    selected = {row["condition"]: int(row["configuration_id"].removeprefix("cfg"))
                for row in summary["selected_configurations"]}
    if set(selected) != set(CONDITIONS) or not seeds:
        raise ValueError("Tanlangan sharoitlar yoki qo'shimcha seedlar mos emas.")
    for condition, index in selected.items():
        expected = {**configurations(policy)[index - 1]}
        row = next(r for r in summary["selected_configurations"] if r["condition"] == condition)
        if row["configuration"] != expected:
            raise ValueError(f"Tanlangan cfg parametrlari grid bilan mos emas: {condition}")
    walls = [row["fit_wall_seconds_mean"] for row in summary["selected_configurations"]]
    return {
        "policy_sha256": POLICY_SHA256,
        "decision": "C30",
        "selection_summary": str(summary_path.relative_to(ROOT)),
        "selection_summary_sha256": sha256(summary_path),
        "source_cv_manifest_sha256": summary["inputs"]["cv_manifest_sha256"],
        "selected_configurations": selected,
        "seeds": seeds,
        "folds": policy["data"]["folds"],
        "fit_wall_seconds": sum(walls) / len(walls),
        "planned_fit_count": len(seeds) * len(selected) * policy["data"]["folds"],
    }


def selected_seed_jobs(plan):
    return [(seed, condition, plan["selected_configurations"][condition], fold)
            for seed in plan["seeds"] for condition in CV_CONDITIONS
            for fold in range(1, plan["folds"] + 1)]


def cv_jobs(policy, budget):
    return itertools.product(
        budget["search_seeds"], CV_CONDITIONS,
        range(1, len(configurations(policy)) + 1), range(1, policy["data"]["folds"] + 1))


def run_cv_fit(args, loader, inner, config, fixed, fit_id):
    manifest_path = OUTPUT / "manifest.json"
    while True:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        entry = manifest.get("fits", {}).get(fit_id, {})
        failures = sum(item["status"] == "failed" for item in entry.get("history", []))
        if failures >= 2 and entry.get("status") != "completed":
            print(f"Ikki marta xato qilgan fit o'tkazildi: {fit_id}", flush=True)
            return
        try:
            run_fit(args, loader, inner, config, fixed, fit_id)
            return
        except FitFailedError as exc:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            entry = manifest["fits"][fit_id]
            if entry.get("checkpoint_error"):
                raise RuntimeError(
                    f"Checkpoint tekshiruvi muvaffaqiyatsiz: {entry['checkpoint_error']}") from exc
            failures = sum(item["status"] == "failed" for item in entry["history"])
            print(f"Fit xatosi: {fit_id}; xatolar={failures}; {exc}", flush=True)
            if failures >= 2:
                return
            print(f"Fit qayta uriniladi: {fit_id}", flush=True)


def cv_budget(policy):
    manifest = json.loads((TRIAL_OUTPUT / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("selection_use") is not False:
        raise ValueError("Sinov manifestida selection_use=False bo'lishi kerak.")
    entry = manifest["fits"]["fold1-gold_upos_feats-cfg01-seed42"]
    if entry["status"] != "completed":
        raise ValueError("CVdan avval tasdiqlangan sinov fiti tugashi kerak.")
    result_path = ROOT / entry["result"]
    if sha256(result_path) != entry["result_sha256"]:
        raise ValueError("Sinov natijasi SHA-256 mos emas.")
    result = json.loads(result_path.read_text(encoding="utf-8"))
    if result["selection_use"] is not False:
        raise ValueError("Sinov natijasini CV tanlovida ishlatib bo'lmaydi.")
    count_per_seed = len(configurations(policy)) * len(CONDITIONS) * policy["data"]["folds"]
    threshold = policy["search_budget"]["threshold_hours"]
    five_seed_count = len(policy["search_budget"]["at_or_below_threshold"]["search_seeds"])
    estimate = result["fit_wall_seconds"] * count_per_seed * five_seed_count / 3600
    branch = "at_or_below_threshold" if estimate <= threshold else "above_threshold"
    seeds = policy["search_budget"][branch]["search_seeds"]
    return {
        "policy_sha256": POLICY_SHA256,
        "trial_result": entry["result"],
        "trial_result_sha256": entry["result_sha256"],
        "trial_selection_use": False,
        "training_wall_seconds": result["timing"]["training_seconds"],
        "fit_wall_seconds": result["fit_wall_seconds"],
        "five_seed_estimated_wall_hours": estimate,
        "threshold_hours": threshold,
        "branch": branch,
        "search_seeds": seeds,
        "planned_fit_count": count_per_seed * len(seeds),
    }


def run_fit(args, loader, inner, config, fixed, fit_id):
    manifest_path = OUTPUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {
        **IDENTITY, "fits": {},
    }
    if any(manifest.get(key) != value for key, value in IDENTITY.items()):
        raise ValueError("Mavjud Stanza manifest identifikatori mos emas.")
    previous = manifest["fits"].get(fit_id, {})
    if previous.get("status") == "completed":
        result = ROOT / previous["result"]
        if sha256(result) != previous["result_sha256"]:
            raise ValueError("Tugallangan fit natijasi SHA-256 mos emas.")
        stored = json.loads(result.read_text(encoding="utf-8"))
        prediction = result.parent / "heldout_prediction.conllu"
        if sha256(prediction) != stored["prediction_sha256"]:
            raise ValueError("Tugallangan fit bashorati SHA-256 mos emas.")
        print(f"Fit allaqachon tugagan: {result}")
        return
    if previous:
        old_attempt = OUTPUT / "fits" / fit_id / f"attempt{previous['attempts']:03d}"
        ensure_previous_parser_stopped(old_attempt)
    entry = _start_attempt(previous)
    attempt = OUTPUT / "fits" / fit_id / f"attempt{entry['attempts']:03d}"
    manifest["fits"][fit_id] = entry
    _write_manifest(manifest_path, manifest)
    try:
        attempt.mkdir(parents=True, exist_ok=False)
        resume = None
        if previous:
            resume = prepare_resume(old_attempt, previous, attempt)
        entry["resume_info"] = resume
        _write_manifest(manifest_path, manifest)

        def record_inputs(hashes):
            entry["input_sha256"] = hashes
            entry["history"][-1]["input_sha256"] = hashes
            _write_manifest(manifest_path, manifest)

        with prevent_sleep(True):
            result = fit(loader, inner, args.fold, args.condition, config, args.seed,
                         fixed, attempt, resume, record_inputs)
    except Exception as exc:
        entry["status"] = "failed"
        entry["error"] = f"{type(exc).__name__}: {exc}"
        entry["history"][-1].update(status="failed", error=entry["error"])
        checkpoint, model = attempt / "model_checkpoint.pt", attempt / "model.pt"
        if checkpoint.is_file() and model.is_file():
            try:
                entry["checkpoint_info"] = model_info(model, checkpoint)
                entry["history"][-1]["checkpoint_info"] = entry["checkpoint_info"]
            except (subprocess.CalledProcessError, ValueError, json.JSONDecodeError) as inspect_error:
                entry["checkpoint_error"] = f"{type(inspect_error).__name__}: {inspect_error}"
                entry["history"][-1]["checkpoint_error"] = entry["checkpoint_error"]
        _write_manifest(manifest_path, manifest)
        raise
    entry["status"] = "completed"
    entry["result"] = str(result.relative_to(ROOT))
    entry["result_sha256"] = sha256(result)
    checkpoint = attempt / "model_checkpoint.pt"
    if checkpoint.is_file():
        entry["checkpoint_sha256"] = sha256(checkpoint)
    entry["history"][-1].update(
        status="completed", result=entry["result"], result_sha256=entry["result_sha256"],
        checkpoint_sha256=entry.get("checkpoint_sha256"),
    )
    _write_manifest(manifest_path, manifest)
    print(f"Fit tugadi: {result}")


if __name__ == "__main__":
    main()
