from __future__ import annotations

import os
from pii_proxy.backends.base import LLMBackend


class AnthropicBackend(LLMBackend):
    def __init__(self, model: str = "claude-sonnet-4-5", api_key: str | None = None) -> None:
        try:
            import anthropic as _anthropic
        except ImportError as exc:
            raise ImportError(
                "anthropic SDK required. Run: pip install anthropic"
            ) from exc
        self._client = _anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        self.model = model

    def complete(self, messages: list[dict], max_tokens: int = 1024, **kwargs) -> str:
        response = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=messages,
            **kwargs,
        )
        return response.content[0].text
