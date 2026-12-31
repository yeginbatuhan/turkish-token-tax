from __future__ import annotations

from html import escape
from pathlib import Path

from .report import TURKISH_ONLY, tr_number

CARD = Path("docs/card.html")
SAMPLE_TR = "Ekibimize katılacak, Python ve makine öğrenmesi konusunda deneyimli bir mühendis arıyoruz."
SAMPLE_EN = "We are looking for an engineer experienced in Python and machine learning to join our team."
COLORS = ["#3b2f63", "#1f4b3f", "#5a3a1e", "#1e3f5a", "#5a1e3f", "#3f5a1e"]


def token_pieces(text: str, encoding: str = "o200k_base") -> list[str]:
    import tiktoken

    enc = tiktoken.get_encoding(encoding)
    pieces: list[str] = []
    buffer = b""
    for token in enc.encode(text):
        buffer += enc.decode_single_token_bytes(token)
        try:
            pieces.append(buffer.decode("utf-8"))
            buffer = b""
        except UnicodeDecodeError:
            continue
    return pieces


def bars(results: list[dict]) -> str:
    top = max(item["tax"] for item in results)
    rows = []
    for item in results:
        color = "#34d399" if item["tax"] < 1 else "#a78bfa"
        width = int(100 * item["tax"] / top)
        rows.append(f"<div class='r'><div class='l'>{escape(item['label'])}</div><div class='t'><div class='b' style='width:{width}%;background:{color}'></div></div>"
                    f"<div class='v'>{tr_number(item['tax'])}×</div></div>")
    return "".join(rows)


def write_card(results: list[dict]) -> Path:
    tr = token_pieces(SAMPLE_TR)
    en = token_pieces(SAMPLE_EN)
    chips = "".join(f"<span style='background:{COLORS[i % len(COLORS)]}'>{escape(p)}</span>" for i, p in enumerate(tr))
    multi = [item for item in results if item["label"] != TURKISH_ONLY]
    html = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><style>
body{{margin:0;background:#0b0d12;color:#e7ebf2;font-family:"Segoe UI",system-ui,sans-serif}}
.c{{width:1200px;height:1400px;box-sizing:border-box;padding:70px 72px;display:flex;flex-direction:column}}
.k{{color:#a78bfa;font-size:26px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}}
h1{{font-size:76px;line-height:1.05;margin:18px 0 18px;letter-spacing:-.02em}} h1 b{{color:#a78bfa}}
.s{{font-size:30px;color:#9aa4b6;margin:0 0 40px;line-height:1.4}}
.box{{background:#141821;border:1px solid #232a36;border-radius:22px;padding:30px 32px;margin-bottom:30px}}
.lab{{font-size:22px;color:#8b95a7;margin-bottom:14px}}
.chips{{font-size:31px;line-height:2.05}} .chips span{{padding:4px 3px;border-radius:6px;margin-right:2px}}
.cnt{{font-size:26px;color:#9aa4b6;margin-top:16px}} .cnt b{{color:#e7ebf2}}
.r{{display:flex;align-items:center;margin:15px 0;font-size:27px}} .l{{width:390px}} .t{{flex:1;height:22px;background:#0f131a;border-radius:11px;margin:0 20px}}
.b{{height:22px;border-radius:11px}} .v{{width:110px;text-align:right;font-weight:700;font-variant-numeric:tabular-nums}}
.f{{margin-top:auto;display:flex;justify-content:space-between;font-size:25px;color:#8b95a7}} .f b{{color:#e7ebf2}}
</style></head><body><div class="c">
<div class="k">Deneme · 40 paralel cümle</div>
<h1>Türkçe yazınca LLM'ler<br><b>{tr_number(multi[0]['tax'])}× ile {tr_number(multi[-1]['tax'])}×</b> arası daha fazla token harcıyor</h1>
<p class="s">Aynı anlamdaki cümlenin Türkçe token sayısı / İngilizce token sayısı. Token = API ücreti, bağlam penceresi, süre.</p>
<div class="box"><div class="lab">GPT-4o tokenizer bu cümleyi böyle parçalıyor</div><div class="chips">{chips}</div>
<div class="cnt">Türkçe <b>{len(tr)} token</b> · aynı cümlenin İngilizcesi <b>{len(en)} token</b></div></div>
<div class="box"><div class="lab">Türkçe / İngilizce token oranı (düşük = iyi)</div>{bars(results)}</div>
<div class="f"><span>Canlı dene: <b>unickai.com/lab/turkish-token-tax</b></span><span>Batuhan Yegin – AI Developer</span></div>
</div></body></html>"""
    CARD.parent.mkdir(parents=True, exist_ok=True)
    CARD.write_text(html, encoding="utf-8")
    return CARD
