"""Tests for pii_proxy.detector — uses a mocked pipeline."""
from unittest.mock import MagicMock, patch

import pytest


def _make_pipeline_result(entities):
    """Build fake pipeline output matching transformers aggregation format."""
    return [
        {
            "entity_group": e["entity_group"],
            "word": e["word"],
            "start": e["start"],
            "end": e["end"],
            "score": 0.99,
        }
        for e in entities
    ]


@patch("pii_proxy.detector._pipeline", None)
@patch("pii_proxy.detector.pipeline")
def test_detect_pii_string(mock_pipeline_ctor):
    fake_pipe = MagicMock(return_value=_make_pipeline_result([
        {"entity_group": "PRIVATE_PERSON", "word": "Jane Doe", "start": 8, "end": 16},
        {"entity_group": "PRIVATE_EMAIL",  "word": "jane@example.com", "start": 25, "end": 41},
        {"entity_group": "PRIVATE_PHONE",  "word": "+1-555-0100", "start": 45, "end": 56},
    ]))
    mock_pipeline_ctor.return_value = fake_pipe

    import pii_proxy.detector as det
    det._pipeline = None

    spans = det.detect_spans("Name is Jane Doe, email jane@example.com, +1-555-0100")

    labels = {s["label"] for s in spans}
    assert "private_person" in labels
    assert "private_email" in labels
    assert "private_phone" in labels


@patch("pii_proxy.detector._pipeline", None)
@patch("pii_proxy.detector.pipeline")
def test_detect_clean_string(mock_pipeline_ctor):
    fake_pipe = MagicMock(return_value=[])
    mock_pipeline_ctor.return_value = fake_pipe

    import pii_proxy.detector as det
    det._pipeline = None

    spans = det.detect_spans("The weather is nice today.")
    assert spans == []
