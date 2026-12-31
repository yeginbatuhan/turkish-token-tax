from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Protocol

import httpx

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")


class Counter(Protocol):
    label: str
    family: str

    def count(self, text: str) -> int: ...


@dataclass
class TiktokenCounter:
    label: str
    encoding: str
    family: str = "OpenAI"

    def __post_init__(self) -> None:
        import tiktoken

        self._enc = tiktoken.get_encoding(self.encoding)

    def count(self, text: str) -> int:
        return len(self._enc.encode(text))


@dataclass
class HuggingFaceCounter:
    label: str
    repo: str
    family: str = "Hugging Face"

    def __post_init__(self) -> None:
        from tokenizers import Tokenizer

        self._tok = Tokenizer.from_pretrained(self.repo)

    def count(self, text: str) -> int:
        return len(self._tok.encode(text, add_special_tokens=False).ids)


@dataclass
class OllamaCounter:
    label: str
    model: str
    base_url: str = "http://127.0.0.1:11434"
    family: str = "Ollama"
    _offset: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        self._client = httpx.Client(base_url=self.base_url, timeout=120)
        self._offset = self._raw_count("a") - 1

    def _raw_count(self, text: str) -> int:
        response = self._client.post(
            "/api/generate",
            json={"model": self.model, "prompt": text, "raw": True, "stream": False,
                  "options": {"num_predict": 1}},
        )
        response.raise_for_status()
        return int(response.json()["prompt_eval_count"])

    def count(self, text: str) -> int:
        return self._raw_count(text) - self._offset


def default_counters(ollama_models: list[str] | None = None, base_url: str = "http://127.0.0.1:11434") -> list[Counter]:
    counters: list[Counter] = [
        TiktokenCounter("GPT-4o / o200k", "o200k_base"),
        TiktokenCounter("GPT-4 / cl100k", "cl100k_base"),
        HuggingFaceCounter("Qwen3", "Qwen/Qwen3-8B"),
        HuggingFaceCounter("DeepSeek-V3", "deepseek-ai/DeepSeek-V3"),
        HuggingFaceCounter("Mistral Nemo", "mistralai/Mistral-Nemo-Instruct-2407"),
        HuggingFaceCounter("Turkish GPT-2 (YTU Cosmos)", "ytu-ce-cosmos/turkish-gpt2-large"),
    ]
    for model in ollama_models or []:
        counters.append(OllamaCounter(model, model, base_url))
    return counters
