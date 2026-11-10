import json
import math
import random
import re
import statistics
from collections import Counter
from pathlib import Path

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)

TREEBANKS = {"UzUDT": RAW / "UD_Uzbek-UzUDT", "UT": RAW / "UD_Uzbek-UT"}
INVIS = {"U+00AD": "\u00ad", "U+200B": "\u200b", "U+200C": "\u200c", "U+200D": "\u200d",
         "U+FEFF": "\ufeff", "U+00A0": "\u00a0", "U+00B4": "\u00b4"}
CYR = re.compile(r"[\u0400-\u04FF]")
LAT = re.compile(r"[A-Za-z]")
LAGS = range(1, 31)
RANDOM_PAIRS = 2000
NONE = "yo'q"


def read_conllu(path):
    out, meta, rows = [], {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if rows:
                    out.append((meta, rows))
                meta, rows = {}, []
            elif line.startswith("#"):
                m = re.match(r"#\s*([^=]+?)\s*=\s*(.*)$", line)
                if m:
                    meta.setdefault(m.group(1), m.group(2))
            else:
                cols = line.split("\t")
                if len(cols) == 10 and "-" not in cols[0] and "." not in cols[0]:
                    rows.append(cols)
    if rows:
        out.append((meta, rows))
    return out


def build(folder):
    sents = []
    for path in sorted(folder.glob("*.conllu")):
        for meta, rows in read_conllu(path):
            toks = []
            for c in rows:
                feats = {}
                if c[5] != "_":
                    for item in c[5].split("|"):
                        if "=" in item:
                            k, v = item.split("=", 1)
                            feats[k] = v
                toks.append({"id": int(c[0]), "form": c[1], "lemma": c[2], "upos": c[3],
                             "xpos": c[4], "feats_raw": c[5], "vf": feats.get("VerbForm", NONE),
                             "head": int(c[6]), "deprel": c[7]})
            byid = {t["id"]: t for t in toks}
            kids = {}
            for t in toks:
                h = byid.get(t["head"])
                if t["head"] == 0:
                    t["head_form"] = t["head_upos"] = t["head_vf"] = t["head_lemma"] = "ROOT"
                else:
                    t["head_form"] = h["form"] if h else "?"
                    t["head_upos"] = h["upos"] if h else "?"
                    t["head_vf"] = h["vf"] if h else "?"
                    t["head_lemma"] = h["lemma"] if h else "?"
                if t["head"] == 0:
                    t["order"] = "ROOT"
                elif t["id"] < t["head"]:
                    t["order"] = "dep<head (oldin)"
                else:
                    t["order"] = "dep>head (keyin)"
                kids.setdefault(t["head"], []).append(t)
            sents.append({"file": path.name, "split": "train" if "train" in path.name else "test",
                          "sent_id": meta.get("sent_id", ""),
                          "text": meta.get("text") or " ".join(t["form"] for t in toks),
                          "tokens": toks, "kids": kids})
    return sents


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def pct(a, b):
    return round(100 * a / b, 2) if b else 0.0


# 1) s132 / s443: tree_shape_by_position_equal tekshiruvi
def sec1(sents):
    found = {sid: [s for s in sents if s["sent_id"] == sid] for sid in ("s132", "s443")}
    md = ["## 1. s132 / s443: bayroqlarning ma'nosi"]
    md.append("`tree_shape_by_position_equal` (schema_comparison2.py) kodi: "
              "`shape = [(t['head'], t['deprel'], t['upos']) for t in tokens]` va `shape_a == shape_b`. "
              "Ya'ni HEAD, DEPREL va UPOS uchalasi ham solishtiriladi, faqat HEAD emas.")
    if not all(len(v) == 1 for v in found.values()):
        md.append("sent_id bo'yicha aniq bitta gap topilmadi.")
        return {"error": "not unique"}, md
    a, b = found["s132"][0], found["s443"][0]
    ta, tb = a["tokens"], b["tokens"]
    head_eq = [t["head"] for t in ta] == [t["head"] for t in tb]
    deprel_diff = [i + 1 for i, (x, y) in enumerate(zip(ta, tb)) if x["deprel"] != y["deprel"]]
    upos_diff = [i + 1 for i, (x, y) in enumerate(zip(ta, tb)) if x["upos"] != y["upos"]]
    shape_eq = [(t["head"], t["deprel"], t["upos"]) for t in ta] == [(t["head"], t["deprel"], t["upos"]) for t in tb]
    res = {"A_file": a["file"], "B_file": b["file"], "head_only_equal": head_eq,
           "deprel_diff_positions": deprel_diff, "deprel_diff_count": len(deprel_diff),
           "upos_diff_positions": upos_diff, "shape_equal_as_in_schema_comparison2": shape_eq,
           "tokens_A": len(ta), "tokens_B": len(tb)}
    md.append(md_table(["metrika", "qiymat"], [
        ["A file", a["file"]], ["B file", b["file"]],
        ["HEAD faqat tengmi", head_eq], ["DEPREL farq soni", len(deprel_diff)],
        ["DEPREL farq pozitsiyalari", ", ".join(map(str, deprel_diff)) or "-"],
        ["UPOS farq pozitsiyalari", ", ".join(map(str, upos_diff)) or "-"],
        ["shape (HEAD+DEPREL+UPOS) tengmi", shape_eq]]))
    md.append("")
    md.append(md_table(["#", "A form", "A HEAD", "A DEPREL", "B form", "B HEAD", "B DEPREL"],
                       [[i + 1, x["form"], x["head"], x["deprel"], y["form"], y["head"], y["deprel"]]
                        for i, (x, y) in enumerate(zip(ta, tb))]))
    md.append("")
    return res, md


# 2) Fe'l qurilmalari
def sec2(name, sents):
    toks = [(s, t) for s in sents for t in s["tokens"]]
    md = [f"## 2. Fe'l qurilmalari: {name}"]
    res = {}

    # 2a
    svc = Counter()
    for s, t in toks:
        if t["deprel"] == "compound:svc":
            svc[(t["upos"], t["vf"], t["head_upos"], t["head_vf"], t["order"])] += 1
    res["2a_compound_svc_total"] = sum(svc.values())
    res["2a_compound_svc"] = [{"dep_upos": k[0], "dep_vf": k[1], "head_upos": k[2], "head_vf": k[3],
                               "order": k[4], "count": v} for k, v in svc.most_common()]
    md.append("### 2a. compound:svc")
    md.append(f"Jami: {sum(svc.values())}")
    md.append(md_table(["dep UPOS", "dep VerbForm", "head UPOS", "head VerbForm", "joylashuv", "soni"],
                       [[*k, v] for k, v in svc.most_common()]))
    md.append("")

    # 2b
    roots = [(s, t) for s, t in toks if t["head"] == 0 and t["vf"] == "Conv"]
    res["2b_root_conv_total"] = len(roots)
    examples = []
    for s, t in roots[:20]:
        kids = [f"{k['form']}({k['deprel']})" for k in s["kids"].get(t["id"], [])]
        examples.append({"sent_id": s["sent_id"], "file": s["file"], "text": s["text"],
                         "root_form": t["form"], "children": kids})
    res["2b_root_conv_examples"] = examples
    md.append("### 2b. VerbForm=Conv root tokenlar")
    md.append(f"Jami: {len(roots)} (birinchi 20 ta misol)")
    md.append(md_table(["sent_id", "gap", "root", "bolalari (DEPREL)"],
                       [[e["sent_id"], e["text"], e["root_form"], ", ".join(e["children"]) or "-"] for e in examples]))
    md.append("")

    # 2c
    conv = Counter()
    for s, t in toks:
        if t["vf"] == "Conv":
            conv[(t["head_vf"], t["deprel"], t["order"])] += 1
    res["2c_conv_total"] = sum(conv.values())
    res["2c_conv_by_head_vf_deprel_order"] = [{"head_vf": k[0], "deprel": k[1], "order": k[2], "count": v}
                                             for k, v in conv.most_common()]
    md.append("### 2c. VerbForm=Conv: HEAD VerbForm, DEPREL va joylashuv (top 30)")
    md.append(f"Jami: {sum(conv.values())}")
    md.append(md_table(["head VerbForm", "DEPREL", "joylashuv", "soni"],
                       [[*k, v] for k, v in conv.most_common(30)]))
    md.append("")

    # 2d (surface -ib)
    ib = [(s, t) for s, t in toks if t["form"].lower().endswith("ib")]
    per = {}
    for s, t in ib:
        d = per.setdefault(t["head_lemma"], Counter())
        d["head_Conv"] += t["head_vf"] == "Conv"
        d["head_Fin"] += t["head_vf"] == "Fin"
        d["head_other"] += t["head_vf"] not in ("Conv", "Fin")
        d["dep_before"] += t["order"].startswith("dep<")
        d["dep_after"] += t["order"].startswith("dep>")
        d["total"] += 1
    top = sorted(per.items(), key=lambda kv: -kv[1]["total"])[:15]
    res["2d_ib_tokens_total"] = len(ib)
    res["2d_top15_head_lemma"] = [{"head_lemma": k, **dict(v)} for k, v in top]
    md.append("### 2d. Surface -ib tokenlar: head lemma bo'yicha top 15")
    md.append(f"-ib bilan tugagan tokenlar jami: {len(ib)}")
    md.append(md_table(["head lemma", "jami", "head=Conv", "head=Fin", "head=boshqa", "dep oldin", "dep keyin"],
                       [[k, v["total"], v["head_Conv"], v["head_Fin"], v["head_other"], v["dep_before"], v["dep_after"]]
                        for k, v in top]))
    md.append("")
    return res, md


# 3) Ko'rinmas va kirill belgilar
def sec3(name, sents):
    md = [f"## 3. Ko'rinmas va kirill belgilar: {name}"]
    cnt = {"form": Counter(), "text": Counter()}
    ex = {"form": {c: [] for c in INVIS}, "text": {c: [] for c in INVIS}}
    for s in sents:
        for t in s["tokens"]:
            for c, ch in INVIS.items():
                if ch in t["form"]:
                    cnt["form"][c] += 1
                    if len(ex["form"][c]) < 10 and s["sent_id"] not in [e[0] for e in ex["form"][c]]:
                        ex["form"][c].append((s["sent_id"], t["form"]))
        for c, ch in INVIS.items():
            if ch in s["text"]:
                cnt["text"][c] += 1
                if len(ex["text"][c]) < 10:
                    ex["text"][c].append((s["sent_id"], s["text"]))
    rows = [[c, cnt["form"][c], cnt["text"][c],
             ", ".join(f"{sid}" for sid, _ in ex["form"][c]) or "-",
             ", ".join(f"{sid}" for sid, _ in ex["text"][c]) or "-"] for c in INVIS]
    md.append(md_table(["kod", "form ichida (token)", "text ichida (gap)", "form misollari sent_id", "text misollari sent_id"], rows))
    md.append("")
    cyr_tokens, cyr_ex = 0, []
    cyr_sents, cyr_mixed = 0, 0
    for s in sents:
        if CYR.search(s["text"]):
            cyr_sents += 1
            if LAT.search(s["text"]):
                cyr_mixed += 1
        for t in s["tokens"]:
            if CYR.search(t["form"]):
                cyr_tokens += 1
                if len(cyr_ex) < 10:
                    cyr_ex.append({"sent_id": s["sent_id"], "form": t["form"], "text": s["text"]})
    res = {"invisible": {"form": dict(cnt["form"]), "text": dict(cnt["text"]),
                         "examples_form": {c: [{"sent_id": a, "form": b} for a, b in ex["form"][c]] for c in INVIS},
                         "examples_text": {c: [{"sent_id": a, "text": b} for a, b in ex["text"][c]] for c in INVIS}},
           "cyrillic_tokens": cyr_tokens, "cyrillic_sentences": cyr_sents,
           "cyrillic_and_latin_sentences": cyr_mixed, "cyrillic_examples": cyr_ex}
    md.append(md_table(["metrika", "qiymat"], [
        ["kirill harfli tokenlar", cyr_tokens],
        ["kirill harfli gaplar", cyr_sents],
        ["kirill + lotin harfli gaplar", cyr_mixed]]))
    md.append("")
    md.append(md_table(["sent_id", "form", "gap"], [[e["sent_id"], e["form"], e["text"]] for e in cyr_ex]))
    md.append("")
    return res, md


# 4) Lag bo'yicha leksik o'xshashlik
def jacc(a, b):
    u = a | b
    return len(a & b) / len(u) if u else None


def sec4(name, sents, freq):
    md = [f"## 4. Lag bo'yicha lemma Jaccard: {name}"]
    scopes = {"treebank": sents}
    files = sorted({s["file"] for s in sents})
    for fn in files:
        scopes[fn] = [s for s in sents if s["file"] == fn]
    res = {}
    for sc, lst in scopes.items():
        sets = [set(t["lemma"] for t in s["tokens"]
                    if t["upos"] != "PUNCT" and freq[t["lemma"]] > 1) for s in lst]
        rng = random.Random(SEED)
        rnd_vals = []
        n = len(sets)
        tries = 0
        while len(rnd_vals) < RANDOM_PAIRS and n >= 2 and tries < RANDOM_PAIRS * 50:
            tries += 1
            i, j = rng.randrange(n), rng.randrange(n)
            if i == j:
                continue
            v = jacc(sets[i], sets[j])
            if v is not None:
                rnd_vals.append(v)
        rnd_mean = sum(rnd_vals) / len(rnd_vals) if rnd_vals else None
        rnd_se = statistics.stdev(rnd_vals) / math.sqrt(len(rnd_vals)) if len(rnd_vals) > 1 else None
        rnd_upper = rnd_mean + 2 * rnd_se if rnd_mean is not None and rnd_se is not None else None
        rows, conv_k = [], None
        lag_res = {}
        for k in LAGS:
            vals = []
            if sc == "treebank":
                groups = [[s for s in sents if s["file"] == fn] for fn in files]
                for g in groups:
                    gs = [set(t["lemma"] for t in s["tokens"] if t["upos"] != "PUNCT" and freq[t["lemma"]] > 1) for s in g]
                    for i in range(len(gs) - k):
                        v = jacc(gs[i], gs[i + k])
                        if v is not None:
                            vals.append(v)
            else:
                for i in range(len(sets) - k):
                    v = jacc(sets[i], sets[i + k])
                    if v is not None:
                        vals.append(v)
            mean = sum(vals) / len(vals) if vals else None
            close = mean is not None and rnd_upper is not None and mean <= rnd_upper
            lag_res[k] = {"pairs": len(vals), "mean": mean, "close_to_random": close}
            if conv_k is None and close:
                conv_k = k
            rows.append([k, len(vals), round(mean, 4) if mean is not None else "-",
                         round(rnd_mean, 4) if rnd_mean is not None else "-", "da" if close else "yo'q"])
        res[sc] = {"random_pairs": len(rnd_vals), "random_mean": rnd_mean,
                   "random_se": rnd_se, "random_upper_mean_plus_2se": rnd_upper,
                   "converged_at_k": conv_k, "lags": lag_res}
        md.append(f"### {sc}")
        md.append(f"Tasodifiy juftliklar (seed={SEED}): {len(rnd_vals)}, o'rtacha: "
                  f"{round(rnd_mean, 4) if rnd_mean is not None else '-'}, "
                  f"SE: {round(rnd_se, 6) if rnd_se is not None else '-'}, "
                  f"chegara (o'rtacha + 2*SE): {round(rnd_upper, 4) if rnd_upper is not None else '-'}. "
                  f"Birinchi yaqinlashgan k: {conv_k or 'topilmadi'}.")
        md.append("Qoida: o'rtacha Jaccard <= tasodifiy o'rtacha + 2*SE bo'lsa, 'tasodifiyga yaqin' = da.")
        md.append(md_table(["k", "juftliklar", "o'rtacha Jaccard", "tasodifiy o'rtacha", "tasodifiyga yaqin"], rows))
        md.append("")
    return res, md


# 5) UT: 50 talik bloklar
def sec5(sents):
    md = ["## 5. UT: gap tartibi bo'yicha 50 talik bloklar"]
    md.append("Bosh harf ulushi: PUNCT bo'lmagan tokenlarda form[0] katta harf. "
              "O'rtacha uzunlik: gapdagi barcha tokenlar (punktuatsiya ham) soni.")
    rows, out = [], []
    for b, start in enumerate(range(0, len(sents), 50)):
        blk = sents[start:start + 50]
        toks = [t for s in blk for t in s["tokens"]]
        nonp = [t for t in toks if t["upos"] != "PUNCT"]
        cap = sum(1 for t in nonp if t["form"][:1].isupper())
        avg_len = sum(len(s["tokens"]) for s in blk) / len(blk)
        propn = sum(1 for t in toks if t["upos"] == "PROPN")
        rec = {"block": b + 1, "sent_from": start + 1, "sent_to": start + len(blk), "sentences": len(blk),
               "capitalized_share": round(cap / len(nonp), 4) if nonp else None,
               "avg_len_tokens": round(avg_len, 2), "propn_share": round(propn / len(toks), 4) if toks else None}
        out.append(rec)
        rows.append([rec["block"], f"{rec['sent_from']}-{rec['sent_to']}", rec["capitalized_share"],
                     rec["avg_len_tokens"], rec["propn_share"]])
    md.append(md_table(["blok", "gaplar", "bosh harfli ulush", "o'rtacha uzunlik", "PROPN ulushi"], rows))
    md.append("")
    return out, md


def main():
    data = {name: build(folder) for name, folder in TREEBANKS.items()}
    result = {"seed": SEED, "treebanks": {}}
    md_all = ["# Schema comparison part 3 (skript chiqishi)", ""]

    uz = data["UzUDT"]
    r1, m1 = sec1(uz)
    result["sec1_s132_s443"] = r1
    md_all += m1

    for name, sents in data.items():
        r2, m2 = sec2(name, sents)
        r3, m3 = sec3(name, sents)
        freq = Counter(t["lemma"] for s in sents for t in s["tokens"] if t["upos"] != "PUNCT")
        r4, m4 = sec4(name, sents, freq)
        result["treebanks"][name] = {"sec2": r2, "sec3": r3, "sec4": r4}
        md_all += m2 + m3 + m4

    ut = data["UT"]
    ut_sorted = sorted(ut, key=lambda s: (s["file"], 0))
    r5, m5 = sec5(ut_sorted)
    result["sec5_UT_blocks"] = r5
    md_all += m5

    (OUT / "schema_comparison_part3.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "schema_comparison_part3.md").write_text("\n".join(md_all), encoding="utf-8")
    print("wrote", OUT / "schema_comparison_part3.md", "and .json")


if __name__ == "__main__":
    main()
