"""Normalize apostrophes in CoNLL-U copies; never modify the raw treebanks."""
import argparse
import csv
import json
import unicodedata
from collections import Counter
from pathlib import Path

from conllu import parse_incr

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = frozenset("'ʻʼ‘’")
FLAG_ONLY = frozenset("`´")


def latin_letter(char):
    return bool(char) and char.isalpha() and "LATIN" in unicodedata.name(char, "")


def normalize(text):
    result = []
    events = []
    for i, char in enumerate(text):
        if char not in VARIANTS and char not in FLAG_ONLY:
            result.append(char)
            continue
        before = text[i - 1] if i else ""
        after = text[i + 1] if i + 1 < len(text) else ""
        replacement = char
        if char in FLAG_ONLY or not latin_letter(before):
            rule = "R2"
        elif before in "ogOG":
            replacement = "ʻ"
            rule = "R1"
        elif not latin_letter(after):
            rule = "R2"
        else:
            replacement = "ʼ"
            rule = "R1"
        if rule == "R2" or replacement != char:
            events.append({"index": i, "before": char, "after": replacement, "rule": rule})
        result.append(replacement)
    return "".join(result), events


def read_conllu(path):
    with path.open(encoding="utf-8") as handle:
        return list(parse_incr(handle))


def run(output_root=None, csv_path=None, report_path=None):
    raw = ROOT / "data" / "raw"
    out = Path(output_root) if output_root else ROOT / "data" / "normalized"
    csv_path = Path(csv_path) if csv_path else ROOT / "results" / "apostrophe_changes.csv"
    report_path = Path(report_path) if report_path else ROOT / "results" / "apostrophe_report.json"
    files = sorted(raw.glob("UD_Uzbek-*/*.conllu"))
    if len(files) != 3:
        raise RuntimeError(f"Expected 3 treebank files, found {len(files)}")
    outputs = [out / p.parent.name / p.name for p in files] + [csv_path, report_path]
    if any(p.exists() for p in outputs):
        raise FileExistsError("Output already exists; choose a fresh output location")
    stats, rows, checks = {}, [], {}
    for path in files:
        tb = path.parent.name
        originals = read_conllu(path)
        counters = stats.setdefault(tb, {k: Counter() for k in ("FORM", "LEMMA", "# text")})
        lines, sent_id = [], ""
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# sent_id = "):
                sent_id = line.split("=", 1)[1].strip()
            column, token_id, old = None, "", ""
            if line.startswith("# text = "):
                column, old = "# text", line[len("# text = "):]
            elif line and not line.startswith("#"):
                cols = line.split("\t")
                if len(cols) != 10:
                    raise ValueError(f"{path}: invalid column count in {sent_id}")
                if cols[0].isdigit():
                    for index, colname in ((1, "FORM"), (2, "LEMMA")):
                        old = cols[index]
                        new, events = normalize(old)
                        counters[colname]["changed" if old != new else "unchanged"] += 1
                        counters[colname]["flagged"] += any(e["rule"] == "R2" for e in events)
                        for event in events:
                            rows.append([tb, path.name, sent_id, cols[0], colname, old, new,
                                         event["rule"], event["index"], event["before"], event["after"]])
                        cols[index] = new
                line = "\t".join(cols)
            if column:
                new, events = normalize(old)
                counters[column]["changed" if old != new else "unchanged"] += 1
                counters[column]["flagged"] += any(e["rule"] == "R2" for e in events)
                for event in events:
                    rows.append([tb, path.name, sent_id, token_id, column, old, new,
                                 event["rule"], event["index"], event["before"], event["after"]])
                line = "# text = " + new
            lines.append(line)
        destination = out / tb / path.name
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")
        normalized = read_conllu(destination)
        if len(originals) != len(normalized):
            raise AssertionError(f"{path}: sentence count changed")
        tokens = 0
        for a, b in zip(originals, normalized):
            if len(a) != len(b):
                raise AssertionError(f"{path}: token count changed")
            text = b.metadata.get("text", "")
            offset = 0
            for x, y in zip(a, b):
                if not isinstance(x["id"], int):
                    if x != y:
                        raise AssertionError(f"{path}: nonstandard token changed")
                    continue
                for field in ("id", "upos", "xpos", "feats", "head", "deprel", "deps", "misc"):
                    if x[field] != y[field]:
                        raise AssertionError(f"{path}: {field} changed")
                if normalize(y["form"])[0] != y["form"] or normalize(y["lemma"])[0] != y["lemma"]:
                    raise AssertionError(f"{path}: not idempotent")
                pos = text.find(y["form"], offset)
                if pos < 0:
                    raise AssertionError(f"{path}: # text and FORM mismatch at {b.metadata.get('sent_id')}")
                offset = pos + len(y["form"])
                tokens += 1
            if normalize(text)[0] != text:
                raise AssertionError(f"{path}: text not idempotent")
        checks[str(path.relative_to(ROOT))] = {
            "sentences": len(normalized), "regular_tokens": tokens,
            "unchanged_annotations": True, "text_form_ordered_match": True,
            "conllu_parse": True, "idempotent": True,
        }
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["treebank", "file", "sent_id", "token_id", "column", "old", "new",
                         "rule", "char_index", "old_char", "new_char"])
        writer.writerows(rows)
    report = {"counts_per_field": stats, "checks": checks,
              "validator": "not found; before/after UD validation not performed"}
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", type=Path,
                        help="Root directory for normalized treebank copies")
    parser.add_argument("--csv", dest="csv_path", type=Path,
                        help="Normalization change CSV path")
    parser.add_argument("--report", dest="report_path", type=Path,
                        help="JSON report path")
    args = parser.parse_args()
    run(args.output_root, args.csv_path, args.report_path)
