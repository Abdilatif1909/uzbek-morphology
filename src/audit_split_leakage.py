"""Count release-split text similarities without changing treebank data."""
import hashlib
import json
import unicodedata

from make_splits import ROOT, SOURCES, canonical, read_records, similarity

OUTPUT = ROOT / "results" / "split_leakage_audit_v2.json"


def difference_type(left, right):
    a, b = canonical(left), canonical(right)
    if a == b:
        return "canonical_equal"
    def without_punctuation(text):
        return " ".join("".join(
            " " if unicodedata.category(char).startswith("P") else char
            for char in text
        ).split())
    if without_punctuation(a) == without_punctuation(b):
        return "punctuation_only"
    if f" {a} " in f" {b} " or f" {b} " in f" {a} ":
        return "text_added_or_removed"
    return "word_or_other_text_difference"


def compare(left, right, threshold):
    matches = []
    nearest = []
    for a in left:
        scores = [(similarity(a["text"], b["text"]), b) for b in right]
        best_score, best = min(scores, key=lambda pair: (-pair[0], pair[1]["id"]))
        nearest.append({"left": a["id"], "right": best["id"], "jaccard": best_score})
        for score, b in scores:
            if score >= threshold:
                matches.append({"left": a["id"], "right": b["id"], "jaccard": score,
                                "difference_type": difference_type(a["text"], b["text"])})
    return nearest, matches


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"Refusing to overwrite {OUTPUT}")
    data = {}
    for key, (tb, filename, expected) in SOURCES.items():
        normalized = ROOT / "data" / "normalized" / "r2.19" / tb / filename
        if hashlib.sha256(normalized.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected normalized source hash: {normalized}")
        data[key] = read_records(ROOT / "data" / "raw" / tb / filename, normalized)
    if [len(data[key]) for key in ("train", "test", "ut")] != [483, 201, 500]:
        raise ValueError("Unexpected release sentence counts")
    test_200 = [r for r in data["test"] if r["id"] != "s132"]
    nearest, matches = compare(test_200, data["train"], 0.6)
    bins = {"<0.5": 0, "0.5-0.6": 0, "0.6-0.7": 0, "0.7-0.85": 0, ">=0.85": 0}
    for record in nearest:
        score = record["jaccard"]
        bucket = ("<0.5" if score < 0.5 else "0.5-0.6" if score < 0.6
                  else "0.6-0.7" if score < 0.7 else "0.7-0.85" if score < 0.85
                  else ">=0.85")
        bins[bucket] += 1
    _, ut_train = compare(data["ut"], data["train"], 0.7)
    _, ut_test = compare(data["ut"], test_200, 0.7)
    test_block = [r for r in data["test"] if r["id"] in {"s129", "s130", "s131", "s132"}]
    train_block = [r for r in data["train"] if r["id"] in {"s440", "s441", "s442", "s443"}]
    block = [{"test": a["id"], "train": b["id"], "jaccard": similarity(a["text"], b["text"])}
             for a in test_block for b in train_block]
    report = {
        "release": "UD r2.19", "test_scope": "200 sentences; s132 excluded, s130 retained",
        "similarity": "R1/R2, whitespace collapse, casefold, character 3-gram set Jaccard",
        "nearest_ties": "lexicographically smallest train sent_id",
        "bins": bins, "nearest_for_each_test": nearest,
        "test_train_pairs_at_least_0.6": matches,
        "ut_train_pairs_at_least_0.7": ut_train,
        "ut_test_200_pairs_at_least_0.7": ut_test,
        "block_s129_s132_vs_s440_s443": block,
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8", newline="\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("nearest_for_each_test", "block_s129_s132_vs_s440_s443")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
