"""Stanza fold-1 sinovi: ichki dev va tashqi held-out bahosi."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from make_inner_splits import POLICY_PATH, POLICY_SHA256, sha256
from tier23_common import (
    prepare_condition_file,
    prepare_predict_input,
    run_evaluation,
    write_json_exclusive,
)
from v4_data import V4DataLoader

INNER = ROOT / "data" / "splits" / "v4_internal_dev"
OUTPUT = ROOT / "results" / "tier23" / "stanza" / "trial_inner_dev_20261202"
STANZA_PYTHON = ROOT / "venv-stanza" / "Scripts" / "python.exe"
EXPECTED_INNER_MANIFEST = "53b873dd44ecf08fb24663c4e172e37546eee5fd6383450c77e3ef0ebd7f8c25"


def gpu_memory_mib():
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
        check=True, capture_output=True, text=True,
    )
    values = result.stdout.strip().splitlines()
    if len(values) != 1:
        raise RuntimeError(f"Expected one GPU, got: {values}")
    return int(values[0].strip())


def main():
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Frozen policy SHA-256 mismatch.")
    if sha256(INNER / "manifest.json") != EXPECTED_INNER_MANIFEST:
        raise ValueError("Inner dev manifest SHA-256 mismatch.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    loader = V4DataLoader()
    if sha256(loader.manifest_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("V4 manifest SHA-256 mismatch.")
    loader.load_fold(1)
    manifest = json.loads((INNER / "manifest.json").read_text(encoding="utf-8"))
    split = manifest["folds"][0]
    for partition in ("train", "dev"):
        entry = split[partition]
        if sha256(INNER / entry["filename"]) != entry["sha256"]:
            raise ValueError(f"Inner {partition} SHA-256 mismatch.")

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    gpu_check = subprocess.run(
        [str(STANZA_PYTHON), "-c",
         "import torch; assert torch.cuda.is_available(); "
         "print(torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))"],
        check=True, capture_output=True, text=True, env=env,
    )
    if "(12, 0)" not in gpu_check.stdout:
        raise RuntimeError(f"Unexpected CUDA capability: {gpu_check.stdout}")

    OUTPUT.mkdir(parents=True, exist_ok=False)
    train = OUTPUT / "train.conllu"
    dev = OUTPUT / "dev.conllu"
    heldout = loader.split_dir / "fold1_valid.conllu"
    predict_input = OUTPUT / "heldout_input.conllu"
    prepare_condition_file(INNER / split["train"]["filename"], train, "gold_upos_feats")
    prepare_condition_file(INNER / split["dev"]["filename"], dev, "gold_upos_feats")
    prepare_predict_input(heldout, predict_input, "gold_upos_feats")

    base = [str(STANZA_PYTHON), "-u", "-m", "stanza.models.parser"]
    train_command = base + [
        "--mode", "train", "--train_file", str(train), "--eval_file", str(dev),
        "--save_dir", str(OUTPUT), "--save_name", "model.pt", "--lang", "uz",
        "--seed", "42", "--device", "cuda", "--no_pretrain", "--no_bert_model",
    ]
    baseline = gpu_memory_mib()
    peak = baseline
    with (OUTPUT / "train.log").open("x", encoding="utf-8") as log:
        started = time.monotonic()
        process = subprocess.Popen(
            train_command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
        )
        while process.poll() is None:
            peak = max(peak, gpu_memory_mib())
            time.sleep(2)
        seconds = time.monotonic() - started
        if process.returncode:
            raise subprocess.CalledProcessError(process.returncode, train_command)

    native = OUTPUT / "heldout_native.conllu"
    predict_command = base + [
        "--mode", "predict", "--eval_file", str(predict_input),
        "--output_file", str(native), "--no_gold_labels", "--save_dir", str(OUTPUT),
        "--save_name", "model.pt", "--lang", "uz", "--device", "cpu",
        "--no_pretrain", "--no_bert_model",
    ]
    with (OUTPUT / "predict.log").open("x", encoding="utf-8") as log:
        subprocess.run(predict_command, cwd=ROOT, env=env, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    report = run_evaluation(
        heldout, native, OUTPUT / "heldout_prediction.conllu",
        run_id="stanza-inner-dev-gold-upos-feats-fold1-seed42",
    )
    if report["primary_official_punct_included"]["UAS"]["f1"] == 1:
        raise RuntimeError("Held-out UAS is 100%; stop and investigate leakage.")
    report["training"] = {
        "seconds": seconds,
        "gpu_total_memory_baseline_mib": baseline,
        "gpu_total_memory_peak_mib_sampled": peak,
        "gpu": gpu_check.stdout.strip(),
        "inner_manifest_sha256": EXPECTED_INNER_MANIFEST,
        "policy_sha256": POLICY_SHA256,
        "train_command": train_command,
        "predict_command": predict_command,
    }
    write_json_exclusive(OUTPUT / "evaluation.json", report)
    print(json.dumps({
        "training": report["training"],
        "primary_official_punct_included": report["primary_official_punct_included"],
        "secondary_without_punct": report["secondary_without_punct"],
        "invalid_tree_count": report["invalid_tree_count"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
