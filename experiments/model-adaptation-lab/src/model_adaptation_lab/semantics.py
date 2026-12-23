"""Semantic checks that sit beside schema validation."""

from __future__ import annotations

from model_adaptation_lab.schema import MigrationIntake
from model_adaptation_lab.vocab import (
    REVIEW_MISSING_FIELDS,
    REVIEW_RISK_FLAGS,
    Environment,
    MigrationStrategy,
    Workstream,
)


def human_review_required(record: MigrationIntake) -> bool:
    """Return the deterministic review rule used by gold labels and checks."""
    if record.workstream == Workstream.UNCLEAR.value:
        return True
    if record.migration_strategy == MigrationStrategy.UNKNOWN.value:
        return True
    if record.source_environment == Environment.UNKNOWN.value:
        return True
    if record.target_environment == Environment.UNKNOWN.value:
        return True
    if any(flag in REVIEW_RISK_FLAGS for flag in record.risk_flags):
        return True
    if any(item in REVIEW_MISSING_FIELDS for item in record.missing_information):
        return True
    return False


def validate_semantics(record: MigrationIntake, request_text: str) -> list[str]:
    """Return semantic issues. An empty list means the record is semantically valid."""
    issues: list[str] = []
    for quote in record.evidence_quotes:
        if quote.quote not in request_text:
            issues.append(f"evidence quote is not an exact substring: {quote.quote!r}")
    expected_review = human_review_required(record)
    if record.human_review_required != expected_review:
        issues.append(
            "human_review_required does not match the defined risk or ambiguity conditions"
        )
    if (
        record.source_environment == Environment.UNKNOWN.value
        and "source_environment" not in record.missing_information
        and record.workstream != Workstream.UNCLEAR.value
    ):
        # Unknown is allowed when the request does not state the value. Missing
        # information should usually record that absence, but the hard semantic
        # rule is quote integrity and the review condition.
        pass
    return issues


def quotes_are_valid(record: MigrationIntake, request_text: str) -> bool:
    """True when every evidence quote is an exact substring of the request."""
    return all(quote.quote in request_text for quote in record.evidence_quotes)
