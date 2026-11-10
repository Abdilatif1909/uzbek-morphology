#!/usr/bin/env python3
"""Audit CoNLL-U treebanks under data/raw (standard library only).
Writes results/dataset_audit.md and results/dataset_audit.json. All numbers are computed here.
"""
import json
import re
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"
SPLIT_RE = re.compile(r"-(train|dev|test)\.conllu$", re.IGNORECASE)
EMPTY = {"", "_"}


def read_sentences(path):
    meta, rows, mwt, empty = {}, [], 0, 0
    with path.open(encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.rstrip("\r\n")
            if not line.strip():
                if rows or mwt or empty:
                    yield meta, rows, mwt, empty
                meta, rows, mwt, empty = {}, [], 0, 0
                continue
            if line.startswith("#"):
                k, sep, v = line[1:].partition("=")
                if sep:
                    meta[k.strip()] = v.strip()
                continue
            cols = line.split("\t")
            if len(cols) != 10:
                raise ValueError(f"{path.name}:{lineno}: {len(cols)} columns (expected 10)")
            if "-" in cols[0]:
                mwt += 1
            elif "." in cols[0]:
                empty += 1
            else:
                rows.append(cols)
    if rows or mwt or empty:
        yield meta, rows, mwt, empty


def check_tree(pairs):
    n = len(pairs)
    if n == 0:
        return ["empty sentence"]
    problems, heads = [], {}
    for tid_s, h in pairs:
        tid = int(tid_s)
        if h in EMPTY:
            problems.append(f"missing HEAD at id {tid}")
        elif not h.isdigit() or not 0 <= int(h) <= n:
            problems.append(f"invalid HEAD '{h}' at id {tid}")
        else:
            heads[tid] = int(h)
    roots = sum(1 for v in heads.values() if v == 0)
    if roots != 1:
        problems.append(f"{roots} root(s) (expected 1)")
    if len(heads) == n:
        for start in heads:
            cur, steps = start, 0
            while cur != 0 and cur in heads and steps <= n:
                cur = heads[cur]
                steps += 1
            if cur != 0:
                problems.append("cycle detected")
                break
    return problems


def pct(x, total):
    return f"{100 * x / total:.2f}%" if total else "n/a"


def table(counter, total, head):
    rows = [f"| {head} | Count | % of tokens |", "|---|---:|---:|"]
    for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])):
        rows.append(f"| `{k}` | {v} | {pct(v, total)} |")
    return rows


def main():
    files = sorted(RAW.rglob("*.conllu"))
    if not files:
        raise SystemExit("No .conllu files found under data/raw")

    agg, per_file = {}, {}
    for path in files:
        tb = path.relative_to(RAW).parts[0]
        a = agg.setdefault(tb, {"sent_len": [], "invalid": [], "texts": Counter(),
                                "forms": set(), "lemmas": set(), "upos": Counter(),
                                "feats": Counter(), "deprel": Counter(), "splits": Counter(),
                                "tokens": 0, "sentences": 0, "mwt": 0, "empty": 0,
                                "punct": 0, "no_text": 0, "xpos": 0, "feats_filled": 0,
                                "head_missing": 0, "deprel_missing": 0})
        m = SPLIT_RE.search(path.name)
        split = m.group(1).lower() if m else "unsplit"
        a["splits"][split] += 1
        fs = {"file": path.relative_to(ROOT).as_posix(), "split": split,
              "sentences": 0, "tokens": 0, "mwt": 0, "empty": 0, "invalid": 0}
        for meta, rows, mwt, empty in read_sentences(path):
            n = len(rows)
            fs["sentences"] += 1
            fs["tokens"] += n
            fs["mwt"] += mwt
            fs["empty"] += empty
            a["sentences"] += 1
            a["tokens"] += n
            a["mwt"] += mwt
            a["empty"] += empty
            a["sent_len"].append(n)
            text = meta.get("text")
            if text is None:
                a["no_text"] += 1
            else:
                a["texts"][text] += 1
            sid = meta.get("sent_id", f"{path.name}:{fs['sentences']}")
            for c in rows:
                a["forms"].add(c[1])
                a["lemmas"].add(c[2])
                a["upos"][c[3]] += 1
                a["punct"] += c[3] == "PUNCT"
                a["xpos"] += c[4] not in EMPTY
                if c[5] not in EMPTY:
                    a["feats_filled"] += 1
                    a["feats"].update(c[5].split("|"))
                a["head_missing"] += c[6] in EMPTY
                if c[7] in EMPTY:
                    a["deprel_missing"] += 1
                else:
                    a["deprel"][c[7]] += 1
            probs = check_tree([(c[0], c[6]) for c in rows])
            if probs:
                fs["invalid"] += 1
                a["invalid"].append({"sent_id": sid, "file": fs["file"], "problems": probs})
        per_file.setdefault(tb, []).append(fs)

    text_tb = {}
    for tb, a in agg.items():
        for t in a["texts"]:
            text_tb.setdefault(t, set()).add(tb)
    shared = sorted(t for t, s in text_tb.items() if len(s) > 1)

    md = ["# Dataset audit", "",
          "Generated by `src/audit_treebanks.py` from `data/raw/**/*.conllu`. All numbers are script output.", ""]
    summary = {}
    for tb in sorted(agg):
        a = agg[tb]
        T = a["tokens"]
        L = a["sent_len"]
        ln = (min(L), statistics.mean(L), statistics.median(L), max(L)) if L else (0, 0, 0, 0)
        within = sum(c - 1 for c in a["texts"].values() if c > 1)
        md += [f"## {tb}", "", "| Metric | Value |", "|---|---:|",
               f"| Files | {len(per_file[tb])} |",
               f"| Sentences | {a['sentences']} |",
               f"| Tokens (regular IDs) | {T} |",
               f"| Multiword token lines (excluded from tokens) | {a['mwt']} |",
               f"| Empty node lines (excluded from tokens) | {a['empty']} |",
               f"| PUNCT tokens | {a['punct']} ({pct(a['punct'], T)}) |",
               f"| Unique word forms | {len(a['forms'])} |",
               f"| Unique lemmas | {len(a['lemmas'])} |",
               f"| XPOS filled | {a['xpos']} ({pct(a['xpos'], T)}) |",
               f"| FEATS filled | {a['feats_filled']} ({pct(a['feats_filled'], T)}) |",
               f"| HEAD missing | {a['head_missing']} |",
               f"| DEPREL missing | {a['deprel_missing']} |",
               f"| Sentences without `# text` | {a['no_text']} |",
               f"| Within-treebank duplicate texts | {within} |",
               f"| Sentence length min / mean / median / max | {ln[0]} / {ln[1]:.2f} / {ln[2]} / {ln[3]} |",
               f"| Invalid trees | {len(a['invalid'])} of {a['sentences']} |", "",
               "### Files", "", "| File | Split | Sentences | Tokens | MWT | Empty | Invalid |",
               "|---|---|---:|---:|---:|---:|---:|"]
        for f in per_file[tb]:
            md.append(f"| `{f['file']}` | {f['split']} | {f['sentences']} | {f['tokens']} | "
                      f"{f['mwt']} | {f['empty']} | {f['invalid']} |")
        md += [""] + ["### UPOS", ""] + table(a["upos"], T, "UPOS") + [""]
        md += ["### FEATS", ""] + table(a["feats"], T, "FEATS") + [""]
        md += ["### DEPREL", ""] + table(a["deprel"], T, "DEPREL") + [""]
        md += ["### Invalid trees", ""]
        md += [f"- `{x['sent_id']}` ({x['file']}): {'; '.join(x['problems'])}" for x in a["invalid"]] or ["None."]
        md += [""]
        summary[tb] = {"files": per_file[tb], "sentences": a["sentences"], "tokens": T,
                       "mwt_lines": a["mwt"], "empty_node_lines": a["empty"],
                       "punct_tokens": a["punct"], "unique_forms": len(a["forms"]),
                       "unique_lemmas": len(a["lemmas"]), "xpos_filled": a["xpos"],
                       "feats_filled": a["feats_filled"], "head_missing": a["head_missing"],
                       "deprel_missing": a["deprel_missing"], "sentences_without_text": a["no_text"],
                       "within_duplicate_texts": within,
                       "sentence_length": {"min": ln[0], "mean": ln[1], "median": ln[2], "max": ln[3]},
                       "invalid_tree_count": len(a["invalid"]), "invalid_trees": a["invalid"],
                       "split_file_counts": dict(a["splits"]), "upos": dict(a["upos"]),
                       "feats": dict(a["feats"]), "deprel": dict(a["deprel"])}

    md += ["## Cross-treebank comparison", "",
           f"Sentences whose `# text` appears in more than one treebank: **{len(shared)}**", ""]
    md += [f"- `{t[:120]}`" for t in shared[:50]] + [""]

    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "dataset_audit.md").write_text("\n".join(md), encoding="utf-8")
    out = {"treebanks": summary, "cross_treebank_shared_text_count": len(shared),
           "cross_treebank_shared_text_examples": shared[:50]}
    (RESULTS / "dataset_audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                encoding="utf-8")

    for tb in sorted(agg):
        a = agg[tb]
        print(f"{tb}: sentences={a['sentences']} tokens={a['tokens']} "
              f"invalid_trees={len(a['invalid'])} splits={dict(a['splits'])}")
    print(f"shared sentence texts across treebanks: {len(shared)}")
    print("Wrote results/dataset_audit.md and results/dataset_audit.json")


if __name__ == "__main__":
    main()

