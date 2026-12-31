from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .counters import HuggingFaceCounter, TiktokenCounter
from .measure import load_pairs, measure_all

RESULTS = Path("results/results.json")


def run(args: argparse.Namespace) -> None:
    from .counters import default_counters

    counters = default_counters(args.ollama, args.ollama_url)
    results = measure_all(counters, load_pairs())
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'tokenizer':32} {'TR':>6} {'EN':>6} {'tax':>6} {'ascii':>6}")
    for item in results:
        print(f"{item['label']:32} {item['tr_tokens']:>6} {item['en_tokens']:>6} {item['tax']:>6.2f} {item['ascii_tax']:>6.2f}")


def count(args: argparse.Namespace) -> None:
    text = args.text or sys.stdin.read()
    counters = [TiktokenCounter("GPT-4o / o200k", "o200k_base"), HuggingFaceCounter("Qwen3", "Qwen/Qwen3-8B"),
                HuggingFaceCounter("Turkish GPT-2 (YTU Cosmos)", "ytu-ce-cosmos/turkish-gpt2-large")]
    for counter in counters:
        print(f"{counter.label:32} {counter.count(text):>6}")


def report(_: argparse.Namespace) -> None:
    from .report import write_reports

    from .card import write_card

    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    write_reports(results)
    write_card(results)
    print("README.md, docs/index.html and docs/card.html updated")


def main() -> None:
    parser = argparse.ArgumentParser(prog="token-tax", description="How many more tokens does Turkish cost?")
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--ollama", nargs="*", default=[], help="local Ollama models to include")
    run_parser.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    run_parser.set_defaults(func=run)
    count_parser = sub.add_parser("count")
    count_parser.add_argument("text", nargs="?")
    count_parser.set_defaults(func=count)
    sub.add_parser("report").set_defaults(func=report)
    args = parser.parse_args()
    args.func(args)
