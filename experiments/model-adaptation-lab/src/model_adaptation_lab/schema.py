"""Strict Pydantic output contract for migration intake extraction."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator

from model_adaptation_lab.vocab import (
    ENVIRONMENTS,
    EVIDENCE_FIELDS,
    MISSING_INFORMATION,
    RISK_FLAGS,
    STRATEGIES,
    WORKSTREAMS,
)


class EvidenceQuote(BaseModel):
    """One evidence quote that must later be checked against the source request."""

    model_config = ConfigDict(extra="forbid")

    field: str
    quote: str

    @field_validator("field")
    @classmethod
    def field_must_be_known(cls, value: str) -> str:
        if value not in EVIDENCE_FIELDS:
            raise ValueError(f"unknown evidence field: {value}")
        return value

    @field_validator("quote")
    @classmethod
    def quote_must_be_non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("evidence quote must be non-empty")
        return value


class MigrationIntake(BaseModel):
    """Strict JSON object returned by the intake assistant."""

    model_config = ConfigDict(extra="forbid")

    workstream: str
    migration_strategy: str
    source_environment: str
    target_environment: str
    risk_flags: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    human_review_required: bool
    evidence_quotes: list[EvidenceQuote] = Field(default_factory=list)

    @field_validator("workstream")
    @classmethod
    def workstream_known(cls, value: str) -> str:
        if value not in WORKSTREAMS:
            raise ValueError(f"invalid workstream: {value}")
        return value

    @field_validator("migration_strategy")
    @classmethod
    def strategy_known(cls, value: str) -> str:
        if value not in STRATEGIES:
            raise ValueError(f"invalid migration_strategy: {value}")
        return value

    @field_validator("source_environment", "target_environment")
    @classmethod
    def environment_known(cls, value: str) -> str:
        if value not in ENVIRONMENTS:
            raise ValueError(f"invalid environment: {value}")
        return value

    @field_validator("risk_flags")
    @classmethod
    def risks_known(cls, value: list[str]) -> list[str]:
        unknown = [item for item in value if item not in RISK_FLAGS]
        if unknown:
            raise ValueError(f"invalid risk_flags: {unknown}")
        if len(value) != len(set(value)):
            raise ValueError("risk_flags must be unique")
        return value

    @field_validator("missing_information")
    @classmethod
    def missing_known(cls, value: list[str]) -> list[str]:
        unknown = [item for item in value if item not in MISSING_INFORMATION]
        if unknown:
            raise ValueError(f"invalid missing_information: {unknown}")
        if len(value) != len(set(value)):
            raise ValueError("missing_information must be unique")
        return value


def validate_schema(payload: object) -> MigrationIntake:
    """Validate a parsed JSON object against the strict output schema."""
    return MigrationIntake.model_validate(payload)
