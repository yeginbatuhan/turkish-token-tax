from __future__ import annotations

import json
from collections import defaultdict
from importlib import resources

from .counters import Counter

FOLD = str.maketrans({"ç": "c", "Ç": "C", "ğ": "g", "Ğ": "G", "ı": "i", "İ": "I",
                      "ö": "o", "Ö": "O", "ş": "s", "Ş": "S", "ü": "u", "Ü": "U", "â": "a", "î": "i", "û": "u"})


def load_pairs() -> list[dict]:
    return json.loads(resources.files("turkish_token_tax").joinpath("pairs.json").read_text(encoding="utf-8"))


def ascii_fold(text: str) -> str:
    return text.translate(FOLD)


def ratio(a: int, b: int) -> float:
    return round(a / b, 3) if b else 0.0


def measure(counter: Counter, pairs: list[dict]) -> dict:
    tr_total = en_total = folded_total = 0
    tr_chars = en_chars = 0
    by_category: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    rows = []
    for pair in pairs:
        tr = counter.count(pair["tr"])
        en = counter.count(pair["en"])
        folded = counter.count(ascii_fold(pair["tr"]))
        tr_total += tr
        en_total += en
        folded_total += folded
        tr_chars += len(pair["tr"])
        en_chars += len(pair["en"])
        by_category[pair["category"]][0] += tr
        by_category[pair["category"]][1] += en
        rows.append({"tr": tr, "en": en, "tr_ascii": folded})
    return {
        "label": counter.label,
        "family": counter.family,
        "pairs": len(pairs),
        "tr_tokens": tr_total,
        "en_tokens": en_total,
        "tr_ascii_tokens": folded_total,
        "tax": ratio(tr_total, en_total),
        "ascii_tax": ratio(folded_total, en_total),
        "tr_chars_per_token": ratio(tr_chars, tr_total),
        "en_chars_per_token": ratio(en_chars, en_total),
        "by_category": {name: ratio(tr, en) for name, (tr, en) in by_category.items()},
        "rows": rows,
    }


def measure_all(counters: list[Counter], pairs: list[dict]) -> list[dict]:
    return sorted((measure(counter, pairs) for counter in counters), key=lambda item: item["tax"])
