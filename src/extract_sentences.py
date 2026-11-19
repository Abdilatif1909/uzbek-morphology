"""Extract a bounded, provenance-labelled Wikipedia sample from one local shard."""
import argparse
import hashlib
import json
import random
import re
import sqlite3
import tempfile
import unicodedata
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

import pyarrow.parquet as pq
from conllu import parse_incr
from normalize_apostrophes import ROOT, normalize

TOKEN = re.compile(r"[^\W\d_]+(?:[ʻʼ'‘’][^\W\d_]+)*[ʻʼ'‘’]?|\d+|[^\w\s]", re.UNICODE)
PLACEHOLDER = re.compile(r"\[(?:NAME|ADDRESS|PHONE|EMAIL|BIRTH_DATE|PASSPORT|JSHSHIR|STIR|BANK_CARD|BANK_ACCOUNT|BANK_CODE|MFO|VEHICLE_PLATE|VEHICLE_ID|CADASTRE|SOCIAL_HANDLE|IP_ADDRESS|MAC_ADDRESS|CREDENTIAL)\]")
BOUNDARY = re.compile(r"[.!?…]+(?:[\"”»')\]]+)?(?=\s|$)")


def split_spans(text, abbreviations):
    start = 0
    result = []
    for match in BOUNDARY.finditer(text):
        prefix = text[start:match.end()].rstrip().casefold()
        if any(prefix.endswith(abbr.casefold()) for abbr in abbreviations):
            continue
        fragment = text[start:match.end()].strip()
        if fragment:
            begin = text.find(fragment, start, match.end())
            result.append((fragment, begin, begin + len(fragment)))
        start = match.end()
    fragment = text[start:].strip()
    if fragment:
        begin = text.find(fragment, start)
        result.append((fragment, begin, begin + len(fragment)))
    return result


def split_sentences(text, abbreviations):
    return [fragment for fragment, _, _ in split_spans(text, abbreviations)]


def writing_system(text):
    latin = cyrillic = False
    for char in text:
        if char.isalpha():
            name = unicodedata.name(char, "")
            latin |= "LATIN" in name
            cyrillic |= "CYRILLIC" in name
    if latin and cyrillic:
        return "mixed"
    if cyrillic:
        return "cyrillic"
    return "latin" if latin else "other"


def canonical(text):
    return " ".join(normalize(text)[0].casefold().split())


def ngrams(text, n):
    return {text[i:i+n] for i in range(len(text)-n+1)}


def load_gold(n):
    raw = ROOT / "data" / "raw"
    normalized = ROOT / "data" / "normalized"
    gold, index = [], defaultdict(set)
    files = sorted(raw.glob("UD_Uzbek-*/*.conllu"))
    if len(files) != 3:
        raise RuntimeError("Expected three raw treebank files")
    for path in files:
        counterpart = normalized / path.parent.name / path.name
        with path.open(encoding="utf-8") as a, counterpart.open(encoding="utf-8") as b:
            original, updated = list(parse_incr(a)), list(parse_incr(b))
        if len(original) != len(updated):
            raise RuntimeError(f"Sentence count mismatch: {path}")
        for before, after in zip(original, updated):
            raw_text, norm_text = before.metadata["text"], after.metadata["text"]
            if normalize(raw_text)[0] != norm_text:
                raise RuntimeError(f"Normalized text mismatch in {path}")
            entry = {"treebank": path.parent.name, "file": path.name,
                     "sent_id": before.metadata.get("sent_id"), "raw": raw_text,
                     "norm": norm_text, "grams": ngrams(canonical(norm_text), n)}
            idx = len(gold)
            gold.append(entry)
            for gram in entry["grams"]:
                index[gram].add(idx)
    return gold, index


def leakage(text, normalized, gold, index, config):
    grams = ngrams(canonical(normalized), config["ngram_size"])
    candidates = set()
    for gram in grams:
        candidates.update(index.get(gram, ()))
    matches = []
    for i in candidates:
        entry = gold[i]
        exact = text == entry["raw"]
        normalized_equal = normalized == entry["norm"]
        union = grams | entry["grams"]
        score = len(grams & entry["grams"]) / len(union) if union else 0
        if exact or normalized_equal or score >= config["jaccard_threshold"]:
            matches.append({"treebank": entry["treebank"], "file": entry["file"],
                            "sent_id": entry["sent_id"], "exact": exact,
                            "normalized_equal": normalized_equal, "jaccard": round(score, 6)})
    return matches


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def randomized_documents(pf, config):
    columns = ["id", "source", "format_origin"]
    locations = {}
    for group in range(pf.num_row_groups):
        for batch in pf.iter_batches(row_groups=[group], batch_size=config["batch_size"], columns=columns):
            for doc in batch.to_pylist():
                if doc["source"] == "Wikipedia" and doc["format_origin"] == "Digital":
                    if not doc["id"] or doc["id"] in locations:
                        raise ValueError(f"Missing or duplicated Wikipedia document ID: {doc['id']}")
                    locations[doc["id"]] = group
    order = list(locations)
    random.Random(config["seed"]).shuffle(order)
    yield len(order), None
    with tempfile.TemporaryDirectory(prefix="uz-extract-") as directory:
        with closing(sqlite3.connect(str(Path(directory) / "documents.sqlite"))) as db:
            db.execute("CREATE TABLE documents (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
            for start in range(0, len(order), config["document_batch_size"]):
                selected = order[start:start + config["document_batch_size"]]
                remaining = set(selected)
                groups = sorted({locations[doc_id] for doc_id in selected})
                for group in groups:
                    for batch in pf.iter_batches(
                        row_groups=[group], batch_size=config["batch_size"],
                        columns=["id", "text", "source", "format_origin", "domain", "register"],
                    ):
                        for doc in batch.to_pylist():
                            if (doc["id"] in remaining and doc["source"] == "Wikipedia"
                                    and doc["format_origin"] == "Digital"):
                                db.execute("INSERT INTO documents VALUES (?, ?)",
                                           (doc["id"], json.dumps(doc, ensure_ascii=False)))
                                remaining.remove(doc["id"])
                if remaining:
                    raise RuntimeError(f"Indexed documents missing during second pass: {len(remaining)}")
                db.commit()
                for doc_id in selected:
                    row = db.execute("SELECT payload FROM documents WHERE id = ?", (doc_id,)).fetchone()
                    if row is None:
                        raise RuntimeError(f"Missing staged document: {doc_id}")
                    yield len(order), json.loads(row[0])
                db.execute("DELETE FROM documents")
                db.commit()


def extract(shard, config, out):
    limit = config["max_sentences_per_document"]
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("max_sentences_per_document must be a positive integer")
    batch_size = config["document_batch_size"]
    if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
        raise ValueError("document_batch_size must be a positive integer")
    if shard.name != config["shard_name"] or digest(shard) != config["shard_sha256"]:
        raise ValueError("Shard name or SHA-256 does not match the pinned revision")
    paths = {name: out / name for name in (
        "sentences_sample.jsonl", "sentences_cyrillic.jsonl", "sentences_mixed.jsonl",
        "segmentation_examples.json", "extraction_report.json")}
    if any(p.exists() for p in paths.values()):
        raise FileExistsError("Extraction output already exists; preserve the previous run")
    gold, index = load_gold(config["ngram_size"])
    pf = pq.ParquetFile(shard)
    columns = ["id", "text", "source", "format_origin", "domain", "register"]
    missing = set(columns) - set(pf.schema_arrow.names)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    counts, lengths, leak_counts, accepted_per_doc = Counter(), Counter(), Counter(), Counter()
    examples, leakage_examples, seen = [], [], set()
    rng = random.Random(config["seed"])
    sentence_rng = random.Random(config["seed"])
    sample_count = example_seen = docs = 0
    out.mkdir(parents=True, exist_ok=True)
    with paths["sentences_sample.jsonl"].open("x", encoding="utf-8") as main, \
         paths["sentences_cyrillic.jsonl"].open("x", encoding="utf-8") as cyr, \
         paths["sentences_mixed.jsonl"].open("x", encoding="utf-8") as mixed, \
         closing(randomized_documents(pf, config)) as documents:
        stopped = False
        total_documents, _ = next(documents)
        for _, doc in documents:
            if not isinstance(doc["text"], str) or not doc["id"]:
                raise ValueError("Wikipedia document missing text or id")
            docs += 1
            fragments = split_spans(doc["text"], config["abbreviations"])
            indices = list(range(len(fragments)))
            sentence_rng.shuffle(indices)
            for i in indices:
                original, _, _ = fragments[i]
                counts["candidates"] += 1
                normalized, events = normalize(original)
                script = writing_system(normalized)
                record = {"text": normalized, "doc_id": doc["id"], "source": doc["source"],
                          "domain": doc["domain"], "register": doc["register"],
                          "shard": shard.name, "shard_sha256": config["shard_sha256"],
                          "revision": config["revision"], "sentence_index": i,
                          "document_sentence_count": len(fragments),
                          "apos_flag": any(e["rule"] == "R2" for e in events),
                          "normalization_changed": normalized != original, "script": script}
                if script in ("cyrillic", "mixed"):
                    record["leakage_flag"] = leakage(original, normalized, gold, index, config)
                    target = cyr if script == "cyrillic" else mixed
                    target.write(json.dumps(record, ensure_ascii=False) + "\n")
                    counts["separated_" + script] += 1
                    continue
                if script != "latin":
                    counts["rejected_no_latin"] += 1
                    continue
                tokens = TOKEN.findall(normalized)
                if len(tokens) < config["min_tokens"]:
                    counts["rejected_short"] += 1
                    continue
                if len(tokens) > config["max_tokens"]:
                    counts["rejected_long"] += 1
                    continue
                if PLACEHOLDER.search(normalized):
                    counts["rejected_placeholder"] += 1
                    continue
                noisy = sum(unicodedata.category(c) in ("Cc", "Cf", "Cs", "Co", "Cn")
                            or c == "\ufffd" for c in normalized if not c.isspace())
                denominator = sum(not c.isspace() for c in normalized)
                if denominator and noisy / denominator > config["max_noise_fraction"]:
                    counts["rejected_noise"] += 1
                    continue
                key = canonical(normalized)
                if key in seen:
                    counts["rejected_duplicate"] += 1
                    continue
                if accepted_per_doc[doc["id"]] >= limit:
                    counts["rejected_document_limit"] += 1
                    continue
                seen.add(key)
                record["leakage_flag"] = leakage(original, normalized, gold, index, config)
                matches = record["leakage_flag"]
                for flag in ("exact", "normalized_equal"):
                    leak_counts[flag] += any(m[flag] for m in matches)
                leak_counts["near"] += any(m["jaccard"] >= config["jaccard_threshold"] for m in matches)
                if matches and len(leakage_examples) < 20:
                    leakage_examples.append({"doc_id": doc["id"], "sentence_index": i, "matches": matches})
                counts["apos_flagged"] += record["apos_flag"]
                main.write(json.dumps(record, ensure_ascii=False) + "\n")
                accepted_per_doc[doc["id"]] += 1
                sample_count += 1
                lengths[len(tokens)] += 1
                example_seen += 1
                neighbors = fragments[max(0, i-1):i+2]
                example = {"doc_id": doc["id"], "sentence_index": i,
                           "input_excerpt": doc["text"][neighbors[0][1]:neighbors[-1][2]],
                           "result_sentences": [s[0] for s in neighbors]}
                if len(examples) < 20:
                    examples.append(example)
                else:
                    chosen = rng.randrange(example_seen)
                    if chosen < 20:
                        examples[chosen] = example
                if sample_count >= config["sample_limit"]:
                    stopped = True
                    break
            if stopped:
                break
    if sample_count < config["sample_limit"]:
        raise RuntimeError(f"Only {sample_count} usable sentences found, expected {config['sample_limit']}")
    report = {"revision": config["revision"], "shard": shard.name,
              "shard_sha256": config["shard_sha256"], "documents_seen": docs,
              "eligible_documents_in_shard": total_documents,
              "accepted": sample_count, "counts": counts, "token_length_distribution": lengths,
              "leakage_counts_overlapping": leak_counts, "leakage_examples": leakage_examples,
              "jaccard_threshold": config["jaccard_threshold"], "ngram_size": config["ngram_size"],
              "seed": config["seed"], "scope": "random document and within-document order; stopped at sample limit",
              "max_sentences_per_document": limit,
              "accepted_documents": len(accepted_per_doc),
              "accepted_sentences_per_document_distribution": dict(sorted(Counter(accepted_per_doc.values()).items())),
              "document_limit_scope": "accepted Latin sample only; separated Cyrillic and mixed records are retained",
              "filter_order": ["script separation", "length", "placeholder", "noise", "duplicate", "document limit"],
              "labels_warning": "domain and register are automatically generated"}
    for key, value in (("segmentation_examples.json", examples), ("extraction_report.json", report)):
        with paths[key].open("x", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shard", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("extract_config.json"))
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "external" / "v3")
    args = parser.parse_args()
    with args.config.open(encoding="utf-8") as f:
        config = json.load(f)
    extract(args.shard, config, args.output_dir)


if __name__ == "__main__":
    main()
