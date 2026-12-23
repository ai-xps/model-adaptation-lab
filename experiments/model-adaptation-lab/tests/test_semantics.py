"""Human-review rule and quote integrity."""

from __future__ import annotations

from model_adaptation_lab.schema import validate_schema
from model_adaptation_lab.semantics import human_review_required, validate_semantics


def _record(**overrides: object):
    payload = {
        "workstream": "application",
        "migration_strategy": "rehost",
        "source_environment": "vmware",
        "target_environment": "aws",
        "risk_flags": [],
        "missing_information": [],
        "human_review_required": False,
        "evidence_quotes": [{"field": "source_environment", "quote": "VMware cluster"}],
    }
    payload.update(overrides)
    return validate_schema(payload)


def test_clear_low_risk_does_not_require_review() -> None:
    record = _record()
    assert human_review_required(record) is False


def test_unclear_requires_review() -> None:
    record = _record(workstream="unclear", human_review_required=True)
    assert human_review_required(record) is True


def test_review_risk_requires_review() -> None:
    record = _record(risk_flags=["legacy_runtime"], human_review_required=True)
    assert human_review_required(record) is True


def test_low_severity_risk_does_not_force_review() -> None:
    record = _record(risk_flags=["downtime_window"], missing_information=["downtime_window"])
    assert human_review_required(record) is False


def test_blocking_missing_field_requires_review() -> None:
    record = _record(
        missing_information=["rollback_plan"],
        human_review_required=True,
        evidence_quotes=[{"field": "missing_information", "quote": "rollback"}],
    )
    assert human_review_required(record) is True


def test_quote_must_be_substring() -> None:
    record = _record()
    issues = validate_semantics(record, "Move the payroll app from a VMware cluster to AWS.")
    assert issues == []
    issues = validate_semantics(record, "Move the payroll app to AWS.")
    assert issues
