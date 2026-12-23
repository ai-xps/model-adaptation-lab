"""Family-level split and leakage tests."""

from __future__ import annotations

from model_adaptation_lab.generate import assign_families
from model_adaptation_lab.splits import (
    assert_no_duplicate_requests,
    assert_no_family_leakage,
    family_ids,
)


def test_family_assignment_counts() -> None:
    assignment = assign_families(42)
    assert len(assignment["train"]) == 20
    assert len(assignment["valid"]) == 4
    assert len(assignment["test"]) == 4
    assert_no_family_leakage(
        {
            "train": [{"scenario_family_id": item} for item in assignment["train"]],
            "valid": [{"scenario_family_id": item} for item in assignment["valid"]],
            "test": [{"scenario_family_id": item} for item in assignment["test"]],
        }
    )


def test_generated_splits_have_no_leakage(generated_splits: dict) -> None:
    assert len(generated_splits["train"]) == 420
    assert len(generated_splits["valid"]) == 90
    assert len(generated_splits["test"]) == 90
    assert_no_family_leakage(generated_splits)
    assert_no_duplicate_requests(generated_splits)
    assert len(family_ids(generated_splits["train"])) == 20
    train_workstreams = {row["gold"]["workstream"] for row in generated_splits["train"]}
    assert "unclear" in train_workstreams
    assert "security_compliance" in train_workstreams
