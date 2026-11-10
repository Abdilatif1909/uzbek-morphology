import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)

TREEBANKS = {
    "UzUDT": RAW / "UD_Uzbek-UzUDT",
    "UT": RAW / "UD_Uzbek-UT",
}
NOUNISH = ("NOUN", "PROPN", "VERB", "ADJ")


def parse_file(path):
    sents, meta, tokens = [], {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if tokens or meta:
                    sents.append((meta, tokens))
                meta, tokens = {}, []
                continue
            if line.startswith("#"):
                m = re.match(r"#\s*([^=]+?)\s*=\s*(.*)$", line)
                if m:
                    meta.setdefault(m.group(1), m.group(2))
                continue
            cols = line.split("\t")
            if len(cols) != 10 or "-" in cols[0] or "." in cols[0]:
                continue
            tokens.append({
                "id": int(cols[0]), "form": cols[1], "lemma": cols[2],
                "upos": cols[3], "xpos": cols[4], "feats": cols[5],
                "head": int(cols[6]), "deprel": cols[7],
            })
    if tokens or meta:
        sents.append((meta, tokens))
    return sents


def load(folder):
    recs = []
    for path in sorted(folder.glob("*.conllu")):
        for meta, tokens in parse_file(path):
            forms = {t["id"]: t["form"] for t in tokens}
            for t in tokens:
                t["head_form"] = "ROOT" if t["head"] == 0 else forms.get(t["head"], "?")
            text = meta.get("text") or " ".join(t["form"] for t in tokens)
            recs.append({"file": path.name, "split": "train" if "train" in path.name else "test",
                         "sent_id": meta.get("sent_id", ""), "text": text,
                         "meta": meta, "tokens": tokens})
    return recs


def sent_group(sid):
    return re.sub(r"[-_:.]?\d+$", "", sid) or "(bo'sh)"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def main():
    data = {name: load(folder) for name, folder in TREEBANKS.items()}
    res, md = {}, ["# Schema comparison (skript chiqishi)", ""]

    # 1) Takroriy gaplar va train/test leakage (UzUDT)
    uz = data["UzUDT"]
    by_text = defaultdict(list)
    for r in uz:
        by_text[r["text"]].append(r)
    dups = [{"text": t, "count": len(v), "sent_ids": [r["sent_id"] for r in v],
             "files": [r["file"] for r in v]} for t, v in by_text.items() if len(v) > 1]
    splits = defaultdict(set)
    for r in uz:
        splits[r["text"]].add(r["split"])
    leak = sorted(t for t, s in splits.items() if {"train", "test"} <= s)
    res["1_duplicates_UzUDT"] = {"duplicates": dups, "train_test_leakage_texts": leak}
    md += ["## 1. UzUDT takroriy gaplar", f"Takroriy matnlar soni: {len(dups)}"]
    md.append(md_table(["text", "count", "sent_ids", "files"],
                       [(d["text"], d["count"], ", ".join(d["sent_ids"]), ", ".join(d["files"])) for d in dups]))
    md.append(f"\nTrain va test o'rtasida umumiy matn (leakage): {len(leak)} ta")
    for t in leak:
        md.append(f"- {t}")
    md.append("")

    # 2) Metadata kalitlari va sent_id guruhlari
    meta_res = {}
    md.append("## 2. Metadata")
    for name, recs in data.items():
        keys, groups, ex = Counter(), Counter(), defaultdict(list)
        for r in recs:
            keys.update(r["meta"].keys())
            g = sent_group(r["sent_id"])
            groups[g] += 1
            if len(ex[g]) < 2:
                ex[g].append(r["sent_id"])
        top = [{"group": g, "count": c, "examples": ex[g]} for g, c in groups.most_common(20)]
        meta_res[name] = {"meta_keys": dict(keys), "sent_id_groups_top20": top}
        md.append(f"### {name}")
        md.append(md_table(["meta kalit", "gaplar soni"], keys.most_common()))
        md.append("\nsent_id guruhlari (top 20):")
        md.append(md_table(["guruh", "soni", "misollar"],
                           [(x["group"], x["count"], ", ".join(x["examples"])) for x in top]))
        md.append("")
    res["2_metadata"] = meta_res

    # 3) XPOS = '_' (UzUDT)
    miss = [{"sent_id": r["sent_id"], "form": t["form"], "upos": t["upos"]}
            for r in uz for t in r["tokens"] if t["xpos"] == "_"]
    res["3_xpos_missing_UzUDT"] = {"total": len(miss), "examples": miss[:30]}
    md += ["## 3. UzUDT: XPOS = `_`", f"Umumiy soni: {len(miss)}",
           md_table(["sent_id", "form", "UPOS"], [(m["sent_id"], m["form"], m["upos"]) for m in miss[:30]]), ""]

    # 4) dep munosabati (har treebankdan 15 ta)
    dep_res = {}
    md.append("## 4. `dep` munosabatli tokenlar")
    for name, recs in data.items():
        items = [{"sent_id": r["sent_id"], "text": r["text"], "form": t["form"],
                  "upos": t["upos"], "head_form": t["head_form"]}
                 for r in recs for t in r["tokens"] if t["deprel"] == "dep"]
        dep_res[name] = {"total": len(items), "examples": items[:15]}
        md.append(f"### {name} (jami: {len(items)})")
        md.append(md_table(["sent_id", "gap", "form", "UPOS", "HEAD form"],
                           [(i["sent_id"], i["text"], i["form"], i["upos"], i["head_form"]) for i in items[:15]]))
        md.append("")
    res["4_dep"] = dep_res

    # 5) FEATS kalitlari, NOUN Number, PROPN/NOUN chegarasi
    feat_res = {}
    md.append("## 5. FEATS kalitlari (UPOS bo'yicha), Number, PROPN/NOUN")
    for name, recs in data.items():
        keysets = defaultdict(set)
        noun_total = noun_num = 0
        propns, nouns_cap = [], []
        for r in recs:
            for t in r["tokens"]:
                if t["upos"] in NOUNISH and t["feats"] != "_":
                    for item in t["feats"].split("|"):
                        if "=" in item:
                            keysets[t["upos"]].add(item.split("=", 1)[0])
                if t["upos"] == "NOUN":
                    noun_total += 1
                    keys = [i.split("=", 1)[0] for i in t["feats"].split("|") if "=" in i] if t["feats"] != "_" else []
                    if "Number" in keys:
                        noun_num += 1
                    if t["form"][:1].isupper():
                        nouns_cap.append({"sent_id": r["sent_id"], "text": r["text"], "form": t["form"], "lemma": t["lemma"]})
                if t["upos"] == "PROPN":
                    propns.append({"sent_id": r["sent_id"], "text": r["text"], "form": t["form"], "lemma": t["lemma"]})
        p_sample = random.sample(propns, min(10, len(propns)))
        n_sample = random.sample(nouns_cap, min(10, len(nouns_cap)))
        feat_res[name] = {
            "feats_keys_by_upos": {k: sorted(v) for k, v in keysets.items()},
            "noun_total": noun_total, "noun_with_number": noun_num,
            "propn_total": len(propns), "propn_examples": p_sample, "noun_examples": n_sample,
        }
        md.append(f"### {name}")
        md.append(md_table(["UPOS", "FEATS kalitlari"], [(k, ", ".join(sorted(v))) for k, v in sorted(keysets.items())]))
        md.append(f"\nNOUN jami: {noun_total}, Number kaliti bor: {noun_num}; PROPN jami: {len(propns)}")
        md.append("\nPROPN misollari (10):")
        md.append(md_table(["sent_id", "gap", "form", "lemma"], [(x["sent_id"], x["text"], x["form"], x["lemma"]) for x in p_sample]))
        md.append("\nNOUN misollari (bosh harfli, 10):")
        md.append(md_table(["sent_id", "gap", "form", "lemma"], [(x["sent_id"], x["text"], x["form"], x["lemma"]) for x in n_sample]))
        md.append("")
    res["5_feats_propn_noun"] = feat_res

    # 6) compound:lvc, compound:svc, iobj (har treebankdan 8 ta)
    rel_res = {}
    md.append("## 6. compound:lvc, compound:svc, iobj")
    for name, recs in data.items():
        rel_res[name] = {}
        for rel in ("compound:lvc", "compound:svc", "iobj"):
            items = [{"text": r["text"], "form": t["form"], "head_form": t["head_form"]}
                     for r in recs for t in r["tokens"] if t["deprel"] == rel]
            rel_res[name][rel] = {"total": len(items), "examples": items[:8]}
            md.append(f"### {name} / {rel} (jami: {len(items)})")
            md.append(md_table(["gap", "form", "HEAD form"], [(i["text"], i["form"], i["head_form"]) for i in items[:8]]))
            md.append("")
    res["6_relations"] = rel_res

    # 7) Ko'p qiymatli FEATS (vergul)
    multi_res = {}
    md.append("## 7. FEATS ko'p qiymatli holatlar")
    for name, recs in data.items():
        count, examples, values = 0, [], Counter()
        for r in recs:
            for t in r["tokens"]:
                if t["feats"] == "_":
                    continue
                for item in t["feats"].split("|"):
                    if "=" in item and "," in item.split("=", 1)[1]:
                        count += 1
                        values[item] += 1
                        if len(examples) < 10:
                            examples.append({"sent_id": r["sent_id"], "form": t["form"], "feat": item})
        multi_res[name] = {"count": count, "distinct_values": dict(values.most_common()), "examples": examples}
        md.append(f"### {name}: jami {count} ta")
        md.append(md_table(["sent_id", "form", "FEATS"], [(e["sent_id"], e["form"], e["feat"]) for e in examples]))
        md.append("")
    res["7_multivalued_feats"] = multi_res

    (OUT / "schema_comparison.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "schema_comparison.md").write_text("\n".join(md), encoding="utf-8")
    print("Done:", OUT / "schema_comparison.md", OUT / "schema_comparison.json")


if __name__ == "__main__":
    main()
