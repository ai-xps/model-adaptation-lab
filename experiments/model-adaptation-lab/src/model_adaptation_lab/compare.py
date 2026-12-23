"""Absolute baseline-versus-adapted metric deltas. No percentage claims."""

from __future__ import annotations

from typing import Any

SCALAR_KEYS = (
    "json_parse_rate",
    "strict_schema_pass_rate",
    "workstream_accuracy",
    "workstream_macro_f1",
    "migration_strategy_accuracy",
    "migration_strategy_macro_f1",
    "source_environment_accuracy",
    "target_environment_accuracy",
    "human_review_precision",
    "human_review_recall",
    "human_review_f1",
    "evidence_quote_validity_rate",
    "full_record_exact_match",
    "invalid_malformed_output_rate",
    "semantic_pass_rate",
)

NESTED_KEYS = ("risk_flags", "missing_information")


def compare_metrics(baseline: dict[str, Any], adapted: dict[str, Any]) -> dict[str, Any]:
    """Return adapted minus baseline for every reported metric."""
    deltas: dict[str, Any] = {}
    for key in SCALAR_KEYS:
        deltas[key] = float(adapted[key]) - float(baseline[key])
    for group in NESTED_KEYS:
        deltas[group] = {
            name: float(adapted[group][name]) - float(baseline[group][name])
            for name in baseline[group]
        }
    return {
        "baseline": baseline,
        "adapted": adapted,
        "absolute_delta_adapted_minus_baseline": deltas,
        "note": (
            "Deltas are absolute differences on a synthetic held-out set. "
            "They are not percentage improvements."
        ),
    }
