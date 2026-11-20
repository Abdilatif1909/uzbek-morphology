"""CV-only factorized morphology exploration and DEPREL attribution."""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import replace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tier1_baselines import (  # noqa: E402
    POLICY_SHA256,
    StatisticalBaseline,
    load_frozen_policy,
)
from tier1_posthoc import _sentence_scores, _verify_saved_fold  # noqa: E402
from v4_data import V4DataLoader  # noqa: E402


RUN_ID = "tier1-v4-b6490ec03be4-seed42-fix1"
REPORT_DIR = ROOT / "results" / "baselines"
OUTPUT_DIR = REPORT_DIR
BASELINE_NAMES = ("stat_form_only", "stat_gold_upos", "stat_gold_upos_feats")
EXPLORATORY_CONDITIONS = {
    "gold_upos_case": ("Case",),
    "gold_upos_case_verbform": ("Case", "VerbForm"),
}


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_input_reports():
    reports = {}
    hashes = {}
    for baseline in BASELINE_NAMES:
        path = REPORT_DIR / f"tier1_{baseline}_{RUN_ID}.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        if (report.get("run_id") != RUN_ID
                or report.get("baseline") != baseline
                or report.get("policy_sha256") != POLICY_SHA256):
            raise ValueError(f"Unexpected run or policy in {path}.")
        reports[baseline] = report
        hashes[baseline] = {
            "path": str(path.relative_to(ROOT)),
            "sha256": _sha256_file(path),
        }
    summary_path = REPORT_DIR / (
        f"tier1_extended_analysis_{RUN_ID}.json")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary.get("run_id") != RUN_ID:
        raise ValueError(f"Unexpected run ID in {summary_path}.")
    hashes["posthoc_summary"] = {
        "path": str(summary_path.relative_to(ROOT)),
        "sha256": _sha256_file(summary_path),
    }
    return reports, summary, hashes


def _filter_sentence_feats(sentence, keep_keys):
    keep_keys = frozenset(keep_keys)
    tokens = tuple(
        replace(
            token,
            gold_feats=tuple(
                item for item in token.gold_feats
                if item.split("=", 1)[0] in keep_keys
            ),
        )
        for token in sentence.tokens
    )
    return replace(sentence, tokens=tokens)


def _aggregate_scores(scores):
    return {
        "sentences": len(scores),
        "tokens": sum(row.tokens for row in scores),
        "uas_correct": sum(row.uas_correct for row in scores),
        "las_correct": sum(row.las_correct for row in scores),
    }


def _metrics_from_counts(counts):
    return {
        "sentences": counts["sentences"],
        "tokens": counts["tokens"],
        "uas": counts["uas_correct"] / counts["tokens"],
        "las": counts["las_correct"] / counts["tokens"],
    }


def _load_saved_cv_rows(report):
    rows_by_fold = {}
    for run in report["cv_validation"]["fold_runs"]:
        if run["invalid_tree_count"] != 0:
            raise ValueError("Saved CV report contains invalid prediction trees.")
        rows_by_fold[run["fold"]] = run["evaluation"]["sentence_scores"]
    if set(rows_by_fold) != {1, 2, 3, 4, 5}:
        raise ValueError("Saved CV report must contain all five validation folds.")
    return rows_by_fold


def _deprel_comparison_rows(posthoc, form_report):
    rows = posthoc["cv_morphology"]["deprel_las"]["all_labels"]
    sentence_counts = defaultdict(int)
    token_counts = defaultdict(int)
    for run in form_report["cv_validation"]["fold_runs"]:
        breakdown = run["evaluation"]["breakdowns"]["deprel_base"]["all_tokens"]
        for relation, values in breakdown.items():
            sentence_counts[relation] += values["sentences"]
            token_counts[relation] += values["tokens"]

    enriched = []
    for source in rows:
        relation = source["deprel"]
        if token_counts[relation] != source["tokens"]:
            raise ValueError(f"DEPREL token total mismatch for {relation}.")
        base = {
            "deprel": relation,
            "sentences": sentence_counts[relation],
            "tokens": token_counts[relation],
            "form_las": source["stat_form_only_las"],
            "gold_upos_las": source["stat_gold_upos_las"],
            "gold_upos_feats_las": source["stat_gold_upos_feats_las"],
        }
        base["pos_contribution_pp"] = (
            base["gold_upos_las"] - base["form_las"]
        ) * 100
        base["morphology_contribution_pp"] = (
            base["gold_upos_feats_las"] - base["gold_upos_las"]
        ) * 100
        enriched.append(base)

    return {
        "definition": (
            "Gold DEPREL base label; subtype is ignored as in the pinned "
            "CoNLL 2018 LAS evaluator."
        ),
        "sentence_count_definition": (
            "Sum of per-fold sentences containing at least one token of the relation."
        ),
        "previous_table": (
            "The earlier top-10 table compared gold_upos_feats against form_only. "
            "It measured total POS-plus-FEATS difference, not morphology-only gain."
        ),
        "pos_contribution": {
            "comparison": "gold_upos minus form_only",
            "formula": "LAS(gold_upos) - LAS(form_only)",
            "top_10": sorted(
                enriched,
                key=lambda row: (-row["pos_contribution_pp"], row["deprel"]),
            )[:10],
        },
        "morphology_contribution": {
            "comparison": "gold_upos_feats minus gold_upos",
            "formula": "LAS(gold_upos_feats) - LAS(gold_upos)",
            "top_10": sorted(
                enriched,
                key=lambda row: (-row["morphology_contribution_pp"], row["deprel"]),
            )[:10],
        },
        "all_labels": enriched,
    }


def cv_factorized_morphology(reports, posthoc, loader):
    _, policy_hash = load_frozen_policy()
    if policy_hash != POLICY_SHA256:
        raise ValueError("Frozen Tier 1 policy hash changed.")

    saved_cv = {
        baseline: _load_saved_cv_rows(report)
        for baseline, report in reports.items()
    }
    totals = {
        baseline: {"sentences": 0, "tokens": 0, "uas_correct": 0, "las_correct": 0}
        for baseline in ("stat_gold_upos_feats", *EXPLORATORY_CONDITIONS)
    }
    fold_totals = defaultdict(list)

    for fold_number in range(1, 6):
        fold = loader.load_fold(fold_number)
        full_model = StatisticalBaseline(fold.train, "gold_upos_feats")
        full_predictions = [full_model.predict(sentence) for sentence in fold.validation]
        full_scores = _sentence_scores(fold.validation, full_predictions)
        _verify_saved_fold(
            full_scores,
            saved_cv["stat_gold_upos_feats"][fold_number],
            "stat_gold_upos_feats",
            fold_number,
        )
        full_counts = _aggregate_scores(full_scores)
        for metric, value in full_counts.items():
            totals["stat_gold_upos_feats"][metric] += value
        fold_totals["stat_gold_upos_feats"].append(
            {"fold": fold_number, **full_counts})

        for condition_name, feature_keys in EXPLORATORY_CONDITIONS.items():
            train = tuple(
                _filter_sentence_feats(sentence, feature_keys)
                for sentence in fold.train
            )
            validation = tuple(
                _filter_sentence_feats(sentence, feature_keys)
                for sentence in fold.validation
            )
            model = StatisticalBaseline(train, "gold_upos_feats")
            predictions = [model.predict(sentence) for sentence in validation]
            scores = _sentence_scores(validation, predictions)
            counts = _aggregate_scores(scores)
            for metric, value in counts.items():
                totals[condition_name][metric] += value
            fold_totals[condition_name].append(
                {"fold": fold_number, **counts})

    full_saved = posthoc["cv_morphology"]["feats_ablation"]["full_condition_cv"][
        "stat_gold_upos_feats"]
    full_counts = totals["stat_gold_upos_feats"]
    if (full_counts["tokens"] != full_saved["tokens"]
            or abs(full_counts["uas_correct"] / full_counts["tokens"]
                   - full_saved["uas"]) > 1e-12
            or abs(full_counts["las_correct"] / full_counts["tokens"]
                   - full_saved["las"]) > 1e-12):
        raise ValueError("CV replay of full FEATS condition differs from saved result.")

    rows = []
    full_metrics = _metrics_from_counts(full_counts)
    for condition_name in EXPLORATORY_CONDITIONS:
        counts = totals[condition_name]
        metrics = _metrics_from_counts(counts)
        rows.append({
            "condition": condition_name,
            "input": "gold UPOS + " + " + ".join(
                EXPLORATORY_CONDITIONS[condition_name]),
            "status": "exploratory; not a baseline; not frozen in advance",
            **metrics,
            "uas_difference_vs_full_feats_pp": (
                metrics["uas"] - full_metrics["uas"]) * 100,
            "las_difference_vs_full_feats_pp": (
                metrics["las"] - full_metrics["las"]) * 100,
            "fold_counts": fold_totals[condition_name],
        })

    return {
        "scope": "UzUDT five-fold validation only; punctuation included",
        "status": "exploratory; not a baseline; not frozen in advance",
        "policy_sha256": policy_hash,
        "policy_file_changed": False,
        "comparison_reference": {
            "condition": "gold_upos_feats",
            **full_metrics,
            "fold_counts": fold_totals["stat_gold_upos_feats"],
        },
        "exploratory_conditions": rows,
        "rq2_deprel": _deprel_comparison_rows(
            posthoc, reports["stat_form_only"]),
        "manifest_sha256": _sha256_file(loader.manifest_path),
        "analysis_code_sha256": _sha256_file(Path(__file__)),
    }


def _pct(value):
    return f"{100 * value:.2f}%"


def _followup_markdown(report):
    lines = [
        "# Tier 1 CV follow-up",
        "",
        "Barcha hisoblar faqat UzUDT 5-fold validation'da bajarildi. "
        "Yangi final test baholashi yo'q.",
        "",
        "## DEPREL bo'yicha LAS hissasi",
        "",
        "Oldingi jadval `gold_upos_feats - form_only` edi: u POS va FEATS "
        "umumiy farqini ko'rsatgan, morphology hissasini alohida ajratmagan.",
    ]
    for key, title, metric_key in (
            ("pos_contribution", "FORM -> gold UPOS (POS hissasi)",
             "pos_contribution_pp"),
            ("morphology_contribution", "gold UPOS -> gold UPOS+FEATS (morfologiya hissasi)",
             "morphology_contribution_pp")):
        lines.extend([
            "",
            f"### {title}",
            "",
            "| DEPREL | Gap | Token | Pastki sharoit LAS | Yuqori sharoit LAS | Farq (pp) |",
            "|---|---:|---:|---:|---:|---:|",
        ])
        for row in report["rq2_deprel"][key]["top_10"]:
            if key == "pos_contribution":
                lower = row["form_las"]
                higher = row["gold_upos_las"]
            else:
                lower = row["gold_upos_las"]
                higher = row["gold_upos_feats_las"]
            lines.append(
                f"| {row['deprel']} | {row['sentences']} | {row['tokens']} | "
                f"{_pct(lower)} | {_pct(higher)} | {row[metric_key]:.2f} |"
            )

    reference = report["comparison_reference"]
    lines.extend([
        "",
        "## Exploratory: FEATS faktorlangan kirish",
        "",
        "Oldindan muzlatilmagan va baseline emas. Faqat gold UPOS bilan "
        "birga tanlangan FEATS kalitlari berildi; full FEATS satri bilan "
        "CV pooled UAS/LAS taqqoslandi.",
        "",
        "| Sharoit | Gap | Token | UAS | LAS | UAS - full (pp) | LAS - full (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| gold_upos_feats (to'liq FEATS) | "
        f"{reference['sentences']} | {reference['tokens']} | "
        f"{_pct(reference['uas'])} | {_pct(reference['las'])} | 0.00 | 0.00 |",
    ])
    for row in report["exploratory_conditions"]:
        lines.append(
            f"| {row['input']} | {row['sentences']} | {row['tokens']} | "
            f"{_pct(row['uas'])} | {_pct(row['las'])} | "
            f"{row['uas_difference_vs_full_feats_pp']:.2f} | "
            f"{row['las_difference_vs_full_feats_pp']:.2f} |"
        )
    lines.extend([
        "",
        "Full condition to'liq FEATS satri kalitidan foydalanadi. Qisman "
        "sharoitlar faqat ko'rsatilgan key'larni saqlaydi.",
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
    reports, posthoc, hashes = _load_input_reports()
    loader = V4DataLoader()
    report = cv_factorized_morphology(reports, posthoc, loader)
    report["input_report_hashes"] = hashes
    report["run_id"] = RUN_ID
    _write_report(
        report, args.output_dir, "tier1_cv_followup_v1", _followup_markdown(report))
    print("CV follow-up analysis completed; no final test was evaluated.")


if __name__ == "__main__":
    main()
