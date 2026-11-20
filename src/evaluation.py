"""Gold-tokenized dependency evaluation using the pinned CoNLL 2018 script."""
import argparse
import hashlib
import importlib.util
import json
import math
import random
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from conllu import parse


ROOT = Path(__file__).resolve().parents[1]
OFFICIAL_EVALUATOR_VERSION = "1.2"
OFFICIAL_EVALUATOR_COMMIT = "f2bc4dd16326d149d68bb53b427d3266fbe6a00a"
OFFICIAL_EVALUATOR_SHA256 = "589506a892ccb4aa8b0164b2dcc6536ecb571441786f0618c0f6328656c1a582"
OFFICIAL_EVALUATOR_URL = (
    "https://github.com/ufal/conll2018/blob/"
    f"{OFFICIAL_EVALUATOR_COMMIT}/evaluation_script/conll18_ud_eval.py"
)
OFFICIAL_EVALUATOR_PATH = ROOT / "data" / "external" / "conll18_ud_eval.py"
LENGTH_BUCKETS = ("1-5", "6-10", "11-20", "21+")


@dataclass(frozen=True)
class Token:
    id: int
    form: str
    upos: str
    head: int
    deprel: str


@dataclass(frozen=True)
class Sentence:
    sent_id: str
    tokens: tuple


@dataclass(frozen=True)
class SentenceCounts:
    sent_id: str
    tokens: int
    uas_correct: int
    las_correct: int
    nonpunct_tokens: int
    nonpunct_uas_correct: int
    nonpunct_las_correct: int


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_official_evaluator(path=None):
    script_path = Path(path) if path is not None else OFFICIAL_EVALUATOR_PATH
    if not script_path.is_file():
        raise FileNotFoundError(
            "Pinned CoNLL 2018 evaluator is missing. Download the source at "
            f"{OFFICIAL_EVALUATOR_URL} to {script_path}."
        )
    actual_hash = _sha256_file(script_path)
    if actual_hash != OFFICIAL_EVALUATOR_SHA256:
        raise ValueError(
            f"CoNLL 2018 evaluator SHA-256 mismatch: expected "
            f"{OFFICIAL_EVALUATOR_SHA256}, got {actual_hash}."
        )
    spec = importlib.util.spec_from_file_location(
        "_pinned_conll18_ud_eval", script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load pinned evaluator from {script_path}.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_sentences(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    parsed = parse(path.read_text(encoding="utf-8"))
    sentences = []
    seen_ids = set()
    for index, token_list in enumerate(parsed, start=1):
        sent_id = str(token_list.metadata.get("sent_id", f"sentence-{index}"))
        if sent_id in seen_ids:
            raise ValueError(f"Duplicate sent_id in {path}: {sent_id}")
        seen_ids.add(sent_id)
        tokens = []
        for row in token_list:
            token_id = row.get("id")
            if not isinstance(token_id, int):
                continue
            form = row.get("form")
            upos = row.get("upostag")
            head = row.get("head")
            deprel = row.get("deprel")
            if not isinstance(form, str) or not isinstance(upos, str):
                raise ValueError(f"Missing FORM or UPOS in {path}, sent_id={sent_id}.")
            if isinstance(head, bool) or not isinstance(head, int):
                raise ValueError(f"Invalid HEAD in {path}, sent_id={sent_id}, ID={token_id}.")
            if not isinstance(deprel, str) or deprel == "_":
                raise ValueError(f"Invalid DEPREL in {path}, sent_id={sent_id}, ID={token_id}.")
            tokens.append(Token(token_id, form, upos, head, deprel))
        if not tokens:
            raise ValueError(f"No syntactic tokens in {path}, sent_id={sent_id}.")
        if [token.id for token in tokens] != list(range(1, len(tokens) + 1)):
            raise ValueError(f"Non-consecutive syntactic token IDs in {path}, sent_id={sent_id}.")
        if any(token.head < 0 or token.head > len(tokens) for token in tokens):
            raise ValueError(f"HEAD outside sentence in {path}, sent_id={sent_id}.")
        sentences.append(Sentence(sent_id, tuple(tokens)))
    if not sentences:
        raise ValueError(f"No sentences in {path}.")
    return sentences


def _base_deprel(deprel):
    return deprel.split(":", 1)[0]


def _length_bucket(length):
    if length <= 5:
        return "1-5"
    if length <= 10:
        return "6-10"
    if length <= 20:
        return "11-20"
    return "21+"


def _metric(correct, total):
    return {"correct": correct, "total": total,
            "score": correct / total if total else None}


def _scope_counts(group, sentence_ids):
    return {
        "sentences": len(sentence_ids),
        "tokens": group["tokens"],
        "uas": _metric(group["uas_correct"], group["tokens"]),
        "las": _metric(group["las_correct"], group["tokens"]),
    }


def _score_breakdowns(gold_sentences, system_sentences):
    deprel_groups = {
        "all_tokens": defaultdict(
            lambda: {"tokens": 0, "uas_correct": 0, "las_correct": 0, "sent_ids": set()}),
        "without_punct": defaultdict(
            lambda: {"tokens": 0, "uas_correct": 0, "las_correct": 0, "sent_ids": set()}),
    }
    length_groups = {
        "all_tokens": defaultdict(
            lambda: {"tokens": 0, "uas_correct": 0, "las_correct": 0, "sent_ids": set()}),
        "without_punct": defaultdict(
            lambda: {"tokens": 0, "uas_correct": 0, "las_correct": 0, "sent_ids": set()}),
    }

    for gold_sentence, system_sentence in zip(gold_sentences, system_sentences):
        bucket = _length_bucket(len(gold_sentence.tokens))
        length_groups["all_tokens"][bucket]["sent_ids"].add(gold_sentence.sent_id)
        for gold, system in zip(gold_sentence.tokens, system_sentence.tokens):
            uas_correct = gold.head == system.head
            las_correct = uas_correct and _base_deprel(gold.deprel) == _base_deprel(system.deprel)
            relation = _base_deprel(gold.deprel)
            scopes = ["all_tokens"]
            if gold.upos != "PUNCT":
                scopes.append("without_punct")
            for scope in scopes:
                relation_group = deprel_groups[scope][relation]
                relation_group["tokens"] += 1
                relation_group["uas_correct"] += int(uas_correct)
                relation_group["las_correct"] += int(las_correct)
                relation_group["sent_ids"].add(gold_sentence.sent_id)

                length_group = length_groups[scope][bucket]
                length_group["tokens"] += 1
                length_group["uas_correct"] += int(uas_correct)
                length_group["las_correct"] += int(las_correct)
                length_group["sent_ids"].add(gold_sentence.sent_id)

    def serialize(groups):
        return {
            scope: {
                name: _scope_counts(group, group["sent_ids"])
                for name, group in sorted(by_name.items())
            }
            for scope, by_name in groups.items()
        }

    return {
        "deprel_base": serialize(deprel_groups),
        "sentence_length_tokens": serialize(length_groups),
    }


def evaluate_files(gold_path, system_path, official_script=None, run_id=None):
    gold_path = Path(gold_path)
    system_path = Path(system_path)
    gold_sentences = _read_sentences(gold_path)
    system_sentences = _read_sentences(system_path)
    if len(gold_sentences) != len(system_sentences):
        raise ValueError("Gold and system sentence counts differ.")

    for gold_sentence, system_sentence in zip(gold_sentences, system_sentences):
        if gold_sentence.sent_id != system_sentence.sent_id:
            raise ValueError(
                f"sent_id mismatch: {gold_sentence.sent_id} != {system_sentence.sent_id}.")
        if [token.form for token in gold_sentence.tokens] != [
                token.form for token in system_sentence.tokens]:
            raise ValueError(
                f"Gold-tokenization FORM mismatch in sent_id={gold_sentence.sent_id}.")

    official = _load_official_evaluator(official_script)
    with gold_path.open("r", encoding="utf-8") as stream:
        gold_ud = official.load_conllu(stream)
    with system_path.open("r", encoding="utf-8") as stream:
        system_ud = official.load_conllu(stream)
    official_scores = official.evaluate(gold_ud, system_ud)

    sentence_counts = []
    punct_tokens = 0
    for gold_sentence, system_sentence in zip(gold_sentences, system_sentences):
        uas_correct = las_correct = nonpunct_tokens = 0
        nonpunct_uas_correct = nonpunct_las_correct = 0
        for gold, system in zip(gold_sentence.tokens, system_sentence.tokens):
            head_correct = gold.head == system.head
            label_correct = head_correct and (
                _base_deprel(gold.deprel) == _base_deprel(system.deprel))
            uas_correct += int(head_correct)
            las_correct += int(label_correct)
            if gold.upos == "PUNCT":
                punct_tokens += 1
            else:
                nonpunct_tokens += 1
                nonpunct_uas_correct += int(head_correct)
                nonpunct_las_correct += int(label_correct)
        sentence_counts.append(SentenceCounts(
            sent_id=gold_sentence.sent_id,
            tokens=len(gold_sentence.tokens),
            uas_correct=uas_correct,
            las_correct=las_correct,
            nonpunct_tokens=nonpunct_tokens,
            nonpunct_uas_correct=nonpunct_uas_correct,
            nonpunct_las_correct=nonpunct_las_correct,
        ))

    all_tokens = sum(row.tokens for row in sentence_counts)
    all_uas_correct = sum(row.uas_correct for row in sentence_counts)
    all_las_correct = sum(row.las_correct for row in sentence_counts)
    if (official_scores["UAS"].correct, official_scores["LAS"].correct,
            official_scores["UAS"].gold_total, official_scores["LAS"].gold_total) != (
            all_uas_correct, all_las_correct, all_tokens, all_tokens):
        raise RuntimeError("Local gold-tokenized counts disagree with the official evaluator.")

    def official_metric(score):
        return {
            "precision": score.precision,
            "recall": score.recall,
            "f1": score.f1,
            "aligned_accuracy": score.aligned_accuracy,
            "correct": score.correct,
            "gold_total": score.gold_total,
            "system_total": score.system_total,
            "aligned_total": score.aligned_total,
        }

    nonpunct_total = sum(row.nonpunct_tokens for row in sentence_counts)
    report = {
        "run_id": run_id,
        "official_evaluator": {
            "name": "CoNLL 2018 UD evaluation script",
            "version": OFFICIAL_EVALUATOR_VERSION,
            "commit": OFFICIAL_EVALUATOR_COMMIT,
            "sha256": OFFICIAL_EVALUATOR_SHA256,
            "source": OFFICIAL_EVALUATOR_URL,
        },
        "files": {
            "gold": {"name": gold_path.name, "sha256": _sha256_file(gold_path)},
            "system": {"name": system_path.name, "sha256": _sha256_file(system_path)},
        },
        "corpus": {
            "sentences": len(gold_sentences),
            "tokens": all_tokens,
            "punct_tokens": punct_tokens,
        },
        "primary_official_punct_included": {
            "UAS": official_metric(official_scores["UAS"]),
            "LAS": official_metric(official_scores["LAS"]),
        },
        "secondary_without_punct": {
            "UAS": _metric(
                sum(row.nonpunct_uas_correct for row in sentence_counts), nonpunct_total),
            "LAS": _metric(
                sum(row.nonpunct_las_correct for row in sentence_counts), nonpunct_total),
        },
        "breakdowns": _score_breakdowns(
            gold_sentences, system_sentences),
        "sentence_scores": [asdict(row) for row in sentence_counts],
    }
    return report


def sentence_counts_from_report(report):
    return [SentenceCounts(**row) for row in report["sentence_scores"]]


def _paired_rows(scores_a, scores_b, metric, scope):
    if metric not in ("uas", "las"):
        raise ValueError("metric must be 'uas' or 'las'.")
    if scope not in ("all", "without_punct"):
        raise ValueError("scope must be 'all' or 'without_punct'.")
    if len(scores_a) != len(scores_b) or not scores_a:
        raise ValueError("Paired scores must contain the same non-empty sentence set.")
    by_id_b = {row.sent_id: row for row in scores_b}
    if len(by_id_b) != len(scores_b):
        raise ValueError("Duplicate sent_id in system B scores.")
    if len({row.sent_id for row in scores_a}) != len(scores_a):
        raise ValueError("Duplicate sent_id in system A scores.")

    denominator = "tokens" if scope == "all" else "nonpunct_tokens"
    correct = f"{metric}_correct" if scope == "all" else f"nonpunct_{metric}_correct"
    paired = []
    for row_a in scores_a:
        row_b = by_id_b.get(row_a.sent_id)
        if row_b is None or getattr(row_a, denominator) != getattr(row_b, denominator):
            raise ValueError(f"Unpaired sentence or token count mismatch: {row_a.sent_id}.")
        if getattr(row_a, denominator) > 0:
            paired.append((getattr(row_a, denominator),
                           getattr(row_a, correct), getattr(row_b, correct)))
    if not paired:
        raise ValueError("No eligible tokens for this metric scope.")
    return paired


def _paired_difference(paired, selected=None, swaps=None):
    if swaps is None:
        indices = list(range(len(paired))) if selected is None else list(selected)
        total = sum(paired[index][0] for index in indices)
        correct_a = sum(paired[index][1] for index in indices)
        correct_b = sum(paired[index][2] for index in indices)
    else:
        total = sum(row[0] for row in paired)
        differences = [
            (row[1] - row[2]) * (-1 if swaps[index] else 1)
            for index, row in enumerate(paired)
        ]
        return sum(differences) / total
    return (correct_a - correct_b) / total


def _percentile(sorted_values, probability):
    position = (len(sorted_values) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return sorted_values[lower]
    fraction = position - lower
    return sorted_values[lower] * (1 - fraction) + sorted_values[upper] * fraction


def paired_bootstrap_ci(
        scores_a, scores_b, metric="las", scope="all",
        n_resamples=10_000, seed=42, confidence=0.95):
    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
        raise ValueError("n_resamples must be a positive integer.")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1.")
    paired = _paired_rows(scores_a, scores_b, metric, scope)
    point = _paired_difference(paired)
    rng = random.Random(seed)
    values = []
    for _ in range(n_resamples):
        sample = [rng.randrange(len(paired)) for _ in paired]
        values.append(_paired_difference(paired, selected=sample))
    values.sort()
    tail = (1 - confidence) / 2
    return {
        "metric": metric,
        "scope": scope,
        "system_a_minus_b": point,
        "confidence": confidence,
        "ci_low": _percentile(values, tail),
        "ci_high": _percentile(values, 1 - tail),
        "n_sentences": len(paired),
        "n_resamples": n_resamples,
        "seed": seed,
    }


def paired_randomization_test(
        scores_a, scores_b, metric="las", scope="all",
        n_resamples=10_000, seed=42):
    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
        raise ValueError("n_resamples must be a positive integer.")
    paired = _paired_rows(scores_a, scores_b, metric, scope)
    observed = _paired_difference(paired)
    rng = random.Random(seed)
    extreme = 0
    for _ in range(n_resamples):
        swaps = [bool(rng.getrandbits(1)) for _ in paired]
        permuted = _paired_difference(paired, swaps=swaps)
        if abs(permuted) >= abs(observed) - 1e-12:
            extreme += 1
    return {
        "metric": metric,
        "scope": scope,
        "system_a_minus_b": observed,
        "p_value_two_sided": (extreme + 1) / (n_resamples + 1),
        "n_sentences": len(paired),
        "n_resamples": n_resamples,
        "seed": seed,
        "test": "paired sentence-level randomization",
    }


def _percent(value):
    return "NA" if value is None else f"{100 * value:.2f}%"


def report_markdown(report):
    primary = report["primary_official_punct_included"]
    secondary = report["secondary_without_punct"]
    lines = [
        f"# Evaluation: {report.get('run_id') or 'unnamed'}",
        "",
        f"Official evaluator: version {report['official_evaluator']['version']}, "
        f"commit `{report['official_evaluator']['commit']}`, "
        f"SHA-256 `{report['official_evaluator']['sha256']}`.",
        "",
        "| Metric | Official CoNLL 2018 (punctuation included) | PUNCTsiz |",
        "|---|---:|---:|",
        f"| UAS | {_percent(primary['UAS']['f1'])} | "
        f"{_percent(secondary['UAS']['score'])} |",
        f"| LAS | {_percent(primary['LAS']['f1'])} | "
        f"{_percent(secondary['LAS']['score'])} |",
        "",
        f"Gaplar: {report['corpus']['sentences']}; tokenlar: "
        f"{report['corpus']['tokens']}; PUNCT tokenlar: {report['corpus']['punct_tokens']}.",
        "",
        "## Gold DEPREL bo'yicha",
        "",
    ]
    for scope, groups in report["breakdowns"]["deprel_base"].items():
        lines.extend([
            f"### {scope}",
            "",
            "| DEPREL (subtypesiz) | Token | UAS | LAS |",
            "|---|---:|---:|---:|",
        ])
        for relation, values in groups.items():
            lines.append(
                f"| {relation} | {values['tokens']} | "
                f"{_percent(values['uas']['score'])} | {_percent(values['las']['score'])} |"
            )
        lines.append("")
    lines.extend(["## Gap uzunligi bo'yicha", ""])
    for scope, groups in report["breakdowns"]["sentence_length_tokens"].items():
        lines.extend([
            f"### {scope}",
            "",
            "| Token oralig'i | Gap | Token | UAS | LAS |",
            "|---|---:|---:|---:|---:|",
        ])
        for bucket in LENGTH_BUCKETS:
            values = groups.get(bucket)
            if values is None:
                continue
            lines.append(
                f"| {bucket} | {values['sentences']} | {values['tokens']} | "
                f"{_percent(values['uas']['score'])} | {_percent(values['las']['score'])} |"
            )
        lines.append("")
    return "\n".join(lines)


def write_report(report, output_dir, run_id):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", run_id):
        raise ValueError("run_id must contain only letters, digits, dot, underscore or hyphen.")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{run_id}.json"
    markdown_path = output_dir / f"{run_id}.md"
    if json_path.exists() or markdown_path.exists():
        raise FileExistsError(f"Refusing to overwrite report for run_id={run_id}.")
    json_text = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    markdown_text = report_markdown(report) + "\n"
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json_text)
    with markdown_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown_text)
    return json_path, markdown_path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", required=True, type=Path)
    parser.add_argument("--system", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "evaluation")
    parser.add_argument("--official-script", type=Path, default=OFFICIAL_EVALUATOR_PATH)
    args = parser.parse_args(argv)
    report = evaluate_files(
        args.gold, args.system, official_script=args.official_script, run_id=args.run_id)
    json_path, markdown_path = write_report(report, args.output_dir, args.run_id)
    print(json.dumps({"json": str(json_path), "markdown": str(markdown_path)},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
