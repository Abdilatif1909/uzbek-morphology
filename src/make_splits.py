"""Create reproducible r2.19 splits without changing source treebanks."""
import hashlib
import io
import json
import random
from functools import lru_cache
from pathlib import Path

from conllu import parse_incr
from normalize_apostrophes import ROOT, normalize

SEED = 42
FOLDS = 5
THRESHOLD = 0.85
SOURCES = {
    "train": ("UD_Uzbek-UzUDT", "uz_uzudt-ud-train.conllu",
              "476479be0fb99c6badee78b6f35f2f40850e7c72f94a89671d6ea63e1c09a878"),
    "test": ("UD_Uzbek-UzUDT", "uz_uzudt-ud-test.conllu",
             "c26657c78cd04d49b1300aa146bfb3360445fc1af507611b607e0feb36a0b0ec"),
    "ut": ("UD_Uzbek-UT", "uz_ut-ud-test.conllu",
           "478183ef09cea1e82ddb1f19a1c37e7198968b7f3c72dba1a0b5139fe222dbc0"),
}
REVISIONS = {
    "UD_Uzbek-UzUDT": "170a1b303619b58273b4bc84fe45c241a039101f",
    "UD_Uzbek-UT": "95d31e8a28d999365c5f241d6a2731745ce70234",
}


def canonical(text):
    return " ".join(normalize(text)[0].casefold().split())


@lru_cache(maxsize=None)
def grams(text):
    text = canonical(text)
    return {text[i:i + 3] for i in range(len(text) - 2)}


def similarity(a, b):
    left, right = grams(a), grams(b)
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def pairs(left, right, same=False):
    result = []
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            if same and j <= i:
                continue
            score = similarity(a["text"], b["text"])
            raw_exact = a["raw_text"] == b["raw_text"]
            normalized_exact = a["text"] == b["text"]
            if raw_exact or normalized_exact or score >= THRESHOLD:
                result.append({"left": a["id"], "right": b["id"],
                               "raw_exact": raw_exact,
                               "normalized_exact": normalized_exact,
                               "jaccard": round(score, 8)})
    return result


def make_folds(records, seed=SEED, count=FOLDS):
    if count < 2 or len(records) < count:
        raise ValueError("Not enough records for the requested folds")
    parent = list(range(len(records)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    id_to_index = {r["id"]: i for i, r in enumerate(records)}
    if len(id_to_index) != len(records):
        raise ValueError("Duplicate sentence ID")
    for match in pairs(records, records, same=True):
        a, b = find(id_to_index[match["left"]]), find(id_to_index[match["right"]])
        parent[a] = b
    groups = {}
    for i in range(len(records)):
        groups.setdefault(find(i), []).append(i)
    if len(groups) < count:
        raise ValueError("Not enough independent duplicate groups for folds")
    shuffled = list(groups.values())
    random.Random(seed).shuffle(shuffled)
    shuffled.sort(key=len, reverse=True)
    folds = [[] for _ in range(count)]
    for group in shuffled:
        target = min(range(count), key=lambda i: (len(folds[i]), i))
        folds[target].extend(group)
    return [[records[i] for i in sorted(fold)] for fold in folds], len(groups)


def read_records(raw_path, normalized_path):
    def blocks(path):
        text = path.read_text(encoding="utf-8").strip()
        return [block + "\n\n" for block in text.split("\n\n")]

    originals, normalized = blocks(raw_path), blocks(normalized_path)
    if len(originals) != len(normalized):
        raise ValueError(f"Sentence count mismatch: {normalized_path}")
    records = []
    for before, after in zip(originals, normalized):
        raw_sentences = list(parse_incr(io.StringIO(before)))
        sentences = list(parse_incr(io.StringIO(after)))
        if len(raw_sentences) != 1 or len(sentences) != 1:
            raise ValueError(f"Malformed sentence: {normalized_path}")
        raw, sentence = raw_sentences[0], sentences[0]
        sid = sentence.metadata["sent_id"]
        text = sentence.metadata["text"]
        if raw.metadata["sent_id"] != sid or normalize(raw.metadata["text"])[0] != text:
            raise ValueError(f"Source mismatch: {normalized_path}, {sid}")
        records.append({"id": sid, "text": text, "raw_text": raw.metadata["text"],
                        "tokens": sum(isinstance(t["id"], int) for t in sentence),
                        "block": after})
    if len({r["id"] for r in records}) != len(records):
        raise ValueError(f"Duplicate sentence ID: {normalized_path}")
    return records


def run(output):
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    data = {}
    sources = {}
    for key, (treebank, filename, expected) in SOURCES.items():
        normalized = ROOT / "data" / "normalized" / "r2.19" / treebank / filename
        raw = ROOT / "data" / "raw" / treebank / filename
        digest = hashlib.sha256(normalized.read_bytes()).hexdigest()
        if digest != expected:
            raise ValueError(f"Unexpected normalized source hash: {normalized}")
        data[key] = read_records(raw, normalized)
        sources[key] = {"normalized_path": str(normalized.relative_to(ROOT)).replace("\\", "/"),
                        "normalized_sha256": digest,
                        "raw_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
                        "treebank_revision": REVISIONS[treebank]}
    if [len(data[k]) for k in ("train", "test", "ut")] != [483, 201, 500]:
        raise ValueError("Unexpected release sentence counts")
    excluded = {"s129", "s130", "s132"}
    if {r["id"] for r in data["test"] if r["id"] in excluded} != excluded:
        raise ValueError("Expected s129, s130 and s132 not found")
    if not {"s441", "s442", "s443"} <= {r["id"] for r in data["train"]}:
        raise ValueError("Expected s441, s442 and s443 not found")
    data["test"] = [r for r in data["test"] if r["id"] not in excluded]
    folds, group_count = make_folds(data["train"])
    outputs = {"uzudt_train.conllu": data["train"],
               "uzudt_test.conllu": data["test"],
               "ut_test.conllu": data["ut"]}
    fold_info = []
    for i, valid in enumerate(folds, 1):
        ids = {r["id"] for r in valid}
        train = [r for r in data["train"] if r["id"] not in ids]
        cross = pairs(train, valid)
        if cross:
            raise AssertionError(f"Fold {i} has duplicate leakage")
        outputs[f"fold{i}_train.conllu"] = train
        outputs[f"fold{i}_valid.conllu"] = valid
        fold_info.append({"fold": i, "train_sentences": len(train),
                          "valid_sentences": len(valid), "cross_fold_matches": len(cross)})
    overlaps = {f"{a}_vs_{b}": pairs(data[a], data[b])
                for a, b in (("train", "test"), ("train", "ut"), ("test", "ut"))}
    overlaps["train_internal"] = pairs(data["train"], data["train"], same=True)
    audit_path = ROOT / "results" / "containment_block_audit_v3.json"
    audit_text = audit_path.read_text(encoding="utf-8")
    audit = json.loads(audit_text)
    if (audit["release"] != "UD r2.19"
            or audit["normalized_source_sha256"] != {key: value[2] for key, value in SOURCES.items()}
            or audit["v3_test_excluded"] != sorted(excluded)):
        raise ValueError("Containment audit does not match the selected release and split")
    fold_by_id = {r["id"]: i for i, fold in enumerate(folds, 1) for r in fold}
    test_by_id = {r["id"]: r for r in data["test"]}
    train_by_id = {r["id"]: r for r in data["train"]}
    comparisons = audit["comparisons_containment_or_jaccard_at_least_0.6"]
    test_flags = [item for item in comparisons["test_vs_train"] if item["left"] in test_by_id]
    cross_fold_flags = [item for item in comparisons["train_vs_train"]
                        if fold_by_id[item["left"]] != fold_by_id[item["right"]]]
    for item in test_flags:
        score = similarity(test_by_id[item["left"]]["text"],
                           train_by_id[item["right"]]["text"])
        if score != item["jaccard"]:
            raise ValueError("Stale test/train audit score")
    for item in cross_fold_flags:
        score = similarity(train_by_id[item["left"]]["text"],
                           train_by_id[item["right"]]["text"])
        if (item["left_fold"] != fold_by_id[item["left"]]
                or item["right_fold"] != fold_by_id[item["right"]]
                or score != item["jaccard"]):
            raise ValueError("Stale cross-fold audit")
    if not any(item["left"] == "s110" and item["right"] == "s438" for item in test_flags):
        raise ValueError("Expected s110/s438 audit flag not found")
    output.mkdir(parents=True)
    entries = {}
    for name, records in outputs.items():
        payload = "".join(r["block"] for r in records).encode("utf-8")
        (output / name).write_bytes(payload)
        entries[name] = {"sentences": len(records), "tokens": sum(r["tokens"] for r in records),
                         "sha256": hashlib.sha256(payload).hexdigest(),
                         "sent_ids": [r["id"] for r in records]}
    manifest = {
        "version": "v3", "release": "UD r2.19", "seed": SEED, "folds": FOLDS,
        "similarity": "R1/R2, whitespace collapse, casefold, character 3-gram set Jaccard",
        "threshold": THRESHOLD, "grouping": "connected components; seeded shuffle and greedy balancing",
        "train_group_count": group_count, "fold_summary": fold_info,
        "excluded_from_primary_test": sorted(excluded), "sources": sources, "files": entries,
        "overlaps": overlaps,
        "review_flags": {
            "audit_path": "results/containment_block_audit_v3.json",
            "audit_sha256_lf": hashlib.sha256(audit_text.encode("utf-8")).hexdigest(),
            "test_vs_train": test_flags,
            "cross_fold_train": cross_fold_flags,
            "s110_s438_note": "Near pair; word forms differ (aytganini/aytganlarini, xalqi/xalq).",
            "policy": "Flag only; further exclusions or fold changes require user approval.",
        },
        "overlap_policy": "flag only; do not remove additional source sentences",
        "license": "CC BY-SA 4.0; retain source attribution and license notices",
        "source_urls": ["https://github.com/UniversalDependencies/UD_Uzbek-UzUDT",
                        "https://github.com/UniversalDependencies/UD_Uzbek-UT"],
    }
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8", newline="\n")
    print(json.dumps({"group_count": group_count, "folds": fold_info, "overlaps": overlaps},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run(ROOT / "data" / "splits" / "v3")
