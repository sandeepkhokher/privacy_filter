from abc import ABC, abstractmethod


class LLMBackend(ABC):
    @abstractmethod
    def complete(self, messages: list[dict], **kwargs) -> str:
        """Send messages, return assistant reply as plain string."""
