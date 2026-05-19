from __future__ import annotations

_pipeline = None


def _get_pipeline():
    global _pipeline
    if _pipeline is not None:
        return _pipeline
    try:
        from transformers import pipeline
    except ImportError as exc:
        raise ImportError(
            "transformers and torch are required. Run: pip install -r requirements.txt"
        ) from exc
    _pipeline = pipeline(
        task="token-classification",
        model="openai/privacy-filter",
        aggregation_strategy="simple",
    )
    return _pipeline


def detect_spans(text: str) -> list[dict]:
    """
    Returns list of detected PII spans:
      { 'label': str, 'word': str, 'start': int, 'end': int, 'score': float }
    Labels: private_person, private_email, private_phone, private_address,
            private_url, private_date, account_number, secret
    """
    pipe = _get_pipeline()
    results = pipe(text)
    spans = []
    for r in results:
        spans.append({
            "label": r["entity_group"].lower(),
            "word": r["word"],
            "start": r["start"],
            "end": r["end"],
            "score": float(r["score"]),
        })
    return spans
