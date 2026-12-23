"""Frozen evaluation and training prompt. Hash this text into the eval lockfile."""

from __future__ import annotations

import hashlib

SYSTEM_PROMPT = (
    "You extract a structured migration-intake record from an unstructured "
    "enterprise request.\n"
    "\n"
    "Return JSON only.\n"
    "Do not add Markdown fences or prose.\n"
    "Use unknown when information is not explicit.\n"
    "Never invent source or target environments.\n"
    "Do not infer a migration strategy without evidence.\n"
    "Include evidence quotes only when the quote is an exact substring of the input.\n"
    "Identify missing information explicitly.\n"
    "Require human review for the defined risk or ambiguity conditions.\n"
    "Never provide a fabricated confidence score.\n"
    "\n"
    "The JSON object must contain exactly these fields:\n"
    "workstream, migration_strategy, source_environment, target_environment,\n"
    "risk_flags, missing_information, human_review_required, evidence_quotes.\n"
    "\n"
    "Allowed workstream values: application, database, infrastructure, integration,\n"
    "identity_access, data_platform, security_compliance, unclear.\n"
    "Allowed migration_strategy values: rehost, replatform, refactor, replace, "
    "retain, retire, unknown.\n"
    "Allowed environment values: on_prem, vmware, mainframe_zos, windows_server, linux,\n"
    "oracle, sql_server, postgresql, aws, azure, gcp, unknown.\n"
    "Allowed risk_flags: legacy_runtime, unsupported_os, data_residency, downtime_window,\n"
    "integration_dependency, identity_cutover, missing_rollback, license_constraint, "
    "security_boundary.\n"
    "Allowed missing_information: source_environment, target_environment, "
    "migration_strategy,\n"
    "downtime_window, data_classification, rollback_plan, integration_inventory, "
    "owner_contact.\n"
    "\n"
    "Set human_review_required to true only when at least one of these holds:\n"
    "- workstream is unclear\n"
    "- migration_strategy is unknown\n"
    "- source_environment or target_environment is unknown\n"
    "- risk_flags contains data_residency, identity_cutover, security_boundary, "
    "missing_rollback, or legacy_runtime\n"
    "- missing_information contains source_environment, target_environment, "
    "migration_strategy, or rollback_plan\n"
    "\n"
    "evidence_quotes is a list of objects with field and quote.\n"
)


def user_prompt(request_text: str) -> str:
    """Wrap the raw request for the model. Baseline and adapted evals share this text."""
    return (
        "Extract the migration intake record from the following request.\n\n"
        f"{request_text}"
    )


def prompt_sha256() -> str:
    """Stable hash of the frozen system prompt."""
    return hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest()
