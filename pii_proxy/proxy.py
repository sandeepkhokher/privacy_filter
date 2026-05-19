from __future__ import annotations

import logging

from pii_proxy.backends.base import LLMBackend
from pii_proxy.session import PIISession

logger = logging.getLogger(__name__)


class PIIProxy:
    def __init__(self, backend: LLMBackend, session: PIISession | None = None) -> None:
        self.backend = backend
        self.session = session or PIISession()

    def chat(
        self,
        user_message: str,
        history: list[dict] | None = None,
        **kwargs,
    ) -> str:
        sanitized_user = self.session.sanitize(user_message)
        logger.debug("original user message: %s", user_message)
        logger.debug("sanitized user message: %s", sanitized_user)

        messages: list[dict] = []
        for turn in (history or []):
            sanitized_content = self.session.sanitize(turn["content"])
            messages.append({"role": turn["role"], "content": sanitized_content})

        messages.append({"role": "user", "content": sanitized_user})

        raw_response = self.backend.complete(messages, **kwargs)
        logger.debug("raw LLM response: %s", raw_response)

        restored = self.session.restore(raw_response)
        logger.debug("restored response: %s", restored)
        return restored
