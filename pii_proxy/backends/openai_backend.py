from __future__ import annotations

import os
from pii_proxy.backends.base import LLMBackend


class OpenAIBackend(LLMBackend):
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        try:
            import openai as _openai
        except ImportError as exc:
            raise ImportError(
                "openai SDK required. Run: pip install openai"
            ) from exc
        self._client = _openai.OpenAI(
            api_key=api_key or os.environ.get("OPENAI_API_KEY"),
            base_url=base_url,
        )
        self.model = model

    def complete(self, messages: list[dict], max_tokens: int = 1024, **kwargs) -> str:
        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            **kwargs,
        )
        return response.choices[0].message.content
