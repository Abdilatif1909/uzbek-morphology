"""Reproduce Tier 1 paired statistics and CV-only morphology analyses."""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import asdict, replace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evaluation import (  # noqa: E402
    SentenceCounts,
    paired_bootstrap_ci,
    paired_randomization_test,
)
from tier1_baselines import (  # noqa: E402
    POLICY_SHA256,
    StatisticalBaseline,
)
from v4_data import V4DataLoader  # noqa: E402


RUN_ID = "tier1-v4-b6490ec03be4-seed42-fix1"
BASELINES = (
    "trivial_right_chain",
    "stat_form_only",
    "stat_gold_upos",
    "stat_gold_upos_feats",
)
PAIRS = (
    ("trivial_right_chain", "stat_form_only"),
    ("stat_form_only", "stat_gold_upos"),
    ("stat_gold_upos", "stat_gold_upos_feats"),
)
REPORT_DIR = ROOT / "results" / "baselines"
OUTPUT_DIR = REPORT_DIR


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_saved_reports():
    reports = {}
    paths = {}
    for baseline in BASELINES:
        path = REPORT_DIR / f"tier1_{baseline}_{RUN_ID}.json"
        reports[baseline] = json.loads(path.read_text(encoding="utf-8"))
        paths[baseline] = {
            "path": str(path.relative_to(ROOT)),
            "sha256": _sha256_file(path),
        }
        if reports[baseline].get("run_id") != RUN_ID:
            raise ValueError(f"Unexpected run ID in {path}.")
    return reports, paths


def _scores_from_cv(report):
    scores = []
    runs = report["cv_validation"]["fold_runs"]
    if len(runs) != 5:
        raise ValueError("Saved report must contain all five validation folds.")
    for run in runs:
        if run["invalid_tree_count"] != 0:
            raise ValueError("Saved CV report contains invalid prediction trees.")
        scores.extend(
            SentenceCounts(**row)
            for row in run["evaluation"]["sentence_scores"]
        )
    if len({row.sent_id for row in scores}) != len(scores):
        raise ValueError("CV sentence IDs must be unique across validation folds.")
    return scores


def _scores_from_final(report, test_name):
    return [
        SentenceCounts(**row)
        for row in report["final_tests"][test_name]["evaluation"]["sentence_scores"]
    ]


def _holm_adjust(p_values):
    if not p_values:
        return []
    order = sorted(range(len(p_values)), key=lambda index: (p_values[index], index))
    adjusted = [0.0] * len(p_values)
    previous = 0.0
    count = len(p_values)
    for rank, index in enumerate(order):
        candidate = min(1.0, (count - rank) * p_values[index])
        previous = max(previous, candidate)
        adjusted[index] = previous
    return adjusted


def paired_statistics(reports, report_paths):
    score_sets = {}
    for baseline, report in reports.items():
        score_sets[baseline] = {
            "CV validation": _scores_from_cv(report),
            "UzUDT test (197)": _scores_from_final(report, "uzudt_test_all"),
            "UzUDT test (195)": _scores_from_final(
                report, "uzudt_test_without_flagged"),
            "UT test (500)": _scores_from_final(report, "ut_test_all"),
        }

    results = []
    for set_name in (
            "CV validation", "UzUDT test (197)", "UzUDT test (195)", "UT test (500)"):
        for system_a, system_b in PAIRS:
            scores_a = score_sets[system_a][set_name]
            scores_b = score_sets[system_b][set_name]
            for metric in ("uas", "las"):
                ci = paired_bootstrap_ci(
                    scores_a, scores_b, metric=metric, scope="all",
                    n_resamples=10_000, seed=42)
                test = paired_randomization_test(
                    scores_a, scores_b, metric=metric, scope="all",
                    n_resamples=10_000, seed=42)
                results.append({
                    "dataset": set_name,
                    "system_a": system_a,
                    "system_b": system_b,
                    "metric": metric.upper(),
                    "difference": ci["system_a_minus_b"],
                    "ci95_low": ci["ci_low"],
                    "ci95_high": ci["ci_high"],
                    "p_value": test["p_value_two_sided"],
                    "n_sentences": ci["n_sentences"],
                    "n_resamples": ci["n_resamples"],
                    "seed": ci["seed"],
                })

    if len(results) != 24:
        raise ValueError(f"Expected 24 paired comparisons, got {len(results)}.")
    adjusted = _holm_adjust([row["p_value"] for row in results])
    for row, p_holm in zip(results, adjusted):
        row["p_holm"] = p_holm
    return {
        "method": {
            "bootstrap": "paired sentence-level percentile bootstrap",
            "randomization": "paired sentence-level, two-sided",
            "scope": "all tokens, including punctuation",
            "resamples": 10_000,
            "seed": 42,
            "confidence": 0.95,
            "holm_family": "all 24 p-values in this report",
            "holm_adjustment": "step-down Holm-Bonferroni",
            "difference_sign": "system_a minus system_b",
        },
        "comparisons": results,
        "input_reports": report_paths,
    }


def _sentence_scores(sentences, predictions):
    by_id = {prediction.sent_id: prediction for prediction in predictions}
    if set(by_id) != {sentence.sent_id for sentence in sentences}:
        raise ValueError("Prediction and validation sentence inventories differ.")
    rows = []
    for sentence in sentences:
        prediction = by_id[sentence.sent_id]
        if len(prediction.heads) != len(sentence.tokens):
            raise ValueError(f"Token count mismatch for {sentence.sent_id}.")
        uas = 0
        las = 0
        nonpunct = 0
        nonpunct_uas = 0
        nonpunct_las = 0
        for token, head, deprel in zip(
                sentence.tokens, prediction.heads, prediction.deprels):
            head_ok = head == token.head
            label_ok = deprel.split(":", 1)[0] == token.deprel.split(":", 1)[0]
            uas += int(head_ok)
            las += int(head_ok and label_ok)
            if token.gold_upos != "PUNCT":
                nonpunct += 1
                nonpunct_uas += int(head_ok)
                nonpunct_las += int(head_ok and label_ok)
        rows.append(SentenceCounts(
            sent_id=sentence.sent_id,
            tokens=len(sentence.tokens),
            uas_correct=uas,
            las_correct=las,
            nonpunct_tokens=nonpunct,
            nonpunct_uas_correct=nonpunct_uas,
            nonpunct_las_correct=nonpunct_las,
        ))
    return rows


def _verify_saved_fold(rows, saved_rows, baseline, fold_number):
    actual = {row.sent_id: asdict(row) for row in rows}
    expected = {row["sent_id"]: row for row in saved_rows}
    if actual != expected:
        raise ValueError(
            f"Deterministic CV replay differs from saved {baseline}, "
            f"fold {fold_number}; stopping analysis.")


def _feats_without(sentence, feature_key):
    tokens = tuple(
        replace(
            token,
            gold_feats=tuple(
                item for item in token.gold_feats
                if item.split("=", 1)[0] != feature_key
            ),
        )
        for token in sentence.tokens
    )
    return replace(sentence, tokens=tokens)


def cv_morphology_analysis(reports, report_paths, loader):
    condition_map = {
        "stat_form_only": "form_only",
        "stat_gold_upos": "gold_upos",
        "stat_gold_upos_feats": "gold_upos_feats",
    }
    gold_reports = {
        baseline: {
            run["fold"]: run["evaluation"]["sentence_scores"]
            for run in reports[baseline]["cv_validation"]["fold_runs"]
        }
        for baseline in condition_map
    }
    deprel_counts = {
        baseline: defaultdict(lambda: {"tokens": 0, "las_correct": 0})
        for baseline in condition_map
    }
    full_scores = {key: {"tokens": 0, "uas_correct": 0, "las_correct": 0}
                   for key in condition_map}
    features_by_fold = {}

    for fold_number in range(1, 6):
        fold = loader.load_fold(fold_number)
        features_by_fold[fold_number] = fold
        for baseline, condition in condition_map.items():
            model = StatisticalBaseline(fold.train, condition)
            predictions = [model.predict(sentence) for sentence in fold.validation]
            scores = _sentence_scores(fold.validation, predictions)
            _verify_saved_fold(
                scores, gold_reports[baseline][fold_number], baseline, fold_number)
            totals = full_scores[baseline]
            for row in scores:
                totals["tokens"] += row.tokens
                totals["uas_correct"] += row.uas_correct
                totals["las_correct"] += row.las_correct
            if baseline == "stat_form_only":
                per_prediction = {
                    prediction.sent_id: prediction for prediction in predictions
                }
                for sentence in fold.validation:
                    prediction = per_prediction[sentence.sent_id]
                    for token, head, deprel in zip(
                            sentence.tokens, prediction.heads, prediction.deprels):
                        relation = token.deprel.split(":", 1)[0]
                        group = deprel_counts[baseline][relation]
                        group["tokens"] += 1
                        group["las_correct"] += int(
                            head == token.head
                            and deprel.split(":", 1)[0]
                            == token.deprel.split(":", 1)[0])
            elif baseline in ("stat_gold_upos", "stat_gold_upos_feats"):
                per_prediction = {
                    prediction.sent_id: prediction for prediction in predictions
                }
                for sentence in fold.validation:
                    prediction = per_prediction[sentence.sent_id]
                    for token, head, deprel in zip(
                            sentence.tokens, prediction.heads, prediction.deprels):
                        relation = token.deprel.split(":", 1)[0]
                        group = deprel_counts[baseline][relation]
                        group["tokens"] += 1
                        group["las_correct"] += int(
                            head == token.head
                            and deprel.split(":", 1)[0]
                            == token.deprel.split(":", 1)[0])

    deprel_rows = []
    all_labels = sorted(deprel_counts["stat_form_only"])
    for label in all_labels:
        total = deprel_counts["stat_form_only"][label]["tokens"]
        row = {"deprel": label, "tokens": total}
        for baseline in condition_map:
            group = deprel_counts[baseline][label]
            if group["tokens"] != total:
                raise ValueError(f"Gold DEPREL token count mismatch for {label}.")
            row[baseline + "_las"] = group["las_correct"] / total
        row["feats_minus_form_pp"] = (
            row["stat_gold_upos_feats_las"] - row["stat_form_only_las"]
        ) * 100
        deprel_rows.append(row)
    top10 = sorted(
        deprel_rows,
        key=lambda row: (-row["feats_minus_form_pp"], row["deprel"]),
    )[:10]

    reference = full_scores["stat_gold_upos_feats"]
    ablation_keys = sorted({
        item.split("=", 1)[0]
        for sentence in loader.load_train()
        for token in sentence.tokens
        for item in token.gold_feats
    })
    ablations = []
    for feature_key in ablation_keys:
        totals = {"tokens": 0, "uas_correct": 0, "las_correct": 0}
        fold_results = []
        for fold_number, fold in features_by_fold.items():
            train = tuple(_feats_without(sentence, feature_key) for sentence in fold.train)
            validation = tuple(
                _feats_without(sentence, feature_key)
                for sentence in fold.validation
            )
            model = StatisticalBaseline(train, "gold_upos_feats")
            predictions = [model.predict(sentence) for sentence in validation]
            rows = _sentence_scores(validation, predictions)
            fold_totals = {
                "tokens": sum(row.tokens for row in rows),
                "uas_correct": sum(row.uas_correct for row in rows),
                "las_correct": sum(row.las_correct for row in rows),
            }
            for metric in totals:
                totals[metric] += fold_totals[metric]
            fold_results.append({"fold": fold_number, **fold_totals})
        if totals["tokens"] != reference["tokens"]:
            raise ValueError("Ablation validation token denominator changed.")
        ablations.append({
            "feature_key_removed": feature_key,
            "tokens": totals["tokens"],
            "uas": totals["uas_correct"] / totals["tokens"],
            "las": totals["las_correct"] / totals["tokens"],
            "uas_full_minus_ablated_pp": (
                reference["uas_correct"] / reference["tokens"]
                - totals["uas_correct"] / totals["tokens"]
            ) * 100,
            "las_full_minus_ablated_pp": (
                reference["las_correct"] / reference["tokens"]
                - totals["las_correct"] / totals["tokens"]
            ) * 100,
            "fold_counts": fold_results,
        })
    ablations.sort(
        key=lambda row: (-row["las_full_minus_ablated_pp"],
                         row["feature_key_removed"])
    )
    return {
        "scope": "five-fold UzUDT validation only; punctuation included",
        "deprel_las": {
            "label_definition": (
                "gold DEPREL base label; subtype is ignored as in the pinned "
                "CoNLL 2018 LAS evaluator"
            ),
            "ranking": "gold_upos_feats LAS minus form_only LAS",
            "all_labels": deprel_rows,
            "top_10": top10,
        },
        "feats_ablation": {
            "feature_keys": ablation_keys,
            "reference_condition": "gold_upos_feats",
            "ranking": "full LAS minus ablated LAS, descending",
            "full_condition_cv": {
                baseline: {
                    "tokens": values["tokens"],
                    "uas": values["uas_correct"] / values["tokens"],
                    "las": values["las_correct"] / values["tokens"],
                }
                for baseline, values in full_scores.items()
            },
            "ablations": ablations,
        },
        "input_reports": report_paths,
        "manifest_sha256": _sha256_file(loader.manifest_path),
        "policy_sha256": POLICY_SHA256,
        "analysis_code_sha256": _sha256_file(Path(__file__)),
    }


def ut_feats_diagnostic(loader):
    train = loader.load_train()
    ut = loader.load_ut_test(deliberate=True)

    def inventory(sentences):
        keys = set()
        values = set()
        bundles = set()
        token_count = 0
        for sentence in sentences:
            for token in sentence.tokens:
                token_count += 1
                keys.update(item.split("=", 1)[0] for item in token.gold_feats)
                values.update(token.gold_feats)
                bundles.add((token.gold_upos, token.gold_feats))
        return keys, values, bundles, token_count

    train_keys, train_values, train_bundles, train_tokens = inventory(train)
    ut_keys, ut_values, ut_bundles, ut_tokens = inventory(ut)
    unseen_tokens = sum(
        (token.gold_upos, token.gold_feats) not in train_bundles
        for sentence in ut
        for token in sentence.tokens
    )
    return {
        "purpose": "descriptive FEATS inventory only; no model scoring or tuning",
        "uzudt_train": {
            "sentences": len(train),
            "tokens": train_tokens,
            "feature_key_count": len(train_keys),
            "feature_key_value_count": len(train_values),
        },
        "ut_test": {
            "sentences": len(ut),
            "tokens": ut_tokens,
            "feature_key_count": len(ut_keys),
            "feature_key_value_count": len(ut_values),
        },
        "feature_keys": {
            "common": sorted(train_keys & ut_keys),
            "common_count": len(train_keys & ut_keys),
            "only_uzudt_train": sorted(train_keys - ut_keys),
            "only_uzudt_train_count": len(train_keys - ut_keys),
            "only_ut": sorted(ut_keys - train_keys),
            "only_ut_count": len(ut_keys - train_keys),
        },
        "feature_key_values": {
            "common": sorted(train_values & ut_values),
            "common_count": len(train_values & ut_values),
            "only_uzudt_train": sorted(train_values - ut_values),
            "only_uzudt_train_count": len(train_values - ut_values),
            "only_ut": sorted(ut_values - train_values),
            "only_ut_count": len(ut_values - train_values),
        },
        "upos_feats_bundle_coverage": {
            "definition": "complete (UPOS, canonical FEATS tuple) signature",
            "train_distinct_bundles": len(train_bundles),
            "ut_distinct_bundles": len(ut_bundles),
            "ut_unseen_tokens": unseen_tokens,
            "ut_total_tokens": ut_tokens,
            "ut_unseen_percent": 100 * unseen_tokens / ut_tokens,
        },
        "manifest_sha256": _sha256_file(loader.manifest_path),
    }


def _pct(value):
    return f"{100 * value:.2f}%"


def _posthoc_markdown(report):
    lines = [
        "# Tier 1 juftlangan post-hoc tahlil",
        "",
        "Natijalar saqlangan bashoratlardan hisoblandi; test fayllari qayta "
        "ochilmadi. RQ2 va FEATS ablation faqat 5-fold validation'da bajarildi.",
        "",
        "Bootstrap va randomization gap darajasida, 10 000 resample, seed 42. "
        "Bir Holm oilasiga 24 ta p-qiymat kiritildi. Farq `A - B`; asosiy "
        "ko'rsatkich tinish belgilarini o'z ichiga oladi.",
        "",
        "| To'plam | A - B | Ko'rsatkich | Farq (pp) | 95% CI (pp) | p | Holm p | Gap |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in report["paired_statistics"]["comparisons"]:
        interval = f"[{100 * row['ci95_low']:.2f}, {100 * row['ci95_high']:.2f}]"
        lines.append(
            f"| {row['dataset']} | {row['system_a']} - {row['system_b']} | "
            f"{row['metric']} | {100 * row['difference']:.2f} | {interval} | "
            f"{row['p_value']:.6g} | {row['p_holm']:.6g} | "
            f"{row['n_sentences']} |"
        )
    rq2 = report["cv_morphology"]["deprel_las"]
    lines.extend([
        "",
        "## CV'da DEPREL bo'yicha LAS",
        "",
        "DEPREL asosiy yorlig'i bo'yicha guruhlandi; subtype CoNLL 2018 "
        "rasmiy LAS ta'rifiga muvofiq hisobga olinmadi. "
        "Quyida gold UPOS+FEATS va FORM orasidagi LAS o'sishi eng katta "
        "10 yorliq keltirilgan.",
        "",
        "| DEPREL | Token | FORM LAS | Gold UPOS LAS | Gold UPOS+FEATS LAS | FEATS - FORM (pp) |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for row in rq2["top_10"]:
        lines.append(
            f"| {row['deprel']} | {row['tokens']} | "
            f"{_pct(row['stat_form_only_las'])} | "
            f"{_pct(row['stat_gold_upos_las'])} | "
            f"{_pct(row['stat_gold_upos_feats_las'])} | "
            f"{row['feats_minus_form_pp']:.2f} |"
        )
    ablations = report["cv_morphology"]["feats_ablation"]["ablations"]
    lines.extend([
        "",
        "## FEATS key ablation: CV",
        "",
        "Har bir key fold-train va fold-validation'dan bir vaqtda chiqarilgan; "
        "natija LAS hissasi (`to'liq - olib tashlangan`) bo'yicha "
        "kamayish tartibida.",
        "",
        "| Olib tashlangan key | Token | UAS | LAS | To'liq - ablation UAS (pp) | To'liq - ablation LAS (pp) |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for row in ablations:
        lines.append(
            f"| {row['feature_key_removed']} | {row['tokens']} | "
            f"{_pct(row['uas'])} | {_pct(row['las'])} | "
            f"{row['uas_full_minus_ablated_pp']:.2f} | "
            f"{row['las_full_minus_ablated_pp']:.2f} |"
        )
    return "\n".join(lines)


def _ut_markdown(report):
    lines = [
        "# UT FEATS mosligi diagnostikasi",
        "",
        "Bu faqat tavsifiy sanash; model baholash yoki tuning bajarilmadi. "
        "UT test fayliga ataylab kirildi.",
        "",
        "| Manba | Gap | Token | FEATS key | Key=value |",
        "|---|---:|---:|---:|---:|",
        f"| UzUDT train | {report['uzudt_train']['sentences']} | "
        f"{report['uzudt_train']['tokens']} | "
        f"{report['uzudt_train']['feature_key_count']} | "
        f"{report['uzudt_train']['feature_key_value_count']} |",
        f"| UT test | {report['ut_test']['sentences']} | "
        f"{report['ut_test']['tokens']} | "
        f"{report['ut_test']['feature_key_count']} | "
        f"{report['ut_test']['feature_key_value_count']} |",
        "",
        "## FEATS key to'plamlari",
        "",
        "| Guruh | Soni | Qiymatlar |",
        "|---|---:|---|",
    ]
    for group in ("common", "only_uzudt_train", "only_ut"):
        value = report["feature_keys"][group]
        lines.append(
            f"| {group} | {report['feature_keys'][group + '_count']} | "
            f"{', '.join(value) or '-'} |"
        )
    lines.extend([
        "",
        "## FEATS key=value to'plamlari",
        "",
        "| Guruh | Soni | Qiymatlar |",
        "|---|---:|---|",
    ])
    for group in ("common", "only_uzudt_train", "only_ut"):
        value = report["feature_key_values"][group]
        lines.append(
            f"| {group} | {report['feature_key_values'][group + '_count']} | "
            f"{', '.join(value) or '-'} |"
        )
    coverage = report["upos_feats_bundle_coverage"]
    lines.extend([
        "",
        "## UT tokenlaridagi ko'rilmagan morfologik bundle",
        "",
        f"To'liq `(UPOS, canonical FEATS)` imzosi UzUDT train'da yo'q tokenlar: "
        f"{coverage['ut_unseen_tokens']} / {coverage['ut_total_tokens']} "
        f"({coverage['ut_unseen_percent']:.2f}%).",
    ])
    return "\n".join(lines)


def _write_report(payload, output_dir, basename, markdown):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{basename}.json"
    markdown_path = output_dir / f"{basename}.md"
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with markdown_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown.rstrip() + "\n")
    return json_path, markdown_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    reports, report_paths = _load_saved_reports()
    loader = V4DataLoader()
    report = {
        "run_id": RUN_ID,
        "paired_statistics": paired_statistics(reports, report_paths),
        "cv_morphology": cv_morphology_analysis(
            reports, report_paths, loader),
    }
    _write_report(
        report, args.output_dir,
        "tier1_extended_analysis_" + RUN_ID,
        _posthoc_markdown(report),
    )
    diagnostic = ut_feats_diagnostic(loader)
    _write_report(
        diagnostic, args.output_dir, "ut_feats_diagnostic_v4",
        _ut_markdown(diagnostic),
    )
    print("Tier 1 post-hoc analysis and UT FEATS diagnostic completed.")


if __name__ == "__main__":
    main()
