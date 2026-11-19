"""Audit token containment and adjacent sentence-ID matches in UD r2.19."""
import hashlib
import io
import json
import re
from itertools import combinations

from conllu import parse_incr

from make_splits import ROOT, SOURCES, canonical, read_records, similarity

OUTPUT = ROOT / "results" / "containment_block_audit_v3.json"
V2_MANIFEST = ROOT / "data" / "splits" / "v2" / "manifest.json"
MIN_TOKENS = 4
BLOCK_THRESHOLD = 0.6


def forms(record):
    sentence = next(parse_incr(io.StringIO(record["block"])))
    return tuple(canonical(token["form"]) for token in sentence
                 if isinstance(token["id"], int))


def containment(left, right):
    """Return all one-based positions of a whole sentence in the other."""
    if min(len(left), len(right)) < MIN_TOKENS:
        return []
    results = []
    for contained, container, direction in (
        (left, right, "left_in_right"),
        (right, left, "right_in_left"),
    ):
        positions = [i + 1 for i in range(len(container) - len(contained) + 1)
                     if container[i:i + len(contained)] == contained]
        if positions:
            results.append({"direction": direction, "positions_1_based": positions})
    return results


def sentence_number(sent_id, scope):
    match = re.fullmatch(r"s(\d+)" if scope != "ut" else r"(\d+)", sent_id)
    if match is None:
        raise ValueError(f"Unexpected {scope} sentence ID: {sent_id}")
    return int(match.group(1))


def candidate_blocks(matches, allow_one_gap, reverse=False):
    """Find maximal ordered matching-ID paths with at least two pairs."""
    coordinates = {(m["left_number"], m["right_number"]): m for m in matches}
    if len(coordinates) != len(matches):
        raise ValueError("Duplicate block coordinates")
    offsets = [(1, 1)]
    if allow_one_gap:
        offsets.extend([(1, 2), (2, 1)])
    if reverse:
        offsets = [(a, -b) for a, b in offsets]
    successors = {
        point: sorted((point[0] + a, point[1] + b) for a, b in offsets
                      if (point[0] + a, point[1] + b) in coordinates)
        for point in coordinates
    }
    has_predecessor = {n for values in successors.values() for n in values}
    blocks = []

    def visit(path):
        next_points = successors[path[-1]]
        if next_points:
            for point in next_points:
                visit(path + [point])
        elif len(path) >= 2:
            members = [coordinates[point] for point in path]
            blocks.append({
                "left_range": [members[0]["left"], members[-1]["left"]],
                "right_range": [members[0]["right"], members[-1]["right"]],
                "pair_count": len(members),
                "pairs": members,
            })

    for point in sorted(coordinates):
        if point not in has_predecessor:
            visit([point])
    return blocks


def pair_record(left, right, fold_by_id=None):
    locations = containment(left["forms"], right["forms"])
    score = similarity(left["text"], right["text"])
    result = {
        "left": left["id"], "right": right["id"],
        "left_tokens": len(left["forms"]), "right_tokens": len(right["forms"]),
        "containment": locations, "jaccard": score,
    }
    if fold_by_id is not None:
        result.update({"left_fold": fold_by_id[left["id"]],
                       "right_fold": fold_by_id[right["id"]]})
    return result


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"Refusing to overwrite {OUTPUT}")
    data = {}
    for key, (tb, filename, expected) in SOURCES.items():
        normalized = ROOT / "data" / "normalized" / "r2.19" / tb / filename
        if hashlib.sha256(normalized.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected normalized source hash: {normalized}")
        data[key] = read_records(ROOT / "data" / "raw" / tb / filename, normalized)
        for record in data[key]:
            record["forms"] = forms(record)
            record["number"] = sentence_number(record["id"], key)
    if [len(data[key]) for key in ("train", "test", "ut")] != [483, 201, 500]:
        raise ValueError("Unexpected release sentence counts")

    manifest = json.loads(V2_MANIFEST.read_text(encoding="utf-8"))
    fold_by_id = {}
    for i in range(1, 6):
        for sent_id in manifest["files"][f"fold{i}_valid.conllu"]["sent_ids"]:
            if sent_id in fold_by_id:
                raise ValueError(f"ID assigned to multiple folds: {sent_id}")
            fold_by_id[sent_id] = i
    if set(fold_by_id) != {r["id"] for r in data["train"]}:
        raise ValueError("Fold IDs do not match train")

    comparisons = {}
    blocks = {}
    for left_name, right_name in (
        ("test", "train"), ("train", "train"), ("test", "test"),
        ("ut", "train"), ("ut", "test"), ("ut", "ut"),
    ):
        left, right = data[left_name], data[right_name]
        pairs = combinations(left, 2) if left_name == right_name else (
            (a, b) for a in left for b in right)
        matches = []
        block_matches = []
        for a, b in pairs:
            item = pair_record(a, b, fold_by_id if left_name == right_name == "train" else None)
            if item["containment"] or item["jaccard"] >= BLOCK_THRESHOLD:
                matches.append(item)
                block_matches.append({**item, "left_number": a["number"],
                                      "right_number": b["number"]})
        name = f"{left_name}_vs_{right_name}"
        comparisons[name] = matches
        blocks[name] = {
            "strict": candidate_blocks(block_matches, False),
            "one_missing_id_per_step": candidate_blocks(block_matches, True),
            "strict_reverse": candidate_blocks(block_matches, False, reverse=True),
            "one_missing_id_per_step_reverse": candidate_blocks(block_matches, True, reverse=True),
        }

    report = {
        "release": "UD r2.19",
        "scope": "Full release: train 483, test 201, UT 500; no sentences excluded",
        "v2_test_excluded": ["s130", "s132"],
        "v3_test_excluded": ["s129", "s130", "s132"],
        "tokenization": "CoNLL-U integer-ID FORM tokens; punctuation included; R1/R2 and casefold",
        "containment": "whole sentence is contiguous token subsequence of another; minimum 4 tokens",
        "jaccard": "normalized whitespace-collapsed casefolded character 3-gram set, threshold >=0.6",
        "block_matching": "containment or Jaccard >=0.6; >=2 matched ID pairs; strict (+1,+1) or gap (+1,+2)/(+2,+1), also reverse right ID direction; maximal paths",
        "normalized_source_sha256": {key: value[2] for key, value in SOURCES.items()},
        "v2_validation_manifest_sha256": hashlib.sha256(V2_MANIFEST.read_bytes()).hexdigest(),
        "comparisons_containment_or_jaccard_at_least_0.6": comparisons,
        "blocks": blocks,
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8", newline="\n")
    print(json.dumps({name: {"pairs": len(comparisons[name]),
                             "strict_blocks": len(blocks[name]["strict"]),
                             "gap_blocks": len(blocks[name]["one_missing_id_per_step"])}
                      for name in comparisons}, indent=2))


if __name__ == "__main__":
    main()
