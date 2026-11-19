"""Count case, punctuation-tokenization and source-domain properties."""
import json
from collections import Counter
from pathlib import Path

from conllu import parse_incr

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "UzUDT train": ROOT / "data" / "normalized" / "r2.19" /
    "UD_Uzbek-UzUDT" / "uz_uzudt-ud-train.conllu",
    "UzUDT test": ROOT / "data" / "splits" / "v4" / "uzudt_test.conllu",
    "UT test": ROOT / "data" / "normalized" / "r2.19" /
    "UD_Uzbek-UT" / "uz_ut-ud-test.conllu",
}
WIKI_SAMPLE = ROOT / "data" / "external" / "v3" / "sentences_sample.jsonl"
JSON_OUT = ROOT / "results" / "case_domain_audit.json"
MARKDOWN_OUT = ROOT / "results" / "case_domain_audit.md"


def has_letter(text):
    return any(char.isalpha() for char in text)


def has_upper(text):
    return any(char.isupper() for char in text)


def text_tokens(text):
    tokens, current = [], []
    for char in text:
        if char.isalnum():
            current.append(char)
            continue
        if current:
            tokens.append("".join(current))
            current = []
        if not char.isspace():
            tokens.append(char)
    if current:
        tokens.append("".join(current))
    return tokens


def ratio(numerator, denominator):
    return {
        "count": numerator,
        "total": denominator,
        "percent": round(100 * numerator / denominator, 6) if denominator else None,
    }


def token_metrics(items):
    letter_items = [item for item in items if has_letter(item)]
    return ratio(sum(has_upper(item) for item in letter_items), len(letter_items))


def sentence_start_metrics(texts, forms):
    text_first = []
    form_first = []
    for text, sentence_forms in zip(texts, forms):
        text_first.append(next((token for token in text_tokens(text) if has_letter(token)), ""))
        form_first.append(next((token for token in sentence_forms if has_letter(token)), ""))
    return {
        "text_first_letter_token_has_upper": ratio(
            sum(has_upper(token) for token in text_first), len(text_first)),
        "form_first_letter_token_has_upper": ratio(
            sum(has_upper(token) for token in form_first), len(form_first)),
    }


def punctuation_metrics(sentences, texts):
    sentence_count = len(sentences)
    first_punct = sum(bool(sentence) and sentence[0]["upos"] == "PUNCT"
                      for sentence in sentences)
    first_forms = [sentence[0]["form"] if sentence else "" for sentence in sentences]
    first_text_chars = [next((char for char in text if not char.isspace()), "")
                        for text in texts]
    dash_chars = set("-–—‑")
    punct_count = sum(token["upos"] == "PUNCT" for sentence in sentences for token in sentence
                      if isinstance(token["id"], int))
    regular_count = sum(isinstance(token["id"], int)
                        for sentence in sentences for token in sentence)
    comma_count = sum(token["form"] == ","
                      for sentence in sentences for token in sentence
                      if isinstance(token["id"], int))
    dash_count = sum(token["form"] == "-"
                     for sentence in sentences for token in sentence
                     if isinstance(token["id"], int))
    return {
        "form_punct_tokens": ratio(punct_count, regular_count),
        "form_comma_tokens": ratio(comma_count, regular_count),
        "form_hyphen_minus_tokens": ratio(dash_count, regular_count),
        "first_form_upos_punct": ratio(first_punct, sentence_count),
        "first_form_comma": ratio(first_forms.count(","), sentence_count),
        "first_form_hyphen_minus": ratio(first_forms.count("-"), sentence_count),
        "first_form_dash_any": ratio(
            sum(bool(form) and form[0] in dash_chars for form in first_forms),
            sentence_count),
        "first_text_char_comma": ratio(first_text_chars.count(","), sentence_count),
        "first_text_char_hyphen_minus": ratio(first_text_chars.count("-"),
                                              sentence_count),
        "text_space_before_comma": ratio(
            sum(" ," in text for text in texts), sentence_count),
    }


def analyze_conllu(name, path):
    with path.open(encoding="utf-8") as handle:
        sentences = list(parse_incr(handle))
    texts = [sentence.metadata["text"] for sentence in sentences]
    all_text_tokens = [token for text in texts for token in text_tokens(text)]
    regular_tokens = [
        token for sentence in sentences for token in sentence
        if isinstance(token["id"], int)
    ]
    forms = [token["form"] for token in regular_tokens]
    propn_forms = [token["form"] for token in regular_tokens if token["upos"] == "PROPN"]
    sentence_forms = [[token["form"] for token in sentence
                       if isinstance(token["id"], int)] for sentence in sentences]
    start = sentence_start_metrics(texts, sentence_forms)
    return {
        "dataset": name,
        "source_path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "sentences": len(sentences),
        "form_tokens_with_letters": token_metrics(forms)["total"],
        "metrics": {
            "form_tokens_with_uppercase": token_metrics(forms),
            "text_tokens_with_uppercase": token_metrics(all_text_tokens),
            **start,
            "propn_forms_with_uppercase": token_metrics(propn_forms),
            **punctuation_metrics(sentences, texts),
        },
    }


def analyze_wikipedia(path):
    records = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    texts = [record["text"] for record in records]
    tokens = [token for text in texts for token in text_tokens(text)]
    starts = [
        next((token for token in text_tokens(text) if has_letter(token)), "")
        for text in texts
    ]
    first_chars = [next((char for char in text if not char.isspace()), "")
                   for text in texts]
    dash_chars = set("-–—‑")
    return {
        "dataset": "V3 Wikipedia namunasi",
        "source_path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "sentences": len(records),
        "source": dict(Counter(record["source"] for record in records)),
        "domains": dict(Counter(record["domain"] for record in records)),
        "registers": dict(Counter(record["register"] for record in records)),
        "metrics": {
            "text_tokens_with_uppercase": token_metrics(tokens),
            "text_first_letter_token_has_upper": ratio(
                sum(has_upper(token) for token in starts), len(starts)),
            "first_text_char_comma": ratio(first_chars.count(","), len(first_chars)),
            "first_text_char_hyphen_minus": ratio(first_chars.count("-"),
                                                  len(first_chars)),
            "first_text_char_dash_any": ratio(
                sum(bool(char) and char[0] in dash_chars for char in first_chars),
                len(first_chars)),
            "text_space_before_comma": ratio(
                sum(" ," in text for text in texts), len(texts)),
        },
        "propn_note": "V3 JSONL UPOS/PROPN annotationga ega emas; PROPN o'lchovi mavjud emas.",
    }


def markdown_report(report):
    lines = [
        "# Harf registri va domen auditi",
        "",
        "Sana: 2026-11-19. Bu faqat tavsifiy hisob; kirish ma'lumotlari o'zgartirilmagan.",
        "",
        "## Ta'riflar",
        "",
        "- `FORM`: CoNLL-Udagi integer IDli tokenlar; biror Unicode bosh harf borligi "
        "sanaladi.",
        "- `# text`: Unicode alfanumerik ketma-ketliklar so'z tokeni sifatida ajratilgan; "
        "tinish belgilarining har biri alohida token. FORM tokenizatsiyasi bilan mos bo'lishi "
        "talab qilinmaydi.",
        "- Gap boshi: gapdagi birinchi harfli token. Unicode `isupper()` asosida aniqlanadi.",
        "- PROPN: faqat CoNLL-U `UPOS=PROPN`; V3 JSONLda UPOS yo'q.",
        "- Tirelar: alohida `-` va umumiy `-–—‑` to'plami.",
        "",
        "## Asosiy jadval",
        "",
        "| To'plam | Gap | FORM bosh harf % | # text bosh harf % | Gap boshi FORM % | "
        "Gap boshi text % | PROPN bosh harf % | birinchi FORM PUNCT % | birinchi comma % | "
        "birinchi '-' % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["datasets"]:
        metrics = item["metrics"]
        value = lambda key: metrics[key]["percent"] if key in metrics else "—"
        lines.append(
            f"| {item['dataset']} | {item['sentences']} | "
            f"{value('form_tokens_with_uppercase')} | "
            f"{value('text_tokens_with_uppercase')} | "
            f"{value('form_first_letter_token_has_upper')} | "
            f"{value('text_first_letter_token_has_upper')} | "
            f"{value('propn_forms_with_uppercase')} | "
            f"{value('first_form_upos_punct')} | "
            f"{value('first_form_comma')} | "
            f"{value('first_form_hyphen_minus')} |")
    lines.extend([
        "",
        "To'liq count/total va barcha tire/tinish belgisi ko'rsatkichlari "
        "[case_domain_audit.json](../results/case_domain_audit.json) da.",
        "",
        "## Domen va janr ta'rifi",
        "",
        "- UzUDT README: 684 gap o'zbek badiiy adabiyoti va ta'lim matnlaridan; "
        "machine-readable metadata `Genre: fiction academic`. Manba: "
        "`data/raw/UD_Uzbek-UzUDT/README.md`, pin "
        "`170a1b303619b58273b4bc84fe45c241a039101f` "
        "(https://github.com/UniversalDependencies/UD_Uzbek-UzUDT/"
        "tree/170a1b303619b58273b4bc84fe45c241a039101f), 2026-11-19 tekshirildi.",
        "- UT README: 500 gapning 250 tasi yangiliklar, 250 tasi badiiy matn; "
        "machine-readable metadata `Genre: news fiction`. Manba: "
        "`data/raw/UD_Uzbek-UT/README.md`, pin "
        "`95d31e8a28d999365c5f241d6a2731745ce70234` "
        "(https://github.com/UniversalDependencies/UD_Uzbek-UT/"
        "tree/95d31e8a28d999365c5f241d6a2731745ce70234), 2026-11-19 tekshirildi.",
        "- V3 namunada `domain` va `register` qiymatlari "
        "[extraction skriptida](../src/extract_sentences.py) avtomatik yaratiladi, "
        "gold/qo'lda tekshirilgan ta'rif emas. Manba yozuvi muhim: "
        "`source=Wikipedia`; namuna bitta pinlangan sharddan va `seed=42` filtrli "
        "tanlovdan olingan.",
    ])
    wiki = next(item for item in report["datasets"]
                if item["dataset"] == "V3 Wikipedia namunasi")
    lines.extend(["", "### V3 avtomatik domain labelari", "",
                  "| Domain | Gap | Ulush % |", "|---|---:|---:|"])
    for name, count in sorted(wiki["domains"].items()):
        lines.append(f"| {name} | {count} | {100 * count / wiki['sentences']:.3f} |")
    lines.extend(["", "### V3 avtomatik register labelari", "",
                  "| Register | Gap | Ulush % |", "|---|---:|---:|"])
    for name, count in sorted(wiki["registers"].items()):
        lines.append(f"| {name} | {count} | {100 * count / wiki['sentences']:.3f} |")
    lines.extend([
        "", "## Harf registri variantlari", "",
        "1. **Barcha kirishlarni kichik harfga keltirish.** Model uchun so'z "
        "shakli registrini kamaytiradi; ayni vaqtda PROPN/gap boshi signalini "
        "yo'qotadi. Bu variantdagi xususiyatni faqat train preprocessingda "
        "o'rganish mumkin.",
        "2. **Asl registrni saqlash.** PROPN, qisqartma, gap boshi va domen "
        "farqidagi signal saqlanadi; kam uchraydigan bosh harfli shakllar va "
        "yozilish farqlari sparse bo'lishi mumkin.",
        "3. **Ikkalasini ablation sifatida solishtirish.** Eng kuzatiladigan "
        "taqqoslash: bir xil split, seed va model; faqat case normalization "
        "ayiriladi. Qaror test natijasiga qarab emas, oldindan belgilangan CV "
        "qoidasi bo'yicha qabul qilinadi.",
        "",
        "Jadvaldagi farqlar sababli asosiy registr tanlovi foydalanuvchi tomonidan "
        "qabul qilinadi; ushbu audit tanlovni qabul qilmaydi.",
    ])
    return "\n".join(lines) + "\n"


def run():
    datasets = [analyze_conllu(name, path) for name, path in SOURCES.items()]
    datasets.append(analyze_wikipedia(WIKI_SAMPLE))
    report = {
        "date": "2026-11-19",
        "method": {
            "uppercase": "Unicode str.isupper() on any character in a token",
            "form_scope": "CoNLL-U tokens with integer IDs",
            "text_tokenization": "Unicode alphanumeric runs plus each non-space punctuation character",
            "sentence_start": "first token containing an alphabetic character",
        },
        "datasets": datasets,
    }
    JSON_OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    MARKDOWN_OUT.write_text(markdown_report(report), encoding="utf-8", newline="\n")
    print(json.dumps({"datasets": [item["dataset"] for item in datasets],
                      "json": str(JSON_OUT.relative_to(ROOT)),
                      "markdown": str(MARKDOWN_OUT.relative_to(ROOT))},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run()
