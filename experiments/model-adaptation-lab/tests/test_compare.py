"""Comparison reports absolute deltas only."""

from __future__ import annotations

from model_adaptation_lab.compare import compare_metrics


def _metrics(value: float) -> dict:
    nested = {
        "micro_precision": value,
        "micro_recall": value,
        "micro_f1": value,
        "macro_precision": value,
        "macro_recall": value,
        "macro_f1": value,
    }
    return {
        "json_parse_rate": value,
        "strict_schema_pass_rate": value,
        "workstream_accuracy": value,
        "workstream_macro_f1": value,
        "migration_strategy_accuracy": value,
        "migration_strategy_macro_f1": value,
        "source_environment_accuracy": value,
        "target_environment_accuracy": value,
        "human_review_precision": value,
        "human_review_recall": value,
        "human_review_f1": value,
        "evidence_quote_validity_rate": value,
        "full_record_exact_match": value,
        "invalid_malformed_output_rate": 1.0 - value,
        "semantic_pass_rate": value,
        "risk_flags": nested,
        "missing_information": nested,
    }


def test_absolute_delta() -> None:
    comparison = compare_metrics(_metrics(0.4), _metrics(0.7))
    deltas = comparison["absolute_delta_adapted_minus_baseline"]
    assert abs(deltas["workstream_accuracy"] - 0.3) < 1e-9
    assert "absolute" in comparison["note"].lower()
    assert "not percentage improvements" in comparison["note"].lower()
