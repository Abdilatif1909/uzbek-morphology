"""C33 1-bosqich: Tier 2/3 yakuniy modellarini to'liq UzUDT train'da o'qitish.

Stanza cfg03 x {form_only, gold_upos, gold_upos_feats} x seed 42-46 (15 model)
va UDPipe 1 form_only cfg07, gold_upos cfg07, gold_upos_feats cfg08,
predicted_morphology cfg11 (4 model). Ichki dev: data/splits/v4_internal_dev_final.
Test fayllari o'qilmaydi va ularga bashorat qilinmaydi (2-bosqich alohida
yozma tasdiq bilan). Uzilgan fit checkpointdan emas, yangi urinishda noldan
boshlanadi; xato bo'lsa ish to'xtaydi (avtomatik qayta urinish yo'q).
"""

import datetime
import json
import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import stanza_cv_runner as stanza_runner
import tier23_udpipe_cv_v2 as udpipe_cv
import tier23_udpipe_significance as udpipe_sig
from make_inner_splits import FINAL_OUTPUT as INNER_FINAL, POLICY_SHA256, sha256
from tier23_common import prepare_condition_file
from tier23_cv import UDPIPE_PYTHON, _parameter_grid

OUTPUT = ROOT / "results" / "_final_c33"
TRACKED_MANIFEST = ROOT / "results" / "tier23" / "final_c33" / "models_manifest.json"
INNER_FINAL_MANIFEST_SHA256 = "7e9e9a53b8f8d2a838ca76795cf439cb5e5864dae3b12d8d644d6d38d6c7736f"
STANZA_SUMMARY = ROOT / "results" / "tier23" / "stanza" / "cv_v2" / "summary.json"
RUN_ID = "tier23-final-c33-train"
STANZA_CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
STANZA_CFG = 3
STANZA_SEEDS = (42, 43, 44, 45, 46)
UDPIPE_CFG = {"form_only": 7, "gold_upos": 7, "gold_upos_feats": 8, "predicted_morphology": 11}
IDENTITY = {
    "run_id": RUN_ID,
    "decision": "C33",
    "policy_sha256": POLICY_SHA256,
    "inner_final_manifest_sha256": INNER_FINAL_MANIFEST_SHA256,
    "patch_sha256": stanza_runner.IDENTITY["patch_sha256"],
    "model_sha256": stanza_runner.IDENTITY["model_sha256"],
    "trainer_sha256": stanza_runner.IDENTITY["trainer_sha256"],
    "test_access": False,
}


def jobs():
    """UDPipe (CPU) avval, so'ng Stanza: seed -> sharoit."""
    out = [("udpipe", condition, index, None) for condition, index in UDPIPE_CFG.items()]
    out += [("stanza", condition, STANZA_CFG, seed)
            for seed in STANZA_SEEDS for condition in STANZA_CONDITIONS]
    return out


def fit_id(tool, condition, index, seed):
    suffix = f"-seed{seed}" if seed is not None else ""
    return f"{tool}-{condition}-cfg{index:02d}{suffix}"


def check_inputs():
    policy, loader, _ = stanza_runner.check_inputs()
    manifest_path = INNER_FINAL / "manifest.json"
    if sha256(manifest_path) != INNER_FINAL_MANIFEST_SHA256:
        raise ValueError("Yakuniy ichki dev manifest SHA-256 mos emas.")
    inner = json.loads(manifest_path.read_text(encoding="utf-8"))
    outer = loader.manifest["files"]["uzudt_train.conllu"]
    if (inner["policy_sha256"] != POLICY_SHA256
            or inner["v4_manifest_sha256"] != policy["data"]["manifest_sha256"]
            or inner["source"] != "uzudt_train.conllu" or inner["source_sha256"] != outer["sha256"]
            or sha256(loader.split_dir / "uzudt_train.conllu") != outer["sha256"]):
        raise ValueError("Yakuniy ichki dev manbasi mos emas.")
    for name in ("train", "dev"):
        if sha256(INNER_FINAL / inner[name]["filename"]) != inner[name]["sha256"]:
            raise ValueError(f"Yakuniy ichki {name} SHA-256 mos emas.")
    udpipe_cv.verify_partition(inner["train"]["sent_ids"], inner["dev"]["sent_ids"],
                               outer["sent_ids"], loader.manifest["train_grouping_pairs"])

    stanza_summary = json.loads(STANZA_SUMMARY.read_text(encoding="utf-8"))
    stanza_config = {**stanza_runner.configurations(policy)[STANZA_CFG - 1], "index": STANZA_CFG}
    for row in stanza_summary["selected_configurations"]:
        if (row["configuration_id"] != f"cfg{STANZA_CFG:02d}"
                or row["configuration"] != {k: v for k, v in stanza_config.items() if k != "index"}):
            raise ValueError(f"Stanza tanlangan cfg mos emas: {row['condition']}")
    if policy["search_budget"][stanza_summary["budget_branch"]]["selected_configuration_seeds"] \
            != list(STANZA_SEEDS):
        raise ValueError("Stanza seedlari siyosatga mos emas.")

    selected = udpipe_sig.select_configurations(
        json.loads((udpipe_cv.OUTPUT / "summary.json").read_text(encoding="utf-8")))
    grid = _parameter_grid()
    udpipe_params = {}
    for condition, index in UDPIPE_CFG.items():
        row = selected[condition]
        if row["configuration_id"] != f"cfg{index:02d}" or row["configuration"] != grid[index - 1]:
            raise ValueError(f"UDPipe tanlangan cfg mos emas: {condition}")
        udpipe_params[condition] = grid[index - 1]
    if not UDPIPE_PYTHON.is_file() or not udpipe_cv.WORKER.is_file():
        raise FileNotFoundError("UDPipe venv yoki worker topilmadi.")
    fixed = policy["tools"]["stanza"]["fixed_settings"]
    return inner, stanza_config, fixed, udpipe_params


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
            raise RuntimeError("Boshqa C33 o'qitish jarayoni ishlayapti.") from exc
        try:
            yield
        finally:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def prepare_inputs(inner, condition, attempt):
    paths = {}
    for name in ("train", "dev"):
        paths[name] = prepare_condition_file(INNER_FINAL / inner[name]["filename"],
                                             attempt / f"{name}.conllu", condition)
    return paths, {name: sha256(path) for name, path in paths.items()}


def train_stanza(inner, condition, config, seed, fixed, attempt):
    started = time.monotonic()
    paths, inputs = prepare_inputs(inner, condition, attempt)
    command = stanza_runner.training_command(paths["train"], paths["dev"], attempt, config, seed, fixed)
    timing = stanza_runner.train(command, attempt / "train.log")
    info = stanza_runner.model_info(attempt / "model.pt", attempt / "model_checkpoint.pt")
    log = (attempt / "train.log").read_text(encoding="utf-8", errors="replace")
    if "Continuing from checkpoint" in log:
        raise RuntimeError(f"Kutilmagan checkpoint davomi: {attempt}")
    return {
        "tool": "stanza", "condition": condition, "seed": seed,
        "configuration": config, "input_sha256": inputs, "timing": timing,
        "model": info["model"], "checkpoint_info": info,
        "model_pt_sha256": sha256(attempt / "model.pt"),
        "checkpoint_sha256": sha256(attempt / "model_checkpoint.pt"),
        "fit_wall_seconds": time.monotonic() - started,
    }


def train_udpipe(inner, condition, index, parameters, attempt):
    started = time.monotonic()
    paths, inputs = prepare_inputs(inner, condition, attempt)
    model, metadata = attempt / "model.bin", attempt / "training.json"
    udpipe_cv._execute(udpipe_cv.training_command(paths["train"], paths["dev"], model, metadata,
                                                  condition, parameters), attempt / "train.log")
    return {
        "tool": "udpipe", "condition": condition, "seed": None,
        "configuration": {**parameters, "index": index}, "input_sha256": inputs,
        "training": json.loads(metadata.read_text(encoding="utf-8")),
        "model_bin_sha256": sha256(model), "fit_wall_seconds": time.monotonic() - started,
    }


def load_manifest():
    path = OUTPUT / "manifest.json"
    if not path.exists():
        return {**IDENTITY, "fits": {}}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if any(manifest.get(key) != value for key, value in IDENTITY.items()):
        raise ValueError("Mavjud C33 manifest identifikatori mos emas.")
    return manifest


def run_job(manifest, job, inner, stanza_config, fixed, udpipe_params):
    tool, condition, index, seed = job
    key = fit_id(tool, condition, index, seed)
    previous = manifest["fits"].get(key, {})
    if previous.get("status") == "completed":
        result = ROOT / previous["result"]
        if sha256(result) != previous["result_sha256"]:
            raise ValueError(f"Tugallangan fit natijasi SHA-256 mos emas: {key}")
        print(f"Allaqachon tugagan: {key}", flush=True)
        return
    if previous.get("status") == "failed":
        raise RuntimeError(f"Avval xato bergan fit; qayta urinish faqat tekshiruvdan keyin: {key}")
    if previous and tool == "stanza":
        stanza_runner.ensure_previous_parser_stopped(
            OUTPUT / "fits" / key / f"attempt{previous['attempts']:03d}")
    entry = udpipe_cv._start_attempt(previous)
    entry["restart_from_scratch"] = bool(previous)
    attempt = OUTPUT / "fits" / key / f"attempt{entry['attempts']:03d}"
    manifest["fits"][key] = entry
    udpipe_cv._write_manifest(OUTPUT / "manifest.json", manifest)
    print(f"FIT_START {key} attempt={entry['attempts']} "
          f"utc={datetime.datetime.now(datetime.timezone.utc).isoformat()}", flush=True)
    try:
        attempt.mkdir(parents=True, exist_ok=False)
        if tool == "stanza":
            result = train_stanza(inner, condition, stanza_config, seed, fixed, attempt)
        else:
            result = train_udpipe(inner, condition, index, udpipe_params[condition], attempt)
        result["fit_id"] = key
        path = attempt / "result.json"
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    except BaseException as exc:
        entry["status"] = "failed"
        entry["error"] = f"{type(exc).__name__}: {exc}"
        entry["history"][-1].update(status="failed", error=entry["error"])
        udpipe_cv._write_manifest(OUTPUT / "manifest.json", manifest)
        raise
    entry.update(status="completed", result=str(path.relative_to(ROOT)), result_sha256=sha256(path))
    entry["history"][-1].update(status="completed", result=entry["result"],
                                result_sha256=entry["result_sha256"])
    udpipe_cv._write_manifest(OUTPUT / "manifest.json", manifest)
    print(f"FIT_DONE {key} wall={result['fit_wall_seconds']:.1f}s", flush=True)


def write_tracked_manifest(manifest):
    fits = {}
    for key, entry in sorted(manifest["fits"].items()):
        result = json.loads((ROOT / entry["result"]).read_text(encoding="utf-8"))
        fits[key] = {
            "tool": result["tool"], "condition": result["condition"], "seed": result["seed"],
            "configuration": result["configuration"], "attempts": entry["attempts"],
            "result": entry["result"], "result_sha256": entry["result_sha256"],
            "input_sha256": result["input_sha256"],
            **({"model_pt_sha256": result["model_pt_sha256"],
                "checkpoint_sha256": result["checkpoint_sha256"],
                "global_step": result["model"]["global_step"],
                "last_best_step": result["model"]["last_best_step"],
                "best_dev_las": result["model"]["best_dev_las"],
                "training_seconds": result["timing"]["training_seconds"]}
               if result["tool"] == "stanza" else
               {"model_bin_sha256": result["model_bin_sha256"],
                "training_seconds": result["training"]["training_seconds"]}),
        }
    tracked = {**{k: v for k, v in manifest.items() if k != "fits"},
               "work_manifest_sha256": sha256(OUTPUT / "manifest.json"),
               "fit_count": len(fits), "fits": fits}
    TRACKED_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    if TRACKED_MANIFEST.exists():
        if json.loads(TRACKED_MANIFEST.read_text(encoding="utf-8")) != tracked:
            raise ValueError("Mavjud kuzatiladigan model manifesti mos emas.")
        return
    with TRACKED_MANIFEST.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(tracked, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    inner, stanza_config, fixed, udpipe_params = check_inputs()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with run_lock(), udpipe_cv.prevent_sleep(True):
        manifest = load_manifest()
        planned = jobs()
        print(f"C33_TRAIN_START pid={os.getpid()} fits={len(planned)} "
              f"utc={datetime.datetime.now(datetime.timezone.utc).isoformat()}", flush=True)
        for job in planned:
            run_job(manifest, job, inner, stanza_config, fixed, udpipe_params)
        if set(manifest["fits"]) != {fit_id(*job) for job in planned} or any(
                entry["status"] != "completed" for entry in manifest["fits"].values()):
            raise RuntimeError("Barcha yakuniy modellar tugamagan.")
        write_tracked_manifest(manifest)
        print(f"C33_TRAIN_DONE fits={len(planned)}; test ochilmadi.", flush=True)


if __name__ == "__main__":
    main()
