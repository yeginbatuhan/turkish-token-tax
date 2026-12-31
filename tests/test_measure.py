from turkish_token_tax.measure import ascii_fold, load_pairs, measure, ratio
from turkish_token_tax.report import findings, markdown_table


class WordCounter:
    label = "words"
    family = "test"

    def count(self, text: str) -> int:
        return len(text.split())


def test_pairs_are_balanced():
    pairs = load_pairs()
    assert len(pairs) == 40
    categories = {pair["category"] for pair in pairs}
    assert len(categories) == 5
    assert all(sum(p["category"] == c for p in pairs) == 8 for c in categories)
    assert all(pair["tr"] and pair["en"] for pair in pairs)


def test_ascii_fold_handles_turkish_letters():
    assert ascii_fold("Çığ İşçi Öğün Şüphe") == "Cig Isci Ogun Suphe"


def test_ratio_handles_zero():
    assert ratio(3, 0) == 0.0
    assert ratio(3, 2) == 1.5


def test_measure_sums_rows():
    pairs = load_pairs()[:3]
    result = measure(WordCounter(), pairs)
    assert result["tr_tokens"] == sum(len(p["tr"].split()) for p in pairs)
    assert result["en_tokens"] == sum(len(p["en"].split()) for p in pairs)
    assert len(result["rows"]) == 3


def fake(label, tr, en, folded):
    return {"label": label, "tr_tokens": tr, "en_tokens": en, "tax": tr / en, "ascii_tax": folded / en,
            "tr_chars_per_token": 4.0, "by_category": {"haber": tr / en, "hukuk": tr / en + 0.1}}


def test_findings_and_table():
    results = [fake("A", 100, 80, 110), fake("C", 120, 80, 130), fake("B", 150, 80, 140)]
    notes = findings(results)
    assert "A" in notes[0] and "B" in notes[0]
    assert any("hukuk" in note for note in notes)
    assert markdown_table(results).count("\n") == 4
