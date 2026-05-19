"""Tests for pii_proxy.proxy.PIIProxy — mocks backend and detector."""
from unittest.mock import MagicMock, patch, call


def test_chat_sanitizes_before_llm():
    fake_spans = [{"label": "private_person", "word": "Jane", "start": 8, "end": 12, "score": 0.99}]

    with patch("pii_proxy.session.detect_spans", return_value=fake_spans):
        from pii_proxy.proxy import PIIProxy
        from pii_proxy.session import PIISession

        backend = MagicMock()
        backend.complete.return_value = "Hello [PRIVATE_PERSON_1]!"

        proxy = PIIProxy(backend=backend, session=PIISession())
        proxy.chat("Hi Jane!")

    sent_messages = backend.complete.call_args[0][0]
    user_content = sent_messages[-1]["content"]
    assert "Jane" not in user_content
    assert "[PRIVATE_PERSON_1]" in user_content


def test_chat_restores_response():
    fake_spans = [{"label": "private_person", "word": "Jane", "start": 8, "end": 12, "score": 0.99}]

    with patch("pii_proxy.session.detect_spans", return_value=fake_spans):
        from pii_proxy.proxy import PIIProxy
        from pii_proxy.session import PIISession

        backend = MagicMock()
        backend.complete.return_value = "Nice to meet you, [PRIVATE_PERSON_1]!"

        proxy = PIIProxy(backend=backend, session=PIISession())
        result = proxy.chat("Hi Jane!")

    assert "Jane" in result
    assert "[PRIVATE_PERSON_1]" not in result


def test_chat_sanitizes_history_assistant_turns():
    call_num = 0

    def fake_detect(text):
        # Only detect on the history assistant turn which still has "Jane"
        if "Jane" in text:
            start = text.index("Jane")
            return [{"label": "private_person", "word": "Jane", "start": start, "end": start + 4, "score": 0.99}]
        return []

    with patch("pii_proxy.session.detect_spans", side_effect=fake_detect):
        from pii_proxy.proxy import PIIProxy
        from pii_proxy.session import PIISession

        backend = MagicMock()
        backend.complete.return_value = "Sure!"

        session = PIISession()
        # Pre-populate mapping so restore works
        session._mapping["[PRIVATE_PERSON_1]"] = "Jane"
        session._reverse_mapping["Jane"] = "[PRIVATE_PERSON_1]"
        session._counters["PRIVATE_PERSON"] = 1

        proxy = PIIProxy(backend=backend, session=session)
        history = [
            {"role": "user",      "content": "Hi!"},
            {"role": "assistant", "content": "Hello Jane!"},
        ]
        proxy.chat("How are you?", history=history)

    sent_messages = backend.complete.call_args[0][0]
    # The assistant turn (index 1) should have Jane replaced
    assistant_content = sent_messages[1]["content"]
    assert "Jane" not in assistant_content
