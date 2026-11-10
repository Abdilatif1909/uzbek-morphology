import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)

TREEBANKS = {"UzUDT": RAW / "UD_Uzbek-UzUDT", "UT": RAW / "UD_Uzbek-UT"}
PUNCT = "PUNCT"
APOS = {"\u0027": "U+0027", "\u02bb": "U+02BB", "\u02bc": "U+02BC",
        "\u2018": "U+2018", "\u2019": "U+2019", "\u0060": "U+0060"}
LETTERS = {"\u00f6": "U+00F6 (o')", "\u00fc": "U+00FC (u')", "\u011f": "U+011F (g')"}
NONE = "yo'q"


def parse_feats(s):
    if s == "_":
        return {}
    out = {}
    for item in s.split("|"):
        if "=" in item:
            k, v = item.split("=", 1)
            out[k] = v
    return out


def read_blocks(path):
    meta, rows = {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if meta or rows:
                    yield meta, rows
                meta, rows = {}, []
            elif line.startswith("#"):
                m = re.match(r"#\s*([^=]+?)\s*=\s*(.*)$", line)
                if m:
                    meta.setdefault(m.group(1), m.group(2))
            else:
                cols = line.split("\t")
                if len(cols) == 10 and "-" not in cols[0] and "." not in cols[0]:
                    rows.append(cols)
    if meta or rows:
        yield meta, rows


def load(folder):
    sents = []
    for path in sorted(folder.glob("*.conllu")):
        split = "train" if "train" in path.name else "test"
        for meta, rows in read_blocks(path):
            toks = [{"id": int(c[0]), "form": c[1], "lemma": c[2], "upos": c[3], "xpos": c[4],
                     "feats_raw": c[5], "fd": parse_feats(c[5]), "head": int(c[6]),
                     "deprel": c[7]} for c in rows]
            by_id = {t["id"]: t for t in toks}
            for t in toks:
                if t["head"] == 0:
                    t["head_form"], t["head_upos"] = "ROOT", "ROOT"
                else:
                    h = by_id.get(t["head"])
                    t["head_form"] = h["form"] if h else "?"
                    t["head_upos"] = h["upos"] if h else "?"
            sents.append({"file": path.name, "split": split,
                          "sent_id": meta.get("sent_id", ""),
                          "text": meta.get("text") or " ".join(t["form"] for t in toks),
                          "tokens": toks})
    return sents


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


# 1) Takroriy gap s132 / s443: yonma-yon token jadvali va daraxt solishtirish
def item1(uz):
    found = {sid: [s for s in uz if s["sent_id"] == sid] for sid in ("s132", "s443")}
    res, md = {}, ["## 1. Takroriy gap s132 / s443"]
    for sid, lst in found.items():
        res[sid] = [{"file": s["file"], "text": s["text"]} for s in lst]
    if not all(len(v) == 1 for v in found.values()):
        res["comparison"] = "sent_id bo'yicha aniq bitta gap topilmadi"
        md.append(res["comparison"])
        return res, md
    a, b = found["s132"][0], found["s443"][0]
    ka = [(t["form"], t["lemma"], t["upos"], t["feats_raw"], t["head"], t["deprel"]) for t in a["tokens"]]
    kb = [(t["form"], t["lemma"], t["upos"], t["feats_raw"], t["head"], t["deprel"]) for t in b["tokens"]]
    shape_a = [(t["head"], t["deprel"], t["upos"]) for t in a["tokens"]]
    shape_b = [(t["head"], t["deprel"], t["upos"]) for t in b["tokens"]]
    multi_a = Counter((t["form"], t["head_form"], t["deprel"]) for t in a["tokens"])
    multi_b = Counter((t["form"], t["head_form"], t["deprel"]) for t in b["tokens"])
    cmp = {"text_equal": a["text"] == b["text"], "token_rows_equal": ka == kb,
           "tree_shape_by_position_equal": shape_a == shape_b,
           "dep_triples_multiset_equal": multi_a == multi_b,
           "tokens_s132": len(ka), "tokens_s443": len(kb)}
    res["comparison"] = cmp
    res["s132_tokens"] = [{k: t[k] for k in ("id", "form", "lemma", "upos", "feats_raw", "head", "deprel", "head_form")} for t in a["tokens"]]
    res["s443_tokens"] = [{k: t[k] for k in ("id", "form", "lemma", "upos", "feats_raw", "head", "deprel", "head_form")} for t in b["tokens"]]
    md.append(f"A = s132 ({a['file']}), B = s443 ({b['file']})")
    md.append(md_table(list(cmp.keys()), [list(cmp.values())]))
    md.append("\nYonma-yon token jadvali (A | B):")
    rows = []
    for i in range(max(len(ka), len(kb))):
        ra = a["tokens"][i] if i < len(a["tokens"]) else None
        rb = b["tokens"][i] if i < len(b["tokens"]) else None
        f = lambda t, k: t[k] if t else "—"
        rows.append([i + 1] +
                    [f(ra, k) for k in ("id", "form", "lemma", "upos", "feats_raw", "head", "deprel")] +
                    [f(rb, k) for k in ("id", "form", "lemma", "upos", "feats_raw", "head", "deprel")])
    md.append(md_table(["#", "A id", "A form", "A lemma", "A UPOS", "A FEATS", "A HEAD", "A DEPREL",
                        "B id", "B form", "B lemma", "B UPOS", "B FEATS", "B HEAD", "B DEPREL"], rows))
    md.append("")
    return res, md


# 2) XPOS = '_' tokenlar: gaplar ro'yxati
def item2(name, sents):
    rows = []
    for s in sents:
        miss = [t for t in s["tokens"] if t["xpos"] == "_"]
        if miss:
            rows.append({"sent_id": s["sent_id"], "file": s["file"], "missing": len(miss),
                         "total": len(s["tokens"]), "all_tokens": len(miss) == len(s["tokens"]),
                         "forms": [t["form"] for t in miss]})
    total_missing = sum(r["missing"] for r in rows)
    res = {"sentences_with_missing": len(rows), "tokens_missing": total_missing,
           "sentences_all_tokens_missing": sum(r["all_tokens"] for r in rows),
           "sentences_partial": sum(not r["all_tokens"] for r in rows), "rows": rows}
    md = [f"### {name}", md_table(["metrika", "qiymat"], [
        ["gaplar soni", res["sentences_with_missing"]], ["tokenlar soni", total_missing],
        ["hammasi _", res["sentences_all_tokens_missing"]], ["qisman", res["sentences_partial"]]]),
        md_table(["sent_id", "fayl", "_ tokenlar", "jami tokenlar", "hammasi _", "formlar"],
                 [(r["sent_id"], r["file"], r["missing"], r["total"], r["all_tokens"], ", ".join(r["forms"])) for r in rows]),
        ""]
    return res, md


# 3) UzUDT dep tokenlari
def item3(uz):
    deps = [(t, s) for s in uz for t in s["tokens"] if t["deprel"] == "dep"]
    combos = Counter((t["upos"], t["fd"].get("Case", NONE), t["head_upos"]) for t, _ in deps)
    verbs = [t for t, _ in deps if t["upos"] == "VERB"]
    vf = Counter(t["fd"].get("VerbForm", NONE) for t in verbs)
    vh = Counter(t["head_upos"] for t in verbs)
    res = {"total": len(deps),
           "combinations": [{"UPOS": u, "Case": c, "HEAD_UPOS": h, "count": n}
                            for (u, c, h), n in combos.most_common()],
           "verb_total": len(verbs),
           "verb_verbform": dict(vf.most_common()),
           "verb_head_upos": dict(vh.most_common())}
    md = [f"## 3. UzUDT dep tokenlari (jami: {len(deps)})",
          md_table(["UPOS", "Case", "HEAD UPOS", "soni"],
                   [(c["UPOS"], c["Case"], c["HEAD_UPOS"], c["count"]) for c in res["combinations"]]),
          f"\nVERB bo'lganlar: {len(verbs)}",
          "VerbForm taqsimoti:", md_table(["VerbForm", "soni"], vf.most_common()),
          "HEAD UPOS taqsimoti (VERB):", md_table(["HEAD UPOS", "soni"], vh.most_common()), ""]
    return res, md


# 4) VerbForm=Conv DEPREL; lvc/svc (UPOS, VerbForm)
def item4(name, sents):
    toks = [t for s in sents for t in s["tokens"]]
    conv = [t for t in toks if t["fd"].get("VerbForm") == "Conv"]
    dc = Counter(t["deprel"] for t in conv)
    rel = {}
    for r in ("compound:lvc", "compound:svc"):
        rel[r] = dict(Counter((t["upos"], t["fd"].get("VerbForm", NONE))
                              for t in toks if t["deprel"] == r).most_common())
    res = {"conv_total": len(conv),
           "conv_deprel": [{"deprel": d, "count": n, "percent": round(100 * n / len(conv), 2) if conv else 0}
                           for d, n in dc.most_common()],
           "lvc_svc_upos_verbform": {k: [{"UPOS": u, "VerbForm": v, "count": n} for (u, v), n in
                                         Counter((t["upos"], t["fd"].get("VerbForm", NONE))
                                                 for t in toks if t["deprel"] == k).most_common()]
                                     for k in ("compound:lvc", "compound:svc")}}
    md = [f"### {name}: VerbForm=Conv jami {len(conv)}",
          md_table(["DEPREL", "soni", "%"], [(x["deprel"], x["count"], x["percent"]) for x in res["conv_deprel"]])]
    for k in ("compound:lvc", "compound:svc"):
        md.append(f"\n{k} (UPOS, VerbForm):")
        md.append(md_table(["UPOS", "VerbForm", "soni"],
                           [(x["UPOS"], x["VerbForm"], x["count"]) for x in res["lvc_svc_upos_verbform"][k]]))
    md.append("")
    return res, md


# 5) Imlo/tokenizatsiya
def item5(name, sents):
    forms = [(t["form"], t["id"]) for s in sents for t in s["tokens"]]
    res = {"apostrophe_like": {}, "letters": {}}
    for ch, cp in APOS.items():
        res["apostrophe_like"][cp] = sum(f.count(ch) for f, _ in forms)
    for ch, cp in LETTERS.items():
        res["letters"][cp] = sum(f.count(ch) for f, _ in forms)
    dash_only = sum(1 for f, _ in forms if f == "-")
    dash_inside = sum(1 for f, _ in forms if "-" in f and f != "-")
    alpha = [(f, i) for f, i in forms if f and f[0].isalpha()]
    cap_all = sum(f[0].isupper() for f, _ in alpha)
    alpha_nostart = [(f, i) for f, i in alpha if i != 1]
    cap_nostart = sum(f[0].isupper() for f, _ in alpha_nostart)
    both = 0
    for s in sents:
        joined = "".join(t["form"] for t in s["tokens"])
        if "\u02bb" in joined and "\u0027" in joined:
            both += 1
    res.update({"dash_only_tokens": dash_only, "tokens_containing_dash": dash_inside,
                "capital_share_all": round(cap_all / len(alpha), 4) if alpha else 0,
                "capital_share_excl_sentence_initial": round(cap_nostart / len(alpha_nostart), 4) if alpha_nostart else 0,
                "sentences_with_both_U02BB_and_ASCII_apostrophe": both})
    md = [f"### {name}", md_table(["belgi", "kod nuqtasi", "soni"],
          [(APOS[c], cp, res["apostrophe_like"][cp]) for c, cp in []] +
          [("apostrof-o'xshash", cp, res["apostrophe_like"][cp]) for cp in APOS.values()] +
          [("harf", cp, res["letters"][cp]) for cp in LETTERS.values()]),
          md_table(["metrika", "qiymat"], [
              ["\"-\" tokenlari", dash_only], ["ichida \"-\" bor tokenlar", dash_inside],
              ["bosh harf ulushi (hammasi)", res["capital_share_all"]],
              ["bosh harf ulushi (gap boshisiz)", res["capital_share_excl_sentence_initial"]],
              ["ʻ va ASCII ' ikkalasi bor gaplar", both]]), ""]
    return res, md


# 6) Poss
def item6(name, sents):
    toks = [t for s in sents for t in s["tokens"]]
    if name == "UT":
        c = Counter(t["upos"] for t in toks if t["fd"].get("Poss") == "Yes")
        res = {"Poss=Yes_by_UPOS": dict(c.most_common()), "total": sum(c.values())}
        md = [f"### {name}: Poss=Yes", md_table(["UPOS", "soni"], c.most_common())]
    else:
        conds = {"Poss=Yes": lambda t: t["fd"].get("Poss") == "Yes",
                 "Person[psor]": lambda t: "Person[psor]" in t["fd"],
                 "Number[psor]": lambda t: "Number[psor]" in t["fd"]}
        res, md = {}, [f"### {name}"]
        any_c = Counter(t["upos"] for t in toks if any(f(t) for f in conds.values()))
        for k, f in conds.items():
            c = Counter(t["upos"] for t in toks if f(t))
            res[k] = {"by_UPOS": dict(c.most_common()), "total": sum(c.values())}
            md.append(f"\n{k}:")
            md.append(md_table(["UPOS", "soni"], c.most_common()))
        res["any_of_three"] = {"by_UPOS": dict(any_c.most_common()), "total": sum(any_c.values())}
        md.append("\nHar uchalasidan biri:")
        md.append(md_table(["UPOS", "soni"], any_c.most_common()))
    md.append("")
    return res, md


# 7) Gaplar tartibi: Jaccard (lemma to'plamlari)
def jacc(a, b):
    u = a | b
    return len(a & b) / len(u) if u else None


def item7(name, sents):
    cnt = Counter(t["lemma"].lower() for s in sents for t in s["tokens"]
                  if t["upos"] != PUNCT and t["lemma"] != "_")
    keep = {l for l, c in cnt.items() if c > 1}
    sets = [{t["lemma"].lower() for t in s["tokens"] if t["upos"] != PUNCT and t["lemma"].lower() in keep}
            for s in sents]
    by_file = defaultdict(list)
    for i, s in enumerate(sents):
        by_file[s["file"]].append(i)
    adj = []
    for idxs in by_file.values():
        for a, b in zip(idxs, idxs[1:]):
            v = jacc(sets[a], sets[b])
            if v is not None:
                adj.append(v)
    rng = random.Random(SEED)
    rnd, n = [], len(sents)
    while len(rnd) < 2000:
        i, j = rng.randrange(n), rng.randrange(n)
        if i == j:
            continue
        v = jacc(sets[i], sets[j])
        if v is not None:
            rnd.append(v)
    mean = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    res = {"lemma_kept_types": len(keep), "adjacent_pairs": len(adj),
           "adjacent_mean_jaccard": mean(adj), "random_pairs": len(rnd),
           "random_mean_jaccard": mean(rnd),
           "note": "adjacent pairs: ketma-ket gaplar, faqat bir fayl ichida (fayl chegarasi kesilgan)"}
    md = [f"### {name}", md_table(["metrika", "qiymat"], [
        ["saqlangan lemma turlari (punktuatsiyasiz, >1 marta)", len(keep)],
        ["qo'shni juftliklar soni", len(adj)], ["qo'shni o'rtacha Jaccard", res["adjacent_mean_jaccard"]],
        ["tasodifiy juftliklar soni (seed=42)", len(rnd)], ["tasodifiy o'rtacha Jaccard", res["random_mean_jaccard"]]]),
        f"\n{res['note']}", ""]
    return res, md


def main():
    data = {name: load(folder) for name, folder in TREEBANKS.items()}
    uz = data["UzUDT"]
    res, md = {}, ["# Schema comparison part 2 (skript chiqishi)", ""]

    res["1_duplicate_s132_s443"], m = item1(uz); md += m

    md.append("## 2. XPOS = `_` tokenlar")
    res["2_xpos_missing"] = {}
    for name, sents in data.items():
        r, m = item2(name, sents); res["2_xpos_missing"][name] = r; md += m

    r, m = item3(uz); res["3_dep_UzUDT"] = r; md += m

    md.append("## 4. VerbForm=Conv DEPREL; compound:lvc/svc")
    res["4_conv_and_compounds"] = {}
    for name, sents in data.items():
        r, m = item4(name, sents); res["4_conv_and_compounds"][name] = r; md += m

    md.append("## 5. Imlo va tokenizatsiya")
    res["5_orthography"] = {}
    for name, sents in data.items():
        r, m = item5(name, sents); res["5_orthography"][name] = r; md += m

    md.append("## 6. Poss")
    res["6_poss"] = {}
    for name, sents in data.items():
        r, m = item6(name, sents); res["6_poss"][name] = r; md += m

    md.append("## 7. Gaplar tartibi (Jaccard)")
    res["7_order_jaccard"] = {}
    for name, sents in data.items():
        r, m = item7(name, sents); res["7_order_jaccard"][name] = r; md += m

    (OUT / "schema_comparison2.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "schema_comparison2.md").write_text("\n".join(md), encoding="utf-8")
    print("Done:", OUT / "schema_comparison2.md", OUT / "schema_comparison2.json")


if __name__ == "__main__":
    main()
