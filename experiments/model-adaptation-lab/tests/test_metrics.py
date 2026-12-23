"""Metrics keep parse failures in the denominator."""

from __future__ import annotations

import json

from model_adaptation_lab.metrics import score_run


def test_perfect_gold_predictions_score_high(test_gold: list[dict]) -> None:
    raw = [json.dumps(row["gold"], ensure_ascii=False) for row in test_gold]
    scored = score_run(test_gold, raw)
    metrics = scored["metrics"]
    assert metrics["n"] == 90
    assert metrics["json_parse_rate"] == 1.0
    assert metrics["strict_schema_pass_rate"] == 1.0
    assert metrics["full_record_exact_match"] == 1.0
    assert metrics["invalid_malformed_output_rate"] == 0.0


def test_failures_stay_in_denominator(sample_gold_row: dict) -> None:
    gold_rows = [sample_gold_row, sample_gold_row]
    raw = [json.dumps(sample_gold_row["gold"], ensure_ascii=False), "not json"]
    metrics = score_run(gold_rows, raw)["metrics"]
    assert metrics["n"] == 2
    assert metrics["json_parse_rate"] == 0.5
    assert metrics["strict_schema_pass_rate"] == 0.5
    assert metrics["invalid_malformed_output_rate"] == 0.5
