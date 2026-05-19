from __future__ import annotations

import uuid
from pii_proxy.detector import detect_spans


class PIISession:
    def __init__(self) -> None:
        self.session_id: str = str(uuid.uuid4())
        self._mapping: dict[str, str] = {}        # placeholder → real value
        self._reverse_mapping: dict[str, str] = {}  # real value → placeholder
        self._counters: dict[str, int] = {}        # label → next counter

    def sanitize(self, text: str) -> str:
        spans = detect_spans(text)
        # Sort descending by start to avoid offset drift
        spans.sort(key=lambda s: s["start"], reverse=True)
        for span in spans:
            real_value = text[span["start"]:span["end"]]
            if real_value in self._reverse_mapping:
                placeholder = self._reverse_mapping[real_value]
            else:
                label = span["label"].upper()
                self._counters[label] = self._counters.get(label, 0) + 1
                placeholder = f"[{label}_{self._counters[label]}]"
                self._mapping[placeholder] = real_value
                self._reverse_mapping[real_value] = placeholder
            text = text[: span["start"]] + placeholder + text[span["end"]:]
        return text

    def restore(self, text: str) -> str:
        for placeholder, real_value in self._mapping.items():
            text = text.replace(placeholder, real_value)
        return text

    def clear(self) -> None:
        self._mapping.clear()
        self._reverse_mapping.clear()
        self._counters.clear()

    def export_mapping(self) -> dict:
        return dict(self._mapping)
