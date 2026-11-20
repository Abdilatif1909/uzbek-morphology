"""Manifest-verified reader for the frozen V4 gold splits."""
import hashlib
import json
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from conllu import parse

from normalize_apostrophes import normalize


ROOT = Path(__file__).resolve().parents[1]
FLAGGED_SENTENCE_IDS = frozenset({"s110", "s131"})
EXPECTED_COUNTS = {
    "uzudt_train.conllu": 483,
    "uzudt_test.conllu": 197,
    "ut_test.conllu": 500,
}


@dataclass(frozen=True)
class TokenRecord:
    id: int
    form: str
    model_form: str
    gold_upos: str
    gold_feats: tuple
    head: int
    deprel: str


@dataclass(frozen=True)
class SentenceRecord:
    sent_id: str
    dataset: str
    split: str
    tokens: tuple
    flagged: bool


@dataclass(frozen=True)
class FoldData:
    number: int
    train: tuple
    validation: tuple


def normalize_model_form(form):
    nfc_form = unicodedata.normalize("NFC", form)
    apostrophe_form, _ = normalize(nfc_form)
    return apostrophe_form.lower()


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_feats(feats, path, sent_id, token_id):
    if feats is None:
        return ()
    if isinstance(feats, dict):
        return tuple(sorted(f"{key}={value}" for key, value in feats.items()))
    if isinstance(feats, str) and feats != "_":
        return tuple(sorted(feats.split("|")))
    if feats == "_":
        return ()
    raise ValueError(
        f"Invalid FEATS in {path}, sent_id={sent_id}, ID={token_id}.")


class V4DataLoader:
    def __init__(self, split_dir=None):
        if split_dir is None:
            self.split_dir = ROOT / "data" / "splits" / "v4"
        else:
            self.split_dir = Path(split_dir)
            if not self.split_dir.is_absolute():
                self.split_dir = ROOT / self.split_dir
        self.manifest_path = self.split_dir / "manifest.json"
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self._validate_manifest()

    def _validate_manifest(self):
        if self.manifest.get("version") != "v4" or self.manifest.get("folds") != 5:
            raise ValueError("Expected the frozen V4 manifest with five folds.")
        files = self.manifest.get("files", {})
        for filename, expected_count in EXPECTED_COUNTS.items():
            entry = files.get(filename)
            if entry is None or entry.get("sentences") != expected_count:
                raise ValueError(
                    f"V4 manifest count mismatch for {filename}; expected "
                    f"{expected_count} sentences.")
        train_ids = set(files["uzudt_train.conllu"].get("sent_ids", []))
        test_ids = set(files["uzudt_test.conllu"].get("sent_ids", []))
        if FLAGGED_SENTENCE_IDS.intersection(train_ids):
            raise ValueError("Flagged test sentence is present in UzUDT train.")
        if not FLAGGED_SENTENCE_IDS.issubset(test_ids):
            raise ValueError("V4 UzUDT test manifest is missing a flagged sentence.")
        if len(self.manifest.get("fold_summary", [])) != 5:
            raise ValueError("V4 manifest must describe all five folds.")

    def _load_file(self, filename, dataset, split):
        path = self.split_dir / filename
        entry = self.manifest["files"].get(filename)
        if entry is None:
            raise ValueError(f"{filename} is not listed in the V4 manifest.")
        actual_hash = _sha256_file(path)
        expected_hash = entry.get("sha256")
        if actual_hash != expected_hash:
            raise ValueError(
                f"V4 SHA-256 mismatch for {path}: expected {expected_hash}, "
                f"got {actual_hash}.")

        parsed = parse(path.read_text(encoding="utf-8"))
        records = []
        for index, token_list in enumerate(parsed, start=1):
            sent_id = str(token_list.metadata.get("sent_id", f"sentence-{index}"))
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
                    raise ValueError(
                        f"Missing FORM or UPOS in {path}, sent_id={sent_id}.")
                if isinstance(head, bool) or not isinstance(head, int):
                    raise ValueError(
                        f"Invalid HEAD in {path}, sent_id={sent_id}, ID={token_id}.")
                if not isinstance(deprel, str) or deprel == "_":
                    raise ValueError(
                        f"Invalid DEPREL in {path}, sent_id={sent_id}, ID={token_id}.")
                tokens.append(TokenRecord(
                    id=token_id,
                    form=form,
                    model_form=normalize_model_form(form),
                    gold_upos=upos,
                    gold_feats=_canonical_feats(
                        row.get("feats"), path, sent_id, token_id),
                    head=head,
                    deprel=deprel,
                ))
            if not tokens:
                raise ValueError(f"No syntactic tokens in {path}, sent_id={sent_id}.")
            if [token.id for token in tokens] != list(range(1, len(tokens) + 1)):
                raise ValueError(
                    f"Non-consecutive syntactic token IDs in {path}, sent_id={sent_id}.")
            if any(token.head < 0 or token.head > len(tokens) for token in tokens):
                raise ValueError(f"HEAD outside sentence in {path}, sent_id={sent_id}.")
            records.append(SentenceRecord(
                sent_id=sent_id,
                dataset=dataset,
                split=split,
                tokens=tuple(tokens),
                flagged=dataset == "uzudt" and sent_id in FLAGGED_SENTENCE_IDS,
            ))

        expected_ids = entry.get("sent_ids")
        actual_ids = [record.sent_id for record in records]
        if len(records) != entry.get("sentences") or actual_ids != expected_ids:
            raise ValueError(
                f"V4 manifest sentence inventory mismatch for {filename}.")
        return tuple(records)

    def load_train(self):
        return self._load_file("uzudt_train.conllu", "uzudt", "train")

    def load_fold(self, number):
        if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= 5:
            raise ValueError("Fold number must be an integer from 1 to 5.")
        train_name = f"fold{number}_train.conllu"
        valid_name = f"fold{number}_valid.conllu"
        train = self._load_file(train_name, "uzudt", f"fold{number}_train")
        validation = self._load_file(valid_name, "uzudt", f"fold{number}_validation")
        train_ids = {sentence.sent_id for sentence in train}
        valid_ids = {sentence.sent_id for sentence in validation}
        full_ids = set(self.manifest["files"]["uzudt_train.conllu"]["sent_ids"])
        if train_ids.intersection(valid_ids) or train_ids.union(valid_ids) != full_ids:
            raise ValueError(f"Fold {number} does not partition the frozen train set.")
        summary = self.manifest["fold_summary"][number - 1]
        if (len(train) != summary["train_sentences"]
                or len(validation) != summary["valid_sentences"]):
            raise ValueError(f"Fold {number} counts disagree with the manifest summary.")
        return FoldData(number, train, validation)

    def load_uzudt_test(self, *, deliberate=False):
        if deliberate is not True:
            raise PermissionError(
                "UzUDT final test access requires deliberate=True.")
        return self._load_file("uzudt_test.conllu", "uzudt", "test")

    def load_ut_test(self, *, deliberate=False):
        if deliberate is not True:
            raise PermissionError("UT final test access requires deliberate=True.")
        return self._load_file("ut_test.conllu", "ut", "test")


def uzudt_test_variants(sentences):
    sentences = tuple(sentences)
    if len(sentences) != EXPECTED_COUNTS["uzudt_test.conllu"] or any(
            sentence.dataset != "uzudt" or sentence.split != "test"
            for sentence in sentences):
        raise ValueError("Expected all 197 explicitly loaded UzUDT test sentences.")
    flagged = {sentence.sent_id for sentence in sentences if sentence.flagged}
    if flagged != FLAGGED_SENTENCE_IDS:
        raise ValueError(
            f"Expected flagged UzUDT test sentences {sorted(FLAGGED_SENTENCE_IDS)}; "
            f"got {sorted(flagged)}.")
    without_flagged = tuple(sentence for sentence in sentences if not sentence.flagged)
    if len(without_flagged) != 195:
        raise ValueError("Expected 195 UzUDT test sentences without the two flagged items.")
    return {
        "all": sentences,
        "without_flagged": without_flagged,
    }
