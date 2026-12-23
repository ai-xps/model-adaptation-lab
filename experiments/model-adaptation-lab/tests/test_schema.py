"""Strict schema tests."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from model_adaptation_lab.schema import MigrationIntake, validate_schema


def _valid_payload() -> dict:
    return {
        "workstream": "application",
        "migration_strategy": "rehost",
        "source_environment": "vmware",
        "target_environment": "aws",
        "risk_flags": [],
        "missing_information": [],
        "human_review_required": False,
        "evidence_quotes": [{"field": "workstream", "quote": "payroll application"}],
    }


def test_valid_payload_passes() -> None:
    record = validate_schema(_valid_payload())
    assert isinstance(record, MigrationIntake)
    assert record.workstream == "application"


def test_extra_field_is_forbidden() -> None:
    payload = _valid_payload()
    payload["confidence"] = 0.9
    with pytest.raises(ValidationError):
        validate_schema(payload)


def test_unknown_enum_fails() -> None:
    payload = _valid_payload()
    payload["workstream"] = "mainframe"
    with pytest.raises(ValidationError):
        validate_schema(payload)


def test_duplicate_risk_flags_fail() -> None:
    payload = _valid_payload()
    payload["risk_flags"] = ["legacy_runtime", "legacy_runtime"]
    with pytest.raises(ValidationError):
        validate_schema(payload)
