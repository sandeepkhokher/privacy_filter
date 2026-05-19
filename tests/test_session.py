"""Tests for pii_proxy.session.PIISession — mocks detector."""
from unittest.mock import patch


def _fake_detect(spans_data):
    def _inner(text):
        return [s for s in spans_data if text[s["start"]:s["end"]] == s["word"]]
    return _inner


def test_sanitize_replaces_pii():
    text = "Hi, I'm Jane and my email is jane@ex.com"
    fake_spans = [
        {"label": "private_person", "word": "Jane", "start": 8, "end": 12, "score": 0.99},
        {"label": "private_email",  "word": "jane@ex.com", "start": 29, "end": 40, "score": 0.99},
    ]
    with patch("pii_proxy.session.detect_spans", side_effect=_fake_detect(fake_spans)):
        from pii_proxy.session import PIISession
        s = PIISession()
        result = s.sanitize(text)
    assert "Jane" not in result
    assert "jane@ex.com" not in result
    assert "[PRIVATE_PERSON_1]" in result
    assert "[PRIVATE_EMAIL_1]" in result


def test_same_value_reuses_placeholder():
    text1 = "My name is Jane."
    text2 = "Call me Jane again."
    span1 = [{"label": "private_person", "word": "Jane", "start": 11, "end": 15, "score": 0.99}]
    span2 = [{"label": "private_person", "word": "Jane", "start": 8, "end": 12, "score": 0.99}]

    call_count = 0
    def fake_detect(text):
        nonlocal call_count
        result = span1 if call_count == 0 else span2
        call_count += 1
        return result

    with patch("pii_proxy.session.detect_spans", side_effect=fake_detect):
        from pii_proxy.session import PIISession
        s = PIISession()
        r1 = s.sanitize(text1)
        r2 = s.sanitize(text2)

    assert "[PRIVATE_PERSON_1]" in r1
    assert "[PRIVATE_PERSON_1]" in r2
    assert "[PRIVATE_PERSON_2]" not in r2


def test_restore_reverses_placeholders():
    text = "My name is Jane."
    fake_spans = [{"label": "private_person", "word": "Jane", "start": 11, "end": 15, "score": 0.99}]
    with patch("pii_proxy.session.detect_spans", return_value=fake_spans):
        from pii_proxy.session import PIISession
        s = PIISession()
        sanitized = s.sanitize(text)
        restored = s.restore(sanitized)
    assert restored == text


def test_clear_resets_mapping():
    text = "My name is Jane."
    fake_spans = [{"label": "private_person", "word": "Jane", "start": 11, "end": 15, "score": 0.99}]
    with patch("pii_proxy.session.detect_spans", return_value=fake_spans):
        from pii_proxy.session import PIISession
        s = PIISession()
        s.sanitize(text)
        assert s.export_mapping() != {}
        s.clear()
        assert s.export_mapping() == {}
