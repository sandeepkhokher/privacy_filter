from __future__ import annotations

import requests
from pii_proxy.backends.base import LLMBackend


class OllamaBackend(LLMBackend):
    def __init__(
        self,
        model: str = "llama3",
        base_url: str = "http://localhost:11434",
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")

    def complete(self, messages: list[dict], **kwargs) -> str:
        payload = {"model": self.model, "messages": messages, "stream": False}
        response = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=120)
        response.raise_for_status()
        return response.json()["message"]["content"]
