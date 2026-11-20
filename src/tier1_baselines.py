"""Deterministic CPU-only Tier 1 baselines for the frozen V4 splits."""
import argparse
import hashlib
import json
import re
import statistics
import tempfile
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from evaluation import evaluate_files
from v4_data import (
    V4DataLoader,
    uzudt_test_variants,
)


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "docs" / "tier1_policy.json"
POLICY_SHA256 = "b6490ec03be42c2de06a108ce331a8130b6485533cff4b0fd15c2312bf34d654"
OUTPUT_DIR = ROOT / "results" / "baselines"
CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
BASELINE_SPECS = (
    ("trivial_left_chain", "trivial", "left", None),
    ("trivial_right_chain", "trivial", "right", None),
    ("stat_form_only", "statistical", None, "form_only"),
    ("stat_gold_upos", "statistical", None, "gold_upos"),
    ("stat_gold_upos_feats", "statistical", None, "gold_upos_feats"),
)


@dataclass(frozen=True)
class Prediction:
    sent_id: str
    heads: tuple
    deprels: tuple


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_frozen_policy():
    actual = _sha256_file(POLICY_PATH)
    if actual != POLICY_SHA256:
        raise ValueError(
            f"Tier 1 policy SHA-256 mismatch: expected {POLICY_SHA256}, got {actual}.")
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    if policy.get("version") != "tier1-policy-v1":
        raise ValueError("Unexpected Tier 1 policy version.")
    return policy, actual


def is_punctuation_form(form):
    return bool(form) and all(
        unicodedata.category(char)[0] in ("P", "S") for char in form)


def _is_root_relation(deprel):
    return deprel.split(":", 1)[0] == "root"


def _most_common(counter):
    if not counter:
        raise ValueError("Cannot select a majority label from an empty counter.")
    maximum = max(counter.values())
    return min(label for label, count in counter.items() if count == maximum)


def _global_nonroot_labels(sentences):
    counts = Counter(
        token.deprel
        for sentence in sentences
        for token in sentence.tokens
        if not _is_root_relation(token.deprel)
    )
    if not counts:
        raise ValueError("Fold-train has no non-root DEPREL labels.")
    return counts


def _punctuation_label_counts(sentences):
    counts = defaultdict(Counter)
    for sentence in sentences:
        for token in sentence.tokens:
            if is_punctuation_form(token.form) and not _is_root_relation(token.deprel):
                counts[token.model_form][token.deprel] += 1
    return counts


def _label_key(token, condition):
    if condition == "form_only":
        return token.model_form
    if condition == "gold_upos":
        return token.gold_upos
    if condition == "gold_upos_feats":
        return token.gold_upos, token.gold_feats
    raise ValueError(f"Unknown input condition: {condition}")


def _feature_key(token, condition):
    return _label_key(token, condition)


class TrivialChain:
    def __init__(self, train_sentences, direction):
        if direction not in ("left", "right"):
            raise ValueError("direction must be 'left' or 'right'.")
        self.direction = direction
        self.global_label = _most_common(_global_nonroot_labels(train_sentences))
        self.punctuation_labels = _punctuation_label_counts(train_sentences)

    def _punctuation_label(self, token):
        return _most_common(
            self.punctuation_labels.get(token.model_form, Counter())
            or Counter({self.global_label: 1})
        )

    def predict(self, sentence):
        if not sentence.tokens:
            raise ValueError(f"Empty sentence: {sentence.sent_id}.")
        heads = [None] * len(sentence.tokens)
        deprels = [None] * len(sentence.tokens)
        nonpunct = [
            index for index, token in enumerate(sentence.tokens)
            if not is_punctuation_form(token.form)
        ]
        if nonpunct:
            root = nonpunct[0] if self.direction == "left" else nonpunct[-1]
        else:
            root = 0
        heads[root] = 0
        deprels[root] = "root"

        if self.direction == "left":
            for position in range(1, len(nonpunct)):
                dependent = nonpunct[position]
                heads[dependent] = sentence.tokens[nonpunct[position - 1]].id
                deprels[dependent] = self.global_label
        else:
            for position in range(len(nonpunct) - 1):
                dependent = nonpunct[position]
                heads[dependent] = sentence.tokens[nonpunct[position + 1]].id
                deprels[dependent] = self.global_label

        root_id = sentence.tokens[root].id
        for index, token in enumerate(sentence.tokens):
            if is_punctuation_form(token.form) and index != root:
                heads[index] = root_id
                deprels[index] = self._punctuation_label(token)
        prediction = Prediction(sentence.sent_id, tuple(heads), tuple(deprels))
        return prediction


class StatisticalBaseline:
    def __init__(self, train_sentences, condition):
        if condition not in CONDITIONS:
            raise ValueError(f"Unknown input condition: {condition}")
        self.condition = condition
        self.global_labels = _global_nonroot_labels(train_sentences)
        self.global_label = _most_common(self.global_labels)
        self.punctuation_labels = _punctuation_label_counts(train_sentences)
        self.label_counts = defaultdict(Counter)
        self.offset_counts = defaultdict(Counter)

        for sentence in train_sentences:
            by_id = {token.id: token for token in sentence.tokens}
            for dependent in sentence.tokens:
                if (is_punctuation_form(dependent.form)
                        or dependent.head == 0
                        or _is_root_relation(dependent.deprel)):
                    continue
                self.label_counts[_label_key(dependent, condition)][
                    dependent.deprel] += 1
                head = by_id.get(dependent.head)
                if head is None or is_punctuation_form(head.form):
                    continue
                pair = (_feature_key(head, condition),
                        _feature_key(dependent, condition))
                self.offset_counts[pair][head.id - dependent.id] += 1

    def _punctuation_label(self, token):
        return _most_common(
            self.punctuation_labels.get(token.model_form, Counter())
            or Counter({self.global_label: 1})
        )

    def _deprel(self, token):
        key = _label_key(token, self.condition)
        counters = [self.label_counts.get(key)]
        if self.condition == "gold_upos_feats":
            counters.append(self.label_counts.get(token.gold_upos))
        for counter in counters:
            if counter:
                return _most_common(counter)
        return self.global_label

    def _root_index(self, sentence, nonpunct):
        if not nonpunct:
            return 0
        if self.condition == "form_only":
            return nonpunct[-1]
        verbs = [
            index for index in nonpunct
            if sentence.tokens[index].gold_upos in ("VERB", "AUX")
        ]
        return verbs[-1] if verbs else nonpunct[-1]

    @staticmethod
    def _modal_offset(counter):
        highest_count = max(counter.values())
        tied = [
            candidate for candidate, count in counter.items()
            if count == highest_count
        ]
        offset = min(tied, key=lambda value: (abs(value), value))
        return offset, highest_count

    def predict(self, sentence):
        if not sentence.tokens:
            raise ValueError(f"Empty sentence: {sentence.sent_id}.")
        heads = [None] * len(sentence.tokens)
        deprels = [None] * len(sentence.tokens)
        nonpunct = [
            index for index, token in enumerate(sentence.tokens)
            if not is_punctuation_form(token.form)
        ]
        root = self._root_index(sentence, nonpunct)
        root_id = sentence.tokens[root].id
        heads[root] = 0
        deprels[root] = "root"
        reached = {root}
        pending = set(nonpunct) - reached

        while pending:
            candidates = []
            for dependent_index in pending:
                dependent = sentence.tokens[dependent_index]
                dependent_key = _feature_key(dependent, self.condition)
                for head_index in reached:
                    head = sentence.tokens[head_index]
                    pair = (_feature_key(head, self.condition), dependent_key)
                    counter = self.offset_counts.get(pair)
                    if not counter:
                        continue
                    modal_offset, frequency = self._modal_offset(counter)
                    offset = head.id - dependent.id
                    if offset == modal_offset:
                        candidates.append((
                            -frequency, abs(offset), dependent.id, head.id,
                            dependent_index, head_index,
                        ))
            if candidates:
                _, _, _, _, dependent_index, head_index = min(candidates)
            else:
                dependent_index = min(
                    pending,
                    key=lambda index: (
                        abs(sentence.tokens[index].id - root_id),
                        sentence.tokens[index].id,
                    ),
                )
                head_index = min(
                    reached,
                    key=lambda index: (
                        abs(sentence.tokens[dependent_index].id
                            - sentence.tokens[index].id),
                        sentence.tokens[index].id,
                    ),
                )
            dependent = sentence.tokens[dependent_index]
            head = sentence.tokens[head_index]
            heads[dependent_index] = head.id
            deprels[dependent_index] = self._deprel(dependent)
            reached.add(dependent_index)
            pending.remove(dependent_index)

        for index, token in enumerate(sentence.tokens):
            if is_punctuation_form(token.form) and index != root:
                heads[index] = root_id
                deprels[index] = self._punctuation_label(token)
        return Prediction(sentence.sent_id, tuple(heads), tuple(deprels))


def validate_tree(sentence, prediction):
    errors = []
    count = len(sentence.tokens)
    if prediction.sent_id != sentence.sent_id:
        errors.append("sent_id mismatch")
    if len(prediction.heads) != count or len(prediction.deprels) != count:
        return errors + ["token count mismatch"]

    roots = []
    for index, (head, deprel) in enumerate(
            zip(prediction.heads, prediction.deprels), start=1):
        if isinstance(head, bool) or not isinstance(head, int) or not 0 <= head <= count:
            errors.append(f"invalid HEAD at token {index}")
            continue
        if head == index:
            errors.append(f"self-head at token {index}")
        if head == 0:
            roots.append(index)
            if deprel != "root":
                errors.append(f"root relation missing at token {index}")
        elif _is_root_relation(deprel):
            errors.append(f"non-root token {index} has root DEPREL")
    if len(roots) != 1:
        errors.append(f"expected one root, found {len(roots)}")

    for start in range(1, count + 1):
        visited = set()
        current = start
        while current != 0:
            if current in visited:
                errors.append(f"cycle from token {start}")
                break
            visited.add(current)
            if not 1 <= current <= count:
                errors.append(f"head chain from token {start} leaves sentence")
                break
            head = prediction.heads[current - 1]
            if isinstance(head, bool) or not isinstance(head, int) or not 0 <= head <= count:
                errors.append(f"head chain from token {start} has unassigned HEAD")
                break
            current = head
    return errors


def _make_baseline(kind, train_sentences, direction=None, condition=None):
    if kind == "trivial":
        return TrivialChain(train_sentences, direction)
    if kind == "statistical":
        return StatisticalBaseline(train_sentences, condition)
    raise ValueError(f"Unknown baseline kind: {kind}")


def _conllu_blocks(text):
    blocks = []
    current = []
    for line in text.splitlines():
        if not line:
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line)
    if current:
        blocks.append(current)
    return blocks


def _block_sent_id(block, index):
    for line in block:
        if line.startswith("# sent_id = "):
            return line.split("=", 1)[1].strip()
    return f"sentence-{index}"


def render_conllu(source_path, sentences, predictions, destination, selected_ids=None):
    source_path = Path(source_path)
    destination = Path(destination)
    sentence_by_id = {sentence.sent_id: sentence for sentence in sentences}
    prediction_by_id = (
        {prediction.sent_id: prediction for prediction in predictions}
        if predictions is not None else None
    )
    if (prediction_by_id is not None
            and set(sentence_by_id) != set(prediction_by_id)):
        raise ValueError("Sentence and prediction inventories differ.")
    desired_ids = set(sentence_by_id) if selected_ids is None else set(selected_ids)
    if not desired_ids.issubset(sentence_by_id):
        raise ValueError("Requested output contains unknown sentence IDs.")

    rendered = []
    seen = set()
    for block_index, block in enumerate(
            _conllu_blocks(source_path.read_text(encoding="utf-8")), start=1):
        sent_id = _block_sent_id(block, block_index)
        if sent_id not in desired_ids:
            continue
        sentence = sentence_by_id[sent_id]
        prediction = prediction_by_id[sent_id] if prediction_by_id is not None else None
        token_index = 0
        output_block = []
        for line in block:
            if line.startswith("#"):
                output_block.append(line)
                continue
            columns = line.split("\t")
            if len(columns) != 10:
                raise ValueError(f"Invalid CoNLL-U row in {source_path}: {line}")
            if columns[0].isdigit():
                if token_index >= len(sentence.tokens):
                    raise ValueError(f"Too many syntactic tokens in {source_path}, {sent_id}.")
                if columns[1] != sentence.tokens[token_index].form:
                    raise ValueError(f"FORM mismatch while writing {sent_id}.")
                if prediction is not None:
                    columns[6] = str(prediction.heads[token_index])
                    columns[7] = prediction.deprels[token_index]
                token_index += 1
            output_block.append("\t".join(columns))
        if token_index != len(sentence.tokens):
            raise ValueError(f"Token count mismatch while writing {sent_id}.")
        rendered.append("\n".join(output_block))
        seen.add(sent_id)
    if seen != desired_ids:
        raise ValueError(f"Source file is missing sentences: {sorted(desired_ids - seen)}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n\n".join(rendered) + "\n\n")
    return destination


def _evaluation_summary(report):
    primary = report["primary_official_punct_included"]
    secondary = report["secondary_without_punct"]
    return {
        "official_punctuation_included": {
            "uas": primary["UAS"]["f1"],
            "las": primary["LAS"]["f1"],
        },
        "without_punct": {
            "uas": secondary["UAS"]["score"],
            "las": secondary["LAS"]["score"],
        },
        "sentences": report["corpus"]["sentences"],
        "tokens": report["corpus"]["tokens"],
    }


def _code_hashes():
    return {
        name: _sha256_file(ROOT / "src" / name)
        for name in ("tier1_baselines.py", "v4_data.py", "evaluation.py")
    }


def _validate_run_id(run_id):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", run_id):
        raise ValueError("run_id must contain only letters, digits, dot, underscore or hyphen.")


def _write_json_and_markdown(payload, output_dir, basename, markdown):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{basename}.json"
    markdown_path = output_dir / f"{basename}.md"
    if json_path.exists() or markdown_path.exists():
        raise FileExistsError(f"Refusing to overwrite {basename}.")
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with markdown_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown.rstrip() + "\n")
    return json_path, markdown_path


def _fold_averages(runs):
    result = {}
    metric_names = (
        ("official_punctuation_included", "uas"),
        ("official_punctuation_included", "las"),
        ("without_punct", "uas"),
        ("without_punct", "las"),
    )
    for baseline_name, _, _, _ in BASELINE_SPECS:
        baseline_runs = [
            run for run in runs
            if run["baseline"] == baseline_name and run.get("metrics") is not None
        ]
        averages = {}
        for scope, metric in metric_names:
            values = [run["metrics"][scope][metric] for run in baseline_runs]
            averages[f"{scope}_{metric}"] = {
                "mean": statistics.mean(values),
                "sample_sd": statistics.stdev(values) if len(values) > 1 else 0.0,
            }
        result[baseline_name] = averages
    return result


def _validation_markdown(report):
    lines = [
        f"# Tier 1 CV validation: {report['run_id']}",
        "",
        f"Policy SHA-256: `{report['policy_sha256']}`.",
        f"Noto'g'ri daraxtlar: {report['invalid_tree_count']} (kutilgan 0).",
        "",
        "| Baseline | Condition | Fold | Train | Valid | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for run in report["runs"]:
        metrics = run.get("metrics")
        if metrics is None:
            values = ["NA"] * 4
        else:
            values = [
                f"{100 * metrics['official_punctuation_included']['uas']:.2f}%",
                f"{100 * metrics['official_punctuation_included']['las']:.2f}%",
                f"{100 * metrics['without_punct']['uas']:.2f}%",
                f"{100 * metrics['without_punct']['las']:.2f}%",
            ]
        lines.append(
            f"| {run['baseline']} | {run['condition']} | {run['fold']} | "
            f"{run['train_sentences']} | {run['validation_sentences']} | "
            + " | ".join(values) + " |"
        )
    lines.extend(["", "## Fold o'rtachasi va sample SD", ""])
    lines.extend([
        "| Baseline | Ko'rsatkich | O'rtacha | Sample SD |",
        "|---|---|---:|---:|",
    ])
    for baseline, metrics in report.get("fold_averages", {}).items():
        for metric, values in metrics.items():
            lines.append(
                f"| {baseline} | {metric} | {100 * values['mean']:.2f}% | "
                f"{100 * values['sample_sd']:.2f}% |"
            )
    return "\n".join(lines)


def run_validation(run_id, output_dir=OUTPUT_DIR, loader=None):
    _validate_run_id(run_id)
    _, policy_hash = load_frozen_policy()
    loader = loader or V4DataLoader()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    runs = []
    invalid_trees = []
    with tempfile.TemporaryDirectory(prefix=f".tier1_{run_id}_", dir=output_dir) as temp:
        temp_dir = Path(temp)
        for fold_number in range(1, 6):
            fold = loader.load_fold(fold_number)
            valid_source = loader.split_dir / f"fold{fold_number}_valid.conllu"
            for baseline_name, kind, direction, condition in BASELINE_SPECS:
                model = _make_baseline(kind, fold.train, direction, condition)
                predictions = [model.predict(sentence) for sentence in fold.validation]
                errors = [
                    {"sent_id": sentence.sent_id,
                     "errors": validate_tree(sentence, prediction)}
                    for sentence, prediction in zip(fold.validation, predictions)
                ]
                errors = [item for item in errors if item["errors"]]
                invalid_trees.extend(
                    {"baseline": baseline_name, "fold": fold_number, **item}
                    for item in errors
                )
                run = {
                    "run_id": f"{run_id}-{baseline_name}-fold{fold_number}",
                    "policy_sha256": policy_hash,
                    "baseline": baseline_name,
                    "condition": condition or "condition_independent",
                    "fold": fold_number,
                    "train_sentences": len(fold.train),
                    "validation_sentences": len(fold.validation),
                    "invalid_tree_count": len(errors),
                    "invalid_trees": errors,
                    "metrics": None,
                }
                if not errors:
                    prediction_path = temp_dir / f"{baseline_name}_fold{fold_number}.conllu"
                    render_conllu(
                        valid_source, fold.validation, predictions, prediction_path)
                    evaluation = evaluate_files(
                        valid_source, prediction_path, run_id=run["run_id"])
                    run["evaluation"] = evaluation
                    run["metrics"] = _evaluation_summary(evaluation)
                runs.append(run)

    report = {
        "phase": "validation",
        "run_id": run_id,
        "policy_path": str(POLICY_PATH.relative_to(ROOT)),
        "policy_sha256": policy_hash,
        "code_sha256": _code_hashes(),
        "folds_completed": sorted({run["fold"] for run in runs}),
        "invalid_tree_count": len(invalid_trees),
        "invalid_trees": invalid_trees,
        "runs": runs,
    }
    if report["invalid_tree_count"] == 0:
        report["fold_averages"] = _fold_averages(runs)
    markdown = _validation_markdown(report)
    json_path, markdown_path = _write_json_and_markdown(
        report, output_dir, f"tier1_validation_{run_id}", markdown)
    report["output_files"] = {
        "json": str(json_path.relative_to(ROOT)),
        "markdown": str(markdown_path.relative_to(ROOT)),
    }
    if report["invalid_tree_count"]:
        raise RuntimeError(
            f"Invalid tree count is {report['invalid_tree_count']}; "
            "validation report was written and final-test evaluation was not run.")
    return report


def run_final_tests(run_id, validation_report_path, output_dir=OUTPUT_DIR, loader=None):
    _validate_run_id(run_id)
    _, policy_hash = load_frozen_policy()
    validation_path = Path(validation_report_path)
    if not validation_path.is_absolute():
        validation_path = ROOT / validation_path
    validation = json.loads(validation_path.read_text(encoding="utf-8"))
    if (validation.get("phase") != "validation"
            or validation.get("run_id") != run_id
            or validation.get("policy_sha256") != policy_hash
            or validation.get("invalid_tree_count") != 0
            or len(validation.get("folds_completed", [])) != 5):
        raise ValueError("A complete, valid CV report for this run and policy is required.")
    current_code_hashes = _code_hashes()
    if validation.get("code_sha256") != current_code_hashes:
        raise ValueError("Baseline code changed after validation; refusing test access.")

    loader = loader or V4DataLoader()
    train = loader.load_train()
    uzudt_test = loader.load_uzudt_test(deliberate=True)
    ut_test = loader.load_ut_test(deliberate=True)
    uzudt_views = uzudt_test_variants(uzudt_test)
    prepared = []
    invalid_trees = []
    for baseline_name, kind, direction, condition in BASELINE_SPECS:
        model = _make_baseline(kind, train, direction, condition)
        uzudt_predictions = [model.predict(sentence) for sentence in uzudt_test]
        predictions_by_id = {
            prediction.sent_id: prediction for prediction in uzudt_predictions
        }
        test_sets = (
            ("uzudt_test_all", uzudt_test, uzudt_predictions,
             loader.split_dir / "uzudt_test.conllu", None),
            ("uzudt_test_without_flagged", uzudt_views["without_flagged"],
             [predictions_by_id[sentence.sent_id]
              for sentence in uzudt_views["without_flagged"]],
             loader.split_dir / "uzudt_test.conllu",
             {sentence.sent_id for sentence in uzudt_views["without_flagged"]}),
            ("ut_test_all", ut_test, [model.predict(sentence) for sentence in ut_test],
             loader.split_dir / "ut_test.conllu", None),
        )
        for test_name, sentences, predictions, source_path, selected_ids in test_sets:
            errors = [
                {"sent_id": sentence.sent_id,
                 "errors": validate_tree(sentence, prediction)}
                for sentence, prediction in zip(sentences, predictions)
            ]
            errors = [item for item in errors if item["errors"]]
            invalid_trees.extend(
                {"baseline": baseline_name, "test_set": test_name, **item}
                for item in errors
            )
            prepared.append({
                "baseline": baseline_name,
                "kind": kind,
                "condition": condition or "condition_independent",
                "test_set": test_name,
                "sentences": sentences,
                "predictions": predictions,
                "source_path": source_path,
                "selected_ids": selected_ids,
                "invalid_tree_count": len(errors),
                "invalid_trees": errors,
            })
    if invalid_trees:
        tree_report = {
            "phase": "final_tree_validation",
            "run_id": run_id,
            "policy_sha256": policy_hash,
            "invalid_tree_count": len(invalid_trees),
            "invalid_trees": invalid_trees,
            "metrics_computed": False,
        }
        _write_json_and_markdown(
            tree_report, output_dir, f"tier1_final_tree_validation_{run_id}",
            f"# Final tree validation: {run_id}\n\n"
            f"Noto'g'ri daraxtlar: {len(invalid_trees)}. Metrikalar hisoblanmadi.\n")
        raise RuntimeError(
            f"Invalid test prediction trees: {len(invalid_trees)}; "
            "test metrics were not computed.")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    model_reports = []
    with tempfile.TemporaryDirectory(prefix=f".tier1_final_{run_id}_", dir=output_dir) as temp:
        temp_dir = Path(temp)
        for baseline_name, kind, direction, condition in BASELINE_SPECS:
            cv_runs = [
                run for run in validation["runs"]
                if run["baseline"] == baseline_name
            ]
            test_results = {}
            for item in prepared:
                if item["baseline"] != baseline_name:
                    continue
                safe_name = item["test_set"]
                predicted_path = temp_dir / f"{baseline_name}_{safe_name}.conllu"
                render_conllu(
                    item["source_path"], item["sentences"], item["predictions"],
                    predicted_path, selected_ids=item["selected_ids"])
                if item["selected_ids"] is None:
                    gold_path = item["source_path"]
                else:
                    gold_path = temp_dir / f"gold_{baseline_name}_{safe_name}.conllu"
                    render_conllu(
                        item["source_path"], item["sentences"], None, gold_path,
                        selected_ids=item["selected_ids"])
                    predicted_path = temp_dir / f"pred_{baseline_name}_{safe_name}.conllu"
                    render_conllu(
                        item["source_path"], item["sentences"], item["predictions"],
                        predicted_path, selected_ids=item["selected_ids"])
                evaluation = evaluate_files(
                    gold_path, predicted_path,
                    run_id=f"{run_id}-{baseline_name}-{safe_name}")
                test_results[safe_name] = {
                    "run_id": f"{run_id}-{baseline_name}-{safe_name}",
                    "invalid_tree_count": item["invalid_tree_count"],
                    "evaluation": evaluation,
                    "metrics": _evaluation_summary(evaluation),
                }
            model_report = {
                "phase": "final",
                "run_id": run_id,
                "baseline": baseline_name,
                "condition": condition or "condition_independent",
                "policy_path": str(POLICY_PATH.relative_to(ROOT)),
                "policy_sha256": policy_hash,
                "code_sha256": current_code_hashes,
                "cv_validation": {
                    "fold_runs": cv_runs,
                    "fold_averages": validation["fold_averages"][baseline_name],
                },
                "final_tests": test_results,
            }
            model_reports.append(model_report)

    for model_report in model_reports:
        baseline_name = model_report["baseline"]
        markdown = _final_markdown(model_report)
        _write_json_and_markdown(
            model_report, output_dir, f"tier1_{baseline_name}_{run_id}", markdown)
    return model_reports


def _final_markdown(report):
    lines = [
        f"# Tier 1: {report['baseline']}",
        "",
        f"Run ID: `{report['run_id']}`; condition: `{report['condition']}`.",
        f"Policy SHA-256: `{report['policy_sha256']}`.",
        "",
        "## 5-fold validation",
        "",
        "| Fold | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS |",
        "|---:|---:|---:|---:|---:|",
    ]
    for run in report["cv_validation"]["fold_runs"]:
        metrics = run["metrics"]
        lines.append(
            f"| {run['fold']} | "
            f"{100 * metrics['official_punctuation_included']['uas']:.2f}% | "
            f"{100 * metrics['official_punctuation_included']['las']:.2f}% | "
            f"{100 * metrics['without_punct']['uas']:.2f}% | "
            f"{100 * metrics['without_punct']['las']:.2f}% |"
        )
    lines.extend([
        "",
        "## Final test",
        "",
        "| To'plam / variant | UAS | LAS | PUNCTsiz UAS | PUNCTsiz LAS | Noto'g'ri daraxt |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for test_name, result in report["final_tests"].items():
        metrics = result["metrics"]
        lines.append(
            f"| {test_name} | "
            f"{100 * metrics['official_punctuation_included']['uas']:.2f}% | "
            f"{100 * metrics['official_punctuation_included']['las']:.2f}% | "
            f"{100 * metrics['without_punct']['uas']:.2f}% | "
            f"{100 * metrics['without_punct']['las']:.2f}% | "
            f"{result['invalid_tree_count']} |"
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("validation", "final"), default="validation")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--validation-report", type=Path)
    args = parser.parse_args(argv)
    if args.phase == "validation":
        report = run_validation(args.run_id)
    else:
        if args.validation_report is None:
            parser.error("--validation-report is required for --phase final.")
        report = run_final_tests(args.run_id, args.validation_report)
    if args.phase == "final":
        summary = {
            "phase": args.phase,
            "run_id": args.run_id,
            "policy_sha256": report[0]["policy_sha256"] if report else None,
            "invalid_tree_count": sum(
                result["invalid_tree_count"]
                for model in report
                for result in model["final_tests"].values()
            ),
            "baselines": [model["baseline"] for model in report],
        }
    else:
        summary = {
            "phase": args.phase,
            "run_id": args.run_id,
            "policy_sha256": report.get("policy_sha256"),
            "invalid_tree_count": report.get("invalid_tree_count", 0),
        }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
