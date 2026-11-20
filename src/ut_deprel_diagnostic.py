"""Descriptive base-DEPREL inventory comparison for UzUDT train and UT."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from v4_data import V4DataLoader  # noqa: E402


def _base_deprel(deprel):
    return deprel.split(":", 1)[0]


def _count_base_deprels(sentences):
    return Counter(
        _base_deprel(token.deprel)
        for sentence in sentences
        for token in sentence.tokens
    )


def _sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_diagnostic(train_sentences, ut_sentences, manifest_path):
    train_counts = _count_base_deprels(train_sentences)
    ut_counts = _count_base_deprels(ut_sentences)
    train_labels = set(train_counts)
    ut_labels = set(ut_counts)
    common = train_labels & ut_labels
    train_only = train_labels - ut_labels
    ut_only = ut_labels - train_labels
    ut_tokens = sum(ut_counts.values())
    unseen_ut_tokens = sum(ut_counts[label] for label in ut_only)

    def label_rows(labels):
        return [
            {
                "deprel": label,
                "uzudt_train_tokens": train_counts.get(label, 0),
                "ut_tokens": ut_counts.get(label, 0),
            }
            for label in sorted(labels)
        ]

    groups = {
        "common": label_rows(common),
        "uzudt_train_only": label_rows(train_only),
        "ut_only": label_rows(ut_only),
    }
    return {
        "scope": (
            "Descriptive counts only; no model predictions, scoring, or tuning."
        ),
        "deprel_definition": (
            "CoNLL 2018 base DEPREL: subtype removed at the first colon."
        ),
        "sentence_counts": {
            "uzudt_train": len(train_sentences),
            "ut": len(ut_sentences),
        },
        "token_counts": {
            "uzudt_train": sum(train_counts.values()),
            "ut": ut_tokens,
            "ut_unseen_base_deprel": unseen_ut_tokens,
            "ut_unseen_base_deprel_percent": (
                100 * unseen_ut_tokens / ut_tokens if ut_tokens else 0.0
            ),
        },
        "label_counts": {
            "uzudt_train": len(train_labels),
            "ut": len(ut_labels),
            "common": len(common),
            "uzudt_train_only": len(train_only),
            "ut_only": len(ut_only),
        },
        "groups": groups,
        "input_sha256": {
            "manifest": _sha256_file(manifest_path),
            "uzudt_train": _sha256_file(
                Path(manifest_path).parent / "uzudt_train.conllu"),
            "ut": _sha256_file(Path(manifest_path).parent / "ut_test.conllu"),
        },
    }


def _markdown(report):
    tokens = report["token_counts"]
    lines = [
        "# UT DEPREL yorliq diagnostikasi",
        "",
        "Faqat tavsifiy sanash; model prediction, scoring yoki tuning yo'q.",
        "DEPREL subtype birinchi `:` belgisidan keyin olib tashlandi.",
        "",
        "| Guruh | Yorliq soni | UzUDT train tokenlari | UT tokenlari |",
        "|---|---:|---:|---:|",
    ]
    for key, title in (
            ("common", "Umumiy"),
            ("uzudt_train_only", "Faqat UzUDT train"),
            ("ut_only", "Faqat UT")):
        rows = report["groups"][key]
        lines.append(
            f"| {title} | {report['label_counts'][key]} | "
            f"{sum(row['uzudt_train_tokens'] for row in rows)} | "
            f"{sum(row['ut_tokens'] for row in rows)} |"
        )
    lines.extend([
        "",
        f"UT jami token: {tokens['ut']}; UzUDT train'da ko'rilmagan base-DEPREL "
        f'yorliqli token: {tokens["ut_unseen_base_deprel"]} '
        f'({tokens["ut_unseen_base_deprel_percent"]:.4f}%).',
        "",
        "## Yorliqlar va token sonlari",
        "",
        "| Guruh | DEPREL | UzUDT train tokenlari | UT tokenlari |",
        "|---|---|---:|---:|",
    ])
    for key, title in (
            ("common", "Umumiy"),
            ("uzudt_train_only", "Faqat UzUDT train"),
            ("ut_only", "Faqat UT")):
        for row in report["groups"][key]:
            lines.append(
                f"| {title} | {row['deprel']} | "
                f"{row['uzudt_train_tokens']} | {row['ut_tokens']} |"
            )
    return "\n".join(lines)


def main():
    loader = V4DataLoader()
    train = loader.load_train()
    ut = loader.load_ut_test(deliberate=True)
    report = build_diagnostic(train, ut, loader.manifest_path)
    out_dir = ROOT / "results" / "baselines"
    out_dir.mkdir(parents=True, exist_ok=True)
    basename = "ut_deprel_diagnostic_v4"
    with (out_dir / f"{basename}.json").open(
            "x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with (out_dir / f"{basename}.md").open(
            "x", encoding="utf-8", newline="\n") as stream:
        stream.write(_markdown(report) + "\n")
    print("Descriptive DEPREL diagnostic completed; no test evaluation performed.")


if __name__ == "__main__":
    main()
