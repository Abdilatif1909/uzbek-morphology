"""Isolated-environment worker for UDPipe 1 Tier 2 CV trials."""
import argparse
import hashlib
import json
import tempfile
import time
from pathlib import Path

from ufal.udpipe import (
    InputFormat,
    Model,
    OutputFormat,
    ProcessingError,
    Sentence,
    Sentences,
    Trainer,
    Version,
)


FIXED_SETTINGS = {
    "iterations": 10,
    "hidden_layer": 200,
    "batch_size": 10,
    "learning_rate_final": 0.001,
    "early_stopping": 1,
}


def _read_sentences(path):
    parser = InputFormat.newConlluInputFormat()
    parser.setText(Path(path).read_text(encoding="utf-8"))
    error = ProcessingError()
    sentences = Sentences()
    sentence = Sentence()
    while parser.nextSentence(sentence, error):
        sentences.append(sentence)
        sentence = Sentence()
    if error.occurred():
        raise ValueError(f"UDPipe CoNLL-U read failed: {error.message}")
    if not len(sentences):
        raise ValueError(f"No sentences in {path}.")
    return sentences


def _token_signature(sentence):
    return (
        sentence.getSentId(),
        tuple(
            (sentence.words[index].id, sentence.words[index].form)
            for index in range(1, len(sentence.words))
        ),
    )


def _parse_options(condition, parameters):
    values = {
        "use_gold_tags": 0 if condition == "predicted_morphology" else 1,
        **FIXED_SETTINGS,
    }
    if parameters:
        values.update(parameters)
    if condition == "form_only":
        values["embedding_upostag"] = 0
        values["embedding_feats"] = 0
    elif condition == "gold_upos":
        values["embedding_feats"] = 0
    return ";".join(f"{key}={value}" for key, value in values.items())


def run_udpipe(train_path, valid_path, condition, parameters,
               output_path, metadata_path):
    train = _read_sentences(train_path)
    validation = _read_sentences(valid_path)
    tagger = Trainer.DEFAULT if condition == "predicted_morphology" else Trainer.NONE
    parser_options = _parse_options(condition, parameters)
    error = ProcessingError()
    started = time.perf_counter()
    model_bytes = Trainer.train(
        "morphodita_parsito",
        train,
        validation,
        Trainer.NONE,
        tagger,
        parser_options,
        error,
    )
    training_seconds = time.perf_counter() - started
    if error.occurred() or not model_bytes:
        raise RuntimeError(error.message or "UDPipe returned an empty model.")

    output_path = Path(output_path)
    metadata_path = Path(metadata_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    output_format = OutputFormat.newConlluOutputFormat()
    with tempfile.TemporaryDirectory(
            prefix="udpipe-model-", dir=output_path.parent) as temp_dir:
        model_path = Path(temp_dir) / "model.udpipe"
        model_path.write_bytes(bytes(model_bytes))
        model = Model.load(str(model_path))
        if not model:
            raise RuntimeError("UDPipe could not load its trained model.")

        predictions = []
        with output_path.open("x", encoding="utf-8", newline="\n") as stream:
            for sentence in _read_sentences(valid_path):
                expected_signature = _token_signature(sentence)
                error = ProcessingError()
                if condition == "predicted_morphology":
                    if not model.tag(sentence, Model.DEFAULT, error):
                        raise RuntimeError(error.message or "UDPipe tagging failed.")
                    if error.occurred():
                        raise RuntimeError(error.message)
                if not model.parse(sentence, Model.DEFAULT, error):
                    raise RuntimeError(error.message or "UDPipe parsing failed.")
                if error.occurred():
                    raise RuntimeError(error.message)
                if _token_signature(sentence) != expected_signature:
                    raise RuntimeError(
                        f"UDPipe changed sentence ID or normalized FORM in "
                        f"{expected_signature[0]}.")
                predictions.append([
                    sentence.getSentId(),
                    [
                        [
                            sentence.words[index].id,
                            sentence.words[index].form,
                            sentence.words[index].head,
                            sentence.words[index].deprel,
                        ]
                        for index in range(1, len(sentence.words))
                    ],
                ])
                stream.write(output_format.writeSentence(sentence))
            stream.write(output_format.finishDocument())

    roundtrip = _read_sentences(output_path)
    expected_count = len(validation)
    if len(roundtrip) != expected_count:
        raise RuntimeError("UDPipe CoNLL-U round-trip sentence count mismatch.")
    for expected, actual in zip(predictions, roundtrip):
        if expected[0] != actual.getSentId():
            raise RuntimeError("UDPipe CoNLL-U round-trip sent_id mismatch.")
        expected_tokens = tuple((row[0], row[1]) for row in expected[1])
        actual_tokens = tuple(
            (actual.words[index].id, actual.words[index].form)
            for index in range(1, len(actual.words))
        )
        if expected_tokens != actual_tokens:
            raise RuntimeError("UDPipe CoNLL-U round-trip ID/FORM mismatch.")

    digest = hashlib.sha256(output_path.read_bytes()).hexdigest()
    version = Version.current()
    metadata = {
        "tool": "UDPipe 1",
        "tool_version": f"{version.major}.{version.minor}.{version.patch}",
        "condition": condition,
        "parameters": parameters,
        "fixed_settings": FIXED_SETTINGS,
        "parser_options": parser_options,
        "train_sentences": len(train),
        "validation_sentences": expected_count,
        "training_seconds": training_seconds,
        "prediction_sha256": digest,
        "round_trip": "passed",
        "test_access": False,
    }
    with metadata_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(metadata, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(metadata, ensure_ascii=False, allow_nan=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--valid", type=Path, required=True)
    parser.add_argument("--condition", required=True, choices=(
        "form_only", "gold_upos", "gold_upos_feats", "predicted_morphology"))
    parser.add_argument("--parameters", default="{}")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    args = parser.parse_args()
    parameters = json.loads(args.parameters)
    if not isinstance(parameters, dict):
        raise ValueError("--parameters must be a JSON object.")
    run_udpipe(
        args.train,
        args.valid,
        args.condition,
        parameters,
        args.output,
        args.metadata,
    )


if __name__ == "__main__":
    main()
