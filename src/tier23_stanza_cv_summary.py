"""Stanza CV v2: yaxlitlik tekshiruvi, siyosat bo'yicha config tanlovi va xulosa.

Tanlov (docs/tier23_policy.json, ``selection``): har sharoit uchun seed bo'yicha
pooled validation LAS (PUNCT bilan) qiymatlarining o'rtachasi; har seed ichida
to'g'ri tokenlar besh fold bo'yicha pool qilinadi. Tenglikda kamroq murakkab
konfiguratsiya, so'ng parametr qiymatlari bo'yicha leksikografik tartib.
Test to'plamlari ochilmaydi; faqat V4 fold validation bashoratlari o'qiladi.
"""

import csv
import io
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import apply_stanza_1753 as patch
from evaluation import OFFICIAL_EVALUATOR_SHA256
from make_inner_splits import POLICY_PATH, POLICY_SHA256, sha256
from tier23_cv import _pooled_metrics, _summary_metrics
from tier23_udpipe_cv_v2 import INNER_MANIFEST_SHA256, _atomic_text

CV_DIR = ROOT / "results" / "_stanza_cv_search_v2"
OUTPUT = ROOT / "results" / "tier23" / "stanza" / "cv_v2"
UDPIPE_SUMMARY = ROOT / "results" / "tier23" / "udpipe1" / "cv_v2" / "summary.json"
CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
SEEDS = (42, 43)
FOLDS = range(1, 6)
IDENTITY = {
    "run_id": "tier23-stanza-cv-v2",
    "selection_use": True,
    "policy_sha256": POLICY_SHA256,
    "inner_manifest_sha256": INNER_MANIFEST_SHA256,
    "patch_sha256": patch.PATCH_SHA256,
    "model_sha256": patch.EXPECTED["model.py"],
    "trainer_sha256": patch.EXPECTED["trainer.py"],
}


def configurations(policy):
    grid = policy["tools"]["stanza"]["grid"]
    rows = []
    for hidden in grid["hidden_dim"]:
        for dropout in grid["dropout"]:
            for patience in grid["max_steps_before_stop"]:
                rows.append({"hidden_dim": hidden, "dropout": dropout,
                             "max_steps_before_stop": patience})
    return rows


def complexity_key(config):
    """Kamroq murakkab: kichikroq hidden_dim; so'ng parametrlar grid tartibida."""
    return (config["hidden_dim"], config["hidden_dim"], config["dropout"],
            config["max_steps_before_stop"])


def verify(manifest, policy, v4_manifest):
    """1-qadam: tugallanganlik, hashlar va identifikator izchilligi."""
    if any(manifest.get(key) != value for key, value in IDENTITY.items()):
        raise ValueError("Manifest identifikatori (policy/patch/model/trainer/inner) mos emas.")
    current = {key: patch.sha256(ROOT / path) for key, path in patch.FILES.items()}
    if current != patch.EXPECTED:
        raise ValueError("O'rnatilgan Stanza backport fayllari SHA-256 mos emas.")
    budget = json.loads((CV_DIR / "budget.json").read_text(encoding="utf-8"))
    if budget["policy_sha256"] != POLICY_SHA256 or budget["search_seeds"] != list(SEEDS):
        raise ValueError("budget.json siyosat yoki seedlar bilan mos emas.")
    grid = configurations(policy)
    expected = {f"fold{fold}-{condition}-cfg{index:02d}-seed{seed}"
                for seed in SEEDS for condition in CONDITIONS
                for index in range(1, len(grid) + 1) for fold in FOLDS}
    if set(manifest["fits"]) != expected:
        raise ValueError("Manifest fitlar to'plami rejadagi 240 fitga mos emas.")
    results = {}
    inputs = {}
    for fit_id, entry in manifest["fits"].items():
        if entry["status"] != "completed":
            raise ValueError(f"Tugallanmagan fit: {fit_id}")
        path = ROOT / entry["result"]
        if sha256(path) != entry["result_sha256"]:
            raise ValueError(f"Result SHA-256 mos emas: {fit_id}")
        result = json.loads(path.read_text(encoding="utf-8"))
        prediction = path.parent / "heldout_prediction.conllu"
        if sha256(prediction) != result["prediction_sha256"]:
            raise ValueError(f"Bashorat SHA-256 mos emas: {fit_id}")
        evaluation = result["evaluation"]
        gold = v4_manifest["files"][f"fold{result['fold']}_valid.conllu"]["sha256"]
        config = {key: value for key, value in result["configuration"].items() if key != "index"}
        if (result["fit_id"] != fit_id or result["selection_use"] is not True
                or config != grid[result["configuration"]["index"] - 1]
                or result["outer_validation_sha256"] != gold
                or evaluation["files"]["gold"]["sha256"] != gold
                or evaluation["files"]["system"]["sha256"] != result["prediction_sha256"]
                or evaluation["official_evaluator"]["sha256"] != OFFICIAL_EVALUATOR_SHA256
                or evaluation["invalid_tree_count"] != 0
                or result["model"].get("ufeats_embedding_fixed") is not True):
            raise ValueError(f"Fit provenance mos emas: {fit_id}")
        key = (result["fold"], result["condition"])
        pair = (result["train_sha256"], result["dev_sha256"])
        if inputs.setdefault(key, pair) != pair:
            raise ValueError(f"Bir fold/sharoit uchun ichki train/dev SHA-256 farq qiladi: {fit_id}")
        results[fit_id] = result
    return results, budget


def summarize(results, policy, udpipe):
    grid = configurations(policy)
    configuration_results = []
    for condition in CONDITIONS:
        for index, config in enumerate(grid, 1):
            per_seed = {}
            fold_scores = {"uas": [], "las": [], "uas_without_punct": [], "las_without_punct": []}
            mismatches = 0
            wall = []
            for seed in SEEDS:
                rows = []
                for fold in FOLDS:
                    result = results[f"fold{fold}-{condition}-cfg{index:02d}-seed{seed}"]
                    metrics = _summary_metrics(result["evaluation"])
                    rows.append(metrics)
                    fold_scores["uas"].append(metrics["uas_correct"] / metrics["tokens"])
                    fold_scores["las"].append(metrics["las_correct"] / metrics["tokens"])
                    fold_scores["uas_without_punct"].append(
                        metrics["nonpunct_uas_correct"] / metrics["nonpunct_tokens"])
                    fold_scores["las_without_punct"].append(
                        metrics["nonpunct_las_correct"] / metrics["nonpunct_tokens"])
                    mismatches += result["evaluation"].get("root_label_mismatch_tokens", 0)
                    if result.get("fit_wall_seconds") is not None:
                        wall.append(result["fit_wall_seconds"])
                per_seed[str(seed)] = _pooled_metrics(rows)
            tokens = {item["tokens"] for item in per_seed.values()}
            if len(tokens) != 1:
                raise ValueError("Seedlar orasida token soni farq qiladi.")

            def mean_of(metric, scope):
                return statistics.mean(item[scope][metric] for item in per_seed.values())

            configuration_results.append({
                "condition": condition, "configuration_id": f"cfg{index:02d}",
                "configuration": config,
                "per_seed_pooled": per_seed,
                "objective_mean_seed_pooled_las": mean_of("las", "official_punctuation_included"),
                "mean_seed_pooled": {
                    "official_punctuation_included": {
                        "uas": mean_of("uas", "official_punctuation_included"),
                        "las": mean_of("las", "official_punctuation_included")},
                    "without_punct": {
                        "uas": mean_of("uas", "without_punct"),
                        "las": mean_of("las", "without_punct")},
                },
                "seed_difference_43_minus_42": {
                    metric: per_seed["43"]["official_punctuation_included"][metric]
                    - per_seed["42"]["official_punctuation_included"][metric]
                    for metric in ("uas", "las")},
                "fold_seed_mean_sd": {
                    key: {"mean": statistics.mean(values), "sd": statistics.stdev(values),
                          "n": len(values)}
                    for key, values in fold_scores.items()},
                "root_label_mismatch_tokens": mismatches,
                "fit_wall_seconds_mean": statistics.mean(wall) if wall else None,
                "fit_wall_seconds_n": len(wall),
            })
    selected = []
    udpipe_selected = {row["condition"]: row for row in udpipe["selected_configurations"]}
    for condition in CONDITIONS:
        rows = [row for row in configuration_results if row["condition"] == condition]
        best = max(row["objective_mean_seed_pooled_las"] for row in rows)
        tied = [row for row in rows if row["objective_mean_seed_pooled_las"] == best]
        chosen = min(tied, key=lambda row: complexity_key(row["configuration"]))
        mean_best = max(row["fold_seed_mean_sd"]["las"]["mean"] for row in rows)
        mean_choice = min(
            (row for row in rows if row["fold_seed_mean_sd"]["las"]["mean"] == mean_best),
            key=lambda row: complexity_key(row["configuration"]))
        per_seed_choice = {}
        for seed in map(str, SEEDS):
            seed_best = max(row["per_seed_pooled"][seed]["official_punctuation_included"]["las"]
                            for row in rows)
            per_seed_choice[seed] = min(
                (row for row in rows
                 if row["per_seed_pooled"][seed]["official_punctuation_included"]["las"] == seed_best),
                key=lambda row: complexity_key(row["configuration"]))["configuration_id"]
        ranked = sorted(rows, key=lambda row: -row["objective_mean_seed_pooled_las"])
        reference = udpipe_selected[condition]
        selected.append({
            **chosen,
            "tie_break_used": len(tied) > 1,
            "runner_up_configuration_id": ranked[1]["configuration_id"],
            "margin_over_runner_up": best - ranked[1]["objective_mean_seed_pooled_las"],
            "fold_mean_las_configuration_id": mean_choice["configuration_id"],
            "per_seed_pooled_las_configuration_id": per_seed_choice,
            "udpipe_cv_v2": {
                "configuration_id": reference["configuration_id"],
                "configuration": reference["configuration"],
                "pooled": reference["pooled"],
            },
        })
    return configuration_results, selected


def additional_seed_requirement(policy, budget, configuration_results, selected):
    branch = policy["search_budget"][budget["branch"]]
    extra = [seed for seed in branch["selected_configuration_seeds"]
             if seed not in branch["search_seeds"]]
    fits = len(CONDITIONS) * len(FOLDS) * len(extra)
    per_condition = {}
    for row in selected:
        per_condition[row["condition"]] = {
            "configuration_id": row["configuration_id"],
            "fit_wall_seconds_mean": row["fit_wall_seconds_mean"],
            "fits": len(FOLDS) * len(extra),
        }
    measured = [row["fit_wall_seconds_mean"] for row in selected]
    estimate = sum(len(FOLDS) * len(extra) * seconds for seconds in measured) / 3600
    all_wall = [row["fit_wall_seconds_mean"] * row["fit_wall_seconds_n"]
                for row in configuration_results if row["fit_wall_seconds_mean"] is not None]
    all_n = sum(row["fit_wall_seconds_n"] for row in configuration_results)
    return {
        "branch": budget["branch"],
        "search_seeds": branch["search_seeds"],
        "selected_configuration_seeds": branch["selected_configuration_seeds"],
        "additional_seeds": extra,
        "required": bool(extra),
        "additional_fits": fits,
        "per_condition": per_condition,
        "estimated_wall_hours_selected_cfg_mean": estimate,
        "estimated_wall_hours_all_fit_mean": fits * (sum(all_wall) / all_n) / 3600,
        "executed": False,
    }


def write_reports(summary, results):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    _atomic_text(OUTPUT / "summary.json",
                 json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    buffer = io.StringIO(newline="")
    fields = ["fit_id", "condition", "fold", "seed", "configuration_id", "fit_wall_seconds",
              "tokens", "uas_correct", "las_correct", "nonpunct_tokens",
              "nonpunct_uas_correct", "nonpunct_las_correct", "invalid_tree_count",
              "root_label_mismatch_tokens"]
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for fit_id in sorted(results):
        result = results[fit_id]
        metrics = _summary_metrics(result["evaluation"])
        writer.writerow({
            "fit_id": fit_id, "condition": result["condition"], "fold": result["fold"],
            "seed": result["seed"],
            "configuration_id": f"cfg{result['configuration']['index']:02d}",
            "fit_wall_seconds": result.get("fit_wall_seconds"),
            **{key: metrics[key] for key in fields if key in metrics},
            "root_label_mismatch_tokens": result["evaluation"].get("root_label_mismatch_tokens", 0),
        })
    _atomic_text(OUTPUT / "fit_metrics.csv", buffer.getvalue())

    pct = lambda value: f"{100 * value:.2f}"
    def mean_sd(row, key):
        item = row["fold_seed_mean_sd"][key]
        return f"{pct(item['mean'])} +/- {pct(item['sd'])}"

    extra = summary["additional_seed_requirement"]
    lines = [
        "# Stanza cv_v2 natijalari", "",
        f"- Tugagan fitlar: {summary['fit_count']}/{summary['planned_fit_count']}; failed: {summary['failed_fit_count']}.",
        f"- Seedlar: {', '.join(map(str, SEEDS))} (`{summary['budget_branch']}` tarmog'i).",
        "- Tanlash (siyosat `selection.objective`): seed bo'yicha PUNCT bilan pooled LAS o'rtachasi;",
        "  har seedda to'g'ri tokenlar besh fold bo'yicha pool qilinadi. Har seedda token soni",
        "  bir xil bo'lgani uchun bu ikki seedni birga pool qilish bilan aynan teng.",
        "- Tenglik: kamroq murakkab (kichikroq `hidden_dim`), so'ng parametrlar leksikografik tartibda.",
        "- Mean +/- SD: 5 fold x 2 seed = 10 qiymat, namunaviy SD (ddof=1).",
        "- Yakuniy UzUDT va UT test fayllari ochilmadi.", "",
        "| Sharoit | cfg (hidden_dim, dropout, max_steps_before_stop) | Pooled UAS/LAS (seed o'rtachasi) | PUNCTsiz UAS/LAS | Seed 42 LAS | Seed 43 LAS | LAS farqi 43-42 (pp) | Fold x seed UAS mean +/- SD | Fold x seed LAS mean +/- SD | PUNCTsiz LAS mean +/- SD | root yorliq nomuvofiq | Ikkinchi cfg / farq (pp) | Fold-mean LAS bo'yicha cfg | Seed bo'yicha cfg (42/43) |",
        "|---|---|---|---|---:|---:|---:|---|---|---|---:|---|---|---|",
    ]
    for row in summary["selected_configurations"]:
        pooled = row["mean_seed_pooled"]
        config = row["configuration"]
        seeds = row["per_seed_pooled"]
        lines.append(
            f"| {row['condition']} | {row['configuration_id']} ({config['hidden_dim']}, {config['dropout']}, {config['max_steps_before_stop']}) | "
            f"{pct(pooled['official_punctuation_included']['uas'])}/{pct(pooled['official_punctuation_included']['las'])} | "
            f"{pct(pooled['without_punct']['uas'])}/{pct(pooled['without_punct']['las'])} | "
            f"{pct(seeds['42']['official_punctuation_included']['las'])} | {pct(seeds['43']['official_punctuation_included']['las'])} | "
            f"{100 * row['seed_difference_43_minus_42']['las']:+.2f} | "
            f"{mean_sd(row, 'uas')} | {mean_sd(row, 'las')} | {mean_sd(row, 'las_without_punct')} | "
            f"{row['root_label_mismatch_tokens']} | "
            f"{row['runner_up_configuration_id']} / {100 * row['margin_over_runner_up']:.2f} | "
            f"{row['fold_mean_las_configuration_id']} | "
            f"{row['per_seed_pooled_las_configuration_id']['42']}/{row['per_seed_pooled_las_configuration_id']['43']} |")
    lines += ["", "## UDPipe 1 cv_v2 tanlangan konfiguratsiyalari bilan", "",
              "| Sharoit | Stanza cfg | Stanza UAS/LAS | UDPipe cfg | UDPipe UAS/LAS | LAS farqi Stanza-UDPipe (pp) |",
              "|---|---|---|---|---|---:|"]
    for row in summary["selected_configurations"]:
        stanza = row["mean_seed_pooled"]["official_punctuation_included"]
        udpipe = row["udpipe_cv_v2"]["pooled"]["official_punctuation_included"]
        lines.append(
            f"| {row['condition']} | {row['configuration_id']} | {pct(stanza['uas'])}/{pct(stanza['las'])} | "
            f"{row['udpipe_cv_v2']['configuration_id']} | {pct(udpipe['uas'])}/{pct(udpipe['las'])} | "
            f"{100 * (stanza['las'] - udpipe['las']):+.2f} |")
    lines += ["", "UDPipe bitta takror (seed argumenti yo'q), Stanza ikki seed o'rtachasi; farq tavsifiy.", "",
              "## Barcha konfiguratsiyalar (tanlov maqsadi)", "",
              "| Sharoit | cfg | hidden_dim | dropout | max_steps_before_stop | Seed 42 LAS | Seed 43 LAS | O'rtacha pooled LAS | O'rtacha pooled UAS | root yorliq nomuvofiq |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in summary["configuration_results"]:
        config = row["configuration"]
        seeds = row["per_seed_pooled"]
        lines.append(
            f"| {row['condition']} | {row['configuration_id']} | {config['hidden_dim']} | {config['dropout']} | {config['max_steps_before_stop']} | "
            f"{pct(seeds['42']['official_punctuation_included']['las'])} | {pct(seeds['43']['official_punctuation_included']['las'])} | "
            f"{pct(row['objective_mean_seed_pooled_las'])} | {pct(row['mean_seed_pooled']['official_punctuation_included']['uas'])} | "
            f"{row['root_label_mismatch_tokens']} |")
    lines += ["", "## Qo'shimcha seedlar (siyosat `selected_configuration_seeds`)", "",
              f"- Tarmoq `{extra['branch']}`: search seedlar {extra['search_seeds']}, tanlangan cfg seedlari {extra['selected_configuration_seeds']}.",
              f"- Talab qilinadi: {'ha' if extra['required'] else 'yo`q'}; qo'shimcha seedlar {extra['additional_seeds']}; "
              f"{extra['additional_fits']} fit (3 sharoit x 5 fold x {len(extra['additional_seeds'])} seed).",
              f"- Taxminiy vaqt: tanlangan cfg fitlarining o'rtacha vaqti bo'yicha {extra['estimated_wall_hours_selected_cfg_mean']:.2f} soat; "
              f"barcha fitlar o'rtachasi bo'yicha {extra['estimated_wall_hours_all_fit_mean']:.2f} soat (1 worker, GPU).",
              "- Holat: ishga tushirilmagan.", ""]
    _atomic_text(OUTPUT / "summary.md", "\n".join(lines))


def main():
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Muzlatilgan siyosat SHA-256 mos emas.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    v4_path = ROOT / policy["data"]["manifest"]
    if sha256(v4_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("V4 manifest SHA-256 mos emas.")
    v4_manifest = json.loads(v4_path.read_text(encoding="utf-8"))
    manifest_path = CV_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    results, budget = verify(manifest, policy, v4_manifest)
    udpipe = json.loads(UDPIPE_SUMMARY.read_text(encoding="utf-8"))
    if udpipe["policy_sha256"] != POLICY_SHA256 or udpipe["fit_count"] != 240:
        raise ValueError("UDPipe cv_v2 summary mos emas.")
    configuration_results, selected = summarize(results, policy, udpipe)
    summary = {
        "run_id": IDENTITY["run_id"], "policy_sha256": POLICY_SHA256,
        "identity": IDENTITY,
        "inputs": {"cv_manifest_sha256": sha256(manifest_path),
                   "budget_sha256": sha256(CV_DIR / "budget.json"),
                   "udpipe_summary_sha256": sha256(UDPIPE_SUMMARY),
                   "v4_manifest_sha256": policy["data"]["manifest_sha256"]},
        "verification": {
            "completed": len(results), "failed": 0, "result_and_prediction_sha256": "all match",
            "identity_fields_single_manifest_value": sorted(IDENTITY),
            "installed_backport_sha256_match": True,
            "per_fold_condition_inner_inputs_consistent": True,
            "official_evaluator_sha256": OFFICIAL_EVALUATOR_SHA256,
            "invalid_tree_count_total": 0,
        },
        "planned_fit_count": budget["planned_fit_count"], "fit_count": len(results),
        "failed_fit_count": 0, "budget_branch": budget["branch"], "search_seeds": list(SEEDS),
        "selection_rule": {
            "objective": policy["selection"]["objective"],
            "tie_break": policy["selection"]["tie_break"],
            "applied_as": "mean over search seeds 42 and 43 of per-seed pooled LAS (PUNCT included)",
            "complexity_order": "hidden_dim ascending, then (hidden_dim, dropout, max_steps_before_stop) lexicographic",
        },
        "sample_sd_ddof": 1,
        "configuration_results": configuration_results,
        "selected_configurations": selected,
        "final_test_access": False,
    }
    summary["additional_seed_requirement"] = additional_seed_requirement(
        policy, budget, configuration_results, selected)
    write_reports(summary, results)
    print(json.dumps({
        "selected": {row["condition"]: [row["configuration_id"], row["objective_mean_seed_pooled_las"],
                                        row["tie_break_used"], row["fold_mean_las_configuration_id"],
                                        row["per_seed_pooled_las_configuration_id"]]
                     for row in selected},
        "additional": summary["additional_seed_requirement"],
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
