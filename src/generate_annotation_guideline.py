"""Generate a train-only evidence index for the manual annotation pilot."""
from collections import Counter, defaultdict
import unicodedata

from conllu import parse_incr
from normalize_apostrophes import ROOT

SOURCE = ROOT / "data" / "normalized" / "r2.19" / "UD_Uzbek-UzUDT" / "uz_uzudt-ud-train.conllu"
OUTPUT = ROOT / "docs" / "annotation_guideline_v0.md"


def latin_text(text):
    return all(not ch.isalpha() or "LATIN" in unicodedata.name(ch, "")
               or ch in "\u02bb\u02bc" for ch in text)


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"Refusing to overwrite {OUTPUT}")
    counts = {name: Counter() for name in ("UPOS", "DEPREL", "FEATS")}
    examples = {name: defaultdict(dict) for name in counts}
    texts = {}
    with SOURCE.open(encoding="utf-8") as handle:
        sentences = list(parse_incr(handle))
    for sentence in sentences:
        sid = sentence.metadata["sent_id"]
        text = sentence.metadata["text"]
        texts[sid] = text
        for token in sentence:
            if not isinstance(token["id"], int):
                continue
            labels = [("UPOS", token["upos"]), ("DEPREL", token["deprel"])]
            labels += [("FEATS", f"{key}={','.join(value) if isinstance(value, list) else value}")
                       for key, value in (token["feats"] or {}).items()]
            for category, label in labels:
                counts[category][label] += 1
                if latin_text(text) and len(examples[category][label]) < 2:
                    examples[category][label].setdefault(sid, token["id"])
    if any(not examples[category][label] for category in counts for label in counts[category]):
        raise ValueError("A label has no Latin-script example")
    selected = set()
    lines = [
        "# Annotatsiya qo'llanmasi v0: pilot uchun dalil indeksi",
        "",
        "Bu normativ qoidalar ro'yxati emas: faqat UzUDT r2.19 train",
        "manbasida kuzatilgan annotation qiymatlari va misollar. Test gaplari",
        "qo'llanma yaratishda ishlatilmagan. Biror qiymat kuzatilgani uni",
        "yangi gapda avtomatik qo'llash uchun yetarli qoida emas. Testga xos",
        "qiymatlar ushbu train indeksida bo'lmasligi mumkin.",
        "",
        "Manba: [UzUDT](https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/tree/170a1b303619b58273b4bc84fe45c241a039101f),",
        "CC BY-SA 4.0; matnlar R1/R2 normalizatsiyalangan. Har bir son",
        "integer-ID tokenlar soni, misol esa `sent_id:token_id`. Bir gapda",
        "bir nechta token bo'lsa, shu gap faqat bir marta ko'rsatilgan.",
        "Birgina misol ko'rsatilgan qiymat uchun train'da ikkinchi alohida",
        "gap topilmadi. Test gapidan misol olinmadi.",
        "",
        "Rasmiy UD r2.19 manbalari (2026-11-19 tekshirildi):",
        "[UPOS](https://github.com/UniversalDependencies/docs/tree/r2.19/_u-pos),",
        "[DEPREL](https://github.com/UniversalDependencies/docs/tree/r2.19/_u-dep),",
        "[FEATS](https://github.com/UniversalDependencies/docs/tree/r2.19/_u-feat),",
        "[tokenization](https://github.com/UniversalDependencies/docs/blob/r2.19/_u-overview/tokenization.md).",
        "Tag commit: `c79f48f3047f7782a3203e139c1163077364dd15`.",
        "",
    ]
    for category in ("UPOS", "DEPREL", "FEATS"):
        lines += [f"## {category}", "", "| Qiymat | Token soni | Misollar |",
                  "|---|---:|---|"]
        for label, count in sorted(counts[category].items()):
            ids = examples[category][label]
            selected.update(ids)
            references = ", ".join(f"[{sid}:{token}](#{sid})" for sid, token in ids.items())
            lines.append(f"| `{label}` | {count} | {references} |")
        lines.append("")
    lines += [
        "## UzUDT'da kuzatilgan holatlar",
        "",
        f"- `dep`: {counts['DEPREL']['dep']} token; aniq relation tanlash mezoni ochiq.",
        f"- `compound:lvc`: {counts['DEPREL']['compound:lvc']}; "
        f"`compound:svc`: {counts['DEPREL']['compound:svc']}. "
        "Farq va yangi misollarga tatbiq qilish annotator qarorini talab qiladi.",
        "- `Person[psor]` va `Number[psor]` qiymatlari FEATS jadvalida;",
        "  boshqa treebank sxemasiga avtomatik mapping qilinmaydi.",
        "- Bitta gapda turli yorliqlar uchrashi mumkin; misol labelni",
        "  ta'riflash emas, mavjud annotationni ko'rsatish uchundir.",
        "",
        "## Ochiq masalalar",
        "",
        "- `dep` o'rniga aniq relation tanlash shartlari.",
        "- `compound:lvc` / `compound:svc` va boshqa compound chegaralari.",
        "- Possessor person/number qiymatlarini yangi gaplarda belgilash.",
        "- Kam uchraydigan label va singleton misollar uchun qo'shimcha dalil.",
        "- Tokenization, lemma va noaniq HEAD qarorlarini pilot jurnalida qayd etish.",
        "",
        "## Misol gaplar",
        "",
    ]
    for sid in sorted(selected, key=lambda x: int(x[1:]) if x[1:].isdigit() else x):
        lines.append(f'<a id="{sid}"></a>')
        lines.append(f"- `{sid}`: {texts[sid]}")
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"sentences={len(sentences)} labels={sum(map(len, counts.values()))} "
          f"example_sentences={len(selected)} output={OUTPUT}")


if __name__ == "__main__":
    main()
