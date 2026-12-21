"""Tier 2/3 CV: Stanza va UDPipe 1 juftlangan ahamiyatlilik testlari (C31).

Birlik — V4 fold validation gaplari (5 fold birlashtirilgan). Stanza: tanlangan
cfg03, har gap uchun seed 42-46 bo'yicha to'g'ri tokenlar yig'indisi. UDPipe 1:
cv_v2 da tanlangan cfg, yagona takror qiymati x5. Maxraj ikkala tomonda
5 x tokens, shuning uchun farqlar seed o'rtachasi shkalasida chiqadi.
RQ2 interaksiyasi: d_i = (S_feats - S_upos) - (U_feats - U_upos);
a = S_feats + U_upos, b = S_upos + U_feats (a - b = d_i).
Holm: 6 taqqoslash x LAS/UAS = 12 p qiymatdan iborat bitta oila.
Test to'plamlari ochilmaydi.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import tier23_stanza_cv_final as stanza_final
import tier23_udpipe_significance as udpipe_sig
from evaluation import (
    OFFICIAL_EVALUATOR_SHA256,
    SentenceCounts,
    _read_sentences,
    paired_bootstrap_ci,
    paired_randomization_test,
)
from make_inner_splits import POLICY_SHA256, sha256
from tier1_posthoc import _holm_adjust
from tier23_udpipe_cv_v2 import OUTPUT as UDPIPE_DIR, _load_manifest

OUTPUT = ROOT / "results" / "tier23" / "cv_significance_c31"
CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
UDPIPE_EXPECTED = {"form_only": "cfg07", "gold_upos": "cfg07", "gold_upos_feats": "cfg08"}
RESAMPLES = 10_000
SEED = 42
METRICS = ("las", "uas")
COUNT_FIELDS = ("uas_correct", "las_correct", "nonpunct_uas_correct", "nonpunct_las_correct")
COMPARISONS = (
    ("stanza_form_to_upos", "Stanza: gold_upos - form_only"),
    ("stanza_upos_to_feats", "Stanza: gold_upos_feats - gold_upos"),
    ("form_only_stanza_vs_udpipe", "form_only: Stanza - UDPipe"),
    ("gold_upos_stanza_vs_udpipe", "gold_upos: Stanza - UDPipe"),
    ("gold_upos_feats_stanza_vs_udpipe", "gold_upos_feats: Stanza - UDPipe"),
    ("rq2_interaction", "(Stanza feats-upos) - (UDPipe feats-upos)"),
)


def scale(rows, factor):
    """UDPipe yagona takrorini seedlar soniga ko'paytirish (barcha sanoqlar)."""
    return [SentenceCounts(sent_id=r.sent_id, tokens=r.tokens * factor,
                           nonpunct_tokens=r.nonpunct_tokens * factor,
                           **{field: getattr(r, field) * factor for field in COUNT_FIELDS})
            for r in rows]


def sum_seeds(seed_rows):
    """Bir xil gaplar ro'yxatlarini seedlar bo'yicha yig'adi (tokenlar ham yig'iladi)."""
    first = seed_rows[0]
    for rows in seed_rows[1:]:
        if [(r.sent_id, r.tokens, r.nonpunct_tokens) for r in rows] != \
                [(r.sent_id, r.tokens, r.nonpunct_tokens) for r in first]:
            raise ValueError("Seedlar orasida gap/sent_id tartibi yoki token soni farq qiladi.")
    return [SentenceCounts(sent_id=row.sent_id,
                           tokens=sum(rows[i].tokens for rows in seed_rows),
                           nonpunct_tokens=sum(rows[i].nonpunct_tokens for rows in seed_rows),
                           **{field: sum(getattr(rows[i], field) for rows in seed_rows)
                              for field in COUNT_FIELDS})
            for i, row in enumerate(first)]


def interaction_pair(s_feats, s_upos, u_feats, u_upos):
    """a = S_feats + U_upos, b = S_upos + U_feats; maxraj o'zgarmaydi (5 x tokens)."""
    lists = (s_feats, s_upos, u_feats, u_upos)
    keys = [[(r.sent_id, r.tokens, r.nonpunct_tokens) for r in rows] for rows in lists]
    if any(key != keys[0] for key in keys[1:]):
        raise ValueError("Interaksiya uchun gaplar ro'yxati mos emas.")

    def combine(x, y):
        return [SentenceCounts(sent_id=p.sent_id, tokens=p.tokens, nonpunct_tokens=p.nonpunct_tokens,
                               **{field: getattr(p, field) + getattr(q, field) for field in COUNT_FIELDS})
                for p, q in zip(x, y)]
    return combine(s_feats, u_upos), combine(s_upos, u_feats)


def stanza_scores(results, seeds, selected_cfg):
    scores = {}
    for condition in CONDITIONS:
        cfg = f"cfg{selected_cfg[condition]:02d}"
        combined = []
        for fold in stanza_final.FOLDS:
            per_seed = []
            for seed in seeds:
                result = results[f"fold{fold}-{condition}-{cfg}-seed{seed}"]
                evaluation = result["evaluation"]
                rows = [SentenceCounts(**row) for row in evaluation["sentence_scores"]]
                primary = evaluation["primary_official_punct_included"]
                if (len(rows) != evaluation["corpus"]["sentences"]
                        or sum(r.tokens for r in rows) != evaluation["corpus"]["tokens"]
                        or sum(r.uas_correct for r in rows) != primary["UAS"]["correct"]
                        or sum(r.las_correct for r in rows) != primary["LAS"]["correct"]
                        or evaluation["official_evaluator"]["sha256"] != OFFICIAL_EVALUATOR_SHA256):
                    raise ValueError(f"Stanza gap sanoqlari mos emas: {result['fit_id']}")
                per_seed.append(rows)
            combined.extend(sum_seeds(per_seed))
        scores[condition] = combined
    return scores


def gold_order(v4_manifest):
    order = []
    for fold in stanza_final.FOLDS:
        name = f"fold{fold}_valid.conllu"
        path = ROOT / "data" / "splits" / "v4" / name
        if sha256(path) != v4_manifest["files"][name]["sha256"]:
            raise ValueError(f"Fold validation SHA-256 mos emas: {name}")
        order.extend((s.sent_id, len(s.tokens)) for s in _read_sentences(path))
    return order


def check_order(stanza, udpipe, order, factor):
    expected = [(sent_id, tokens * factor) for sent_id, tokens in order]
    for condition in CONDITIONS:
        for name, rows in (("Stanza", stanza[condition]), ("UDPipe", udpipe[condition])):
            if [(r.sent_id, r.tokens) for r in rows] != expected:
                raise ValueError(f"{name} {condition}: gap/sent_id tartibi oltin fold tartibiga mos emas.")
        if ([(r.sent_id, r.nonpunct_tokens) for r in stanza[condition]]
                != [(r.sent_id, r.nonpunct_tokens) for r in udpipe[condition]]):
            raise ValueError(f"{condition}: PUNCTsiz token soni parserlar orasida farq qiladi.")
    return {"sentences": len(order), "tokens": sum(t for _, t in order),
            "identical_sent_id_order": True}


def pairs(stanza, udpipe):
    return {
        "stanza_form_to_upos": (stanza["gold_upos"], stanza["form_only"]),
        "stanza_upos_to_feats": (stanza["gold_upos_feats"], stanza["gold_upos"]),
        "form_only_stanza_vs_udpipe": (stanza["form_only"], udpipe["form_only"]),
        "gold_upos_stanza_vs_udpipe": (stanza["gold_upos"], udpipe["gold_upos"]),
        "gold_upos_feats_stanza_vs_udpipe": (stanza["gold_upos_feats"], udpipe["gold_upos_feats"]),
        "rq2_interaction": interaction_pair(stanza["gold_upos_feats"], stanza["gold_upos"],
                                            udpipe["gold_upos_feats"], udpipe["gold_upos"]),
    }


def rate(rows, metric, scope):
    total = sum(r.tokens if scope == "all" else r.nonpunct_tokens for r in rows)
    field = f"{metric}_correct" if scope == "all" else f"nonpunct_{metric}_correct"
    return sum(getattr(r, field) for r in rows) / total


def calculate(pair_sets):
    rows = []
    for key, label in COMPARISONS:
        a, b = pair_sets[key]
        for metric in METRICS:
            ci = paired_bootstrap_ci(a, b, metric=metric, scope="all",
                                     n_resamples=RESAMPLES, seed=SEED)
            test = paired_randomization_test(a, b, metric=metric, scope="all",
                                             n_resamples=RESAMPLES, seed=SEED)
            if ci["system_a_minus_b"] != test["system_a_minus_b"]:
                raise ValueError(f"Bootstrap va randomization nuqtaviy bahosi farq qiladi: {key}")
            row = {"comparison": key, "label": label, "metric": metric.upper(),
                   "difference": ci["system_a_minus_b"],
                   "ci95_low": ci["ci_low"], "ci95_high": ci["ci_high"],
                   "p_value": test["p_value_two_sided"], "n_sentences": ci["n_sentences"]}
            if key != "rq2_interaction":
                row["a"], row["b"] = rate(a, metric, "all"), rate(b, metric, "all")
            rows.append(row)
    for row, adjusted in zip(rows, _holm_adjust([r["p_value"] for r in rows])):
        row["p_holm"] = adjusted
    descriptive = []
    for key, label in COMPARISONS:
        a, b = pair_sets[key]
        for metric in METRICS:
            descriptive.append({"comparison": key, "label": label,
                                "metric": f"{metric.upper()} without PUNCT",
                                "difference": rate(a, metric, "without_punct") - rate(b, metric, "without_punct")})
    return rows, descriptive


def markdown(report):
    pp = lambda value: f"{100 * value:+.2f}"
    lines = [
        "# Tier 2/3 CV: Stanza va UDPipe 1 juftlangan ahamiyatlilik testlari (C31)", "",
        "- Birlik: V4 besh fold validation gaplari, juftlangan; PUNCT bilan tokenlar.",
        "- Stanza: cfg03, har gap uchun seed 42-46 to'g'ri tokenlar yig'indisi. UDPipe 1: cv_v2 tanlangan",
        "  cfg (form_only cfg07, gold_upos cfg07, gold_upos_feats cfg08), qiymat x5. Maxraj 5 x tokens,",
        "  shuning uchun farq seed o'rtachasi shkalasida (foiz punkt).",
        "- RQ2 interaksiyasi: d_i = (S_feats - S_upos) - (U_feats - U_upos).",
        "- 95% CI: gap darajasida paired percentile bootstrap; p: ikki tomonlama paired randomization",
        "  (+1 tuzatish). Har usul 10 000 takror, seed 42.",
        "- Holm: 12 ta p (6 taqqoslash x LAS/UAS) bitta oila. PUNCTsiz farqlar faqat tavsifiy.",
        "- Konfiguratsiyalar shu CV bo'yicha tanlangan; bu tanlovdan keyingi CV tahlili. Test to'plamlari ochilmadi.",
        f"- Gaplar: {report['order_check']['sentences']}, tokenlar (bir takror): {report['order_check']['tokens']}.",
        "", "| # | Taqqoslash | Metrika | A | B | Farq (pp) | 95% CI (pp) | p | Holm p |",
        "|---:|---|---|---:|---:|---:|---|---:|---:|",
    ]
    index = {key: number for number, (key, _) in enumerate(COMPARISONS, 1)}
    for row in report["comparisons"]:
        a = f"{100 * row['a']:.2f}" if "a" in row else "-"
        b = f"{100 * row['b']:.2f}" if "b" in row else "-"
        lines.append(
            f"| {index[row['comparison']]} | {row['label']} | {row['metric']} | {a} | {b} | {pp(row['difference'])} | "
            f"[{pp(row['ci95_low'])}, {pp(row['ci95_high'])}] | {row['p_value']:.6g} | {row['p_holm']:.6g} |")
    lines += ["", "## PUNCTsiz farqlar (tavsifiy, test qilinmagan)", "",
              "| # | Taqqoslash | Metrika | Farq (pp) |", "|---:|---|---|---:|"]
    for row in report["descriptive_without_punct"]:
        lines.append(f"| {index[row['comparison']]} | {row['label']} | {row['metric']} | {pp(row['difference'])} |")
    return "\n".join(lines) + "\n"


def main():
    json_path, markdown_path = OUTPUT / "significance.json", OUTPUT / "significance.md"
    if json_path.exists() or markdown_path.exists():
        raise FileExistsError("Ahamiyatlilik natijasi allaqachon mavjud; ustidan yozilmaydi.")
    context = stanza_final.main(write=False)
    final_summary_path = stanza_final.OUTPUT / "summary.json"
    final_summary = json.loads(final_summary_path.read_text(encoding="utf-8"))
    if final_summary["results"] != context["summary"]["results"]:
        raise ValueError("Saqlangan 5 seedlik xulosa joriy hisobga mos emas.")
    seeds = context["seeds"]
    stanza = stanza_scores(context["results"], seeds, context["selected_cfg"])
    for row in final_summary["results"]:
        per_seed = row["per_seed_pooled"].values()
        summed = stanza[row["condition"]]
        if (sum(r.las_correct for r in summed) != sum(item["las_correct"] for item in per_seed)
                or sum(r.uas_correct for r in summed) != sum(item["uas_correct"] for item in per_seed)):
            raise ValueError(f"Stanza gap yig'indisi pooled qiymatga mos emas: {row['condition']}")

    udpipe_manifest_path = UDPIPE_DIR / "manifest.json"
    udpipe_summary_path = UDPIPE_DIR / "summary.json"
    udpipe_summary = json.loads(udpipe_summary_path.read_text(encoding="utf-8"))
    selected = udpipe_sig.select_configurations(udpipe_summary)
    if {c: selected[c]["configuration_id"] for c in CONDITIONS} != UDPIPE_EXPECTED:
        raise ValueError("UDPipe tanlangan cfg C31 dagiga mos emas.")
    udpipe_raw, _, udpipe_sources = udpipe_sig.load_selected_scores(
        _load_manifest(udpipe_manifest_path), selected, context["v4_manifest"])
    udpipe = {c: scale(udpipe_raw[c], len(seeds)) for c in CONDITIONS}

    order_check = check_order(stanza, udpipe, gold_order(context["v4_manifest"]), len(seeds))
    comparisons, descriptive = calculate(pairs(stanza, udpipe))
    report = {
        "run_id": "tier23-cv-significance-c31", "decision": "C31",
        "policy_sha256": POLICY_SHA256,
        "scope": "V4 five-fold CV validation only; punctuation included",
        "post_selection_exploratory": True,
        "method": {
            "confidence_interval": "paired sentence-level percentile bootstrap",
            "p_value": "two-sided paired sentence-level randomization, plus-one correction",
            "functions": "src/evaluation.py paired_bootstrap_ci, paired_randomization_test",
            "resamples": RESAMPLES, "seed": SEED, "confidence": 0.95,
            "holm_family": "12 p-values: 6 comparisons x LAS and UAS (punctuation included)",
            "stanza": f"cfg03; per-sentence sum over seeds {seeds}",
            "udpipe": "cv_v2 selected cfg, single replicate x" + str(len(seeds)),
            "denominator": f"{len(seeds)} x tokens on both sides",
            "interaction": "a = S_feats + U_upos, b = S_upos + U_feats",
            "without_punct": "descriptive point differences only",
        },
        "inputs": {
            "stanza_final_summary_sha256": sha256(final_summary_path),
            "udpipe_manifest_sha256": sha256(udpipe_manifest_path),
            "udpipe_summary_sha256": sha256(udpipe_summary_path),
            "v4_manifest_sha256": context["summary"]["inputs"]["v4_manifest_sha256"],
            "udpipe_selected_fits": udpipe_sources,
        },
        "udpipe_selected_configurations": UDPIPE_EXPECTED,
        "order_check": order_check,
        "comparisons": comparisons,
        "descriptive_without_punct": descriptive,
        "final_test_access": False,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with markdown_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    print(markdown(report))


if __name__ == "__main__":
    main()
