"""C33 2-bosqich: yakuniy modellar bilan test bashorati va baholash (bitta skript).

Standart rejim — quruq sinov: test fayllari o'rniga V4 fold validation fayllari
(UzUDT o'rnida fold1_valid, UT o'rnida fold2_valid) ishlatiladi va butun zanjir
(bashorat -> birlashtirish -> rasmiy baholash -> juftlangan testlar -> hisobot)
oxirigacha bajariladi. `--dry-run-source inner_dev` bilan UzUDT o'rnida
yakuniy ichki dev (final_dev.conllu, 48 gap; modellar unda o'qitilmagan) olinadi. Fold gaplari to'liq train ichida: quruq sinov raqamlari
talqin qilinmaydi, faqat zanjirni tekshiradi. Quruq sinovda test fayli yoki
Tier 1 test natijasiga har qanday murojaat TestAccessError beradi (ochish
audit hook bilan ham to'siladi).

Haqiqiy rejim faqat `--final-test --confirm C33-FINAL-TEST` bilan, foydalanuvchining
alohida yozma tasdig'idan keyin, bir marta ishga tushiriladi (C33).
"""

import argparse
import datetime
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from conllu import parse

import final_train_c33 as train_c33
import stanza_cv_runner as stanza_runner
import tier23_cv_significance as c31
import tier23_udpipe_cv_v2 as udpipe_cv
from evaluation import SentenceCounts, _read_sentences, paired_bootstrap_ci
from make_inner_splits import POLICY_SHA256, sha256
from normalize_apostrophes import normalize
from tier23_common import (
    evaluate_saved_predictions,
    merge_predictions,
    normalize_form,
    prepare_predict_input,
)
from tier23_cv import UDPIPE_PYTHON
from tier23_deprel_c32 import TIER1_COMMIT, TIER1_DIR, TIER1_FOLLOWUP, TIER1_RUN, git_blob
from v4_data import FLAGGED_SENTENCE_IDS

MODELS_MANIFEST = train_c33.TRACKED_MANIFEST
MODELS_MANIFEST_SHA256 = "1848d7e2c00f0e1075ef3f4ece22d88eba42dc34cb319fb667f9f5e6862dd6e5"
FINAL_OUTPUT = ROOT / "results" / "tier23" / "final_test"
FINAL_WORK = train_c33.OUTPUT / "final_test_work"
DRY_RUN_ROOT = train_c33.OUTPUT / "dry_run"
CONFIRM_TOKEN = "C33-FINAL-TEST"

TEST_FILES = frozenset({"uzudt_test.conllu", "ut_test.conllu"})
FINAL_SOURCES = {"uzudt": "uzudt_test.conllu", "ut": "ut_test.conllu"}
DRY_RUN_SOURCES = {"uzudt": "fold1_valid.conllu", "ut": "fold2_valid.conllu"}
DRY_RUN_CHOICES = ("folds", "inner_dev")
FINAL_SENTENCES = {"uzudt": 197, "ut": 500}
TIER1_FINAL_KEYS = {"uzudt_197": "uzudt_test_all", "uzudt_195": "uzudt_test_without_flagged",
                    "ut_500": "ut_test_all"}

# (dataset, kirish registri): har model har biriga bir marta bashorat qiladi.
RUNS = (("uzudt", "lower"), ("ut", "lower"), ("ut", "cased"))
# Ko'rinish -> (run, gaplar to'plami)
VIEWS = {
    "uzudt_197": (("uzudt", "lower"), "all"),
    "uzudt_195": (("uzudt", "lower"), "without_flagged"),
    "ut_500": (("ut", "lower"), "all"),
    "ut_500_cased": (("ut", "cased"), "all"),
}
HOLM_VIEWS = ("uzudt_197", "ut_500")
SENSITIVITY_VIEWS = ("uzudt_195",)
TIER1_VIEWS = ("uzudt_197", "uzudt_195", "ut_500")
MAIN_CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
UDPIPE_CONDITIONS = MAIN_CONDITIONS + ("predicted_morphology",)
PREDICTED_PAIRS = (("predicted_morphology", "form_only"), ("gold_upos_feats", "predicted_morphology"))
RESAMPLES = c31.RESAMPLES
SEED = c31.SEED


class TestAccessError(PermissionError):
    """Quruq sinov rejimida test fayliga yoki test natijasiga murojaat."""


# --- Test fayllari himoyasi -------------------------------------------------

def checked_split_file(split_dir, v4_manifest, name, final_test):
    """V4 split faylini nomi va SHA-256 bo'yicha tekshirib qaytaradi.

    Bayroqsiz (final_test=False) rejimda test fayli nomi so'ralsa, fayl
    ochilishidan oldin TestAccessError beriladi.
    """
    if name in TEST_FILES and not final_test:
        raise TestAccessError(f"Quruq sinov rejimida test fayliga murojaat taqiqlangan: {name}")
    entry = v4_manifest["files"].get(name)
    if entry is None:
        raise ValueError(f"{name} V4 manifestida yo'q.")
    path = Path(split_dir) / name
    if sha256(path) != entry["sha256"]:
        raise ValueError(f"V4 SHA-256 mos emas: {name}")
    return path


def inner_dev_file(inner_dir=None, manifest_sha256=None):
    """Yakuniy ichki dev (48 gap): final manifest SHA-256 va dev fayl SHA-256 tekshiriladi."""
    inner_dir = Path(inner_dir or train_c33.INNER_FINAL)
    manifest_path = inner_dir / "manifest.json"
    if sha256(manifest_path) != (manifest_sha256 or train_c33.INNER_FINAL_MANIFEST_SHA256):
        raise ValueError("Yakuniy ichki dev manifest SHA-256 mos emas.")
    dev = json.loads(manifest_path.read_text(encoding="utf-8"))["dev"]
    path = inner_dir / dev["filename"]
    if sha256(path) != dev["sha256"]:
        raise ValueError("final_dev SHA-256 manifestga mos emas.")
    return path


def source_file(split_dir, v4_manifest, dataset, final_test, dry_source="folds"):
    if final_test:
        return checked_split_file(split_dir, v4_manifest, FINAL_SOURCES[dataset], True)
    if dry_source not in DRY_RUN_CHOICES:
        raise ValueError(f"Noma'lum quruq sinov manbasi: {dry_source}")
    if dry_source == "inner_dev" and dataset == "uzudt":
        return inner_dev_file()
    return checked_split_file(split_dir, v4_manifest, DRY_RUN_SOURCES[dataset], False)


def open_guard(event, args):
    """sys.addaudithook uchun: quruq sinovda test fayllarini ochishni to'sadi."""
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        name = os.path.basename(os.fsdecode(args[0])).lower()
        if name in TEST_FILES:
            raise TestAccessError(f"Quruq sinov rejimida test fayli ochilmaydi: {name}")


def flagged_ids(sent_ids, final_test):
    """UzUDT-195 uchun chiqariladigan gaplar. Quruq sinovda birinchi ikki gap."""
    if final_test:
        if not FLAGGED_SENTENCE_IDS <= set(sent_ids):
            raise ValueError("Flagged UzUDT test gaplari topilmadi.")
        return set(FLAGGED_SENTENCE_IDS)
    return set(sent_ids[:2])


# --- Kirish, bashorat, birlashtirish ----------------------------------------

def cased_form(form):
    return normalize(form)[0]


def prepare_input(source, output, condition, register):
    if register == "lower":
        return prepare_predict_input(source, output, condition)
    if register != "cased":
        raise ValueError(f"Noma'lum registr: {register}")
    sentences = parse(Path(source).read_text(encoding="utf-8"))
    for sentence in sentences:
        for token in sentence:
            if not isinstance(token.get("id"), int):
                continue
            token["form"] = cased_form(token["form"])
            token["lemma"] = token["xpos"] = token["head"] = token["deprel"] = None
            if condition == "form_only":
                token["upos"] = token["feats"] = None
            elif condition == "gold_upos":
                token["feats"] = None
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("".join(sentence.serialize() for sentence in sentences))
    return output


def merge(gold, native, output, register):
    if register == "lower":
        return merge_predictions(gold, native, output)
    gold_sentences = parse(Path(gold).read_text(encoding="utf-8"))
    predicted = parse(Path(native).read_text(encoding="utf-8"))
    if len(gold_sentences) != len(predicted):
        raise ValueError("Bashorat gap soni gold bilan farq qiladi.")
    for gold_sentence, system_sentence in zip(gold_sentences, predicted):
        sent_id = gold_sentence.metadata.get("sent_id")
        if sent_id != system_sentence.metadata.get("sent_id"):
            raise ValueError(f"sent_id mos emas: {sent_id}")
        words = [t for t in gold_sentence if isinstance(t.get("id"), int)]
        system = [t for t in system_sentence if isinstance(t.get("id"), int)]
        if len(words) != len(system):
            raise ValueError(f"Token soni mos emas: {sent_id}")
        for original, token in zip(words, system):
            if original["id"] != token["id"] or cased_form(original["form"]) != token["form"]:
                raise ValueError(f"ID yoki FORM mos emas: {sent_id}")
            if not isinstance(token.get("head"), int) or not isinstance(token.get("deprel"), str):
                raise ValueError(f"HEAD/DEPREL yo'q: {sent_id}")
            original["head"], original["deprel"] = token["head"], token["deprel"]
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("".join(sentence.serialize() for sentence in gold_sentences))
    return output


def subset_file(source, output, keep_ids):
    sentences = [s for s in parse(Path(source).read_text(encoding="utf-8"))
                 if s.metadata.get("sent_id") in keep_ids]
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("".join(sentence.serialize() for sentence in sentences))
    return output


def predict_command(model, input_path, native):
    if model["tool"] == "stanza":
        return [
            str(stanza_runner.STANZA_PYTHON), "-u", "-m", "stanza.models.parser", "--mode", "predict",
            "--eval_file", str(input_path), "--output_file", str(native), "--no_gold_labels",
            "--save_dir", str(model["path"].parent), "--save_name", model["path"].name, "--lang", "uz",
            "--device", "cpu", "--no_pretrain", "--no_bert_model",
        ]
    return [str(UDPIPE_PYTHON), str(udpipe_cv.WORKER), "predict", "--model", str(model["path"]),
            "--input", str(input_path), "--condition", model["condition"], "--output", str(native)]


def run_predict(command, log_path):
    with Path(log_path).open("x", encoding="utf-8", newline="\n") as log:
        log.write("COMMAND " + json.dumps(command, ensure_ascii=False) + "\n")
        log.flush()
        completed = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=False,
                                   env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"))
    if completed.returncode:
        raise RuntimeError(f"Bashorat xatosi ({completed.returncode}); log: {log_path}")


# --- Modellar va Tier 1 -----------------------------------------------------

def load_models(manifest_path=MODELS_MANIFEST, expected_sha256=MODELS_MANIFEST_SHA256):
    if sha256(manifest_path) != expected_sha256:
        raise ValueError("Model manifesti SHA-256 mos emas.")
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    planned = {train_c33.fit_id(*job) for job in train_c33.jobs()}
    if (manifest["fit_count"] != len(planned) or set(manifest["fits"]) != planned
            or manifest["policy_sha256"] != POLICY_SHA256 or manifest["test_access"] is not False):
        raise ValueError("Model manifesti C33 rejasiga mos emas.")
    models = []
    for key, entry in sorted(manifest["fits"].items()):
        result = ROOT / entry["result"]
        if sha256(result) != entry["result_sha256"]:
            raise ValueError(f"result.json SHA-256 mos emas: {key}")
        if entry["tool"] == "stanza":
            path = result.parent / "model.pt"
            expected = entry["model_pt_sha256"]
            if sha256(result.parent / "model_checkpoint.pt") != entry["checkpoint_sha256"]:
                raise ValueError(f"Checkpoint SHA-256 mos emas: {key}")
        else:
            path, expected = result.parent / "model.bin", entry["model_bin_sha256"]
        if sha256(path) != expected:
            raise ValueError(f"Model SHA-256 mos emas: {key}")
        models.append({"fit_id": key, "tool": entry["tool"], "condition": entry["condition"],
                       "seed": entry["seed"], "path": path, "sha256": expected})
    return models


def load_tier1(final_test):
    """Tier 1 (d83f801) sentence_scores: haqiqiy rejimda final_tests, quruq sinovda CV fold."""
    hashes = json.loads(TIER1_FOLLOWUP.read_text(encoding="utf-8"))["input_report_hashes"]
    out, inputs = {}, {}
    for condition in MAIN_CONDITIONS:
        rel = (TIER1_DIR / f"tier1_stat_{condition}_{TIER1_RUN}.json").relative_to(ROOT).as_posix()
        raw = git_blob(TIER1_COMMIT, rel)
        digest = hashlib.sha256(raw).hexdigest()
        if digest != hashes[f"stat_{condition}"]["sha256"]:
            raise ValueError(f"Tier 1 hisoboti SHA-256 mos emas: {condition}")
        report = json.loads(raw.decode("utf-8"))
        if report["run_id"] != TIER1_RUN or report["policy_sha256"] is None:
            raise ValueError(f"Tier 1 run mos emas: {condition}")
        inputs[condition] = {"commit": TIER1_COMMIT, "path": rel, "sha256": digest}
        out[condition] = tier1_scores(report, final_test)
    return out, inputs


def tier1_scores(report, final_test):
    """Haqiqiy rejim: ko'rinish -> qatorlar. Quruq sinov: {"by_id": sent_id -> qator} (5 CV fold)."""
    if final_test:
        return {view: [SentenceCounts(**row) for row in
                       report["final_tests"][key]["evaluation"]["sentence_scores"]]
                for view, key in TIER1_FINAL_KEYS.items()}
    by_id = {}
    for run in report["cv_validation"]["fold_runs"]:
        for row in run["evaluation"]["sentence_scores"]:
            if row["sent_id"] in by_id:
                raise ValueError(f"Tier 1 CV da takror gap: {row['sent_id']}")
            by_id[row["sent_id"]] = SentenceCounts(**row)
    return {"by_id": by_id}


def tier1_views(tier1, orders, keep_195, final_test):
    out = {}
    for condition, data in tier1.items():
        if final_test:
            filtered = filter_rows(data["uzudt_197"], keep_195)
            if data["uzudt_195"] != filtered:
                raise ValueError(f"Tier 1 without_flagged 197 dan filtrlanganiga teng emas: {condition}")
            out[condition] = data
        else:
            out[condition] = {view: [data["by_id"][sent_id] for sent_id, _ in orders[view]]
                              for view in TIER1_VIEWS}
    return out


# --- Hisob ---------------------------------------------------------------

def ci_row(key, label, a, b, metric):
    ci = paired_bootstrap_ci(a, b, metric=metric, scope="all", n_resamples=RESAMPLES, seed=SEED)
    row = {"comparison": key, "label": label, "metric": metric.upper(),
           "difference": ci["system_a_minus_b"], "ci95_low": ci["ci_low"],
            "ci95_high": ci["ci_high"], "n_sentences": ci["n_sentences"]}
    if key != "rq2_interaction":
        row["a"], row["b"] = c31.rate(a, metric, "all"), c31.rate(b, metric, "all")
    return row


def filter_rows(rows, keep_ids):
    return [row for row in rows if row.sent_id in keep_ids]


def check_rows(rows, order, factor, name):
    if [(r.sent_id, r.tokens) for r in rows] != [(s, t * factor) for s, t in order]:
        raise ValueError(f"{name}: gap/sent_id tartibi gold tartibiga mos emas.")


def view_scores(evaluations, view, seeds):
    stanza = {c: c31.sum_seeds([evaluations[view][f"stanza-{c}-cfg03-seed{s}"]["rows"] for s in seeds])
              for c in MAIN_CONDITIONS}
    udpipe_raw = {c: evaluations[view][f"udpipe-{c}-cfg{train_c33.UDPIPE_CFG[c]:02d}"]["rows"]
                  for c in UDPIPE_CONDITIONS}
    return stanza, udpipe_raw


def statistics_for(evaluations, orders, tier1, seeds):
    factor = len(seeds)
    out = {"holm": {}, "sensitivity": {}, "predicted_morphology": {}, "ut_register": [],
           "tier1": {}, "without_punct": {}, "order_checks": {}}
    scores = {}
    for view in VIEWS:
        stanza, udpipe_raw = view_scores(evaluations, view, seeds)
        udpipe = {c: c31.scale(rows, factor) for c, rows in udpipe_raw.items()}
        for c in MAIN_CONDITIONS:
            check_rows(stanza[c], orders[view], factor, f"{view} Stanza {c}")
        for c in UDPIPE_CONDITIONS:
            check_rows(udpipe_raw[c], orders[view], 1, f"{view} UDPipe {c}")
        out["order_checks"][view] = {"sentences": len(orders[view]),
                                     "tokens": sum(t for _, t in orders[view]),
                                     "identical_sent_id_order": True}
        scores[view] = (stanza, udpipe, udpipe_raw)
    for view in HOLM_VIEWS:
        stanza, udpipe, _ = scores[view]
        rows, descriptive = c31.calculate(c31.pairs(stanza, udpipe))
        if len(rows) != 12:
            raise ValueError("Holm oilasi 12 p bo'lishi kerak.")
        out["holm"][view], out["without_punct"][view] = rows, descriptive
    for view in SENSITIVITY_VIEWS:
        stanza, udpipe, _ = scores[view]
        pair_sets = c31.pairs(stanza, udpipe)
        out["sensitivity"][view] = [ci_row(key, label, *pair_sets[key], metric)
                                    for key, label in c31.COMPARISONS for metric in c31.METRICS]
    for view in ("uzudt_197", "uzudt_195", "ut_500"):
        _, _, udpipe_raw = scores[view]
        out["predicted_morphology"][view] = [
            ci_row(f"udpipe_{a}_vs_{b}", f"UDPipe: {a} - {b}", udpipe_raw[a], udpipe_raw[b], metric)
            for a, b in PREDICTED_PAIRS for metric in c31.METRICS]
    lower, cased = scores["ut_500"], scores["ut_500_cased"]
    for c in MAIN_CONDITIONS:
        for metric in c31.METRICS:
            out["ut_register"].append(ci_row(f"stanza_{c}", f"Stanza {c}: lower - cased",
                                             lower[0][c], cased[0][c], metric))
    for c in UDPIPE_CONDITIONS:
        for metric in c31.METRICS:
            out["ut_register"].append(ci_row(f"udpipe_{c}", f"UDPipe {c}: lower - cased",
                                             lower[2][c], cased[2][c], metric))
    for view in TIER1_VIEWS:
        stanza, _, udpipe_raw = scores[view]
        rows = []
        for c in MAIN_CONDITIONS:
            t1 = tier1[c][view]
            check_rows(t1, orders[view], 1, f"{view} Tier 1 {c}")
            for metric in c31.METRICS:
                rows.append(ci_row(f"stanza_{c}_vs_tier1", f"{c}: Stanza - Tier 1",
                                   stanza[c], c31.scale(t1, factor), metric))
                rows.append(ci_row(f"udpipe_{c}_vs_tier1", f"{c}: UDPipe - Tier 1",
                                   udpipe_raw[c], t1, metric))
        out["tier1"][view] = rows
    return out


def model_summary(evaluations, seeds):
    out = {}
    for view, by_fit in evaluations.items():
        rows = []
        for c in MAIN_CONDITIONS:
            per_seed = {s: by_fit[f"stanza-{c}-cfg03-seed{s}"]["metrics"] for s in seeds}
            row = {"tool": "stanza", "condition": c, "per_seed": per_seed}
            for metric in ("las", "uas", "las_without_punct", "uas_without_punct"):
                values = [m[metric] for m in per_seed.values()]
                row[f"{metric}_mean"] = statistics.mean(values)
                row[f"{metric}_sd"] = statistics.stdev(values)
            row["invalid_tree_count"] = sum(m["invalid_tree_count"] for m in per_seed.values())
            row["root_label_mismatch_tokens"] = sum(m["root_label_mismatch_tokens"] for m in per_seed.values())
            rows.append(row)
        for c in UDPIPE_CONDITIONS:
            m = by_fit[f"udpipe-{c}-cfg{train_c33.UDPIPE_CFG[c]:02d}"]["metrics"]
            rows.append({"tool": "udpipe", "condition": c, **m})
        out[view] = rows
    return out


def metrics_of(report):
    primary, secondary = report["primary_official_punct_included"], report["secondary_without_punct"]
    return {"las": primary["LAS"]["f1"], "uas": primary["UAS"]["f1"],
            "las_without_punct": secondary["LAS"]["score"], "uas_without_punct": secondary["UAS"]["score"],
            "sentences": report["corpus"]["sentences"], "tokens": report["corpus"]["tokens"],
            "invalid_tree_count": report["invalid_tree_count"],
            "root_label_mismatch_tokens": report["root_label_mismatch_tokens"]}


# --- Hisobot ---------------------------------------------------------------

def markdown(report):
    pct = lambda v: f"{100 * v:.2f}"
    pp = lambda v: f"{100 * v:+.2f}"
    dry = report["mode"] == "dry_run"
    title = "C33 quruq sinov (test o'rnida fold validation)" if dry else "C33 yakuniy test natijalari"
    lines = [f"# {title}", ""]
    if dry:
        lines += [f"**Quruq sinov ({report['dry_run_source']}): {report['interpretation']}.",
                  "Test fayllari ochilmadi.**", ""]
    lines += [f"- Rejim: `{report['mode']}`; manbalar: " +
              ", ".join(f"{k} → `{v['name']}` ({v['sentences']} gap)" for k, v in report["sources"].items()),
              f"- Model manifesti SHA-256: `{report['inputs']['models_manifest_sha256']}`",
              "- Asosiy metrika: rasmiy CoNLL 2018 LAS (PUNCT bilan). Stanza: seed 42–46 o'rtachasi ± SD;",
              "  juftlangan testlarda har gap uchun 5 seed yig'indisi, UDPipe ×5 (C31 dagidek).",
              "- 95% CI: paired bootstrap; p: paired randomization; 10 000 takror, seed 42.", ""]
    for view, rows in report["model_summary"].items():
        lines += [f"## {view}: model natijalari", "",
                  "| Parser | Sharoit | LAS | UAS | LAS PUNCTsiz | UAS PUNCTsiz | invalid | root mismatch |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
        for r in rows:
            if r["tool"] == "stanza":
                cells = [f"{pct(r[f'{m}_mean'])} ± {pct(r[f'{m}_sd'])}"
                         for m in ("las", "uas", "las_without_punct", "uas_without_punct")]
            else:
                cells = [pct(r[m]) for m in ("las", "uas", "las_without_punct", "uas_without_punct")]
            lines.append(f"| {r['tool']} | {r['condition']} | " + " | ".join(cells) +
                         f" | {r['invalid_tree_count']} | {r['root_label_mismatch_tokens']} |")
        lines.append("")
    stats = report["statistics"]
    for view, rows in stats["holm"].items():
        lines += [f"## {view}: juftlangan testlar (Holm, 12 p)", "",
                  "| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI | p | Holm p |",
                  "|---|---|---:|---:|---:|---|---:|---:|"]
        for r in rows:
            a = pct(r["a"]) if "a" in r else "-"
            b = pct(r["b"]) if "b" in r else "-"
            lines.append(f"| {r['label']} | {r['metric']} | {a} | {b} | {pp(r['difference'])} | "
                         f"[{pp(r['ci95_low'])}, {pp(r['ci95_high'])}] | {r['p_value']:.6g} | {r['p_holm']:.6g} |")
        lines.append("")
    def ci_table(heading, rows):
        out = [heading, "", "| Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI |", "|---|---|---:|---:|---:|---|"]
        out += [f"| {r['label']} | {r['metric']} | {pct(r['a']) if 'a' in r else '-'} | "
                f"{pct(r['b']) if 'b' in r else '-'} | {pp(r['difference'])} | "
                f"[{pp(r['ci95_low'])}, {pp(r['ci95_high'])}] |" for r in rows]
        return out + [""]
    for view, rows in stats["sensitivity"].items():
        lines += ci_table(f"## {view}: sensitivity (tavsifiy, Holm'dan tashqarida)", rows)
    for view, rows in stats["predicted_morphology"].items():
        lines += ci_table(f"## {view}: UDPipe predicted_morphology (tavsifiy)", rows)
    lines += ci_table("## UT registr: lower − cased (tavsifiy)", stats["ut_register"])
    for view, rows in stats["tier1"].items():
        lines += ci_table(f"## {view}: Tier 1 bilan tavsifiy farq (p yo'q)", rows)
    return "\n".join(lines) + "\n"


# --- Asosiy zanjir -----------------------------------------------------------

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--final-test", action="store_true",
                        help="Haqiqiy test rejimi (faqat yozma tasdiqdan keyin).")
    parser.add_argument("--confirm", default=None, help=f"Haqiqiy rejimda aynan {CONFIRM_TOKEN}.")
    parser.add_argument("--dry-run-source", choices=DRY_RUN_CHOICES, default=None,
                        help="Quruq sinovda UzUDT o'rnida: folds (fold1_valid) yoki inner_dev (final_dev, 48 gap).")
    args = parser.parse_args(argv)
    if args.final_test and args.confirm != CONFIRM_TOKEN:
        parser.error(f"--final-test uchun --confirm {CONFIRM_TOKEN} kerak.")
    if not args.final_test and args.confirm is not None:
        parser.error("--confirm faqat --final-test bilan ishlatiladi.")
    if args.final_test and args.dry_run_source is not None:
        parser.error("--dry-run-source faqat quruq sinovda ishlatiladi.")
    if not args.final_test and args.dry_run_source is None:
        args.dry_run_source = "folds"
    return args


def output_dirs(final_test, dry_source=None):
    if final_test:
        if FINAL_OUTPUT.exists() or FINAL_WORK.exists():
            raise FileExistsError("Yakuniy test natijasi yoki ish papkasi mavjud: qayta ishga "
                                  "tushirish yangi yozma tasdiq va qo'lda tekshiruv talab qiladi.")
        FINAL_WORK.mkdir(parents=True)
        FINAL_OUTPUT.mkdir(parents=True)
        return FINAL_WORK, FINAL_OUTPUT
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = DRY_RUN_ROOT / (stamp if dry_source == "folds" else f"{stamp}-{dry_source}")
    (base / "work").mkdir(parents=True)
    return base / "work", base / "report"


def log(message):
    print(f"{datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%S')} {message}", flush=True)


def main(argv=None):
    args = parse_args(argv)
    final_test = args.final_test
    mode = "final_test" if final_test else "dry_run"
    if not final_test:
        sys.addaudithook(open_guard)
    policy, loader, _ = stanza_runner.check_inputs()
    train_c33.check_inputs()
    v4 = loader.manifest
    models = load_models()
    tier1, tier1_inputs = load_tier1(final_test)
    seeds = list(train_c33.STANZA_SEEDS)
    work, report_dir = output_dirs(final_test, args.dry_run_source)
    started = time.monotonic()
    log(f"C33_{mode.upper()}_START pid={os.getpid()} models={len(models)}")

    sources, gold_orders = {}, {}
    for dataset in ("uzudt", "ut"):
        path = source_file(loader.split_dir, v4, dataset, final_test, args.dry_run_source)
        sentences = _read_sentences(path)
        if final_test and len(sentences) != FINAL_SENTENCES[dataset]:
            raise ValueError(f"{dataset}: gap soni kutilganidan farq qiladi.")
        sources[dataset] = {"name": path.name, "sha256": sha256(path), "sentences": len(sentences),
                            "tokens": sum(len(s.tokens) for s in sentences), "path": path}
        gold_orders[dataset] = [(s.sent_id, len(s.tokens)) for s in sentences]
    excluded = flagged_ids([s for s, _ in gold_orders["uzudt"]], final_test)
    keep = {"all": None, "without_flagged": {s for s, _ in gold_orders["uzudt"]} - excluded}
    orders = {view: [row for row in gold_orders[run[0]] if keep[subset] is None or row[0] in keep[subset]]
              for view, (run, subset) in VIEWS.items()}
    if final_test and len(orders["uzudt_195"]) != 195:
        raise ValueError("UzUDT-195 ko'rinishi 195 gap emas.")
    tier1 = tier1_views(tier1, orders, keep["without_flagged"], final_test)

    # 1) Barcha bashoratlar (natijalar hali hisoblanmaydi).
    predictions = {}
    for dataset, register in RUNS:
        run = f"{dataset}_{register}"
        gold = sources[dataset]["path"]
        for model in models:
            key = (run, model["fit_id"])
            folder = work / run / model["fit_id"]
            folder.mkdir(parents=True)
            input_path = prepare_input(gold, folder / "input.conllu", model["condition"], register)
            native = folder / "native.conllu"
            run_predict(predict_command(model, input_path, native), folder / "predict.log")
            merged = merge(gold, native, report_dir / "predictions" / run / f"{model['fit_id']}.conllu",
                           register)
            predictions[key] = {"input_sha256": sha256(input_path), "native_sha256": sha256(native),
                                "prediction": merged, "prediction_sha256": sha256(merged)}
            log(f"PREDICT_DONE {run} {model['fit_id']}")

    # 2) Baholash.
    evaluations = {view: {} for view in VIEWS}
    for view, ((dataset, register), subset) in VIEWS.items():
        run = f"{dataset}_{register}"
        gold = sources[dataset]["path"]
        for model in models:
            prediction = predictions[(run, model["fit_id"])]["prediction"]
            gold_path, system_path = gold, prediction
            if keep[subset] is not None:
                folder = work / "subsets" / view
                gold_path = folder / "gold.conllu"
                if not gold_path.exists():
                    subset_file(gold, gold_path, keep[subset])
                system_path = subset_file(prediction, folder / f"{model['fit_id']}.conllu", keep[subset])
            evaluation = evaluate_saved_predictions(gold_path, system_path,
                                                    run_id=f"c33-{mode}-{view}-{model['fit_id']}")
            path = report_dir / "evaluations" / view / f"{model['fit_id']}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(evaluation, stream, ensure_ascii=False, indent=2, allow_nan=False)
                stream.write("\n")
            evaluations[view][model["fit_id"]] = {
                "rows": [SentenceCounts(**row) for row in evaluation["sentence_scores"]],
                "metrics": metrics_of(evaluation), "evaluation_path": path,
                "evaluation_sha256": sha256(path)}
        log(f"EVAL_DONE {view}")

    # 3) Statistika va hisobot.
    stats = statistics_for(evaluations, orders, tier1, seeds)
    report = {
        "run_id": f"tier23-c33-{mode}", "decision": "C33", "mode": mode,
        "dry_run_source": args.dry_run_source,
        "test_access": final_test, "policy_sha256": POLICY_SHA256,
        "interpretation": ("final test" if final_test else
                           "UzUDT o'rnida final_dev (48 gap, o'qitilmagan, faqat early stopping); "
                           "UT o'rnida fold2_valid (train ichida)" if args.dry_run_source == "inner_dev" else
                           "fold validation gaplari to'liq train ichida; raqamlar talqin qilinmaydi"),
        "sources": {k: {x: v[x] for x in ("name", "sha256", "sentences", "tokens")} for k, v in sources.items()},
        "excluded_for_sensitivity": sorted(excluded),
        "inputs": {"models_manifest_sha256": MODELS_MANIFEST_SHA256,
                   "v4_manifest_sha256": policy["data"]["manifest_sha256"], "tier1": tier1_inputs,
                   "tier1_source": "final_tests" if final_test else "cv_validation fold_runs by sent_id"},
        "method": {"resamples": RESAMPLES, "seed": SEED, "holm_views": list(HOLM_VIEWS),
                   "holm_family": "per dataset: 6 comparisons x LAS/UAS = 12 p",
                   "stanza": "cfg03 seeds 42-46; mean ± SD (ddof=1); paired tests sum over seeds",
                   "udpipe": "form_only cfg07, gold_upos cfg07, gold_upos_feats cfg08, "
                             "predicted_morphology cfg11; single model x5 in paired tests",
                   "descriptive_only": ["uzudt_195", "without_punct", "ut_register",
                                        "predicted_morphology", "tier1"]},
        "models": [{"fit_id": m["fit_id"], "sha256": m["sha256"]} for m in models],
        "predictions": {f"{run}/{fit}": {k: (str(Path(v).relative_to(ROOT)) if k == "prediction" else v)
                                        for k, v in p.items()} for (run, fit), p in predictions.items()},
        "evaluations": {view: {fit: {"path": str(e["evaluation_path"].relative_to(ROOT)),
                                     "sha256": e["evaluation_sha256"]} for fit, e in by_fit.items()}
                        for view, by_fit in evaluations.items()},
        "model_summary": model_summary(evaluations, seeds),
        "statistics": stats,
        "wall_seconds": time.monotonic() - started,
    }
    with (report_dir / "final_test.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with (report_dir / "final_test.md").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    log(f"C33_{mode.upper()}_DONE predictions={len(predictions)} report={report_dir.relative_to(ROOT)}")
    return report_dir


if __name__ == "__main__":
    with udpipe_cv.prevent_sleep(True):
        main()
