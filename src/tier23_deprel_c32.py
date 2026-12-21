"""Tier 2/3 CV DEPREL tahlili (C32): faqat tavsifiy.

Gold DEPREL asosiy yorlig'i (subtype'siz), PUNCT bilan; har yorliq uchun LAS va
UAS. O'tishlar: Stanza form_only -> gold_upos, gold_upos -> gold_upos_feats
(cfg03, seed 42-46 yig'indisi); UDPipe 1 gold_upos (cfg07) -> gold_upos_feats
(cfg08), x5; Tier 1 stat gold_upos -> gold_upos_feats faqat tavsifiy (CI yo'q).
Har yorliq uchun farq va gap darajasida paired percentile bootstrap 95% CI
(10 000, seed 42). p qiymat va Holm hisoblanmaydi. Test to'plamlari ochilmaydi.
"""

import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import tier23_stanza_cv_final as stanza_final
import tier23_udpipe_significance as udpipe_sig
from evaluation import SentenceCounts, _read_sentences, paired_bootstrap_ci
from make_inner_splits import POLICY_SHA256, sha256
from tier23_udpipe_cv_v2 import OUTPUT as UDPIPE_DIR, _load_manifest

OUTPUT = ROOT / "results" / "tier23" / "deprel_c32"
FOLDS = range(1, 6)
UDPIPE_SELECTED = {"form_only": "cfg07", "gold_upos": "cfg07", "gold_upos_feats": "cfg08"}
MIN_TOKENS = 30
RESAMPLES = 10_000
SEED = 42
METRICS = ("las", "uas")
TIER1_RUN = "tier1-v4-b6490ec03be4-seed42-fix1"
TIER1_DIR = ROOT / "results" / "baselines"
TIER1_FOLLOWUP = TIER1_DIR / "tier1_cv_followup_v1.json"
TIER1_COMMIT = "d83f801"
OLD_TABLE_COMMIT = "98cd11c"
OLD_TABLE_PATH = f"results/baselines/tier1_extended_analysis_{TIER1_RUN}.json"
OLD_TABLE_SHA256 = "e533446a545a0841d8907d335cf0f7f1d41a954e6d33e8f88ca7f72ccfa94e2c"
TRANSITIONS = (
    ("stanza", "form_only", "gold_upos", "Stanza: form_only -> gold_upos (UPOS hissasi)"),
    ("stanza", "gold_upos", "gold_upos_feats", "Stanza: gold_upos -> gold_upos_feats (FEATS hissasi)"),
    ("udpipe", "gold_upos", "gold_upos_feats", "UDPipe 1: gold_upos -> gold_upos_feats (FEATS hissasi)"),
)


def base(label):
    return label.split(":", 1)[0]


def gold_sentences(v4_manifest):
    sentences = []
    for fold in FOLDS:
        name = f"fold{fold}_valid.conllu"
        path = ROOT / "data" / "splits" / "v4" / name
        if sha256(path) != v4_manifest["files"][name]["sha256"]:
            raise ValueError(f"Fold validation SHA-256 mos emas: {name}")
        sentences.extend((fold, sentence) for sentence in _read_sentences(path))
    return sentences


def score_prediction(gold, prediction_path, breakdown):
    """Bir fit bashoratini gold fold gaplari bilan tokenma-token solishtiradi.

    Qaytaradi: har gap uchun {yorliq: [tokens, uas, las]} va chalkashlik Counter.
    Sanoqlar rasmiy evaluator ``deprel_base`` breakdown'iga teng bo'lishi shart.
    """
    system = _read_sentences(prediction_path)
    if len(system) != len(gold):
        raise ValueError(f"Gaplar soni mos emas: {prediction_path}")
    per_sentence, confusion, totals = [], Counter(), defaultdict(lambda: [0, 0, 0])
    for gold_sentence, system_sentence in zip(gold, system):
        if (gold_sentence.sent_id != system_sentence.sent_id
                or len(gold_sentence.tokens) != len(system_sentence.tokens)):
            raise ValueError(f"Gap/sent_id yoki token soni mos emas: {gold_sentence.sent_id}")
        counts = defaultdict(lambda: [0, 0, 0])
        for g, s in zip(gold_sentence.tokens, system_sentence.tokens):
            label, predicted = base(g.deprel), base(s.deprel)
            head_ok = g.head == s.head
            for target in (counts[label], totals[label]):
                target[0] += 1
                target[1] += head_ok
                target[2] += head_ok and label == predicted
            if label != predicted:
                confusion[(label, predicted)] += 1
        per_sentence.append(dict(counts))
    expected = {label: [row["tokens"], row["uas"]["correct"], row["las"]["correct"]]
                for label, row in breakdown.items()}
    if {label: list(value) for label, value in totals.items()} != expected:
        raise ValueError(f"Qayta hisob rasmiy deprel_base breakdown'iga mos emas: {prediction_path}")
    return per_sentence, confusion


def add_into(target, source, factor=1):
    for i, counts in enumerate(source):
        for label, values in counts.items():
            row = target[i].setdefault(label, [0, 0, 0])
            for j in range(3):
                row[j] += values[j] * factor


def stanza_counts(context, gold_by_fold):
    seeds, cfg = context["seeds"], context["selected_cfg"]
    counts, confusions = {}, {}
    for condition in ("form_only", "gold_upos", "gold_upos_feats"):
        merged, confusion = [], Counter()
        for fold in FOLDS:
            fold_rows = [dict() for _ in gold_by_fold[fold]]
            for seed in seeds:
                result = context["results"][f"fold{fold}-{condition}-cfg{cfg[condition]:02d}-seed{seed}"]
                prediction = ROOT / result["_result_dir"] / "heldout_prediction.conllu"
                if sha256(prediction) != result["prediction_sha256"]:
                    raise ValueError(f"Bashorat SHA-256 mos emas: {result['fit_id']}")
                rows, conf = score_prediction(
                    gold_by_fold[fold], prediction,
                    result["evaluation"]["breakdowns"]["deprel_base"]["all_tokens"])
                add_into(fold_rows, rows)
                confusion.update(conf)
            merged.extend(fold_rows)
        counts[condition], confusions[condition] = merged, confusion
    return counts, confusions


def udpipe_counts(v4_manifest, gold_by_fold, factor, conditions=("gold_upos", "gold_upos_feats")):
    summary_path, manifest_path = UDPIPE_DIR / "summary.json", UDPIPE_DIR / "manifest.json"
    selected = udpipe_sig.select_configurations(json.loads(summary_path.read_text(encoding="utf-8")))
    manifest = _load_manifest(manifest_path)
    _, _, sources = udpipe_sig.load_selected_scores(manifest, selected, v4_manifest)
    by_id = {source["fit_id"]: source for source in sources}
    counts, confusions, used = {}, {}, {}
    for condition in conditions:
        cfg = selected[condition]["configuration_id"]
        used[condition] = cfg
        merged, confusion = [], Counter()
        for fold in FOLDS:
            source = by_id[f"fold{fold}-{condition}-{cfg}-rep1"]
            result_path = ROOT / source["result"]
            prediction = result_path.parent / "heldout_prediction.conllu"
            if sha256(prediction) != source["prediction_sha256"]:
                raise ValueError(f"UDPipe bashorat SHA-256 mos emas: {source['fit_id']}")
            result = json.loads(result_path.read_text(encoding="utf-8"))
            rows, conf = score_prediction(
                gold_by_fold[fold], prediction,
                result["evaluation"]["breakdowns"]["deprel_base"]["all_tokens"])
            fold_rows = [dict() for _ in rows]
            add_into(fold_rows, rows, factor)
            merged.extend(fold_rows)
            confusion.update({pair: count * factor for pair, count in conf.items()})
        counts[condition], confusions[condition] = merged, confusion
    if used != {c: UDPIPE_SELECTED[c] for c in conditions}:
        raise ValueError(f"UDPipe tanlangan cfg C32 dagiga mos emas: {used}")
    inputs = {"summary_sha256": sha256(summary_path), "manifest_sha256": sha256(manifest_path),
              "selected": used}
    return counts, confusions, inputs


def label_scores(rows, label, sent_ids):
    out = []
    for sent_id, counts in zip(sent_ids, rows):
        tokens, uas, las = counts.get(label, (0, 0, 0))
        out.append(SentenceCounts(sent_id=sent_id, tokens=tokens, uas_correct=uas, las_correct=las,
                                  nonpunct_tokens=tokens, nonpunct_uas_correct=uas,
                                  nonpunct_las_correct=las))
    return out


def totals(rows, label):
    values = [0, 0, 0]
    for counts in rows:
        for j, value in enumerate(counts.get(label, (0, 0, 0))):
            values[j] += value
    return values


def transition_rows(counts, gold_tokens, sent_ids, labels):
    out = []
    for system, old, new, title in TRANSITIONS:
        rows = []
        for label in labels:
            before = label_scores(counts[system][old], label, sent_ids)
            after = label_scores(counts[system][new], label, sent_ids)
            tb, ta = totals(counts[system][old], label), totals(counts[system][new], label)
            row = {"deprel": label, "gold_tokens": gold_tokens[label]["tokens"],
                   "gold_sentences": gold_tokens[label]["sentences"]}
            for metric in METRICS:
                ci = paired_bootstrap_ci(after, before, metric=metric, scope="all",
                                         n_resamples=RESAMPLES, seed=SEED)
                index = 1 if metric == "uas" else 2
                row[metric] = {"from": tb[index] / tb[0], "to": ta[index] / ta[0],
                               "difference": ci["system_a_minus_b"],
                               "ci95_low": ci["ci_low"], "ci95_high": ci["ci_high"],
                               "n_sentences": ci["n_sentences"]}
                if abs(row[metric]["to"] - row[metric]["from"] - row[metric]["difference"]) > 1e-12:
                    raise ValueError(f"Farq nuqtaviy bahosi mos emas: {system} {label}")
            rows.append(row)
        rows.sort(key=lambda r: (-r["las"]["difference"], r["deprel"]))
        out.append({"system": system, "from": old, "to": new, "title": title, "rows": rows})
    return out


def confusion_top(confusions, limit=10):
    before, after = confusions["gold_upos"], confusions["gold_upos_feats"]
    rows = [{"gold": g, "predicted": p, "gold_upos": before[(g, p)], "gold_upos_feats": after[(g, p)],
             "change": after[(g, p)] - before[(g, p)]}
            for g, p in set(before) | set(after)]
    rows.sort(key=lambda r: (-abs(r["change"]), r["gold"], r["predicted"]))
    return rows[:limit]


def tier1_labels(gold_tokens):
    followup = json.loads(TIER1_FOLLOWUP.read_text(encoding="utf-8"))
    hashes = followup["input_report_hashes"]
    rates, inputs = {}, {}
    for condition in ("form_only", "gold_upos", "gold_upos_feats"):
        # Joriy fayl 518c4d8 da faqat code_sha256 maydoni bo'yicha o'zgargan; follow-up
        # qayd etgan SHA-256 TIER1_COMMIT dagi versiyaga tegishli. O'sha versiya
        # o'qiladi va uning cv_validation qismi joriy fayl bilan tengligi tekshiriladi.
        path = TIER1_DIR / f"tier1_stat_{condition}_{TIER1_RUN}.json"
        raw = git_blob(TIER1_COMMIT, path.relative_to(ROOT).as_posix())
        digest = hashlib.sha256(raw).hexdigest()
        if digest != hashes[f"stat_{condition}"]["sha256"]:
            raise ValueError(f"Tier 1 stat hisoboti follow-up'dagi SHA-256 ga mos emas: {condition}")
        report = json.loads(raw.decode("utf-8"))
        current = json.loads(path.read_text(encoding="utf-8"))
        if current["cv_validation"] != report["cv_validation"]:
            raise ValueError(f"Tier 1 cv_validation joriy fayl bilan farq qiladi: {condition}")
        inputs[condition] = {"commit": TIER1_COMMIT, "sha256": digest,
                             "current_file_sha256": sha256(path),
                             "current_cv_validation_identical": True}
        runs = report["cv_validation"]["fold_runs"]
        if report["run_id"] != TIER1_RUN or sorted(run["fold"] for run in runs) != list(FOLDS):
            raise ValueError(f"Tier 1 run yoki foldlar mos emas: {condition}")
        summed = defaultdict(lambda: [0, 0, 0])
        for run in runs:
            for label, row in run["evaluation"]["breakdowns"]["deprel_base"]["all_tokens"].items():
                summed[label][0] += row["tokens"]
                summed[label][1] += row["uas"]["correct"]
                summed[label][2] += row["las"]["correct"]
        if {label: value[0] for label, value in summed.items()} != \
                {label: value["tokens"] for label, value in gold_tokens.items()}:
            raise ValueError(f"Tier 1 yorliq token sonlari gold bilan mos emas: {condition}")
        rates[condition] = {label: {"uas": v[1] / v[0], "las": v[2] / v[0]} for label, v in summed.items()}
    return rates, inputs


def git_blob(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT,
                          capture_output=True, check=True).stdout


def old_tier1_table():
    raw = git_blob(OLD_TABLE_COMMIT, OLD_TABLE_PATH)
    if hashlib.sha256(raw).hexdigest() != OLD_TABLE_SHA256:
        raise ValueError("Avvalgi Tier 1 post-hoc JSON SHA-256 mos emas.")
    return json.loads(raw.decode("utf-8"))["cv_morphology"]["deprel_las"]["top_10"]


def attribution(old_rows, tier1, stanza_rates, udpipe_rates):
    out = []
    for old in old_rows:
        label = old["deprel"]
        t = {c: tier1[c][label]["las"] for c in tier1}
        if (abs(t["form_only"] - old["stat_form_only_las"]) > 1e-12
                or abs(t["gold_upos"] - old["stat_gold_upos_las"]) > 1e-12
                or abs(t["gold_upos_feats"] - old["stat_gold_upos_feats_las"]) > 1e-12
                or abs(100 * (t["gold_upos_feats"] - t["form_only"]) - old["feats_minus_form_pp"]) > 1e-9):
            raise ValueError(f"Avvalgi jadval qiymati Tier 1 breakdown'iga mos emas: {label}")
        out.append({
            "deprel": label, "tokens": old["tokens"],
            "tier1_form_las": t["form_only"], "tier1_gold_upos_las": t["gold_upos"],
            "tier1_gold_upos_feats_las": t["gold_upos_feats"],
            "tier1_total_pp_old_table": 100 * (t["gold_upos_feats"] - t["form_only"]),
            "tier1_upos_contribution_pp": 100 * (t["gold_upos"] - t["form_only"]),
            "tier1_feats_contribution_pp": 100 * (t["gold_upos_feats"] - t["gold_upos"]),
            "stanza_upos_contribution_pp": 100 * (stanza_rates["gold_upos"][label] - stanza_rates["form_only"][label]),
            "stanza_feats_contribution_pp": 100 * (stanza_rates["gold_upos_feats"][label] - stanza_rates["gold_upos"][label]),
            "udpipe_feats_contribution_pp": 100 * (udpipe_rates["gold_upos_feats"][label] - udpipe_rates["gold_upos"][label]),
        })
    return out


def markdown(report):
    pct = lambda v: f"{100 * v:.2f}"
    pp = lambda v: f"{100 * v:+.2f}"
    lines = [
        "# Tier 2/3 CV: DEPREL tahlili (C32)", "",
        "- Ma'lumot: V4 besh fold validation (CV), gold DEPREL asosiy yorlig'i (subtype'siz), PUNCT bilan.",
        "- Stanza cfg03: har gapda seed 42-46 yig'indisi; UDPipe 1 cv_v2 (gold_upos cfg07, gold_upos_feats cfg08) x5.",
        "  Farqlar seed o'rtachasi shkalasida, foiz punktda.",
        "- 95% CI: gap darajasida paired percentile bootstrap (10 000 takror, seed 42), shu yorliqli gold",
        "  tokeni bor gaplar ustida.",
        "- **Bu faqat tavsifiy tahlil: p qiymat va Holm tuzatishi hisoblanmagan, chunki taqqoslashlar soni",
        "  juda ko'p. CI 0 ni kesmasligi ahamiyatlilik da'vosi sifatida talqin qilinmasin.**",
        f"- Asosiy jadvallarda gold'da kamida {MIN_TOKENS} tokenli yorliqlar; qolganlari \"kam namunali\" ro'yxatda.",
        "- Konfiguratsiyalar shu CV bo'yicha tanlangan; bu tanlovdan keyingi CV tahlili. Test to'plamlari ochilmadi.",
        f"- Har fit uchun tokenlardan qayta hisoblangan yorliq sanoqlari rasmiy evaluator breakdown'iga teng"
        f" ({report['verification']['fits_checked']} fit).", "",
    ]
    for block in report["transitions"]:
        lines += [f"## {block['title']}", "",
                  "| DEPREL | Token | Gap | LAS oldin | LAS keyin | LAS farq (pp) | 95% CI | UAS oldin | UAS keyin | UAS farq (pp) | 95% CI |",
                  "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|"]
        for row in block["rows"]:
            las, uas = row["las"], row["uas"]
            lines.append(
                f"| {row['deprel']} | {row['gold_tokens']} | {row['gold_sentences']} | {pct(las['from'])} | {pct(las['to'])} | "
                f"{pp(las['difference'])} | [{pp(las['ci95_low'])}, {pp(las['ci95_high'])}] | "
                f"{pct(uas['from'])} | {pct(uas['to'])} | {pp(uas['difference'])} | "
                f"[{pp(uas['ci95_low'])}, {pp(uas['ci95_high'])}] |")
        lines.append("")
    lines += ["## FEATS hissasi: Stanza, UDPipe va Tier 1 (gold_upos -> gold_upos_feats)", "",
              "Tier 1 `stat` faqat tavsifiy taqqoslash uchun (bitta run, CI yo'q). Manba: commit"
              f" `{TIER1_COMMIT}` dagi stat hisobotlari (follow-up qayd etgan SHA-256 ga mos); joriy fayllar"
              " `518c4d8` da faqat `code_sha256` maydonida farq qiladi, `cv_validation` qismi teng.", "",
              "| DEPREL | Token | Stanza LAS | UDPipe LAS | Tier 1 LAS | Stanza UAS | UDPipe UAS | Tier 1 UAS |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in report["feats_comparison"]:
        lines.append(
            f"| {row['deprel']} | {row['tokens']} | {pp(row['stanza']['las'])} | {pp(row['udpipe']['las'])} | "
            f"{pp(row['tier1']['las'])} | {pp(row['stanza']['uas'])} | {pp(row['udpipe']['uas'])} | {pp(row['tier1']['uas'])} |")
    for system, title in (("stanza", "Stanza (5 seed yig'indisi)"), ("udpipe", "UDPipe 1 (x5)")):
        lines += ["", f"## FEATS qo'shilganda eng ko'p o'zgargan yorliq chalkashliklari: {title}", "",
                  "Bashorat asosiy yorlig'i gold'dan farq qiladigan tokenlar (head hisobga olinmaydi). "
                  "Sanoqlar 5 run shkalasida; bir run o'rtachasi uchun 5 ga bo'ling. "
                  "Manfiy o'zgarish — xato kamaygan.", "",
                  "| Gold -> bashorat | gold_upos | gold_upos_feats | O'zgarish |", "|---|---:|---:|---:|"]
        for row in report["confusions"][system]:
            lines.append(f"| {row['gold']} -> {row['predicted']} | {row['gold_upos']} | {row['gold_upos_feats']} | {row['change']:+d} |")
    lines += ["", "## Tier 1 post-hoc jadvalidagi o'sishlar qaysi o'tishga tegishli", "",
              f"Avvalgi top-10 jadval (commit `{OLD_TABLE_COMMIT}`, `{OLD_TABLE_PATH}`) `gold_upos_feats - form_only`",
              "umumiy LAS farqi edi. Quyida u UPOS hissasi (gold_upos - form_only) va FEATS hissasiga",
              "(gold_upos_feats - gold_upos) ajratilgan; yig'indisi avvalgi qiymatga teng. Taqqoslash uchun",
              "Stanza va UDPipe hissalari ham berilgan (pp).", "",
              "| DEPREL | Token | Tier 1 jami (avvalgi jadval) | Tier 1 UPOS hissasi | Tier 1 FEATS hissasi | Asosan | Stanza UPOS | Stanza FEATS | UDPipe FEATS |",
              "|---|---:|---:|---:|---:|---|---:|---:|---:|"]
    for row in report["tier1_attribution"]:
        upos, feats = row["tier1_upos_contribution_pp"], row["tier1_feats_contribution_pp"]
        main = "FEATS" if feats > upos else "UPOS"
        lines.append(
            f"| {row['deprel']} | {row['tokens']} | {row['tier1_total_pp_old_table']:+.2f} | {upos:+.2f} | {feats:+.2f} | {main} | "
            f"{row['stanza_upos_contribution_pp']:+.2f} | {row['stanza_feats_contribution_pp']:+.2f} | "
            f"{row['udpipe_feats_contribution_pp']:+.2f} |")
    lines += ["", f"## Kam namunali yorliqlar (gold'da {MIN_TOKENS} tokendan kam; jadvallarga kiritilmagan)", "",
              "| DEPREL | Token | Gap |", "|---|---:|---:|"]
    for row in report["low_sample_labels"]:
        lines.append(f"| {row['deprel']} | {row['tokens']} | {row['sentences']} |")
    return "\n".join(lines) + "\n"


def main():
    json_path, md_path = OUTPUT / "deprel.json", OUTPUT / "deprel.md"
    if json_path.exists() or md_path.exists():
        raise FileExistsError("DEPREL natijasi allaqachon mavjud; ustidan yozilmaydi.")
    context = stanza_final.main(write=False)
    seeds = context["seeds"]
    gold = gold_sentences(context["v4_manifest"])
    gold_by_fold = {fold: [s for f, s in gold if f == fold] for fold in FOLDS}
    sent_ids = [s.sent_id for _, s in gold]
    gold_tokens = defaultdict(lambda: {"tokens": 0, "sentences": 0})
    for _, sentence in gold:
        labels = Counter(base(t.deprel) for t in sentence.tokens)
        for label, count in labels.items():
            gold_tokens[label]["tokens"] += count
            gold_tokens[label]["sentences"] += 1
    gold_tokens = dict(gold_tokens)

    stanza, stanza_conf = stanza_counts(context, gold_by_fold)
    udpipe, udpipe_conf, udpipe_inputs = udpipe_counts(context["v4_manifest"], gold_by_fold, len(seeds))
    counts = {"stanza": stanza, "udpipe": udpipe}
    for system in counts:
        for condition, rows in counts[system].items():
            for label, info in gold_tokens.items():
                if totals(rows, label)[0] != len(seeds) * info["tokens"]:
                    raise ValueError(f"Token sanog'i mos emas: {system} {condition} {label}")

    labels = sorted(label for label, info in gold_tokens.items() if info["tokens"] >= MIN_TOKENS)
    low = sorted(({"deprel": label, **info} for label, info in gold_tokens.items()
                  if info["tokens"] < MIN_TOKENS), key=lambda r: (-r["tokens"], r["deprel"]))
    transitions = transition_rows(counts, gold_tokens, sent_ids, labels)

    def rates(rows_by_condition):
        return {condition: {label: totals(rows, label)[2] / totals(rows, label)[0]
                            for label in gold_tokens}
                for condition, rows in rows_by_condition.items()}
    tier1, tier1_inputs = tier1_labels(gold_tokens)
    by_key = {(b["system"], b["from"]): {r["deprel"]: r for r in b["rows"]} for b in transitions}
    feats_comparison = []
    for label in sorted(labels, key=lambda l: (-gold_tokens[l]["tokens"], l)):
        stanza_row, udpipe_row = by_key[("stanza", "gold_upos")][label], by_key[("udpipe", "gold_upos")][label]
        feats_comparison.append({
            "deprel": label, "tokens": gold_tokens[label]["tokens"],
            "stanza": {m: stanza_row[m]["difference"] for m in METRICS},
            "udpipe": {m: udpipe_row[m]["difference"] for m in METRICS},
            "tier1": {m: tier1["gold_upos_feats"][label][m] - tier1["gold_upos"][label][m] for m in METRICS},
        })
    old_rows = old_tier1_table()
    report = {
        "run_id": "tier23-deprel-c32", "decision": "C32", "policy_sha256": POLICY_SHA256,
        "scope": "V4 five-fold CV validation only; gold base DEPREL; punctuation included",
        "descriptive_only": True,
        "no_p_values_or_holm": "Too many comparisons; only differences and bootstrap CIs are reported.",
        "post_selection_exploratory": True,
        "method": {"confidence_interval": "paired sentence-level percentile bootstrap over sentences "
                                          "containing the gold label", "resamples": RESAMPLES,
                   "seed": SEED, "min_gold_tokens": MIN_TOKENS,
                   "stanza": f"cfg03; per-sentence sum over seeds {seeds}",
                   "udpipe": f"cv_v2 selected cfg, single replicate x{len(seeds)}",
                   "tier1": f"{TIER1_RUN} stat, descriptive only, no CI",
                   "confusion": "tokens whose predicted base DEPREL differs from gold (head ignored)"},
        "inputs": {"stanza_final_summary": context["summary"]["inputs"],
                   "udpipe": udpipe_inputs, "tier1_stat_sha256": tier1_inputs,
                   "tier1_old_table": {"commit": OLD_TABLE_COMMIT, "path": OLD_TABLE_PATH,
                                       "sha256": OLD_TABLE_SHA256}},
        "verification": {"fits_checked": 15 * len(seeds) + 10,
                         "recomputed_counts_equal_official_breakdowns": True,
                         "gold_sentences": len(gold), "gold_tokens": sum(len(s.tokens) for _, s in gold)},
        "transitions": transitions,
        "feats_comparison": feats_comparison,
        "confusions": {"stanza": confusion_top(stanza_conf), "udpipe": confusion_top(udpipe_conf)},
        "tier1_attribution": attribution(old_rows, tier1, rates(stanza), rates(udpipe)),
        "low_sample_labels": low,
        "final_test_access": False,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with md_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    print(markdown(report))


if __name__ == "__main__":
    main()
