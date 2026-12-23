"""Parser rejects fences and prose."""

from __future__ import annotations

import json

from model_adaptation_lab.parse import parse_prediction


def _payload() -> dict:
    return {
        "workstream": "application",
        "migration_strategy": "rehost",
        "source_environment": "vmware",
        "target_environment": "aws",
        "risk_flags": [],
        "missing_information": [],
        "human_review_required": False,
        "evidence_quotes": [{"field": "source_environment", "quote": "VMware cluster"}],
    }


REQUEST = "Please rehost the payroll app from a VMware cluster to AWS."


def test_valid_json_parses() -> None:
    result = parse_prediction(json.dumps(_payload()), REQUEST)
    assert result.ok
    assert result.record is not None
    assert result.record.target_environment == "aws"


def test_markdown_fence_is_rejected() -> None:
    raw = "```json\n" + json.dumps(_payload()) + "\n```"
    result = parse_prediction(raw, REQUEST)
    assert result.ok is False
    assert result.json_ok is False


def test_prose_is_rejected() -> None:
    result = parse_prediction("Here is the record: " + json.dumps(_payload()), REQUEST)
    assert result.json_ok is False
