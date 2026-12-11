"""Separate UDPipe training and prediction processes for CV v2."""

import argparse
import json
import time
from importlib.metadata import version
from pathlib import Path

from ufal.udpipe import Model, OutputFormat, ProcessingError, Trainer, Version

from tier23_worker import FIXED_SETTINGS, _parse_options, _read_sentences, _token_signature


def train(train_path, dev_path, condition, parameters, model_path, metadata_path):
    train_sentences = _read_sentences(train_path)
    dev_sentences = _read_sentences(dev_path)
    tagger = Trainer.DEFAULT if condition == "predicted_morphology" else Trainer.NONE
    error = ProcessingError()
    started = time.perf_counter()
    model = Trainer.train(
        "morphodita_parsito", train_sentences, dev_sentences,
        Trainer.NONE, tagger, _parse_options(condition, parameters), error,
    )
    elapsed = time.perf_counter() - started
    if error.occurred() or not model:
        raise RuntimeError(error.message or "UDPipe returned an empty model.")
    with Path(model_path).open("xb") as stream:
        stream.write(bytes(model))
    metadata = {
        "condition": condition,
        "parameters": parameters,
        "fixed_settings": FIXED_SETTINGS,
        "training_seconds": elapsed,
        "train_sentences": len(train_sentences),
        "dev_sentences": len(dev_sentences),
        "seed_argument_available": False,
    }
    with Path(metadata_path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(metadata, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def predict(model_path, input_path, condition, output_path):
    model = Model.load(str(model_path))
    if not model:
        raise RuntimeError("UDPipe could not load its trained model.")
    sentences = _read_sentences(input_path)
    output_format = OutputFormat.newConlluOutputFormat()
    signatures = []
    with Path(output_path).open("x", encoding="utf-8", newline="\n") as stream:
        for sentence in sentences:
            signature = _token_signature(sentence)
            error = ProcessingError()
            if condition == "predicted_morphology":
                if not model.tag(sentence, Model.DEFAULT, error) or error.occurred():
                    raise RuntimeError(error.message or "UDPipe tagging failed.")
            if not model.parse(sentence, Model.DEFAULT, error) or error.occurred():
                raise RuntimeError(error.message or "UDPipe parsing failed.")
            if _token_signature(sentence) != signature:
                raise RuntimeError(f"UDPipe changed ID or FORM in {signature[0]}.")
            signatures.append(signature)
            stream.write(output_format.writeSentence(sentence))
        stream.write(output_format.finishDocument())
    roundtrip = _read_sentences(output_path)
    if [_token_signature(sentence) for sentence in roundtrip] != signatures:
        raise RuntimeError("UDPipe prediction CoNLL-U round-trip mismatch.")


def main():
    package_version = version("ufal.udpipe")
    library = Version.current()
    library_version = f"{library.major}.{library.minor}.{library.patch}"
    if package_version != "1.4.0.1" or library_version != "1.4.0":
        raise RuntimeError(
            f"Unexpected UDPipe versions: package={package_version}, library={library_version}.")
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="action", required=True)
    training = subparsers.add_parser("train")
    training.add_argument("--train", type=Path, required=True)
    training.add_argument("--dev", type=Path, required=True)
    training.add_argument("--model", type=Path, required=True)
    training.add_argument("--metadata", type=Path, required=True)
    training.add_argument("--condition", required=True)
    training.add_argument("--parameters", required=True)
    prediction = subparsers.add_parser("predict")
    prediction.add_argument("--model", type=Path, required=True)
    prediction.add_argument("--input", type=Path, required=True)
    prediction.add_argument("--condition", required=True)
    prediction.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "train":
        parameters = json.loads(args.parameters)
        if not isinstance(parameters, dict):
            raise ValueError("Parameters must be a JSON object.")
        train(args.train, args.dev, args.condition, parameters, args.model, args.metadata)
    else:
        predict(args.model, args.input, args.condition, args.output)


if __name__ == "__main__":
    main()
