"""V4 tashqi fold train qismlaridan guruhlangan ichki dev hosil qilish."""

import hashlib
import json
import random
from pathlib import Path

from conllu import parse

from v4_data import V4DataLoader


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "docs" / "tier23_policy.json"
POLICY_SHA256 = "bee6be2cc0eef52f0c6800248216eb313a251daaf6f9976fa447fe8d199a2c63"
OUTPUT = ROOT / "data" / "splits" / "v4_internal_dev"
FINAL_OUTPUT = ROOT / "data" / "splits" / "v4_internal_dev_final"
SEED = 42


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def choose_dev(ids, pairs, seed=SEED):
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate sentence ID in outer train.")
    parent = {sid: sid for sid in ids}

    def find(sid):
        while parent[sid] != sid:
            parent[sid] = parent[parent[sid]]
            sid = parent[sid]
        return sid

    for pair in pairs:
        left, right = pair["left"], pair["right"]
        if (left in parent) != (right in parent):
            raise ValueError(f"V4 group crosses outer fold: {left}, {right}")
        if left in parent:
            parent[find(left)] = find(right)

    groups = {}
    for sid in ids:
        groups.setdefault(find(sid), []).append(sid)
    shuffled = list(groups.values())
    random.Random(seed).shuffle(shuffled)
    target = (len(ids) + 5) // 10
    if target < 1:
        raise ValueError("Outer train is too small for a 10% dev split.")

    # Subset sum keeps groups intact while reaching the nearest integer to 10%.
    choices = {0: ()}
    for index, group in enumerate(shuffled):
        for count, picked in sorted(choices.copy().items(), reverse=True):
            new_count = count + len(group)
            if new_count <= target and new_count not in choices:
                choices[new_count] = picked + (index,)
        if target in choices:
            break
    if target not in choices:
        raise ValueError(f"Cannot select {target} dev sentences without splitting groups.")
    return {sid for index in choices[target] for sid in shuffled[index]}


def final_split():
    """C33: to'liq UzUDT train uchun C26 tartibidagi ichki dev (test ochilmaydi)."""
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Frozen Tier 2/3 policy SHA-256 mismatch.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    loader = V4DataLoader()
    if sha256(loader.manifest_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("Frozen V4 manifest SHA-256 mismatch.")
    source = loader.split_dir / "uzudt_train.conllu"
    entry = loader.manifest["files"]["uzudt_train.conllu"]
    if sha256(source) != entry["sha256"]:
        raise ValueError("UzUDT train SHA-256 mismatch.")
    sentences = parse(source.read_text(encoding="utf-8"))
    ids = [str(sentence.metadata["sent_id"]) for sentence in sentences]
    if ids != entry["sent_ids"] or ids != [s.sent_id for s in loader.load_train()]:
        raise ValueError("UzUDT train sentence order mismatch.")
    dev_ids = choose_dev(ids, loader.manifest["train_grouping_pairs"])
    partitions, contents = {}, {}
    for name, selected in (
        ("train", [s for s in sentences if str(s.metadata["sent_id"]) not in dev_ids]),
        ("dev", [s for s in sentences if str(s.metadata["sent_id"]) in dev_ids]),
    ):
        content = "".join(sentence.serialize() for sentence in selected).encode("utf-8")
        filename = f"final_{name}.conllu"
        contents[filename] = content
        partitions[name] = {
            "filename": filename,
            "sentences": len(selected),
            "sent_ids": [str(sentence.metadata["sent_id"]) for sentence in selected],
            "sha256": hashlib.sha256(content).hexdigest(),
        }
    manifest = {
        "version": "v4-internal-dev-final-v1",
        "decision": "C33 (C26 procedure applied to the full UzUDT train)",
        "policy_sha256": POLICY_SHA256,
        "v4_manifest_sha256": policy["data"]["manifest_sha256"],
        "seed": SEED,
        "target": "nearest integer to 10% of full train, ties rounded up",
        "grouping": "V4 train_grouping_pairs transitive components",
        "selection": "seeded shuffle, first exact-target subset by group",
        "source": source.name,
        "source_sha256": entry["sha256"],
        "train": partitions["train"],
        "dev": partitions["dev"],
    }
    manifest_path = FINAL_OUTPUT / "manifest.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text(encoding="utf-8")) != manifest:
            raise ValueError(f"Existing final internal dev manifest mismatch: {manifest_path}")
    for filename, content in contents.items():
        path = FINAL_OUTPUT / filename
        if path.exists() and sha256(path) != hashlib.sha256(content).hexdigest():
            raise ValueError(f"Existing final internal dev file SHA-256 mismatch: {path}")
    FINAL_OUTPUT.mkdir(parents=True, exist_ok=True)
    for filename, content in contents.items():
        path = FINAL_OUTPUT / filename
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(content)
    if not manifest_path.exists():
        with manifest_path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    print(f"final: train={partitions['train']['sentences']}, dev={partitions['dev']['sentences']}")
    print(f"manifest_sha256={sha256(manifest_path)}")


def main():
    if sha256(POLICY_PATH) != POLICY_SHA256:
        raise ValueError("Frozen Tier 2/3 policy SHA-256 mismatch.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    loader = V4DataLoader()
    if sha256(loader.manifest_path) != policy["data"]["manifest_sha256"]:
        raise ValueError("Frozen V4 manifest SHA-256 mismatch.")
    folds = []
    for number in range(1, 6):
        fold = loader.load_fold(number)
        source = loader.split_dir / f"fold{number}_train.conllu"
        sentences = parse(source.read_text(encoding="utf-8"))
        ids = [str(sentence.metadata["sent_id"]) for sentence in sentences]
        if ids != [sentence.sent_id for sentence in fold.train]:
            raise ValueError(f"Fold {number} sentence order mismatch.")
        dev_ids = choose_dev(ids, loader.manifest["train_grouping_pairs"])
        partitions = {}
        for name, selected in (
            ("train", [s for s in sentences if str(s.metadata["sent_id"]) not in dev_ids]),
            ("dev", [s for s in sentences if str(s.metadata["sent_id"]) in dev_ids]),
        ):
            content = "".join(sentence.serialize() for sentence in selected).encode("utf-8")
            partitions[name] = {
                "filename": f"fold{number}_{name}.conllu",
                "sentences": len(selected),
                "sent_ids": [str(sentence.metadata["sent_id"]) for sentence in selected],
                "sha256": hashlib.sha256(content).hexdigest(),
                "_content": content,
            }
        folds.append({
            "fold": number,
            "source": source.name,
            "source_sha256": sha256(source),
            "train": partitions["train"],
            "dev": partitions["dev"],
        })

    contents = {}
    for fold in folds:
        for name in ("train", "dev"):
            partition = fold[name]
            contents[partition["filename"]] = partition.pop("_content")
    manifest = {
        "version": "v4-internal-dev-v1",
        "policy_sha256": POLICY_SHA256,
        "v4_manifest_sha256": policy["data"]["manifest_sha256"],
        "seed": SEED,
        "target": "nearest integer to 10% of outer train, ties rounded up",
        "grouping": "V4 train_grouping_pairs transitive components",
        "selection": "seeded shuffle, first exact-target subset by group",
        "folds": folds,
    }
    manifest_path = OUTPUT / "manifest.json"
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing != manifest:
            raise ValueError(f"Existing internal dev manifest mismatch: {manifest_path}")
    for filename, content in contents.items():
        path = OUTPUT / filename
        if path.exists() and sha256(path) != hashlib.sha256(content).hexdigest():
            raise ValueError(f"Existing internal dev file SHA-256 mismatch: {path}")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for filename, content in contents.items():
        path = OUTPUT / filename
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(content)
    if not manifest_path.exists():
        with manifest_path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    for fold in folds:
        print(f"fold{fold['fold']}: train={fold['train']['sentences']}, "
              f"dev={fold['dev']['sentences']}")
    print(f"manifest_sha256={sha256(manifest_path)}")


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--final"]:
        final_split()
    elif sys.argv[1:]:
        raise SystemExit("Usage: make_inner_splits.py [--final]")
    else:
        main()
