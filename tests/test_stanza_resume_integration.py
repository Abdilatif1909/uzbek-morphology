"""GPUda haqiqiy uzilish va qayta davom ettirish sinovi."""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PYTHON = ROOT / "venv" / "Scripts" / "python.exe"
STANZA_PYTHON = ROOT / "venv-stanza" / "Scripts" / "python.exe"
FIT_ID = "fold1-gold_upos_feats-cfg01-seed42"


def worker(output, hold):
    sys.path.insert(0, str(SCRIPTS))
    import stanza_cv_runner as cv

    cv.OUTPUT = output
    cv.IDENTITY = {**cv.IDENTITY, "run_id": "tier23-stanza-resume-test-v1"}
    policy, loader, inner = cv.check_inputs()
    output.mkdir(parents=True, exist_ok=True)
    config = {"hidden_dim": 32, "dropout": 0.33,
              "max_steps_before_stop": 1000, "index": 1}
    fixed = {**policy["tools"]["stanza"]["fixed_settings"],
             "eval_interval": 10, "max_steps": 40}
    args = type("Args", (), {"fold": 1, "condition": "gold_upos_feats", "seed": 42})()
    print(f"TEST_WORKER_PID={os.getpid()}", flush=True)
    with cv.run_lock():
        cv.run_fit(args, loader, inner, config, fixed, FIT_ID)
    print("TEST_WORKER_COMPLETED", flush=True)
    if hold:
        time.sleep(300)


def wait_for(predicate, process, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        if process.poll() is not None:
            raise AssertionError(f"Jarayon erta tugadi: {process.returncode}")
        time.sleep(0.1)
    raise TimeoutError("Kutilgan sinov hodisasi vaqtida sodir bo'lmadi.")


def file_text(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def process_id(text, pattern):
    match = re.search(pattern, text)
    return int(match.group(1)) if match else None


def stop_owned_process(pid, expected_text):
    env = dict(os.environ, STANZA_TEST_EXPECTED=expected_text)
    command = (
        f"$p = Get-CimInstance Win32_Process -Filter 'ProcessId = {int(pid)}'; "
        "if ($null -eq $p -or -not $p.CommandLine.Contains($env:STANZA_TEST_EXPECTED)) "
        "{ throw 'Sinov jarayoni mos emas yoki mavjud emas.' }; "
        f"Stop-Process -Id {int(pid)} -Force -ErrorAction Stop"
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                   cwd=ROOT, env=env, check=True, capture_output=True, text=True)


def parser_process_id(launcher_pid):
    command = (
        f"$p = Get-CimInstance Win32_Process -Filter 'ProcessId = {int(launcher_pid)}'; "
        "if ($null -eq $p) { throw 'Parser launcher topilmadi.' }; "
        "$children = @(Get-CimInstance Win32_Process -Filter "
        f"'ParentProcessId = {int(launcher_pid)}' | "
        "Where-Object { $_.CommandLine -like '*stanza.models.parser*' }); "
        "if ($children.Count -gt 1) { throw 'Bir nechta parser topildi.' }; "
        "if ($children.Count -eq 1) { $children[0].ProcessId } else { $p.ProcessId }"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    return int(result.stdout.strip())


def cleanup_owned_tree(launcher_pid, expected_text):
    env = dict(os.environ, STANZA_TEST_EXPECTED=expected_text)
    command = (
        f"$root = Get-CimInstance Win32_Process -Filter 'ProcessId = {int(launcher_pid)}'; "
        "if ($null -ne $root -and $root.CommandLine.Contains($env:STANZA_TEST_EXPECTED)) { "
        f"$children = @(Get-CimInstance Win32_Process -Filter 'ParentProcessId = {int(launcher_pid)}'); "
        "foreach ($child in $children) { "
        "if ($child.CommandLine.Contains($env:STANZA_TEST_EXPECTED)) { "
        "Stop-Process -Id $child.ProcessId -Force -ErrorAction Stop } }; "
        "if (Get-Process -Id $root.ProcessId -ErrorAction SilentlyContinue) { "
        "Stop-Process -Id $root.ProcessId -Force -ErrorAction Stop } }"
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                   cwd=ROOT, env=env, check=True, capture_output=True, text=True)


def optimizer_matches(checkpoint):
    code = """
import sys, torch
from stanza.models.depparse.trainer import Trainer
path = sys.argv[1]
saved = torch.load(path, map_location='cpu', weights_only=True)['optimizer_state_dict']
trainer = Trainer.load(path, pretrain=None, device=torch.device('cpu'))
def equal(a, b):
    if isinstance(a, torch.Tensor):
        return isinstance(b, torch.Tensor) and torch.equal(a, b)
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, type(a)) and len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b
assert saved and saved.keys() == trainer.optimizer.keys()
assert all(equal(saved[k], trainer.optimizer[k].state_dict()) for k in saved)
print('optimizer_state_restored=True', 'step=' + str(trainer.global_step))
"""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run([str(STANZA_PYTHON), "-B", "-c", code, str(checkpoint)],
                            cwd=ROOT, env=env, capture_output=True, text=True, check=True)
    assert "optimizer_state_restored=True" in result.stdout
    return result.stdout.strip()


@pytest.mark.skipif(
    os.environ.get("STANZA_RESUME_INTEGRATION") != "1",
    reason="GPU training sinovi alohida tasdiq bilan ishga tushiriladi.",
)
def test_real_interruption_resume_and_completed_skip(tmp_path):
    assert tmp_path.is_relative_to(ROOT)
    cv_manifest = ROOT / "results" / "_stanza_cv_search_v2" / "manifest.json"
    before = cv_manifest.read_bytes() if cv_manifest.exists() else None
    output = tmp_path / "isolated"
    fit_dir = output / "fits" / FIT_ID
    attempt1 = fit_dir / "attempt001"
    manifest_path = output / "manifest.json"
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    processes = []

    def launch(name, hold=False):
        log_path = tmp_path / f"{name}.log"
        stream = log_path.open("x", encoding="utf-8")
        command = [str(PYTHON), "-B", "-u", str(Path(__file__).resolve()),
                   "--worker", str(output)]
        if hold:
            command.append("--hold")
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=stream,
                                   stderr=subprocess.STDOUT)
        processes.append((process, stream, log_path))
        return process, log_path

    try:
        first, first_worker_log = launch("worker_first")
        train_log = attempt1 / "train.log"
        wait_for(lambda: "new model checkpoint saved." in file_text(train_log), first, 180)
        launcher_pid = process_id(file_text(train_log), r"RUNNER parser_launcher_pid=(\d+)")
        assert launcher_pid is not None
        parser_pid = parser_process_id(launcher_pid)
        stop_owned_process(parser_pid, str(attempt1))
        first.wait(timeout=90)
        assert first.returncode != 0, file_text(first_worker_log)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        first_entry = manifest["fits"][FIT_ID]
        assert first_entry["status"] == "failed"
        checkpoint = first_entry["checkpoint_info"]["checkpoint"]
        checkpoint_step = checkpoint["global_step"]
        assert checkpoint_step >= 10
        optimizer_evidence = optimizer_matches(attempt1 / "model_checkpoint.pt")

        second, second_worker_log = launch("worker_resume", hold=True)
        wait_for(lambda: "TEST_WORKER_COMPLETED" in file_text(second_worker_log), second, 240)
        resumed_log = file_text(fit_dir / "attempt002" / "train.log")
        assert f"Model was previously trained for {checkpoint_step} steps" in resumed_log
        resumed_steps = [int(value) for value in re.findall(r"Finished STEP (\d+)/", resumed_log)]
        assert resumed_steps and min(resumed_steps) > checkpoint_step
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entry = manifest["fits"][FIT_ID]
        assert [item["status"] for item in entry["history"]] == ["failed", "completed"]
        assert entry["resume_info"]["checkpoint_info"]["checkpoint"]["sha256"] == checkpoint["sha256"]
        assert (fit_dir / "attempt002" / "model.pt").is_file()
        assert (fit_dir / "attempt002" / "result.json").is_file()
        assert (fit_dir / "attempt002" / "heldout_prediction.conllu").is_file()
        runner_pid = process_id(file_text(second_worker_log), r"TEST_WORKER_PID=(\d+)")
        assert runner_pid is not None
        stop_owned_process(runner_pid, str(output))
        second.wait(timeout=60)

        manifest_before_restart = manifest_path.read_bytes()
        third, third_worker_log = launch("worker_completed")
        third.wait(timeout=90)
        assert third.returncode == 0, file_text(third_worker_log)
        assert "allaqachon tugagan" in file_text(third_worker_log)
        assert manifest_path.read_bytes() == manifest_before_restart
        assert not (fit_dir / "attempt003").exists()
        assert (cv_manifest.read_bytes() if cv_manifest.exists() else None) == before
        evidence = {
            "checkpoint_step": checkpoint_step,
            "checkpoint_sha256": checkpoint["sha256"],
            "resumed_steps": resumed_steps,
            "optimizer_check": optimizer_evidence,
            "attempt_statuses": [item["status"] for item in entry["history"]],
            "completed_restart_skipped": True,
            "cv_manifest_unchanged": True,
        }
        (tmp_path / "resume_evidence.json").write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(evidence), flush=True)
    finally:
        for process, stream, log_path in processes:
            if process.poll() is None:
                attempt = attempt1 if log_path.stem == "worker_first" else fit_dir / "attempt002"
                parser_launcher = process_id(file_text(attempt / "train.log"),
                                             r"RUNNER parser_launcher_pid=(\d+)")
                if parser_launcher is not None:
                    cleanup_owned_tree(parser_launcher, str(attempt))
                cleanup_owned_tree(process.pid, str(output))
                process.wait(timeout=60)
            stream.close()


if __name__ == "__main__" and sys.argv[1:2] == ["--worker"]:
    worker(Path(sys.argv[2]), "--hold" in sys.argv[3:])
