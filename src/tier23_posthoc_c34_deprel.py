"""C34 post-hoc (yakuniy): Case/Poss/Number bo'yicha DEPREL taqsimoti va UT chalkashliklari.

1) Faqat gold korpus statistikasi (modelsiz): UzUDT final_train (435 gap) va UT test
   (500 gap) da Case=Nom/Acc/Dat/Loc/Abl/Gen, Poss=Yes va Number qiymatlari bo'yicha
   asosiy DEPREL (":" gacha) taqsimoti — soni va ulushi.
2) UT test'da Case kaliti bor va Poss kaliti bor tokenlar uchun eng ko'p 5 ta DEPREL
   chalkashligi (gold asosiy DEPREL != bashorat asosiy DEPREL, HEAD'dan qat'i nazar; C32
   dagi ta'rif): UDPipe gold_upos (cfg07), UDPipe gold_upos_feats (cfg08), Stanza
   gold_upos_feats (cfg03, 5 seed yig'indisi). Faqat C33 saqlangan bashoratlari.
Talqin yo'q.
"""

import json
from collections import Counter
from pathlib import Path

import tier23_posthoc_c34 as c34
from make_inner_splits import POLICY_SHA256, sha256

ROOT = c34.ROOT
OUTPUT = c34.OUTPUT
CASES = ("Nom", "Acc", "Dat", "Loc", "Abl", "Gen")
SYSTEMS = {
    "udpipe_gold_upos": ["udpipe-gold_upos-cfg07"],
    "udpipe_gold_upos_feats": ["udpipe-gold_upos_feats-cfg08"],
    "stanza_gold_upos_feats": [f"stanza-gold_upos_feats-cfg03-seed{s}" for s in c34.SEEDS],
}
TOP = 5


def categories(token):
    pairs = dict(c34.feature_pairs(token["feats"]))
    out = []
    if pairs.get("Case") in CASES:
        out.append(f"Case={pairs['Case']}")
    if pairs.get("Poss") == "Yes":
        out.append("Poss=Yes")
    if "Number" in pairs:
        out.append(f"Number={pairs['Number']}")
    return out


def distribution(sentences):
    counts = {}
    for _, tokens in sentences:
        for token in tokens:
            for category in categories(token):
                counts.setdefault(category, Counter())[token["deprel"]] += 1
    return counts


def confusions(gold, predictions_by_fit, fits, key):
    counter, total = Counter(), 0
    for fit in fits:
        predicted = c34.read_conllu(predictions_by_fit[fit])
        if [(s, len(t)) for s, t in predicted] != [(s, len(t)) for s, t in gold]:
            raise ValueError(f"Gap/token tartibi mos emas: {fit}")
        for (_, g_tokens), (_, p_tokens) in zip(gold, predicted):
            for g, p in zip(g_tokens, p_tokens):
                if (g["upos"], g["feats"]) != (p["upos"], p["feats"]):
                    raise ValueError(f"Bashorat faylidagi gold ustunlar mos emas: {fit}")
                if key not in dict(c34.feature_pairs(g["feats"])):
                    continue
                total += 1
                if g["deprel"] != p["deprel"]:
                    counter[(g["deprel"], p["deprel"])] += 1
    return counter, total


def markdown(report):
    pct = lambda n, d: f"{100 * n / d:.1f}" if d else "-"
    lines = ["# C34 post-hoc: Case/Poss/Number bo'yicha DEPREL taqsimoti va UT chalkashliklari", "",
             "**Post-hoc, tadqiqiy (C34). Talqin yo'q.**", "",
             f"- Gold: `{report['inputs']['train']['name']}` (UzUDT, {report['inputs']['train']['sentences']} gap) va "
             f"`{report['inputs']['ut']['name']}` (UT, {report['inputs']['ut']['sentences']} gap); SHA-256 tekshirildi.",
             "- DEPREL: asosiy qism (`:` gacha). Bir token bir nechta toifada sanaladi (masalan, Case va Number).",
             "- Chalkashlik: gold asosiy DEPREL ≠ bashorat asosiy DEPREL (HEAD'dan qat'i nazar; C32 ta'rifi).",
             "  Stanza: 5 seed yig'indisi (maxraj 5 × token).", "",
             "## 1. Gold DEPREL taqsimoti (modelsiz)", ""]
    for category, rows in report["distribution"].items():
        train_total, ut_total = rows["train_total"], rows["ut_total"]
        lines += [f"### {category} (UzUDT train: {train_total}, UT: {ut_total})", "",
                  "| DEPREL | UzUDT train soni | % | UT soni | % |", "|---|---:|---:|---:|---:|"]
        for row in rows["labels"]:
            lines.append(f"| {row['deprel']} | {row['train']} | {pct(row['train'], train_total)} | "
                         f"{row['ut']} | {pct(row['ut'], ut_total)} |")
        lines.append("")
    lines += ["## 2. UT test: eng ko'p 5 ta DEPREL chalkashligi", ""]
    for key, by_system in report["confusions"].items():
        for system, data in by_system.items():
            lines += [f"### {key} kaliti bor tokenlar — {system} (token×takror: {data['tokens']}, "
                      f"noto'g'ri yorliq: {data['mislabeled']})", "",
                      "| Gold | Bashorat | Soni | % (token×takror) |", "|---|---|---:|---:|"]
            for row in data["top"]:
                lines.append(f"| {row['gold']} | {row['predicted']} | {row['count']} | {pct(row['count'], data['tokens'])} |")
            lines.append("")
    return "\n".join(lines) + "\n"


def main():
    json_path, md_path = OUTPUT / "deprel_case_poss.json", OUTPUT / "deprel_case_poss.md"
    if json_path.exists() or md_path.exists():
        raise FileExistsError("Natija mavjud; ustidan yozilmaydi.")
    final, train_path, _, gold_paths, predictions, _ = c34.check_inputs()
    train = c34.read_conllu(train_path)
    ut = c34.read_conllu(gold_paths["ut_500"])
    train_dist, ut_dist = distribution(train), distribution(ut)
    order = [f"Case={c}" for c in CASES] + ["Poss=Yes"] + sorted(
        {c for c in set(train_dist) | set(ut_dist) if c.startswith("Number=")})
    dist = {}
    for category in order:
        a, b = train_dist.get(category, Counter()), ut_dist.get(category, Counter())
        labels = sorted(set(a) | set(b), key=lambda label: (-(a[label] + b[label]), label))
        dist[category] = {"train_total": sum(a.values()), "ut_total": sum(b.values()),
                          "labels": [{"deprel": label, "train": a[label], "ut": b[label]} for label in labels]}
    ut_predictions = {fit: path for (dataset, fit), path in predictions.items() if dataset == "ut_500"}
    extra = {}
    for fits in SYSTEMS.values():
        for fit in fits:
            if fit not in ut_predictions:
                entry = final["predictions"][f"ut_lower/{fit}"]
                path = ROOT / entry["prediction"].replace("\\", "/")
                if sha256(path) != entry["prediction_sha256"]:
                    raise ValueError(f"Bashorat SHA-256 mos emas: {fit}")
                extra[fit] = path
    ut_predictions.update(extra)
    conf = {}
    for key in ("Case", "Poss"):
        conf[key] = {}
        for system, fits in SYSTEMS.items():
            counter, total = confusions(ut, ut_predictions, fits, key)
            top = sorted(counter.items(), key=lambda item: (-item[1], item[0]))[:TOP]
            conf[key][system] = {"tokens": total, "mislabeled": sum(counter.values()),
                                 "top": [{"gold": g, "predicted": p, "count": n} for (g, p), n in top]}
    report = {
        "run_id": "tier23-posthoc-c34-deprel-case-poss", "decision": "C34", "post_hoc": True,
        "policy_sha256": POLICY_SHA256,
        "inputs": {"final_test_json_sha256": sha256(c34.FINAL_JSON),
                   "train": {"name": train_path.name, "sha256": sha256(train_path), "sentences": len(train)},
                   "ut": {"name": gold_paths["ut_500"].name, "sha256": sha256(gold_paths["ut_500"]),
                          "sentences": len(ut)}},
        "definition": {"deprel": "base (before ':')", "confusion": "gold base deprel != predicted base deprel",
                       "stanza": "sum over seeds 42-46"},
        "distribution": dist,
        "confusions": conf,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with md_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    print(f"C34 deprel: {len(dist)} categories -> {md_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
