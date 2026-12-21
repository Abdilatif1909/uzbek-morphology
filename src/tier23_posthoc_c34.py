"""C34 post-hoc: UPOS+FEATS imzosi va FEATS kalit=qiymat train'da uchraganligi bo'yicha LAS.

Faqat C33 da saqlangan bashoratlar (results/tier23/final_test/predictions, SHA-256
final_test.json bilan tekshiriladi) va gold fayllar ishlatiladi. Yangi o'qitish,
tuning yoki model tanlash yo'q. Talqin yo'q: faqat sanoq, LAS va 95% bootstrap CI.

"Train" — yakuniy modellar o'qitilgan final_train.conllu (435 gap; C33). Imzo uchun
to'liq UzUDT train (483 gap) bo'yicha ham guruh hajmlari beriladi.
LAS: HEAD to'g'ri va asosiy DEPREL (":" gacha) to'g'ri (rasmiy LAS bilan bir xil).
Stanza: 5 seed yig'indisi (maxraj 5 x token). CI: guruh tokenlari bor gaplar
bo'yicha percentile bootstrap, 10 000 takror, numpy default_rng(42); farq CI juftlangan.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from make_inner_splits import POLICY_SHA256, sha256

FINAL_JSON = ROOT / "results" / "tier23" / "final_test" / "final_test.json"
FINAL_JSON_COMMIT = "dfd8ec5"
INNER_MANIFEST = ROOT / "data" / "splits" / "v4_internal_dev_final" / "manifest.json"
INNER_MANIFEST_SHA256 = "7e9e9a53b8f8d2a838ca76795cf439cb5e5864dae3b12d8d644d6d38d6c7736f"
V4_MANIFEST = ROOT / "data" / "splits" / "v4" / "manifest.json"
OUTPUT = ROOT / "results" / "tier23" / "posthoc_c34"
DATASETS = {"ut_500": ("ut_test.conllu", "ut_lower"), "uzudt_197": ("uzudt_test.conllu", "uzudt_lower")}
SEEDS = (42, 43, 44, 45, 46)
SYSTEMS = {
    ("stanza", "gold_upos"): [f"stanza-gold_upos-cfg03-seed{s}" for s in SEEDS],
    ("stanza", "gold_upos_feats"): [f"stanza-gold_upos_feats-cfg03-seed{s}" for s in SEEDS],
    ("udpipe", "gold_upos"): ["udpipe-gold_upos-cfg07"],
    ("udpipe", "gold_upos_feats"): ["udpipe-gold_upos_feats-cfg08"],
}
RESAMPLES = 10_000
SEED = 42


def read_conllu(path):
    sentences, current, sent_id = [], [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("# sent_id ="):
            sent_id = line.split("=", 1)[1].strip()
        elif not line.strip():
            if current:
                sentences.append((sent_id, current))
            current, sent_id = [], None
        elif not line.startswith("#"):
            cols = line.split("\t")
            if cols[0].isdigit():
                current.append({"upos": cols[3], "feats": cols[5], "head": int(cols[6]),
                                "deprel": cols[7].split(":", 1)[0], "form": cols[1]})
    if current:
        sentences.append((sent_id, current))
    return sentences


def feature_pairs(feats):
    return [] if feats == "_" else [tuple(part.split("=", 1)) for part in feats.split("|")]


def train_inventory(path):
    signatures, pairs, keys, strings = set(), set(), set(), set()
    for _, tokens in read_conllu(path):
        for t in tokens:
            signatures.add((t["upos"], t["feats"]))
            strings.add(t["feats"])
            for k, v in feature_pairs(t["feats"]):
                pairs.add((k, v))
                keys.add(k)
    return {"signatures": signatures, "pairs": pairs, "keys": keys, "feats_strings": strings}


def check_inputs():
    final = json.loads(FINAL_JSON.read_text(encoding="utf-8"))
    if final["mode"] != "final_test" or final["policy_sha256"] != POLICY_SHA256:
        raise ValueError("final_test.json C33 haqiqiy rejim natijasi emas.")
    v4 = json.loads(V4_MANIFEST.read_text(encoding="utf-8"))
    if sha256(V4_MANIFEST) != final["inputs"]["v4_manifest_sha256"]:
        raise ValueError("V4 manifest SHA-256 mos emas.")
    if sha256(INNER_MANIFEST) != INNER_MANIFEST_SHA256:
        raise ValueError("Ichki dev manifest SHA-256 mos emas.")
    inner = json.loads(INNER_MANIFEST.read_text(encoding="utf-8"))
    train_path = INNER_MANIFEST.parent / inner["train"]["filename"]
    if sha256(train_path) != inner["train"]["sha256"]:
        raise ValueError("final_train SHA-256 mos emas.")
    full_train = V4_MANIFEST.parent / "uzudt_train.conllu"
    if sha256(full_train) != v4["files"]["uzudt_train.conllu"]["sha256"]:
        raise ValueError("uzudt_train SHA-256 mos emas.")
    gold = {}
    for dataset, (name, _) in DATASETS.items():
        path = V4_MANIFEST.parent / name
        if sha256(path) != v4["files"][name]["sha256"] or final["sources"][dataset.split("_")[0]]["sha256"] \
                != v4["files"][name]["sha256"]:
            raise ValueError(f"Gold SHA-256 mos emas: {name}")
        gold[dataset] = path
    predictions = {}
    for dataset, (_, run) in DATASETS.items():
        for fits in SYSTEMS.values():
            for fit in fits:
                entry = final["predictions"][f"{run}/{fit}"]
                path = ROOT / entry["prediction"].replace("\\", "/")
                if sha256(path) != entry["prediction_sha256"]:
                    raise ValueError(f"Bashorat SHA-256 mos emas: {run}/{fit}")
                predictions[(dataset, fit)] = path
    return final, train_path, full_train, gold, predictions, inner


def token_correct(gold_sentences, prediction_path):
    predicted = read_conllu(prediction_path)
    if [(s, len(t)) for s, t in predicted] != [(s, len(t)) for s, t in gold_sentences]:
        raise ValueError(f"Gap/token tartibi mos emas: {prediction_path}")
    out = []
    for (_, gold), (_, system) in zip(gold_sentences, predicted):
        row = []
        for g, p in zip(gold, system):
            if (g["upos"], g["feats"]) != (p["upos"], p["feats"]):
                raise ValueError(f"Bashorat faylidagi gold ustunlar mos emas: {prediction_path}")
            row.append(int(g["head"] == p["head"] and g["deprel"] == p["deprel"]))
        out.append(row)
    return out


def rate_ci(tokens, correct):
    eligible = tokens > 0
    tok, cor = tokens[eligible], correct[eligible]
    n = len(tok)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, n, size=(RESAMPLES, n))
    values = cor[idx].sum(axis=1) / tok[idx].sum(axis=1)
    low, high = np.percentile(values, [2.5, 97.5])
    return float(low), float(high), int(n)


def group_rows(dataset, gold_sentences, correct, membership, group_kind):
    """membership(token) -> guruh nomi yoki ro'yxati."""
    groups = defaultdict(lambda: {"tokens": np.zeros(len(gold_sentences), dtype=np.int64),
                                  **{system: np.zeros(len(gold_sentences), dtype=np.int64) for system in SYSTEMS}})
    for s, (_, tokens) in enumerate(gold_sentences):
        for i, token in enumerate(tokens):
            for name in membership(token):
                group = groups[name]
                group["tokens"][s] += 1
                for system in SYSTEMS:
                    group[system][s] += correct[system][s][i]
    rows = []
    for name in sorted(groups, key=lambda x: (str(x[0]), str(x[1])) if isinstance(x, tuple) else (str(x), "")):
        group = groups[name]
        tokens = group["tokens"]
        row = {"dataset": dataset, "kind": group_kind,
               "group": list(name) if isinstance(name, tuple) else name,
               "tokens": int(tokens.sum()), "sentences": int((tokens > 0).sum())}
        for parser in ("stanza", "udpipe"):
            factor = len(SYSTEMS[(parser, "gold_upos")])
            for condition in ("gold_upos", "gold_upos_feats"):
                cor = group[(parser, condition)]
                low, high, _ = rate_ci(tokens * factor, cor)
                row[f"{parser}_{condition}_las"] = float(cor.sum() / (tokens.sum() * factor))
                row[f"{parser}_{condition}_ci95"] = [low, high]
            diff = group[(parser, "gold_upos_feats")] - group[(parser, "gold_upos")]
            eligible = tokens > 0
            n = int(eligible.sum())
            rng = np.random.default_rng(SEED)
            idx = rng.integers(0, n, size=(RESAMPLES, n))
            values = diff[eligible][idx].sum(axis=1) / (tokens[eligible][idx].sum(axis=1) * factor)
            row[f"{parser}_feats_minus_upos"] = float(diff.sum() / (tokens.sum() * factor))
            row[f"{parser}_feats_minus_upos_ci95"] = [float(v) for v in np.percentile(values, [2.5, 97.5])]
        rows.append(row)
    return rows


def markdown(report):
    pct = lambda v: f"{100 * v:.2f}"
    pp = lambda v: f"{100 * v:+.2f}"
    ci = lambda c: f"[{pct(c[0])}, {pct(c[1])}]"
    cip = lambda c: f"[{pp(c[0])}, {pp(c[1])}]"
    lines = [
        "# C34 post-hoc: FEATS imzosi va kalit=qiymat train'da uchraganligi bo'yicha LAS", "",
        "**Post-hoc, tadqiqiy (C34). Talqin yo'q; p qiymatlar yo'q.**", "",
        f"- Bashoratlar: C33 yakuniy test (`{FINAL_JSON_COMMIT}`, final_test.json); SHA-256 tekshirildi.",
        f"- Train (model lug'ati): `{report['inputs']['train']['name']}` ({report['inputs']['train']['sentences']} gap), "
        f"SHA-256 `{report['inputs']['train']['sha256'][:12]}…`.",
        "- LAS: HEAD va asosiy DEPREL to'g'ri; Stanza 5 seed yig'indisi; UDPipe gold_upos cfg07, gold_upos_feats cfg08.",
        "- CI: guruh tokeni bor gaplar bo'yicha percentile bootstrap, 10 000 takror, numpy default_rng(42);",
        "  feats−upos farqi juftlangan.",
        f"- Train'dagi farqli FEATS satrlari (`_` bilan): {report['inventory']['feats_strings']}; "
        f"(UPOS, FEATS) imzolari: {report['inventory']['signatures']}; kalit=qiymat: {report['inventory']['pairs']}; "
        f"kalitlar: {report['inventory']['keys']}.", "",
        "Guruhlar: imzo — `seen`/`unseen` ((UPOS, FEATS) satri train'da bor/yo'q). Kalit bo'yicha — har FEATS",
        "kaliti uchun `seen` (kalit=qiymat train'da bor), `unseen_value` (kalit bor, qiymat yo'q), `unseen_key`",
        "(kalit train'da yo'q). Bir token bir nechta kalit qatorida sanalishi mumkin.", "",
    ]
    for kind, title in (("signature", "(UPOS, FEATS) imzosi"), ("feature", "FEATS kalit=qiymat")):
        for dataset in DATASETS:
            rows = [r for r in report["rows"] if r["kind"] == kind and r["dataset"] == dataset]
            lines += [f"## {dataset}: {title}", "",
                      "| Guruh | Token | Gap | Stanza upos | Stanza feats | Stanza feats−upos (pp) | "
                      "UDPipe upos | UDPipe feats | UDPipe feats−upos (pp) |",
                      "|---|---:|---:|---|---|---|---|---|---|"]
            for r in rows:
                group = "=".join(r["group"]) if isinstance(r["group"], list) else r["group"]
                cells = []
                for parser in ("stanza", "udpipe"):
                    for condition in ("gold_upos", "gold_upos_feats"):
                        cells.append(f"{pct(r[f'{parser}_{condition}_las'])} {ci(r[f'{parser}_{condition}_ci95'])}")
                    cells.append(f"{pp(r[f'{parser}_feats_minus_upos'])} {cip(r[f'{parser}_feats_minus_upos_ci95'])}")
                lines.append(f"| {group} | {r['tokens']} | {r['sentences']} | " + " | ".join(cells) + " |")
            lines.append("")
    lines += ["## Imzo guruhi hajmi: to'liq UzUDT train (483 gap) bo'yicha", "",
              "| Dataset | seen | unseen |", "|---|---:|---:|"]
    for dataset, counts in report["signature_counts_full_train"].items():
        lines.append(f"| {dataset} | {counts['seen']} | {counts['unseen']} |")
    lines += ["", "## Tekshiruv: umumiy LAS final_test.json bilan", "",
              "| Dataset | Tizim | Qayta hisob | final_test.json |", "|---|---|---:|---:|"]
    for row in report["overall_check"]:
        lines.append(f"| {row['dataset']} | {row['system']} | {pct(row['recomputed'])} | {pct(row['final_test_json'])} |")
    return "\n".join(lines) + "\n"


def main():
    json_path, md_path = OUTPUT / "feats_coverage.json", OUTPUT / "feats_coverage.md"
    if json_path.exists() or md_path.exists():
        raise FileExistsError("C34 natijasi mavjud; ustidan yozilmaydi.")
    final, train_path, full_train, gold_paths, predictions, inner = check_inputs()
    inventory = train_inventory(train_path)
    full_inventory = train_inventory(full_train)
    rows, overall, full_counts = [], [], {}
    for dataset, path in gold_paths.items():
        gold = read_conllu(path)
        correct = {}
        for system, fits in SYSTEMS.items():
            per_fit = [token_correct(gold, predictions[(dataset, fit)]) for fit in fits]
            correct[system] = [[sum(values) for values in zip(*sentences)] for sentences in zip(*per_fit)]
            total = sum(len(t) for _, t in gold) * len(fits)
            recomputed = sum(map(sum, correct[system])) / total
            ref_rows = {(r["tool"], r["condition"]): r for r in final["model_summary"][dataset]}
            ref = ref_rows[system]
            reference = ref["las_mean"] if system[0] == "stanza" else ref["las"]
            if abs(recomputed - reference) > 1e-9:
                raise ValueError(f"Qayta hisoblangan LAS mos emas: {dataset} {system}")
            overall.append({"dataset": dataset, "system": f"{system[0]} {system[1]}",
                            "recomputed": recomputed, "final_test_json": reference})
        rows += group_rows(dataset, gold, correct,
                           lambda t: ["seen" if (t["upos"], t["feats"]) in inventory["signatures"] else "unseen"],
                           "signature")

        def by_feature(token):
            out = []
            for key, value in feature_pairs(token["feats"]):
                status = ("seen" if (key, value) in inventory["pairs"] else
                          "unseen_value" if key in inventory["keys"] else "unseen_key")
                out.append((key, status))
            return out
        rows += group_rows(dataset, gold, correct, by_feature, "feature")
        full_counts[dataset] = {"seen": 0, "unseen": 0}
        for _, tokens in gold:
            for t in tokens:
                full_counts[dataset]["seen" if (t["upos"], t["feats"]) in full_inventory["signatures"]
                                     else "unseen"] += 1
    report = {
        "run_id": "tier23-posthoc-c34-feats-coverage", "decision": "C34", "post_hoc": True,
        "policy_sha256": POLICY_SHA256,
        "inputs": {
            "final_test_json_sha256": sha256(FINAL_JSON), "final_test_commit": FINAL_JSON_COMMIT,
            "train": {"name": train_path.name, "sha256": sha256(train_path),
                      "sentences": len(read_conllu(train_path))},
            "full_train": {"name": full_train.name, "sha256": sha256(full_train)},
            "gold": {d: {"name": p.name, "sha256": sha256(p)} for d, p in gold_paths.items()},
        },
        "inventory": {k: len(v) for k, v in inventory.items()},
        "method": {"resamples": RESAMPLES, "rng": "numpy.random.default_rng(42)",
                   "unit": "sentences containing at least one group token",
                   "stanza": "sum over seeds 42-46", "udpipe": "gold_upos cfg07, gold_upos_feats cfg08",
                   "las": "head and base deprel correct"},
        "overall_check": overall,
        "rows": rows,
        "signature_counts_full_train": full_counts,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with md_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    print(f"C34 feats coverage: {len(rows)} rows -> {md_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
