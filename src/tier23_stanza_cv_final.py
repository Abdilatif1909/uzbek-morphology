"""Stanza cv_v2: tanlangan cfg ning 5 seedlik yakuniy CV xulosasi (C30).

Tanlov qayta ko'rib chiqilmaydi: cfg ``results/tier23/stanza/cv_v2/summary.json``
dan olinadi. Seed 42/43 fitlari qidiruv runidan (``_stanza_cv_search_v2``),
44-46 fitlari ``_stanza_cv_selected_seeds`` dan olinadi. Har seed ichida to'g'ri
tokenlar besh fold bo'yicha pool qilinadi; seedlar bo'yicha o'rtacha va
namunaviy SD (ddof=1) beriladi. Test to'plamlari ochilmaydi; faqat V4 fold
validation bashoratlari o'qiladi.

Qo'shimcha tekshiruvlar:
- root DEPREL nomuvofiqligi va strukturaviy xatolar har bir ishlatilgan fitning
  saqlangan bashoratidan ``inspect_predictions`` bilan qayta hisoblanadi
  (result.json dagi qiymatga tayanilmaydi);
- 44-46 fitlarida xulosa faqat oxirgi urinish papkasidan olinadi; oldingi
  urinishlar ``interrupted`` bo'lsa, oxirgisi checkpointsiz (noldan) boshlangan
  bo'lishi shart;
- ikki run manifestidagi policy/inner/patch/model/trainer SHA-256 teng.
"""

import csv
import io
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import apply_stanza_1753 as patch
import tier23_stanza_cv_summary as search
from evaluation import OFFICIAL_EVALUATOR_SHA256
from make_inner_splits import POLICY_PATH, POLICY_SHA256, sha256
from tier23_common import inspect_predictions
from tier23_cv import _pooled_metrics, _summary_metrics
from tier23_udpipe_cv_v2 import _atomic_text

SELECTED_DIR = ROOT / "results" / "_stanza_cv_selected_seeds"
SELECTION_SUMMARY = search.OUTPUT / "summary.json"
OUTPUT = ROOT / "results" / "tier23" / "stanza" / "cv_v2_final5"
CONDITIONS = search.CONDITIONS
FOLDS = search.FOLDS
SHARED_IDENTITY = ("policy_sha256", "inner_manifest_sha256", "patch_sha256",
                   "model_sha256", "trainer_sha256")
SELECTED_IDENTITY = {
    **{key: search.IDENTITY[key] for key in SHARED_IDENTITY},
    "run_id": "tier23-stanza-selected-seeds-v2",
    "selection_use": False,
}
CHECKPOINT_RESUME_MARKER = "Continuing from checkpoint"
FIRST_STEP = re.compile(r"Finished STEP (\d+)/")


def train_log_start(log_path):
    """Checkpointdan davom ettirish belgisi va birinchi qayd etilgan STEP."""
    text = log_path.read_text(encoding="utf-8", errors="replace")
    match = FIRST_STEP.search(text)
    return CHECKPOINT_RESUME_MARKER in text, int(match.group(1)) if match else None


def verify_selected(manifest, budget, policy, v4_manifest, selection, search_manifest):
    if any(manifest.get(key) != value for key, value in SELECTED_IDENTITY.items()):
        raise ValueError("Qo'shimcha seedlar manifesti identifikatori mos emas.")
    for key in SHARED_IDENTITY:
        if manifest[key] != search_manifest[key]:
            raise ValueError(f"Seed 42/43 va 44-46 runlari orasida {key} farq qiladi.")
    if (budget["policy_sha256"] != POLICY_SHA256
            or budget["selection_summary_sha256"] != sha256(SELECTION_SUMMARY)
            or budget["source_cv_manifest_sha256"] != sha256(search.CV_DIR / "manifest.json")):
        raise ValueError("budget.json joriy tanlov xulosasi yoki qidiruv manifestiga mos emas.")
    selected_cfg = {row["condition"]: int(row["configuration_id"].removeprefix("cfg"))
                    for row in selection["selected_configurations"]}
    if budget["selected_configurations"] != selected_cfg:
        raise ValueError("budget.json dagi cfg tanlov xulosasiga mos emas.")
    branch = policy["search_budget"][selection["budget_branch"]]
    seeds = [seed for seed in branch["selected_configuration_seeds"]
             if seed not in branch["search_seeds"]]
    if budget["seeds"] != seeds:
        raise ValueError("budget.json seedlari siyosatga mos emas.")
    grid = search.configurations(policy)
    expected = {f"fold{fold}-{condition}-cfg{selected_cfg[condition]:02d}-seed{seed}"
                for seed in seeds for condition in CONDITIONS for fold in FOLDS}
    if set(manifest["fits"]) != expected or len(expected) != budget["planned_fit_count"]:
        raise ValueError("Qo'shimcha seedlar fitlar to'plami rejaga mos emas.")
    results, retried = {}, {}
    for fit_id, entry in sorted(manifest["fits"].items()):
        if entry["status"] != "completed":
            raise ValueError(f"Tugallanmagan fit: {fit_id}")
        path = ROOT / entry["result"]
        final_dir = SELECTED_DIR / "fits" / fit_id / f"attempt{entry['attempts']:03d}"
        if path.parent.resolve() != final_dir.resolve():
            raise ValueError(f"Natija oxirgi urinish papkasidan emas: {fit_id}")
        history = entry["history"]
        if (len(history) != entry["attempts"] or history[-1]["status"] != "completed"
                or history[-1]["result"] != entry["result"]
                or any(item["status"] != "interrupted" for item in history[:-1])):
            raise ValueError(f"Urinishlar tarixi kutilganidek emas: {fit_id}")
        if sha256(path) != entry["result_sha256"]:
            raise ValueError(f"Result SHA-256 mos emas: {fit_id}")
        result = json.loads(path.read_text(encoding="utf-8"))
        prediction = path.parent / "heldout_prediction.conllu"
        if sha256(prediction) != result["prediction_sha256"]:
            raise ValueError(f"Bashorat SHA-256 mos emas: {fit_id}")
        resumed, first_step = train_log_start(path.parent / "train.log")
        if entry["resume_info"] is not None or result["resumed_from"] is not None or resumed:
            raise ValueError(f"Fit checkpointdan davom ettirilgan: {fit_id}")
        evaluation = result["evaluation"]
        gold = v4_manifest["files"][f"fold{result['fold']}_valid.conllu"]["sha256"]
        config = {key: value for key, value in result["configuration"].items() if key != "index"}
        if (result["fit_id"] != fit_id or result["selection_use"] is not False
                or result["configuration"]["index"] != selected_cfg[result["condition"]]
                or config != grid[result["configuration"]["index"] - 1]
                or result["outer_validation_sha256"] != gold
                or evaluation["files"]["gold"]["sha256"] != gold
                or evaluation["files"]["system"]["sha256"] != result["prediction_sha256"]
                or evaluation["official_evaluator"]["sha256"] != OFFICIAL_EVALUATOR_SHA256
                or evaluation["invalid_tree_count"] != 0
                or result["model"].get("ufeats_embedding_fixed") is not True
                or (result["train_sha256"], result["dev_sha256"])
                != (entry["input_sha256"]["train"], entry["input_sha256"]["dev"])):
            raise ValueError(f"Fit provenance mos emas: {fit_id}")
        if entry["attempts"] > 1:
            retried[fit_id] = {
                "attempts": entry["attempts"],
                "interrupted_attempts": [item["attempt"] for item in history[:-1]],
                "final_attempt_dir": str(final_dir.relative_to(ROOT)),
                "manifest_resume_info": entry["resume_info"],
                "result_resumed_from": result["resumed_from"],
                "continuing_from_checkpoint_in_train_log": resumed,
                "first_logged_step": first_step,
                "final_global_step": result["model"]["global_step"],
                "prediction_sha256": result["prediction_sha256"],
            }
        results[fit_id] = result
    return results, seeds, selected_cfg, retried


def root_check(results, v4_split_dir, v4_manifest):
    """Har fit bashoratini oltin fold validation bilan qayta tekshiradi."""
    rows = {}
    for fit_id, result in results.items():
        name = f"fold{result['fold']}_valid.conllu"
        gold = v4_split_dir / name
        if sha256(gold) != v4_manifest["files"][name]["sha256"]:
            raise ValueError(f"Fold validation SHA-256 mos emas: {name}")
        prediction = ROOT / result["_result_dir"] / "heldout_prediction.conllu"
        invalid, mismatches = inspect_predictions(gold, prediction)
        if invalid:
            raise ValueError(f"Qat'iy validator xatosi: {fit_id}: {invalid[:3]}")
        stored = result.get("root_label_mismatch_tokens")
        if stored is not None and stored != mismatches:
            raise ValueError(f"Saqlangan root nomuvofiqlik qayta hisobga mos emas: {fit_id}")
        rows[fit_id] = {"recomputed": mismatches, "stored": stored}
    return rows


def seed_stats(values):
    return {"mean": statistics.mean(values), "sd": statistics.stdev(values),
            "min": min(values), "max": max(values), "n": len(values)}


def summarize(results, seeds, selected_cfg, roots):
    rows = []
    for condition in CONDITIONS:
        cfg = f"cfg{selected_cfg[condition]:02d}"
        per_seed, fold_las = {}, []
        for seed in seeds:
            fold_rows = []
            for fold in FOLDS:
                metrics = _summary_metrics(results[f"fold{fold}-{condition}-{cfg}-seed{seed}"]["evaluation"])
                fold_rows.append(metrics)
                fold_las.append(metrics["las_correct"] / metrics["tokens"])
            per_seed[str(seed)] = _pooled_metrics(fold_rows)
        if len({item["tokens"] for item in per_seed.values()}) != 1:
            raise ValueError("Seedlar orasida token soni farq qiladi.")
        across = {
            scope: {metric: seed_stats([item[scope][metric] for item in per_seed.values()])
                    for metric in ("uas", "las")}
            for scope in ("official_punctuation_included", "without_punct")}
        ids = [f"fold{fold}-{condition}-{cfg}-seed{seed}" for seed in seeds for fold in FOLDS]
        rows.append({
            "condition": condition, "configuration_id": cfg,
            "configuration": {key: value for key, value in
                              results[ids[0]]["configuration"].items() if key != "index"},
            "tokens_per_seed": per_seed[str(seeds[0])]["tokens"],
            "per_seed_pooled": per_seed,
            "across_seeds": across,
            "fold_seed_las": seed_stats(fold_las),
            "root_label_mismatch_tokens_recomputed": sum(roots[i]["recomputed"] for i in ids),
            "root_label_mismatch_tokens_by_seed": {
                str(seed): sum(roots[f"fold{fold}-{condition}-{cfg}-seed{seed}"]["recomputed"]
                               for fold in FOLDS) for seed in seeds},
        })
    return rows


def write_reports(summary, results, roots):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    _atomic_text(OUTPUT / "summary.json",
                 json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    buffer = io.StringIO(newline="")
    fields = ["fit_id", "run", "condition", "fold", "seed", "configuration_id", "attempt_dir",
              "tokens", "uas_correct", "las_correct", "nonpunct_tokens", "nonpunct_uas_correct",
              "nonpunct_las_correct", "invalid_tree_count", "root_label_mismatch_recomputed",
              "root_label_mismatch_stored"]
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for fit_id in sorted(results, key=lambda i: (results[i]["condition"], results[i]["seed"],
                                                 results[i]["fold"])):
        result = results[fit_id]
        metrics = _summary_metrics(result["evaluation"])
        writer.writerow({
            "fit_id": fit_id, "run": result["_run"], "condition": result["condition"],
            "fold": result["fold"], "seed": result["seed"],
            "configuration_id": f"cfg{result['configuration']['index']:02d}",
            "attempt_dir": result["_result_dir"],
            **{key: metrics[key] for key in fields if key in metrics},
            "root_label_mismatch_recomputed": roots[fit_id]["recomputed"],
            "root_label_mismatch_stored": roots[fit_id]["stored"],
        })
    _atomic_text(OUTPUT / "fit_metrics.csv", buffer.getvalue())

    pct = lambda value: f"{100 * value:.2f}"
    def ms(item):
        return f"{pct(item['mean'])} +/- {pct(item['sd'])}"
    seeds = summary["seeds"]
    check = summary["verification"]
    lines = [
        "# Stanza cv_v2: tanlangan cfg ning 5 seedlik yakuniy CV bahosi", "",
        f"- Seedlar: {', '.join(map(str, seeds))} (siyosat `selected_configuration_seeds`, C30).",
        "- cfg tanlovi qayta ko'rib chiqilmadi: [tanlov xulosasi](../cv_v2/summary.md).",
        "- Har seedda to'g'ri tokenlar besh fold bo'yicha pool qilinadi; jadvalda seed bo'yicha",
        "  pooled qiymatlarning o'rtachasi +/- namunaviy SD (ddof=1, n=5 seed).",
        "- Fitlar: seed 42/43 `results/_stanza_cv_search_v2`, 44-46 `results/_stanza_cv_selected_seeds`;"
        f" jami {check['fits_used']} fit.",
        "- Yakuniy UzUDT va UT test fayllari ochilmadi.", "",
        "| Sharoit | cfg (hidden_dim, dropout, max_steps) | LAS mean +/- SD | UAS mean +/- SD | PUNCTsiz LAS mean +/- SD | PUNCTsiz UAS mean +/- SD | "
        + " | ".join(f"Seed {seed} LAS" for seed in seeds) + " | Fold x seed LAS mean +/- SD (n=25) | root yorliq nomuvofiq (qayta hisob) |",
        "|---|---|---|---|---|---|" + "---:|" * len(seeds) + "---|---:|",
    ]
    for row in summary["results"]:
        config = row["configuration"]
        main, nopunct = row["across_seeds"]["official_punctuation_included"], row["across_seeds"]["without_punct"]
        lines.append(
            f"| {row['condition']} | {row['configuration_id']} ({config['hidden_dim']}, {config['dropout']}, {config['max_steps_before_stop']}) | "
            f"{ms(main['las'])} | {ms(main['uas'])} | {ms(nopunct['las'])} | {ms(nopunct['uas'])} | "
            + " | ".join(pct(row["per_seed_pooled"][str(seed)]["official_punctuation_included"]["las"])
                         for seed in seeds)
            + f" | {ms(row['fold_seed_las'])} | {row['root_label_mismatch_tokens_recomputed']} |")
    lines += ["", "## Tekshiruvlar", "",
              f"- Qidiruv runi: {check['search_fits_verified']} fit (result/bashorat SHA-256, provenance) tekshirildi;"
              f" qo'shimcha seedlar: {check['selected_fits_verified']}/{check['selected_fits_planned']} fit tugagan, failed 0.",
              "- Ikki run manifestidagi SHA-256 bir xil:", ""]
    lines += [f"  - `{key}`: `{value}`" for key, value in check["shared_identity"].items()]
    lines += ["",
              f"- O'rnatilgan Stanza backport fayllari SHA-256 kutilganiga mos: {check['installed_backport_sha256_match']}.",
              f"- Har fold/sharoitda ichki train/dev SHA-256 5 seedda bir xil: {check['inner_inputs_identical_across_seeds']}.",
              f"- root DEPREL nomuvofiqligi va qat'iy validator {check['fits_used']} fit bashoratida qayta bajarildi;"
              f" qat'iy xato 0. Saqlangan qiymat {check['root_stored_missing']} fitda yo'q edi (C29 dan oldingi fitlar),"
              f" qolganlarida qayta hisob bilan teng.",
              f"- 44-46 fitlarida `Continuing from checkpoint` belgisi: 0; seed 42/43 cfg tanlangan fitlarida:"
              f" {check['search_selected_fits_resumed_from_checkpoint']}.", "",
              "## Qayta boshlangan fitlar (44-46)", ""]
    for fit_id, item in check["retried_fits"].items():
        lines.append(
            f"- `{fit_id}`: {item['attempts']} urinish; {item['interrupted_attempts']} interrupted; xulosa faqat"
            f" `{item['final_attempt_dir']}` dan. resume_info={item['manifest_resume_info']}, resumed_from="
            f"{item['result_resumed_from']}, train.log da checkpoint davom belgisi yo'q, birinchi qayd STEP"
            f" {item['first_logged_step']}, oxirgi global_step {item['final_global_step']}.")
    lines.append("")
    _atomic_text(OUTPUT / "summary.md", "\n".join(lines))


def main(write=True):
    """Tekshiradi va xulosani yozadi; write=False bo'lsa faqat tekshirilgan natijalarni qaytaradi."""
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Muzlatilgan siyosat SHA-256 mos emas.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    v4_path = ROOT / policy["data"]["manifest"]
    if sha256(v4_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("V4 manifest SHA-256 mos emas.")
    v4_manifest = json.loads(v4_path.read_text(encoding="utf-8"))
    v4_split_dir = v4_path.parent
    selection = json.loads(SELECTION_SUMMARY.read_text(encoding="utf-8"))
    if selection["policy_sha256"] != POLICY_SHA256 or selection["run_id"] != search.IDENTITY["run_id"]:
        raise ValueError("Tanlov xulosasi mos emas.")

    search_manifest_path = search.CV_DIR / "manifest.json"
    search_manifest = json.loads(search_manifest_path.read_text(encoding="utf-8"))
    if selection["inputs"]["cv_manifest_sha256"] != sha256(search_manifest_path):
        raise ValueError("Tanlov xulosasi joriy qidiruv manifestiga mos emas.")
    search_results, _ = search.verify(search_manifest, policy, v4_manifest)

    selected_manifest_path = SELECTED_DIR / "manifest.json"
    selected_manifest = json.loads(selected_manifest_path.read_text(encoding="utf-8"))
    budget = json.loads((SELECTED_DIR / "budget.json").read_text(encoding="utf-8"))
    current = {key: patch.sha256(ROOT / path) for key, path in patch.FILES.items()}
    if current != patch.EXPECTED:
        raise ValueError("O'rnatilgan Stanza backport fayllari SHA-256 mos emas.")
    selected_results, extra_seeds, selected_cfg, retried = verify_selected(
        selected_manifest, budget, policy, v4_manifest, selection, search_manifest)

    results, search_resumed = {}, 0
    for seed in search.SEEDS:
        for condition in CONDITIONS:
            for fold in FOLDS:
                fit_id = f"fold{fold}-{condition}-cfg{selected_cfg[condition]:02d}-seed{seed}"
                result = dict(search_results[fit_id])
                result_dir = (ROOT / search_manifest["fits"][fit_id]["result"]).parent
                resumed, _ = train_log_start(result_dir / "train.log")
                search_resumed += bool(resumed or result.get("resumed_from"))
                result["_run"] = search.IDENTITY["run_id"]
                result["_result_dir"] = str(result_dir.relative_to(ROOT))
                results[fit_id] = result
    for fit_id, result in selected_results.items():
        result = dict(result)
        result["_run"] = SELECTED_IDENTITY["run_id"]
        result["_result_dir"] = str((ROOT / selected_manifest["fits"][fit_id]["result"]).parent.relative_to(ROOT))
        results[fit_id] = result

    inputs = {}
    for fit_id, result in results.items():
        key = (result["fold"], result["condition"])
        pair = (result["train_sha256"], result["dev_sha256"])
        if inputs.setdefault(key, pair) != pair:
            raise ValueError(f"Seedlar orasida ichki train/dev SHA-256 farq qiladi: {fit_id}")

    roots = root_check(results, v4_split_dir, v4_manifest)
    seeds = list(search.SEEDS) + extra_seeds
    if seeds != policy["search_budget"][selection["budget_branch"]]["selected_configuration_seeds"]:
        raise ValueError("Seedlar siyosatdagi selected_configuration_seeds ga mos emas.")
    rows = summarize(results, seeds, selected_cfg, roots)
    summary = {
        "decision": "C30", "policy_sha256": POLICY_SHA256,
        "seeds": seeds, "folds": len(FOLDS),
        "selection_not_revisited": True,
        "inputs": {
            "selection_summary_sha256": sha256(SELECTION_SUMMARY),
            "search_manifest_sha256": sha256(search_manifest_path),
            "selected_manifest_sha256": sha256(selected_manifest_path),
            "selected_budget_sha256": sha256(SELECTED_DIR / "budget.json"),
            "v4_manifest_sha256": policy["data"]["manifest_sha256"],
        },
        "verification": {
            "search_fits_verified": len(search_results),
            "selected_fits_planned": budget["planned_fit_count"],
            "selected_fits_verified": len(selected_results),
            "fits_used": len(results),
            "shared_identity": {key: selected_manifest[key] for key in SHARED_IDENTITY},
            "shared_identity_equal_between_runs": True,
            "installed_backport_sha256_match": True,
            "inner_inputs_identical_across_seeds": True,
            "official_evaluator_sha256": OFFICIAL_EVALUATOR_SHA256,
            "root_label_check": "recomputed from saved predictions with inspect_predictions",
            "strict_validator_invalid_sentences": 0,
            "root_stored_missing": sum(item["stored"] is None for item in roots.values()),
            "search_selected_fits_resumed_from_checkpoint": search_resumed,
            "retried_fits": retried,
        },
        "sample_sd_ddof": 1,
        "results": rows,
        "final_test_access": False,
    }
    context = {"results": results, "seeds": seeds, "selected_cfg": selected_cfg,
               "summary": summary, "v4_manifest": v4_manifest}
    if not write:
        return context
    write_reports(summary, results, roots)
    print(json.dumps({
        row["condition"]: {
            "cfg": row["configuration_id"],
            "las": row["across_seeds"]["official_punctuation_included"]["las"],
            "uas": row["across_seeds"]["official_punctuation_included"]["uas"],
            "root_mismatch": row["root_label_mismatch_tokens_recomputed"],
        } for row in rows}, ensure_ascii=False, indent=1))
    print(json.dumps({key: value for key, value in summary["verification"].items()
                      if key != "retried_fits"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
