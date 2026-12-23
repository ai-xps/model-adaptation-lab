"""Family-level split helpers and leakage checks."""

from __future__ import annotations

from collections.abc import Iterable


def family_ids(rows: Iterable[dict]) -> set[str]:
    return {row["scenario_family_id"] for row in rows}


def assert_no_family_leakage(splits: dict[str, list[dict]]) -> None:
    """Raise if any scenario family appears in more than one split."""
    names = ("train", "valid", "test")
    sets = {name: family_ids(splits[name]) for name in names}
    overlaps = {
        "train_valid": sets["train"] & sets["valid"],
        "train_test": sets["train"] & sets["test"],
        "valid_test": sets["valid"] & sets["test"],
    }
    leaked = {key: value for key, value in overlaps.items() if value}
    if leaked:
        raise AssertionError(f"family leakage: {leaked}")


def normalise_request(text: str) -> str:
    return " ".join(text.lower().split())


def assert_no_duplicate_requests(splits: dict[str, list[dict]]) -> None:
    """Raise if exact or normalised request text repeats across the corpus."""
    seen: dict[str, str] = {}
    for split, rows in splits.items():
        for row in rows:
            key = normalise_request(row["request"])
            if key in seen:
                raise AssertionError(
                    f"duplicate request in {split} and {seen[key]}: {row['id']}"
                )
            seen[key] = split
