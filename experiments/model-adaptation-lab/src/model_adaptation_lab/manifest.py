"""Dataset manifest: hashes, counts, distributions and family assignment."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

from model_adaptation_lab import EXPERIMENT_ID, GENERATOR_VERSION, SCHEMA_VERSION
from model_adaptation_lab.config import DATA_PROCESSED, SEED


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def _count(rows: list[dict], field: str) -> dict[str, int]:
    counter: Counter[str] = Counter()
    for row in rows:
        value = row["gold"][field]
        if isinstance(value, list):
            counter.update(value)
        else:
            counter[str(value)] += 1
    return dict(sorted(counter.items()))


def build_manifest(splits: dict[str, list[dict]], seed: int = SEED) -> dict:
    """Build the dataset manifest from in-memory gold rows."""
    files = {
        "train": DATA_PROCESSED / "train.jsonl",
        "valid": DATA_PROCESSED / "valid.jsonl",
        "test": DATA_PROCESSED / "test.jsonl",
        "train_gold": DATA_PROCESSED / "train.gold.jsonl",
        "valid_gold": DATA_PROCESSED / "valid.gold.jsonl",
        "test_gold": DATA_PROCESSED / "test.gold.jsonl",
    }
    hashes = {name: sha256_file(path) for name, path in files.items() if path.exists()}
    all_rows = splits["train"] + splits["valid"] + splits["test"]
    family_counts = {
        split: dict(sorted(Counter(row["scenario_family_id"] for row in rows).items()))
        for split, rows in splits.items()
    }
    return {
        "experiment_id": EXPERIMENT_ID,
        "generator_version": GENERATOR_VERSION,
        "schema_version": SCHEMA_VERSION,
        "seed": seed,
        "split_counts": {name: len(rows) for name, rows in splits.items()},
        "family_counts": family_counts,
        "class_distributions": {
            "workstream": _count(all_rows, "workstream"),
            "migration_strategy": _count(all_rows, "migration_strategy"),
            "source_environment": _count(all_rows, "source_environment"),
            "target_environment": _count(all_rows, "target_environment"),
            "risk_flags": _count(all_rows, "risk_flags"),
            "missing_information": _count(all_rows, "missing_information"),
            "human_review_required": _count(all_rows, "human_review_required"),
        },
        "hashes": hashes,
        "synthetic": True,
        "externally_validated": False,
    }


def write_manifest(splits: dict[str, list[dict]], seed: int = SEED) -> Path:
    manifest = build_manifest(splits, seed)
    path = DATA_PROCESSED / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return path
