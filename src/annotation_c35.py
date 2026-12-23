"""C35: gold annotatsiyaning tavsifiy sanog'i (Poss, Case=Gen, [psor] belgilari).

Faqat gold CoNLL-U fayllar: UzUDT train (V4, 483 gap) va UT test (V4, 500 gap);
imzo tekshiruvi uchun final_train.conllu (435 gap; C33). Model, bashorat va p qiymat
yo'q; C33/C34 natijalari o'zgarmaydi. Test natijalari ko'rilgandan keyin bajarilgan.
Talqin yo'q: faqat sanoqlar va misollar.
"""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from make_inner_splits import sha256

V4_MANIFEST = ROOT / "data" / "splits" / "v4" / "manifest.json"
V4_MANIFEST_SHA256 = "37fa6bbb13f63e9e5fe06d548091051a4f8b349a072123f6b1dacbe75db71beb"
INNER_MANIFEST = ROOT / "data" / "splits" / "v4_internal_dev_final" / "manifest.json"
INNER_MANIFEST_SHA256 = "7e9e9a53b8f8d2a838ca76795cf439cb5e5864dae3b12d8d644d6d38d6c7736f"
DATASETS = {"uzudt_train_483": "uzudt_train.conllu", "ut_test_500": "ut_test.conllu"}
OUTPUT = ROOT / "results" / "tier23" / "annotation_c35"
EXAMPLES = 10
PSOR_KEYS = ("Person[psor]", "Number[psor]")


def read_conllu(path):
    """Gap ro'yxati: (sent_id, tokenlar); tokenlarda head_form ham bor."""
    sentences, current, sent_id = [], [], None

    def close():
        forms = {t["id"]: t["form"] for t in current}
        for t in current:
            t["head_form"] = "ROOT" if t["head"] == 0 else forms[t["head"]]
        sentences.append((sent_id, list(current)))

    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("# sent_id ="):
            sent_id = line.split("=", 1)[1].strip()
        elif not line.strip():
            if current:
                close()
            current, sent_id = [], None
        elif not line.startswith("#"):
            cols = line.split("\t")
            if cols[0].isdigit():
                current.append({"id": int(cols[0]), "form": cols[1], "upos": cols[3],
                                "feats": cols[5], "head": int(cols[6]), "deprel": cols[7]})
    if current:
        close()
    return sentences


def feats_dict(feats):
    return {} if feats == "_" else dict(part.split("=", 1) for part in feats.split("|"))


def base(deprel):
    return deprel.split(":", 1)[0]


def ordered(counter):
    return [[k, v] for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))]


def count(sentences):
    tokens = [(sid, t, feats_dict(t["feats"])) for sid, toks in sentences for t in toks]
    poss = [(sid, t, f) for sid, t, f in tokens if f.get("Poss") == "Yes"]
    poss_case = Counter("Gen" if f.get("Case") == "Gen" else
                        ("no_case" if "Case" not in f else f"other:{f['Case']}") for _, _, f in poss)
    gen = [f for _, _, f in tokens if f.get("Case") == "Gen"]
    psor = {}
    for key in PSOR_KEYS:
        rows = [(t, f) for _, t, f in tokens if key in f]
        psor[key] = {"tokens": len(rows),
                     "values": ordered(Counter(f[key] for _, f in rows)),
                     "deprel_base": ordered(Counter(base(t["deprel"]) for t, _ in rows))}
    either = [t for _, t, f in tokens if any(k in f for k in PSOR_KEYS)]
    return {
        "sentences": len(sentences),
        "tokens": len(tokens),
        "poss_yes_tokens": len(poss),
        "poss_yes_by_case": {"Gen": poss_case.get("Gen", 0),
                             "other": ordered(Counter({k.split(":", 1)[1]: v for k, v in poss_case.items()
                                                       if k.startswith("other:")})),
                             "other_total": sum(v for k, v in poss_case.items() if k.startswith("other:")),
                             "no_case": poss_case.get("no_case", 0)},
        "case_gen_tokens": len(gen),
        "case_gen_by_poss": {"poss_yes": sum(1 for f in gen if f.get("Poss") == "Yes"),
                             "no_poss_yes": sum(1 for f in gen if f.get("Poss") != "Yes")},
        "psor": psor,
        "psor_any_tokens": len(either),
        "poss_yes_upos": ordered(Counter(t["upos"] for _, t, _ in poss)),
        "poss_yes_deprel_full": ordered(Counter(t["deprel"] for _, t, _ in poss)),
        "poss_yes_examples": [{"sent_id": sid, "form": t["form"], "feats": t["feats"],
                               "deprel": t["deprel"], "head_form": t["head_form"]}
                              for sid, t, _ in poss[:EXAMPLES]],
    }


def signature_check(test_sentences, train_sentences):
    train = {(t["upos"], t["feats"]) for _, toks in train_sentences for t in toks}
    sigs = Counter((t["upos"], t["feats"]) for _, toks in test_sentences for t in toks
                   if feats_dict(t["feats"]).get("Poss") == "Yes")
    rows = [{"upos": u, "feats": f, "tokens": n, "in_final_train": (u, f) in train}
            for (u, f), n in sorted(sigs.items(), key=lambda kv: (-kv[1], kv[0]))]
    return {"signatures": len(rows),
            "signatures_in_final_train": sum(r["in_final_train"] for r in rows),
            "tokens_in_final_train": sum(r["tokens"] for r in rows if r["in_final_train"]),
            "tokens_not_in_final_train": sum(r["tokens"] for r in rows if not r["in_final_train"]),
            "rows": rows}


def check_inputs():
    if sha256(V4_MANIFEST) != V4_MANIFEST_SHA256:
        raise RuntimeError("V4 manifest SHA-256 mos emas.")
    if sha256(INNER_MANIFEST) != INNER_MANIFEST_SHA256:
        raise RuntimeError("Final ichki dev manifest SHA-256 mos emas.")
    v4 = json.loads(V4_MANIFEST.read_text(encoding="utf-8"))
    inner = json.loads(INNER_MANIFEST.read_text(encoding="utf-8"))
    paths = {}
    for dataset, name in DATASETS.items():
        path = V4_MANIFEST.parent / name
        if sha256(path) != v4["files"][name]["sha256"]:
            raise RuntimeError(f"{name} SHA-256 V4 manifest bilan mos emas.")
        paths[dataset] = path
    train = INNER_MANIFEST.parent / inner["train"]["filename"]
    if sha256(train) != inner["train"]["sha256"]:
        raise RuntimeError("final_train SHA-256 mos emas.")
    return paths, train, v4, inner


YES_NO = {True: "ha", False: "yo'q"}


def md_feats(feats):
    """Markdown jadval katagi uchun: FEATS ichidagi '|' ekranlanadi."""
    return feats.replace("|", "\\|")


def markdown(report):
    lines = ["# C35: gold annotatsiyaning tavsifiy sanog'i", "",
             "**Faqat gold annotatsiya. Model, bashorat va p qiymat yo'q; C33/C34 natijalari "
             "o'zgarmaydi. Test natijalari ko'rilgandan keyin bajarilgan. Talqin yo'q.**", ""]
    for d, src in report["inputs"]["gold"].items():
        lines.append(f"- {d}: `{src['name']}`, SHA-256 `{src['sha256'][:12]}…` (V4 manifest bilan tekshirildi).")
    tr = report["inputs"]["final_train"]
    lines += [f"- Imzo tekshiruvi: `{tr['name']}` ({tr['sentences']} gap), SHA-256 `{tr['sha256'][:12]}…`.",
              "- DEPREL: \"asosiy\" — `:` gacha; \"to'liq\" — subtype bilan. Bir token bir nechta "
              "jadvalda sanalishi mumkin.", ""]
    for d, r in report["datasets"].items():
        lines += [f"## {d} ({r['sentences']} gap, {r['tokens']} token)", "",
                  f"### 1. Poss=Yes × Case (Poss=Yes tokenlari: {r['poss_yes_tokens']})", "",
                  "| Case | Token |", "|---|---:|",
                  f"| Gen | {r['poss_yes_by_case']['Gen']} |"]
        lines += [f"| boshqa: {k} | {v} |" for k, v in r["poss_yes_by_case"]["other"]]
        lines += [f"| boshqa (jami) | {r['poss_yes_by_case']['other_total']} |",
                  f"| Case yo'q | {r['poss_yes_by_case']['no_case']} |", "",
                  f"### 2. Case=Gen tokenlarida Poss=Yes (Case=Gen tokenlari: {r['case_gen_tokens']})", "",
                  "| Poss | Token |", "|---|---:|",
                  f"| Poss=Yes bor | {r['case_gen_by_poss']['poss_yes']} |",
                  f"| Poss=Yes yo'q | {r['case_gen_by_poss']['no_poss_yes']} |", "",
                  f"### 3. [psor] belgilari (kamida bittasi bor tokenlar: {r['psor_any_tokens']})", ""]
        for key, p in r["psor"].items():
            vals = ", ".join(f"{k}: {v}" for k, v in p["values"]) or "—"
            lines += [f"**{key}**: {p['tokens']} token; qiymatlar: {vals}.", ""]
            if p["deprel_base"]:
                lines += ["| Asosiy DEPREL | Token |", "|---|---:|"]
                lines += [f"| {k} | {v} |" for k, v in p["deprel_base"]]
                lines.append("")
        lines += ["### 4. Poss=Yes tokenlari", "", "| UPOS | Token |", "|---|---:|"]
        lines += [f"| {k} | {v} |" for k, v in r["poss_yes_upos"]]
        lines += ["", "| To'liq DEPREL | Token |", "|---|---:|"]
        lines += [f"| {k} | {v} |" for k, v in r["poss_yes_deprel_full"]]
        lines += ["", f"Misollar (fayl tartibida birinchi {EXAMPLES} tasi; "
                  f"mavjudi {len(r['poss_yes_examples'])}):", "",
                  "| sent_id | FORM | FEATS | DEPREL | Head FORM |", "|---|---|---|---|---|"]
        lines += [f"| {e['sent_id']} | {e['form']} | `{md_feats(e['feats'])}` | {e['deprel']} | {e['head_form']} |"
                  for e in r["poss_yes_examples"]]
        lines.append("")
    s = report["ut_poss_signatures_vs_final_train"]
    lines += ["## UT Poss=Yes tokenlarining (UPOS, FEATS) imzosi final_train'da", "",
              f"- Farqli imzolar: {s['signatures']}; final_train'da bori: {s['signatures_in_final_train']}.",
              f"- Tokenlar: final_train'da bor imzo — {s['tokens_in_final_train']}, "
              f"yo'q imzo — {s['tokens_not_in_final_train']}.", "",
              "| UPOS | FEATS | Token | final_train'da |", "|---|---|---:|---|"]
    lines += [f"| {r['upos']} | `{md_feats(r['feats'])}` | {r['tokens']} | {YES_NO[r['in_final_train']]} |"
              for r in s["rows"]]
    return "\n".join(lines) + "\n"


def main():
    paths, train_path, v4, inner = check_inputs()
    data = {d: read_conllu(p) for d, p in paths.items()}
    train = read_conllu(train_path)
    for d, name in DATASETS.items():
        if len(data[d]) != v4["files"][name]["sentences"]:
            raise RuntimeError(f"{d}: gap soni manifest bilan mos emas.")
    if len(train) != inner["train"]["sentences"]:
        raise RuntimeError("final_train gap soni mos emas.")
    report = {
        "decision": "C35",
        "note": "Gold annotation counts only; no models, predictions or p-values; "
                "performed after test results were seen; C33/C34 unchanged.",
        "inputs": {"v4_manifest_sha256": V4_MANIFEST_SHA256,
                   "inner_manifest_sha256": INNER_MANIFEST_SHA256,
                   "gold": {d: {"name": p.name, "sha256": sha256(p)} for d, p in paths.items()},
                   "final_train": {"name": train_path.name, "sha256": sha256(train_path),
                                   "sentences": len(train)}},
        "datasets": {d: count(s) for d, s in data.items()},
        "ut_poss_signatures_vs_final_train": signature_check(data["ut_test_500"], train),
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / "annotation_c35.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with (OUTPUT / "annotation_c35.md").open("x", encoding="utf-8", newline="\n") as f:
        f.write(markdown(report))
    print("C35 hisobot yozildi:", OUTPUT.relative_to(ROOT))


NING_UPOS = ("NOUN", "PROPN", "PRON")


def ning_count(sentences):
    """C35 qo'shimcha (2026-12-23): FORM -ning bilan tugagan, asosiy DEPREL nmod bo'lgan
    NOUN/PROPN/PRON tokenlar; FEATS bo'yicha: Case=Gen bor, FEATS "_", boshqa."""
    rows = [t for _, toks in sentences for t in toks
            if t["form"].lower().endswith("ning") and base(t["deprel"]) == "nmod" and t["upos"] in NING_UPOS]
    gen = sum(1 for t in rows if feats_dict(t["feats"]).get("Case") == "Gen")
    empty = sum(1 for t in rows if t["feats"] == "_")
    other = [t for t in rows if t["feats"] != "_" and feats_dict(t["feats"]).get("Case") != "Gen"]
    return {"tokens": len(rows), "case_gen": gen, "feats_empty": empty, "other": len(other),
            "other_feats": ordered(Counter(t["feats"] for t in other)),
            "by_upos": ordered(Counter(t["upos"] for t in rows))}


def ning_main():
    paths, _, v4, _ = check_inputs()
    data = {d: read_conllu(p) for d, p in paths.items()}
    report = {
        "decision": "C35 addendum (2026-12-23)",
        "note": "Gold annotation counts only; no models, predictions or p-values; "
                "performed after test results were seen; C33/C34 unchanged.",
        "selection": "FORM.lower() ends with 'ning'; base DEPREL nmod; UPOS in NOUN, PROPN, PRON",
        "inputs": {d: {"name": p.name, "sha256": sha256(p)} for d, p in paths.items()},
        "datasets": {d: ning_count(s) for d, s in data.items()},
    }
    lines = ["# C35 qo'shimcha: -ning bilan tugagan nmod tokenlarining FEATS'i", "",
             "**Faqat gold annotatsiya (2026-12-23). Model, bashorat va p qiymat yo'q; C33/C34 "
             "o'zgarmaydi. Test natijalari ko'rilgandan keyin bajarilgan. Talqin yo'q.**", "",
             "- Tanlov: FORM (kichik harfda) `ning` bilan tugaydi; asosiy DEPREL `nmod`; "
             "UPOS NOUN, PROPN yoki PRON.", ""]
    for d, src in report["inputs"].items():
        lines.append(f"- {d}: `{src['name']}`, SHA-256 `{src['sha256'][:12]}…` (V4 manifest bilan tekshirildi).")
    lines += ["", "| Dataset | Token | Case=Gen bor | FEATS `_` | Boshqa |", "|---|---:|---:|---:|---:|"]
    lines += [f"| {d} | {r['tokens']} | {r['case_gen']} | {r['feats_empty']} | {r['other']} |"
              for d, r in report["datasets"].items()]
    for d, r in report["datasets"].items():
        lines += ["", f"## {d}", "", "| UPOS | Token |", "|---|---:|"]
        lines += [f"| {k} | {v} |" for k, v in r["by_upos"]]
        if r["other_feats"]:
            lines += ["", "\"Boshqa\" FEATS:", "", "| FEATS | Token |", "|---|---:|"]
            lines += [f"| `{md_feats(k)}` | {v} |" for k, v in r["other_feats"]]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / "ning_feats.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with (OUTPUT / "ning_feats.md").open("x", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("C35 qo'shimcha yozildi:", OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    if "--ning" in sys.argv[1:]:
        ning_main()
    else:
        main()
