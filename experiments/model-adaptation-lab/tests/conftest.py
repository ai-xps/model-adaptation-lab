"""Shared fixtures. Portable tests never import MLX."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from model_adaptation_lab.config import DATA_PROCESSED
from model_adaptation_lab.generate import generate_dataset
from model_adaptation_lab.manifest import write_manifest
from model_adaptation_lab.validate_data import load_jsonl


@pytest.fixture(scope="session")
def generated_splits() -> dict[str, list[dict]]:
    splits = generate_dataset(42)
    write_manifest(splits, 42)
    return splits


@pytest.fixture(scope="session")
def test_gold(generated_splits: dict[str, list[dict]]) -> list[dict]:
    return generated_splits["test"]


@pytest.fixture(scope="session")
def sample_gold_row(test_gold: list[dict]) -> dict:
    return test_gold[0]


def gold_json(row: dict) -> str:
    return json.dumps(row["gold"], ensure_ascii=False)


def processed_dir() -> Path:
    return DATA_PROCESSED


def load_chat(split: str) -> list[dict]:
    return load_jsonl(DATA_PROCESSED / f"{split}.jsonl")
