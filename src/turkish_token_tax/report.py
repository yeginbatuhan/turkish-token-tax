from __future__ import annotations

from html import escape
from importlib import resources
from pathlib import Path

README = Path("README.md")
PAGE = Path("docs/index.html")
START = "<!-- results:start -->"
END = "<!-- results:end -->"
TURKISH_ONLY = "Turkish GPT-2 (YTU Cosmos)"


def tr_number(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def general(results: list[dict]) -> list[dict]:
    return [item for item in results if item["label"] != TURKISH_ONLY]


def markdown_table(results: list[dict]) -> str:
    lines = ["| Tokenizer | TR tokens | EN tokens | TR / EN | TR without ç ğ ı ö ş ü | TR chars/token |",
             "|---|---:|---:|---:|---:|---:|"]
    for item in results:
        lines.append(f"| {item['label']} | {item['tr_tokens']} | {item['en_tokens']} | **{item['tax']:.2f}×** | "
                     f"{item['ascii_tax']:.2f}× | {item['tr_chars_per_token']:.2f} |")
    return "\n".join(lines)


def html_table(results: list[dict]) -> str:
    top = max(item["tax"] for item in results)
    rows = []
    for item in results:
        width = int(140 * item["tax"] / top)
        rows.append(f"<tr><td>{escape(item['label'])}</td><td class='n'>{item['tr_tokens']}</td><td class='n'>{item['en_tokens']}</td>"
                    f"<td class='n'><b>{tr_number(item['tax'])}×</b></td><td><span class='bar' style='width:{width}px'></span></td>"
                    f"<td class='n'>{tr_number(item['ascii_tax'])}×</td></tr>")
    return ("<table><thead><tr><th>Tokenizer</th><th>TR token</th><th>EN token</th><th>Oran</th><th></th>"
            "<th>ç ğ ı ö ş ü olmadan</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>")


def html_categories(results: list[dict]) -> str:
    categories = list(results[0]["by_category"])
    head = "".join(f"<th>{escape(name)}</th>" for name in categories)
    rows = []
    for item in results:
        cells = "".join(f"<td class='n'>{tr_number(item['by_category'][name])}×</td>" for name in categories)
        rows.append(f"<tr><td>{escape(item['label'])}</td>{cells}</tr>")
    return f"<table><thead><tr><th>Tokenizer</th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def findings(results: list[dict]) -> list[str]:
    multi = general(results)
    best, worst = multi[0], multi[-1]
    by_label = {item["label"]: item for item in results}
    notes = [f"Genel amaçlı tokenizer'lar arasında en verimlisi <b>{escape(best['label'])}</b> ({tr_number(best['tax'])}×), "
             f"en pahalısı <b>{escape(worst['label'])}</b> ({tr_number(worst['tax'])}×). Aynı metin için {worst['tr_tokens']} ile {best['tr_tokens']} token arasında fark var."]
    old, new = by_label.get("GPT-4 / cl100k"), by_label.get("GPT-4o / o200k")
    if old and new:
        notes.append(f"OpenAI'ın tokenizer değişikliği Türkçe'ye çok yaradı: GPT-4'te {tr_number(old['tax'])}× olan oran GPT-4o'da {tr_number(new['tax'])}× seviyesine indi "
                     f"(Türkçe token sayısı {old['tr_tokens']} → {new['tr_tokens']}).")
    turkish = by_label.get(TURKISH_ONLY)
    if turkish:
        notes.append(f"Türkçe metinle eğitilmiş tokenizer'da tablo tersine dönüyor: Türkçe {tr_number(turkish['tax'])}×, yani İngilizce'den daha ucuz. "
                     f"Aynı 40 cümle burada sadece {turkish['tr_tokens']} token.")
    worse = [item for item in multi if item["ascii_tax"] > item["tax"]]
    better = [item for item in multi if item["ascii_tax"] < item["tax"]]
    notes.append(f"Türkçe karakterleri silmek (ç→c, ş→s) çözüm değil: {len(multi)} genel tokenizer'ın {len(worse)} tanesinde token sayısı arttı"
                 + (f", sadece {', '.join(escape(item['label']) for item in better)} tarafında azaldı." if better else "."))
    median = multi[len(multi) // 2]
    notes.append(f"Orta sıradaki {escape(median['label'])} ({tr_number(median['tax'])}×) ile aynı bağlam penceresine İngilizce'ye göre yaklaşık "
                 f"%{round((1 - 1 / median['tax']) * 100)} daha az Türkçe içerik sığıyor; API'de token başı ödüyorsan fatura da aynı oranda büyüyor.")
    hardest: dict[str, int] = {}
    for item in multi:
        name = max(item["by_category"], key=item["by_category"].get)
        hardest[name] = hardest.get(name, 0) + 1
    category = max(hardest, key=hardest.get)
    notes.append(f"En pahalı metin türü çoğu tokenizer'da <b>{escape(category)}</b> ({len(multi)} tokenizer'ın {hardest[category]} tanesinde en yüksek oran).")
    return notes


def write_readme(results: list[dict]) -> None:
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    README.write_text(f"{head}{START}\n{markdown_table(results)}\n{END}{tail}", encoding="utf-8")


def write_page(results: list[dict]) -> None:
    template = resources.files("turkish_token_tax").joinpath("page.html").read_text(encoding="utf-8")
    page = (template.replace("__TABLE__", html_table(results))
            .replace("__CATEGORIES__", html_categories(results))
            .replace("__FINDINGS__", "\n".join(f"<li>{note}</li>" for note in findings(results))))
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(page, encoding="utf-8")


def write_reports(results: list[dict]) -> None:
    write_readme(results)
    write_page(results)
