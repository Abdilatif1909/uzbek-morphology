"""C32 qo'shimchasi: obl/obj/nsubj va advcl/xcomp yorliq chalkashlik matritsalari.

CV validation, mavjud bashoratlardan (yangi o'qitishsiz). Gold asosiy yorlig'i
berilgan tokenlar uchun bashorat asosiy yorlig'i sanaladi (head hisobga
olinmaydi). Stanza cfg03: seed 42-46 yig'indisi; UDPipe 1 cv_v2 tanlangan cfg x5.
Sharoitlar: form_only, gold_upos, gold_upos_feats. Faqat raqamlar; talqin yo'q.
Test to'plamlari ochilmaydi.
"""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import tier23_deprel_c32 as deprel
import tier23_stanza_cv_final as stanza_final
from make_inner_splits import POLICY_SHA256

OUTPUT = deprel.OUTPUT
CONDITIONS = ("form_only", "gold_upos", "gold_upos_feats")
GROUPS = (("obl_obj_nsubj", ("obl", "obj", "nsubj")), ("advcl_xcomp", ("advcl", "xcomp")))
OTHER = "boshqa"


def matrix(confusion, gold_tokens, labels):
    """Qatorlar: gold yorliq; ustunlar: labels + boshqa. Diagonal = tokenlar - xatolar."""
    rows = {}
    for gold in labels:
        errors = {p: c for (g, p), c in confusion.items() if g == gold}
        row = {predicted: errors.get(predicted, 0) for predicted in labels}
        row[gold] = gold_tokens[gold] - sum(errors.values())
        row[OTHER] = gold_tokens[gold] - sum(row[p] for p in labels)
        if row[gold] < 0 or row[OTHER] < 0:
            raise ValueError(f"Matritsa sanog'i manfiy: {gold}")
        rows[gold] = row
    return rows


def markdown(report):
    lines = [
        "# C32 qo'shimchasi: yorliq chalkashlik matritsalari (CV)", "",
        "- V4 besh fold validation, mavjud bashoratlar; yangi o'qitish yo'q. Test to'plamlari ochilmadi.",
        "- Qator: gold asosiy yorliq; ustun: bashorat asosiy yorlig'i (subtype'siz). Head hisobga olinmaydi.",
        f"- `{OTHER}`: ko'rsatilgan yorliqlardan boshqa har qanday bashorat yorlig'i.",
        "- Stanza cfg03: seed 42-46 yig'indisi; UDPipe 1 cv_v2 (form_only cfg07, gold_upos cfg07,",
        "  gold_upos_feats cfg08) x5. Sanoqlar 5 run shkalasida; qavs ichida qator foizi.", "",
    ]
    for group, labels in GROUPS:
        columns = list(labels) + [OTHER]
        for system, title in (("stanza", "Stanza"), ("udpipe", "UDPipe 1")):
            for condition in CONDITIONS:
                lines += [f"## {group}: {title}, {condition}", "",
                          "| Gold \\ bashorat | " + " | ".join(columns) + " | Jami |",
                          "|---|" + "---:|" * (len(columns) + 1)]
                for gold, row in report["matrices"][group][system][condition].items():
                    total = sum(row.values())
                    cells = [f"{row[c]} ({100 * row[c] / total:.1f}%)" for c in columns]
                    lines.append(f"| {gold} | " + " | ".join(cells) + f" | {total} |")
                lines.append("")
    return "\n".join(lines)


def main():
    json_path, md_path = OUTPUT / "confusion_case.json", OUTPUT / "confusion_case.md"
    if json_path.exists() or md_path.exists():
        raise FileExistsError("Matritsa natijasi allaqachon mavjud; ustidan yozilmaydi.")
    context = stanza_final.main(write=False)
    seeds = context["seeds"]
    gold = deprel.gold_sentences(context["v4_manifest"])
    gold_by_fold = {fold: [s for f, s in gold if f == fold] for fold in deprel.FOLDS}
    gold_counts = Counter(deprel.base(t.deprel) for _, s in gold for t in s.tokens)
    _, stanza_conf = deprel.stanza_counts(context, gold_by_fold)
    _, udpipe_conf, udpipe_inputs = deprel.udpipe_counts(
        context["v4_manifest"], gold_by_fold, len(seeds), CONDITIONS)
    scaled = {label: len(seeds) * count for label, count in gold_counts.items()}
    matrices = {group: {"stanza": {c: matrix(stanza_conf[c], scaled, labels) for c in CONDITIONS},
                        "udpipe": {c: matrix(udpipe_conf[c], scaled, labels) for c in CONDITIONS}}
                for group, labels in GROUPS}
    report = {
        "run_id": "tier23-deprel-c32-confusion", "decision": "C32", "policy_sha256": POLICY_SHA256,
        "scope": "V4 five-fold CV validation only; gold base DEPREL rows; head ignored",
        "descriptive_only": True, "interpretation": None,
        "scale": f"Stanza sum over seeds {seeds}; UDPipe single replicate x{len(seeds)}",
        "gold_tokens_single_run": {label: gold_counts[label]
                                   for _, labels in GROUPS for label in labels},
        "inputs": {"stanza_final_summary": context["summary"]["inputs"], "udpipe": udpipe_inputs},
        "matrices": matrices, "final_test_access": False,
    }
    with json_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    with md_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(markdown(report))
    print(markdown(report))


if __name__ == "__main__":
    main()
