#!/usr/bin/env python3
"""Flask web demo for the PII Privacy Filter."""
from __future__ import annotations

import html
import logging
from collections import Counter

from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

LABEL_COLORS = {
    "private_person":  "#7c3aed",
    "private_email":   "#0369a1",
    "private_phone":   "#065f46",
    "private_address": "#92400e",
    "private_url":     "#1d4ed8",
    "private_date":    "#be185d",
    "account_number":  "#b45309",
    "secret":          "#dc2626",
}
DEFAULT_COLOR = "#475569"


def _build_highlighted_html(text: str, spans: list[dict]) -> str:
    """Build HTML with inline highlights for each detected span."""
    sorted_spans = sorted(spans, key=lambda s: s["start"])
    result = []
    cursor = 0
    for span in sorted_spans:
        start, end = span["start"], span["end"]
        if start > cursor:
            result.append(html.escape(text[cursor:start]))
        label = span["label"]
        color = LABEL_COLORS.get(label, DEFAULT_COLOR)
        word = html.escape(text[start:end])
        badge = html.escape(label.upper())
        result.append(
            f'<mark style="background:{color}22;border:1px solid {color};border-radius:4px;'
            f'padding:1px 4px;position:relative;" data-label="{badge}">'
            f'{word}'
            f'<span style="background:{color};color:#fff;font-size:10px;font-weight:600;'
            f'border-radius:3px;padding:1px 5px;margin-left:4px;vertical-align:middle;">'
            f'{badge}</span></mark>'
        )
        cursor = end
    if cursor < len(text):
        result.append(html.escape(text[cursor:]))
    return "".join(result)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/detect", methods=["POST"])
def detect():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400

    try:
        from pii_proxy.detector import detect_spans
        from pii_proxy.session import PIISession
    except ImportError as exc:
        return jsonify({"error": str(exc)}), 500

    try:
        spans = detect_spans(text)
    except Exception as exc:
        return jsonify({"error": f"Model error: {exc}"}), 500

    session = PIISession()
    redacted = session.sanitize(text)

    highlighted_html = _build_highlighted_html(text, spans)

    counts = Counter(s["label"] for s in spans)

    return jsonify({
        "spans": spans,
        "redacted": redacted,
        "highlighted_html": highlighted_html,
        "entity_counts": dict(counts),
        "total": len(spans),
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
