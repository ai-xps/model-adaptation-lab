"""Validator passes a clean corpus and fails closed on corruption."""

from __future__ import annotations

import json
from pathlib import Path

from model_adaptation_lab.config import DATA_PROCESSED
from model_adaptation_lab.validate_data import validate_dataset


def test_generated_dataset_validates(generated_splits: dict) -> None:
    assert generated_splits
    issues = validate_dataset()
    assert issues == []


def test_missing_file_fails(tmp_path: Path, generated_splits: dict) -> None:
    assert generated_splits
    issues = validate_dataset(tmp_path)
    assert issues
    assert any("missing" in issue for issue in issues)


def test_corrupt_gold_fails(generated_splits: dict, tmp_path: Path) -> None:
    assert generated_splits
    for name in (
        "train.jsonl",
        "valid.jsonl",
        "test.jsonl",
        "train.gold.jsonl",
        "valid.gold.jsonl",
        "test.gold.jsonl",
        "manifest.json",
    ):
        (tmp_path / name).write_text((DATA_PROCESSED / name).read_text(encoding="utf-8"))
    gold_path = tmp_path / "test.gold.jsonl"
    rows = [json.loads(line) for line in gold_path.read_text(encoding="utf-8").splitlines()]
    rows[0]["gold"]["workstream"] = "not-a-workstream"
    gold_path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    issues = validate_dataset(tmp_path)
    assert issues
