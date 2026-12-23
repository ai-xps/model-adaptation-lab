"""Parse model text into a validated intake record. Fences and prose are failures."""

from __future__ import annotations

import json
from dataclasses import dataclass

from pydantic import ValidationError

from model_adaptation_lab.schema import MigrationIntake, validate_schema
from model_adaptation_lab.semantics import validate_semantics


@dataclass(frozen=True)
class ParseResult:
    """Outcome of parsing one model response."""

    raw: str
    parsed_json: dict | None
    record: MigrationIntake | None
    json_ok: bool
    schema_ok: bool
    semantic_ok: bool
    errors: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return self.json_ok and self.schema_ok and self.semantic_ok


def parse_prediction(raw: str, request_text: str) -> ParseResult:
    """Parse a model response. Markdown fences and surrounding prose are not repaired."""
    text = raw.strip()
    errors: list[str] = []
    if not text:
        return ParseResult(raw, None, None, False, False, False, ("empty response",))
    if text.startswith("```") or "```" in text:
        return ParseResult(
            raw, None, None, False, False, False, ("markdown fence is not allowed",)
        )
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        return ParseResult(raw, None, None, False, False, False, (f"invalid JSON: {exc}",))
    if not isinstance(payload, dict):
        return ParseResult(raw, None, None, True, False, False, ("JSON root must be an object",))
    try:
        record = validate_schema(payload)
    except ValidationError as exc:
        return ParseResult(raw, payload, None, True, False, False, (str(exc),))
    semantic_issues = validate_semantics(record, request_text)
    if semantic_issues:
        errors.extend(semantic_issues)
        return ParseResult(raw, payload, record, True, True, False, tuple(errors))
    return ParseResult(raw, payload, record, True, True, True, ())
