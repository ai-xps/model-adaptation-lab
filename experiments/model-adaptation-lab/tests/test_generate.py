"""Deterministic generator checks."""

from __future__ import annotations

from model_adaptation_lab.generate import (
    FAMILIES,
    FAMILY_IDS,
    generate_family_examples,
    variant_strategy,
)
from model_adaptation_lab.vocab import STRATEGIES, WORKSTREAMS


def test_twenty_eight_named_families() -> None:
    assert len(FAMILIES) == 28
    assert len(set(FAMILY_IDS)) == 28


def test_generator_is_deterministic() -> None:
    first = generate_family_examples(42)
    second = generate_family_examples(42)
    assert first == second
    assert len(first) == 28 * 24


def test_strategy_and_workstream_coverage() -> None:
    rows = generate_family_examples(42)
    workstreams = {row["gold"]["workstream"] for row in rows}
    strategies = {row["gold"]["migration_strategy"] for row in rows}
    assert workstreams == set(WORKSTREAMS)
    assert strategies == set(STRATEGIES)


def test_retain_families_emit_retire_variants() -> None:
    family = next(item for item in FAMILIES if item.family_id == "app-retain-onprem")
    assert variant_strategy(family, 0) == "retain"
    assert variant_strategy(family, 20) == "retire"
