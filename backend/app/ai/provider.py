"""Provider-independent LLM adapter with prompt-injection isolation and zero-key default."""

from __future__ import annotations

from typing import Protocol

import httpx


class LLMDisabledError(RuntimeError):
    """Raised when an AI-enriched endpoint is called while LLM_PROVIDER=none."""


def wrap_untrusted_source(raw: str) -> str:
    """Isolate untrusted external content inside explicit XML delimiters."""
    safe = raw.replace("</untrusted_source>", "[/untrusted_source]")
    return f"<untrusted_source>\n{safe}\n</untrusted_source>"


class LLMProvider(Protocol):
    name: str

    async def generate_text(
        self,
        system_prompt: str,
        user_content: str,
        *,
        max_tokens: int = 800,
    ) -> str: ...


class DisabledProvider:
    name = "none"

    async def generate_text(
        self,
        system_prompt: str,
        user_content: str,
        *,
        max_tokens: int = 800,
    ) -> str:
        raise LLMDisabledError(
            "LLM enrichment is disabled (LLM_PROVIDER=none). Configure LLM_PROVIDER=ollama to enable local AI."
        )


class OllamaProvider:
    name = "ollama"

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b-instruct") -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def generate_text(
        self,
        system_prompt: str,
        user_content: str,
        *,
        max_tokens: int = 800,
    ) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "options": {"num_predict": max_tokens, "temperature": 0.1},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{self.base_url}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
            return str(data["message"]["content"])


def build_llm_provider(
    provider_name: str,
    *,
    ollama_base_url: str = "http://localhost:11434",
    ollama_model: str = "qwen2.5:7b-instruct",
) -> LLMProvider:
    if provider_name == "ollama":
        return OllamaProvider(base_url=ollama_base_url, model=ollama_model)
    return DisabledProvider()
