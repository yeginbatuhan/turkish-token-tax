# Turkish Token Tax

How many more LLM tokens does Turkish cost than the same text in English? A small, reproducible measurement on 40 parallel sentences, plus an in-browser tool that shows how each tokenizer splits your own text.

**Live demo:** [unickai.com/lab/turkish-token-tax](https://unickai.com/lab/turkish-token-tax/) · backup: [GitHub Pages](https://yeginbatuhan.github.io/turkish-token-tax/)

![Result card](docs/card.png)

## Results

Ratio = Turkish tokens / English tokens for the same 40 sentences (5 domains × 8: daily, news, legal, technical, job ads). Above 1.00 means Turkish is more expensive.

<!-- results:start -->
| Tokenizer | TR tokens | EN tokens | TR / EN | TR without ç ğ ı ö ş ü | TR chars/token |
|---|---:|---:|---:|---:|---:|
| Turkish GPT-2 (YTU Cosmos) | 477 | 924 | **0.52×** | 0.72× | 5.74 |
| gemma4:12b | 736 | 562 | **1.31×** | 1.41× | 3.72 |
| GPT-4o / o200k | 784 | 564 | **1.39×** | 1.47× | 3.49 |
| Mistral Nemo | 872 | 571 | **1.53×** | 1.59× | 3.14 |
| Qwen3 | 931 | 564 | **1.65×** | 1.79× | 2.94 |
| GPT-4 / cl100k | 1095 | 564 | **1.94×** | 1.81× | 2.50 |
| DeepSeek-V3 | 1165 | 567 | **2.06×** | 1.80× | 2.35 |
<!-- results:end -->

The fifth column folds Turkish letters to ASCII (ç→c, ş→s, ı→i …). People often do this to "save tokens"; on most tokenizers it makes things worse.

## Why it matters

- Token count drives API cost, how much text fits in the context window, and latency.
- The gap is not fixed: it depends heavily on the tokenizer (GPT-4 vs GPT-4o is a big jump), so model choice matters for Turkish products.
- A tokenizer trained on Turkish flips the picture, which shows the cost comes from vocabulary, not from the language itself.

## Run it

```bash
uv sync
uv run token-tax run                      # tiktoken + Hugging Face tokenizers
uv run token-tax run --ollama gemma4:12b  # also count with a local Ollama model
uv run token-tax report                   # rewrites the table above and docs/index.html
uv run token-tax count "Bugün hava çok güzel."
uv run pytest
```

Hugging Face tokenizers are downloaded on first run (only the `tokenizer.json`, a few MB each). Ollama models are counted through `prompt_eval_count` with `raw` mode, minus the BOS token.

## How it works

- `pairs.json`: 40 Turkish sentences with meaning-equivalent English translations, written for this test.
- `counters.py`: one interface over tiktoken, Hugging Face `tokenizers` and Ollama.
- `measure.py`: totals, per-domain ratios, chars per token, ASCII-folded variant.
- `report.py`: markdown table + a static page; the page uses [transformers.js](https://github.com/huggingface/transformers.js) to tokenize in the browser, so no text leaves the visitor's machine.

## Limits

- 40 sentences, my own translations. Different phrasing would move the numbers somewhat; treat them as a rough comparison, not an exact price list.
- Gemma's tokenizer is gated on Hugging Face, so it is measured locally through Ollama and is not in the browser demo.
- Only token counts are measured, not model quality in Turkish (for that, see [turkish-local-llm-bench](https://github.com/yeginbatuhan/turkish-local-llm-bench)).

## Source

Inspired by [How LLMs work, an intuitive and visual guide](https://www.jonathanlhuang.com/llms/) (Hacker News front page, Dec 2026), whose tokenization section made me wonder what the picture looks like for Turkish.

Related work I found afterwards, worth reading:

- [The Invisible Tax on Turkish: Why AI Costs Us More](https://pub.towardsai.net/the-invisible-tax-on-turkish-why-ai-costs-us-more-d748c2126011) (Towards AI) reports similar ratios, e.g. about 1.4× for GPT-4o.
- Bayram et al., [Tokenization Standards for Linguistic Integrity: Turkish as a Benchmark](https://arxiv.org/abs/2502.07057) evaluates tokenizers on Turkish MMLU (token count, %TR, token purity).
- [TabiBERT](https://arxiv.org/abs/2512.23065) measures fertility of multilingual vs Turkish-specific tokenizers.

What this repo adds: the same sentences measured in both languages with open code and data, an ASCII-folding check, and an in-browser Turkish demo.

---

Built by **Batuhan Yegin – AI Developer** · [LinkedIn](https://linkedin.com/in/yeginbatuhan) · [GitHub](https://github.com/yeginbatuhan)
