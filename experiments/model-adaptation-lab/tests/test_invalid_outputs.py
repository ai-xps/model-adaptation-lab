"""Invalid model outputs are scored as failures, never repaired."""

from __future__ import annotations

import json

from model_adaptation_lab.errors import analyse_errors
from model_adaptation_lab.metrics import score_run
from model_adaptation_lab.parse import parse_prediction


def test_invented_quote_fails_semantics(sample_gold_row: dict) -> None:
    payload = dict(sample_gold_row["gold"])
    payload["evidence_quotes"] = [{"field": "workstream", "quote": "this quote is invented"}]
    raw = json.dumps(payload)
    parsed = parse_prediction(raw, sample_gold_row["request"])
    assert parsed.schema_ok is True
    assert parsed.semantic_ok is False
    metrics = score_run([sample_gold_row], [raw])["metrics"]
    assert metrics["evidence_quote_validity_rate"] == 0.0
    analysis = analyse_errors([sample_gold_row], [raw])
    assert analysis["invented_or_invalid_quotes"] == 1


def test_extra_confidence_field_fails_schema(sample_gold_row: dict) -> None:
    payload = dict(sample_gold_row["gold"])
    payload["confidence"] = 0.99
    parsed = parse_prediction(json.dumps(payload), sample_gold_row["request"])
    assert parsed.schema_ok is False
