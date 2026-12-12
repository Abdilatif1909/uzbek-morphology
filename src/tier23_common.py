"""Shared data preparation and validation for frozen Tier 2/3 CV runs."""
import json
from pathlib import Path

from conllu import parse

from evaluation import _read_sentences, evaluate_files
from normalize_apostrophes import normalize


ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = (
    "form_only",
    "gold_upos",
    "gold_upos_feats",
    "predicted_morphology",
)


def normalize_form(form):
    normalized, _ = normalize(form)
    return normalized.lower()


def _read_conllu(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    return parse(path.read_text(encoding="utf-8"))


def prepare_condition_file(source_path, output_path, condition):
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown input condition: {condition}.")
    sentences = _read_conllu(source_path)
    for sentence in sentences:
        for token in sentence:
            if not isinstance(token.get("id"), int):
                continue
            token["form"] = normalize_form(token["form"])
            token["lemma"] = None
            token["xpos"] = None
            if condition == "form_only":
                token["upos"] = None
                token["feats"] = None
            elif condition == "gold_upos":
                token["feats"] = None
            # Note: HEAD/DEPREL PRESERVED for training/validation
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("".join(sentence.serialize() for sentence in sentences))
    return output_path


def prepare_predict_input(source_path, output_path, condition):
    """Prepare input for predict phase: clear HEAD/DEPREL (no gold syntax)."""
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown input condition: {condition}.")
    sentences = _read_conllu(source_path)
    for sentence in sentences:
        for token in sentence:
            if not isinstance(token.get("id"), int):
                continue
            token["form"] = normalize_form(token["form"])
            token["lemma"] = None
            token["xpos"] = None
            # Clear parsing: no gold syntax in predict input
            token["head"] = None
            token["deprel"] = None
            if condition == "form_only":
                token["upos"] = None
                token["feats"] = None
            elif condition == "gold_upos":
                token["feats"] = None
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("".join(sentence.serialize() for sentence in sentences))
    return output_path


def merge_predictions(gold_path, native_prediction_path, output_path):
    gold_sentences = _read_conllu(gold_path)
    predicted_sentences = _read_conllu(native_prediction_path)
    if len(gold_sentences) != len(predicted_sentences):
        raise ValueError("Prediction sentence count differs from gold.")

    for gold, predicted in zip(gold_sentences, predicted_sentences):
        gold_id = gold.metadata.get("sent_id")
        predicted_id = predicted.metadata.get("sent_id")
        if gold_id != predicted_id:
            raise ValueError(f"sent_id mismatch: {gold_id} != {predicted_id}.")
        gold_words = [token for token in gold if isinstance(token.get("id"), int)]
        predicted_words = [
            token for token in predicted if isinstance(token.get("id"), int)]
        if len(gold_words) != len(predicted_words):
            raise ValueError(f"Token count mismatch in sent_id={gold_id}.")
        for original, system in zip(gold_words, predicted_words):
            if original["id"] != system["id"]:
                raise ValueError(f"Token ID mismatch in sent_id={gold_id}.")
            if normalize_form(original["form"]) != system["form"]:
                raise ValueError(f"Normalized FORM mismatch in sent_id={gold_id}.")
            if not isinstance(system.get("head"), int):
                raise ValueError(f"Missing predicted HEAD in sent_id={gold_id}.")
            if not isinstance(system.get("deprel"), str):
                raise ValueError(f"Missing predicted DEPREL in sent_id={gold_id}.")
            original["head"] = system["head"]
            original["deprel"] = system["deprel"]

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("".join(sentence.serialize() for sentence in gold_sentences))
    return output_path


def inspect_predictions(gold_path, system_path):
    sentences = _read_sentences(gold_path)
    system = _read_sentences(system_path)
    if len(sentences) != len(system):
        raise ValueError("Sentence count differs after prediction merge.")
    invalid = []
    root_label_mismatch_tokens = 0
    for gold_sentence, system_sentence in zip(sentences, system):
        errors = []
        tokens = system_sentence.tokens
        if gold_sentence.sent_id != system_sentence.sent_id:
            errors.append("sent_id mismatch")
        if len(tokens) != len(gold_sentence.tokens):
            errors.append("token count mismatch")
        roots = sum(token.head == 0 for token in tokens)
        if roots != 1:
            errors.append(f"expected one root, found {roots}")
        for token in tokens:
            root_label = token.deprel.split(":", 1)[0] == "root"
            if (token.head == 0 and token.deprel != "root") or (token.head != 0 and root_label):
                root_label_mismatch_tokens += 1
            visited = set()
            current = token.id
            while current:
                if current in visited:
                    errors.append(f"cycle from token {token.id}")
                    break
                if not 1 <= current <= len(tokens):
                    errors.append(f"head chain from token {token.id} leaves sentence")
                    break
                visited.add(current)
                current = tokens[current - 1].head
        if errors:
            invalid.append({
                "sent_id": gold_sentence.sent_id,
                "errors": errors,
            })
    return invalid, root_label_mismatch_tokens


def validate_predictions(gold_path, system_path):
    return inspect_predictions(gold_path, system_path)[0]


def evaluate_saved_predictions(gold_path, system_path, *, run_id):
    """C29: tuzilma xatolari qat'iy, root yorlig'i nomuvofiqligi faqat sanaladi.

    Bashoratga hech qanday post-processing qo'llanmaydi.
    """
    invalid, mismatches = inspect_predictions(gold_path, system_path)
    if invalid:
        # Rasmiy evaluator bunday daraxtda UDError beradi; aniq xato bilan to'xtaymiz.
        raise ValueError(f"Invalid prediction trees: {invalid}")
    report = evaluate_files(gold_path, system_path, run_id=run_id)
    report["invalid_tree_count"] = 0
    report["invalid_trees"] = []
    report["root_label_mismatch_tokens"] = mismatches
    return report


def run_evaluation(gold_path, native_prediction_path, system_output_path,
                   *, run_id):
    merge_predictions(gold_path, native_prediction_path, system_output_path)
    return evaluate_saved_predictions(gold_path, system_output_path, run_id=run_id)


def write_json_exclusive(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    return path
