"""UDPipe cv_v2 uchun juftlangan CV validation tahlili."""

import json
from collections import defaultdict
from pathlib import Path

from evaluation import (
    OFFICIAL_EVALUATOR_SHA256,
    SentenceCounts,
    paired_bootstrap_ci,
    paired_randomization_test,
)
from tier1_posthoc import _holm_adjust
from tier23_cv import POLICY_PATH, POLICY_SHA256, ROOT, _config_selection_key, _parameter_grid
from tier23_udpipe_cv_v2 import (
    CONDITIONS,
    INNER_MANIFEST_SHA256,
    OUTPUT,
    _load_manifest,
    _read_completed,
    sha256,
)


PAIRS = (
    ("form_only", "gold_upos"),
    ("gold_upos", "gold_upos_feats"),
    ("form_only", "predicted_morphology"),
    ("predicted_morphology", "gold_upos_feats"),
)
RESAMPLES = 10_000
SEED = 42


def select_configurations(summary):
    grid = _parameter_grid()
    if (summary["run_id"] != "tier23-udpipe1-cv-v2"
            or summary["policy_sha256"] != POLICY_SHA256
            or summary["inner_manifest_sha256"] != INNER_MANIFEST_SHA256
            or summary["planned_fit_count"] != len(CONDITIONS) * 5 * len(grid)
            or summary["fit_count"] != summary["planned_fit_count"]
            or summary["failed_fit_count"] != 0):
        raise ValueError("CV v2 summary identity or completion mismatch.")
    selected_rows = summary["selected_configurations"]
    if len(selected_rows) != len(CONDITIONS):
        raise ValueError("Unexpected number of selected conditions.")
    selected = {row["condition"]: row for row in selected_rows}
    if set(selected) != set(CONDITIONS):
        raise ValueError("Selected conditions mismatch.")
    for condition in CONDITIONS:
        rows = [r for r in summary["configuration_results"] if r["condition"] == condition]
        expected = {f"cfg{index:02d}": params for index, params in enumerate(grid, 1)}
        if (len(rows) != len(grid)
                or {r["configuration_id"]: r["configuration"] for r in rows} != expected):
            raise ValueError(f"Configuration grid mismatch: {condition}.")
        best = max(r["pooled"]["official_punctuation_included"]["las"] for r in rows)
        winner = min(
            (r for r in rows if r["pooled"]["official_punctuation_included"]["las"] == best),
            key=lambda r: _config_selection_key(r["configuration"]),
        )
        chosen = selected[condition]
        if (chosen["status"] != "complete"
                or chosen["configuration_id"] != winner["configuration_id"]
                or chosen["pooled"] != winner["pooled"]):
            raise ValueError(f"Selected pooled LAS configuration mismatch: {condition}.")
    return selected


def load_selected_scores(manifest, selected, v4_manifest):
    score_sets = {}
    breakdowns = {}
    sources = []
    for condition in CONDITIONS:
        scores = []
        fold_breakdowns = {}
        chosen = selected[condition]
        for fold in range(1, 6):
            fit_id = f"fold{fold}-{condition}-{chosen['configuration_id']}-rep1"
            entry = manifest["fits"][fit_id]
            if entry["status"] != "completed":
                raise ValueError(f"Selected fit is not completed: {fit_id}.")
            result = _read_completed(entry)
            if (result["fit_id"] != fit_id or result["condition"] != condition
                    or result["fold"] != fold
                    or result["configuration_id"] != chosen["configuration_id"]
                    or result["configuration"] != chosen["configuration"]):
                raise ValueError(f"Selected fit identity mismatch: {fit_id}.")
            evaluation = result["evaluation"]
            gold = v4_manifest["files"][f"fold{fold}_valid.conllu"]["sha256"]
            if (result["outer_validation_sha256"] != gold
                    or evaluation["files"]["gold"]["sha256"] != gold
                    or evaluation["files"]["system"]["sha256"] != result["prediction_sha256"]
                    or evaluation["official_evaluator"]["sha256"] != OFFICIAL_EVALUATOR_SHA256
                    or result["metrics"]["invalid_tree_count"] != 0):
                raise ValueError(f"Selected fit validation provenance mismatch: {fit_id}.")
            rows = [SentenceCounts(**row) for row in evaluation["sentence_scores"]]
            metrics = result["metrics"]
            if (len(rows) != metrics["sentences"]
                    or sum(r.tokens for r in rows) != metrics["tokens"]
                    or sum(r.uas_correct for r in rows) != metrics["uas_correct"]
                    or sum(r.las_correct for r in rows) != metrics["las_correct"]):
                raise ValueError(f"Selected fit sentence scores mismatch: {fit_id}.")
            relations = evaluation["breakdowns"]["deprel_base"]["all_tokens"]
            if (sum(r["tokens"] for r in relations.values()) != metrics["tokens"]
                    or sum(r["las"]["correct"] for r in relations.values()) != metrics["las_correct"]):
                raise ValueError(f"Selected fit DEPREL breakdown mismatch: {fit_id}.")
            scores.extend(rows)
            fold_breakdowns[fold] = relations
            sources.append({
                "fit_id": fit_id, "result": entry["result"],
                "result_sha256": entry["result_sha256"],
                "prediction_sha256": result["prediction_sha256"],
                "outer_validation_sha256": gold,
            })
        if len({r.sent_id for r in scores}) != len(scores):
            raise ValueError(f"Repeated CV sentence ID: {condition}.")
        pooled = chosen["pooled"]
        if (sum(r.tokens for r in scores) != pooled["tokens"]
                or sum(r.uas_correct for r in scores) != pooled["uas_correct"]
                or sum(r.las_correct for r in scores) != pooled["las_correct"]):
            raise ValueError(f"Selected pooled counts mismatch: {condition}.")
        score_sets[condition] = scores
        breakdowns[condition] = fold_breakdowns
    return score_sets, breakdowns, sources


def deprel_differences(breakdowns):
    counts = defaultdict(lambda: {"tokens": 0, "gold_upos_correct": 0, "gold_upos_feats_correct": 0})
    for fold in range(1, 6):
        a = breakdowns["gold_upos"][fold]
        b = breakdowns["gold_upos_feats"][fold]
        if set(a) != set(b):
            raise ValueError(f"DEPREL labels mismatch in fold {fold}.")
        for label in a:
            if a[label]["tokens"] != b[label]["tokens"]:
                raise ValueError(f"DEPREL token count mismatch: fold {fold}, {label}.")
            group = counts[label]
            group["tokens"] += a[label]["tokens"]
            group["gold_upos_correct"] += a[label]["las"]["correct"]
            group["gold_upos_feats_correct"] += b[label]["las"]["correct"]
    rows = []
    for label, group in counts.items():
        total = group["tokens"]
        if total <= 0:
            raise ValueError(f"Empty DEPREL category: {label}.")
        rows.append({
            "deprel": label, **group,
            "gold_upos_las": group["gold_upos_correct"] / total,
            "gold_upos_feats_las": group["gold_upos_feats_correct"] / total,
            "difference": (group["gold_upos_feats_correct"] - group["gold_upos_correct"]) / total,
        })
    return sorted(rows, key=lambda row: (-row["difference"], row["deprel"]))


def calculate_statistics(score_sets):
    rows = []
    for old, new in PAIRS:
        for metric in ("uas", "las"):
            ci = paired_bootstrap_ci(
                score_sets[new], score_sets[old], metric=metric, scope="all",
                n_resamples=RESAMPLES, seed=SEED)
            test = paired_randomization_test(
                score_sets[new], score_sets[old], metric=metric, scope="all",
                n_resamples=RESAMPLES, seed=SEED)
            if ci["system_a_minus_b"] != test["system_a_minus_b"]:
                raise ValueError(f"Bootstrap and randomization point estimates differ: {old}, {new}.")
            rows.append({
                "from": old, "to": new, "metric": metric.upper(),
                "difference": ci["system_a_minus_b"],
                "ci95_low": ci["ci_low"], "ci95_high": ci["ci_high"],
                "p_value": test["p_value_two_sided"], "n_sentences": ci["n_sentences"],
            })
    for row, adjusted in zip(rows, _holm_adjust([r["p_value"] for r in rows])):
        row["p_holm"] = adjusted
    return rows


def markdown(report):
    lines = [
        "# UDPipe cv_v2: juftlangan CV tahlili", "",
        "Tanlangan konfiguratsiyalar, besh validation fold va PUNCT bilan tokenlar.",
        "Farq: keyingi sharoit minus oldingi sharoit, foiz punktda.",
        "95% CI: gap darajasida paired percentile bootstrap; p: ikki tomonlama paired randomization.",
        "Har bir usul: 10 000 takror, seed 42. Holm: sakkizta p qiymatning bitta oilasi.",
        "Konfiguratsiyalar shu CV bo'yicha tanlangani sababli bu tanlovdan keyingi tadqiqiy tahlildir.",
        "", "| Taqqoslash | Metrika | Farq (pp) | 95% CI (pp) | p | Holm p |",
        "|---|---|---:|---|---:|---:|",
    ]
    for row in report["comparisons"]:
        lines.append(
            f"| {row['from']} -> {row['to']} | {row['metric']} | {100 * row['difference']:+.2f} | "
            f"[{100 * row['ci95_low']:+.2f}, {100 * row['ci95_high']:+.2f}] | "
            f"{row['p_value']:.6g} | {row['p_holm']:.6g} |"
        )
    lines.extend([
        "", "## Gold UPOS -> gold UPOS+FEATS: DEPREL LAS",
        "", "Gold asosiy DEPREL yorlig'i; subtype chiqarilgan, PUNCT kiritilgan.",
        "Eng katta musbat farqdan kamayish tartibida; kam sonli guruhlar ehtiyotkor talqin qilinadi.",
        "", "| DEPREL | Token | Gold UPOS LAS | Gold UPOS+FEATS LAS | Farq (pp) |",
        "|---|---:|---:|---:|---:|",
    ])
    for row in report["deprel_las"]["top_10"]:
        lines.append(
            f"| {row['deprel']} | {row['tokens']} | {100 * row['gold_upos_las']:.2f} | "
            f"{100 * row['gold_upos_feats_las']:.2f} | {100 * row['difference']:+.2f} |"
        )
    return "\n".join(lines) + "\n"


def main():
    json_path, markdown_path = OUTPUT / "significance.json", OUTPUT / "significance.md"
    if json_path.exists() or markdown_path.exists():
        raise FileExistsError("Significance output already exists; refusing to overwrite.")
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Frozen policy SHA-256 mismatch.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    v4_path = ROOT / policy["data"]["manifest"]
    if sha256(v4_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("V4 manifest SHA-256 mismatch.")
    v4_manifest = json.loads(v4_path.read_text(encoding="utf-8"))
    manifest_path, summary_path = OUTPUT / "manifest.json", OUTPUT / "summary.json"
    manifest = _load_manifest(manifest_path)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    selected = select_configurations(summary)
    if (len(manifest["fits"]) != summary["planned_fit_count"]
            or any(entry["status"] != "completed" for entry in manifest["fits"].values())):
        raise ValueError("CV v2 manifest is incomplete.")
    scores, breakdowns, sources = load_selected_scores(manifest, selected, v4_manifest)
    deprel = deprel_differences(breakdowns)
    report = {
        "run_id": "tier23-udpipe1-cv-v2-significance",
        "scope": "V4 five-fold CV validation only; punctuation included",
        "post_selection_exploratory": True,
        "method": {
            "confidence_interval": "paired sentence-level percentile bootstrap",
            "p_value": "two-sided paired sentence-level randomization, plus-one correction",
            "resamples": RESAMPLES, "seed": SEED, "confidence": 0.95,
            "holm_family": "all 8 UAS and LAS p-values", "direction": "to minus from",
        },
        "inputs": {
            "policy_sha256": POLICY_SHA256, "v4_manifest_sha256": policy["data"]["manifest_sha256"],
            "cv_manifest_sha256": sha256(manifest_path), "cv_summary_sha256": sha256(summary_path),
            "selected_fits": sources,
        },
        "selected_configurations": {key: value["configuration_id"] for key, value in selected.items()},
        "comparisons": calculate_statistics(scores),
        "deprel_las": {
            "scope": "gold base DEPREL, punctuation included",
            "ranking": "gold_upos_feats minus gold_upos LAS, descending",
            "all_labels": deprel, "top_10": deprel[:10],
        },
        "final_test_access": False,
    }
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with markdown_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    print(f"Yozildi: {json_path.relative_to(ROOT)}, {markdown_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
