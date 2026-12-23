"""Frozen prompt contract."""

from __future__ import annotations

from model_adaptation_lab.prompts import SYSTEM_PROMPT, prompt_sha256, user_prompt

REQUIRED_RULES = (
    "Return JSON only.",
    "Do not add Markdown fences or prose.",
    "Use unknown when information is not explicit.",
    "Never invent source or target environments.",
    "Do not infer a migration strategy without evidence.",
    "Include evidence quotes only when the quote is an exact substring of the input.",
    "Identify missing information explicitly.",
    "Require human review for the defined risk or ambiguity conditions.",
    "Never provide a fabricated confidence score.",
)


def test_prompt_contains_frozen_rules() -> None:
    for rule in REQUIRED_RULES:
        assert rule in SYSTEM_PROMPT


def test_prompt_hash_is_stable() -> None:
    assert prompt_sha256() == prompt_sha256()
    assert len(prompt_sha256()) == 64


def test_user_prompt_wraps_request() -> None:
    text = user_prompt("Please rehost the payroll app.")
    assert "Please rehost the payroll app." in text
    assert text.startswith("Extract the migration intake record")
