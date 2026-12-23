"""Deterministic synthetic enterprise migration scenario generator. No remote LLM."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

from model_adaptation_lab import GENERATOR_VERSION, SCHEMA_VERSION
from model_adaptation_lab.config import (
    DATA_GENERATED,
    DATA_PROCESSED,
    SEED,
    TEST_N,
    TRAIN_N,
    VALID_N,
)
from model_adaptation_lab.prompts import SYSTEM_PROMPT, user_prompt
from model_adaptation_lab.schema import EvidenceQuote, MigrationIntake
from model_adaptation_lab.semantics import human_review_required
from model_adaptation_lab.vocab import ENVIRONMENT_PHRASES, STRATEGY_PHRASES


@dataclass(frozen=True)
class FamilySpec:
    """One scenario family with a stable identifier and compositional axes."""

    family_id: str
    workstream: str
    openings: tuple[str, ...]
    closings: tuple[str, ...]
    default_strategy: str
    default_source: str
    default_target: str
    default_risks: tuple[str, ...]
    default_missing: tuple[str, ...]


FAMILIES: tuple[FamilySpec, ...] = (
    FamilySpec(
        "app-rehost-vmware-aws",
        "application",
        (
            "The payroll application currently sits on a {source}.",
            "Payroll services are hosted on a {source} today.",
            "We need to move the payroll application off the {source}.",
        ),
        (
            "Please {strategy} it to {target}.",
            "The requested path is to {strategy} onto {target}.",
            "Target landing zone: {target}. Approach: {strategy}.",
        ),
        "rehost",
        "vmware",
        "aws",
        (),
        (),
    ),
    FamilySpec(
        "app-replatform-windows-azure",
        "application",
        (
            "The claims portal runs on {source}.",
            "Claims portal workloads are bound to {source}.",
            "Operations asked us to lift the claims portal from {source}.",
        ),
        (
            "Please {strategy} the portal onto {target}.",
            "Preferred treatment is to {strategy} toward {target}.",
            "We want to {strategy} and land on {target}.",
        ),
        "replatform",
        "windows_server",
        "azure",
        ("downtime_window",),
        ("downtime_window",),
    ),
    FamilySpec(
        "app-refactor-linux-gcp",
        "application",
        (
            "The pricing engine is a custom service on {source}.",
            "Pricing calculations currently run on {source}.",
            "Engineering owns a pricing engine hosted on {source}.",
        ),
        (
            "The team wants to {strategy} it for {target}.",
            "Please {strategy} the service and deploy to {target}.",
            "Requested change: {strategy}, destination {target}.",
        ),
        "refactor",
        "linux",
        "gcp",
        ("integration_dependency",),
        ("integration_inventory",),
    ),
    FamilySpec(
        "app-retain-onprem",
        "application",
        (
            "The document archive application remains on {source}.",
            "Document archive hosts are still in the {source}.",
            "Archive application owners asked whether to leave it on {source}.",
        ),
        (
            "Recommendation under review: {strategy} on {target}.",
            "Please {strategy} the application on {target} for now.",
            "No move is requested; {strategy} and keep {target}.",
        ),
        "retain",
        "on_prem",
        "on_prem",
        (),
        ("owner_contact",),
    ),
    FamilySpec(
        "db-oracle-to-postgres",
        "database",
        (
            "Finance ledgers are stored in an {source}.",
            "The ledger database is an {source}.",
            "We were asked to assess the {source} that holds finance ledgers.",
        ),
        (
            "Please {strategy} the data to {target}.",
            "Target store: {target}. Method: {strategy}.",
            "The programme wants to {strategy} onto {target}.",
        ),
        "replatform",
        "oracle",
        "postgresql",
        ("license_constraint",),
        (),
    ),
    FamilySpec(
        "db-sqlserver-rehost-aws",
        "database",
        (
            "The warehouse staging database is a {source}.",
            "Staging tables live on a {source}.",
            "Warehouse staging currently uses {source}.",
        ),
        (
            "Please {strategy} it to {target}.",
            "Requested action: {strategy} toward {target}.",
            "Move method {strategy}; destination {target}.",
        ),
        "rehost",
        "sql_server",
        "aws",
        ("downtime_window",),
        (),
    ),
    FamilySpec(
        "db-mainframe-retain",
        "database",
        (
            "Policy administration data still lives on a {source}.",
            "The policy database remains on the {source}.",
            "Mainframe data services for policy admin use a {source}.",
        ),
        (
            "Please {strategy} the database on {target}.",
            "Current decision: {strategy} and keep {target}.",
            "No exit is approved; {strategy} on {target}.",
        ),
        "retain",
        "mainframe_zos",
        "mainframe_zos",
        ("legacy_runtime",),
        (),
    ),
    FamilySpec(
        "db-missing-target",
        "database",
        (
            "The customer master database is a {source}.",
            "Customer master records sit in a {source}.",
            "We need a plan for the {source} holding customer master data.",
        ),
        (
            "The destination platform has not been named.",
            "No target environment is stated in the request.",
            "Please propose next steps; the landing zone is omitted.",
        ),
        "unknown",
        "sql_server",
        "unknown",
        (),
        ("target_environment", "migration_strategy"),
    ),
    FamilySpec(
        "infra-vmware-exit",
        "infrastructure",
        (
            "Shared compute still depends on a {source}.",
            "The virtualisation layer is a {source}.",
            "Infrastructure asked for an exit from the {source}.",
        ),
        (
            "Please {strategy} the estate to {target}.",
            "Target: {target}. Strategy: {strategy}.",
            "We intend to {strategy} and rebuild on {target}.",
        ),
        "replatform",
        "vmware",
        "aws",
        ("integration_dependency",),
        (),
    ),
    FamilySpec(
        "infra-windows-eol",
        "infrastructure",
        (
            "Several jump hosts still run on {source}.",
            "The jump-host estate is {source}.",
            "Unsupported hosts remain on {source}.",
        ),
        (
            "Please {strategy} those hosts onto {target}.",
            "Requested treatment: {strategy} to {target}.",
            "Landing zone {target}; approach {strategy}.",
        ),
        "rehost",
        "windows_server",
        "azure",
        ("unsupported_os", "legacy_runtime"),
        (),
    ),
    FamilySpec(
        "infra-linux-lift",
        "infrastructure",
        (
            "Batch workers currently run on {source}.",
            "The batch worker fleet is a {source}.",
            "Nightly batch hosts sit on {source}.",
        ),
        (
            "Please {strategy} the fleet to {target}.",
            "We want to {strategy} onto {target}.",
            "Destination {target} with a {strategy} approach.",
        ),
        "rehost",
        "linux",
        "gcp",
        (),
        (),
    ),
    FamilySpec(
        "infra-downtime-window",
        "infrastructure",
        (
            "Core network services are hosted on {source}.",
            "Network service hosts currently use {source}.",
            "The network operations team raised a change for {source}.",
        ),
        (
            "Please {strategy} to {target}. A downtime window is required but not scheduled.",
            "Target {target}; method {strategy}. Cutover window is unspecified.",
            "Move via {strategy} onto {target}. No downtime window is given.",
        ),
        "rehost",
        "on_prem",
        "aws",
        ("downtime_window",),
        ("downtime_window",),
    ),
    FamilySpec(
        "integ-esb-replace",
        "integration",
        (
            "Order routing still flows through an integration bus on {source}.",
            "The enterprise service bus runs on {source}.",
            "Integration traffic is concentrated on a bus hosted on {source}.",
        ),
        (
            "Please {strategy} the bus with a service on {target}.",
            "Requested treatment: {strategy}; destination {target}.",
            "We want to {strategy} and land integration on {target}.",
        ),
        "replace",
        "on_prem",
        "azure",
        ("integration_dependency",),
        (),
    ),
    FamilySpec(
        "integ-api-replatform",
        "integration",
        (
            "Partner APIs are exposed from gateways on {source}.",
            "API gateways currently run on {source}.",
            "Partner integration endpoints are hosted on {source}.",
        ),
        (
            "Please {strategy} the gateways to {target}.",
            "Target {target}; approach {strategy}.",
            "The ask is to {strategy} onto {target}.",
        ),
        "replatform",
        "linux",
        "aws",
        ("integration_dependency",),
        (),
    ),
    FamilySpec(
        "integ-dependency-chain",
        "integration",
        (
            "Fulfilment integration depends on three upstream systems on {source}.",
            "The fulfilment chain is coupled to services on {source}.",
            "Integration owners listed upstream dependencies hosted on {source}.",
        ),
        (
            "Please {strategy} the chain toward {target}.",
            "Destination {target}; method {strategy}.",
            "We need to {strategy} without breaking the chain, landing on {target}.",
        ),
        "refactor",
        "vmware",
        "gcp",
        ("integration_dependency",),
        ("integration_inventory",),
    ),
    FamilySpec(
        "integ-missing-inventory",
        "integration",
        (
            "A file-transfer integration currently runs on {source}.",
            "Managed file transfer is hosted on {source}.",
            "The file-transfer service sits on {source}.",
        ),
        (
            "Please {strategy} it to {target}. The interface inventory is not attached.",
            "Target {target}; method {strategy}. No integration inventory was provided.",
            "Move by {strategy} onto {target}. Interface list is missing.",
        ),
        "rehost",
        "windows_server",
        "azure",
        (),
        ("integration_inventory",),
    ),
    FamilySpec(
        "iam-ad-to-entra",
        "identity_access",
        (
            "Workforce identity currently depends on directory services on {source}.",
            "Staff authentication is hosted on {source}.",
            "The identity directory still runs on {source}.",
        ),
        (
            "Please {strategy} identity to {target}.",
            "Target identity plane: {target}. Method: {strategy}.",
            "We want to {strategy} directory services onto {target}.",
        ),
        "replatform",
        "windows_server",
        "azure",
        ("identity_cutover",),
        (),
    ),
    FamilySpec(
        "iam-privileged-cutover",
        "identity_access",
        (
            "Privileged access tooling is installed on {source}.",
            "Admin access brokers run on {source}.",
            "The privileged-access service is hosted on {source}.",
        ),
        (
            "Please {strategy} the tooling to {target}.",
            "Destination {target}; approach {strategy}.",
            "Requested path: {strategy} onto {target}.",
        ),
        "rehost",
        "linux",
        "aws",
        ("identity_cutover", "security_boundary"),
        (),
    ),
    FamilySpec(
        "iam-missing-owner",
        "identity_access",
        (
            "A legacy identity sync job runs on {source}.",
            "Identity synchronisation currently uses {source}.",
            "The identity sync host is part of {source}.",
        ),
        (
            "Please {strategy} it to {target}. No owner contact is listed.",
            "Target {target}; method {strategy}. Owner contact is absent.",
            "Move via {strategy} onto {target}. Nobody is named as owner.",
        ),
        "rehost",
        "on_prem",
        "azure",
        (),
        ("owner_contact",),
    ),
    FamilySpec(
        "iam-hybrid-unknown",
        "identity_access",
        (
            "Hybrid identity components are mentioned without a hosting platform.",
            "The request talks about hybrid identity but not the current hosts.",
            "Identity modernisation is requested with no source estate named.",
        ),
        (
            "The target identity platform is also omitted.",
            "Neither source nor target environment is explicit.",
            "Please advise; hosting details were not included.",
        ),
        "unknown",
        "unknown",
        "unknown",
        (),
        ("source_environment", "target_environment", "migration_strategy"),
    ),
    FamilySpec(
        "data-warehouse-replatform",
        "data_platform",
        (
            "The analytics warehouse currently runs on {source}.",
            "Warehouse compute is hosted on {source}.",
            "Reporting warehouse workloads sit on {source}.",
        ),
        (
            "Please {strategy} the warehouse to {target}.",
            "Target {target}; method {strategy}.",
            "We want to {strategy} analytics onto {target}.",
        ),
        "replatform",
        "sql_server",
        "gcp",
        (),
        (),
    ),
    FamilySpec(
        "data-residency-eu",
        "data_platform",
        (
            "Customer analytics extracts are stored on {source}.",
            "Analytics extracts currently live on {source}.",
            "The data platform team flagged extracts hosted on {source}.",
        ),
        (
            "Please {strategy} them to {target}. Data must remain in the EU.",
            "Target {target}; method {strategy}. EU data residency applies.",
            "Move by {strategy} onto {target}. Residency constraint: EU only.",
        ),
        "replatform",
        "on_prem",
        "aws",
        ("data_residency",),
        (),
    ),
    FamilySpec(
        "data-platform-retain",
        "data_platform",
        (
            "The lakehouse control plane still runs on {source}.",
            "Lakehouse services are hosted on {source}.",
            "Data platform owners asked to keep the lakehouse on {source}.",
        ),
        (
            "Please {strategy} the platform on {target}.",
            "Decision: {strategy} and keep {target}.",
            "No relocation; {strategy} on {target}.",
        ),
        "retain",
        "linux",
        "linux",
        (),
        ("data_classification",),
    ),
    FamilySpec(
        "data-missing-classification",
        "data_platform",
        (
            "A reporting mart is hosted on {source}.",
            "The reporting mart currently uses {source}.",
            "Reporting mart owners requested a move from {source}.",
        ),
        (
            "Please {strategy} it to {target}. Data classification is not stated.",
            "Target {target}; method {strategy}. Classification is omitted.",
            "Move via {strategy} onto {target}. No data classification is given.",
        ),
        "rehost",
        "postgresql",
        "azure",
        (),
        ("data_classification",),
    ),
    FamilySpec(
        "sec-boundary-review",
        "security_compliance",
        (
            "The inspection proxy currently runs on {source}.",
            "Security inspection proxies are hosted on {source}.",
            "The security boundary includes proxies on {source}.",
        ),
        (
            "Please {strategy} the proxies to {target}.",
            "Target {target}; method {strategy}.",
            "We need to {strategy} inspection onto {target}.",
        ),
        "replatform",
        "vmware",
        "aws",
        ("security_boundary",),
        (),
    ),
    FamilySpec(
        "sec-compliance-gap",
        "security_compliance",
        (
            "Audit log collectors still run on {source}.",
            "Compliance log collectors are hosted on {source}.",
            "The compliance logging tier sits on {source}.",
        ),
        (
            "Please {strategy} collectors to {target}. Rollback steps are not documented.",
            "Target {target}; method {strategy}. No rollback plan is included.",
            "Move by {strategy} onto {target}. Rollback plan is missing.",
        ),
        "rehost",
        "linux",
        "azure",
        ("missing_rollback", "security_boundary"),
        ("rollback_plan",),
    ),
    FamilySpec(
        "unclear-incomplete-request",
        "unclear",
        (
            "Someone asked us to look at a migration, but the system is not named.",
            "A migration request arrived with almost no technical detail.",
            "The ticket says 'please migrate' and stops there.",
        ),
        (
            "No source, target, or strategy is stated.",
            "Hosting and approach are both missing.",
            "Please advise; the request is incomplete.",
        ),
        "unknown",
        "unknown",
        "unknown",
        (),
        (
            "source_environment",
            "target_environment",
            "migration_strategy",
            "owner_contact",
        ),
    ),
    FamilySpec(
        "unclear-conflicting-targets",
        "unclear",
        (
            "The note mentions both a database and a virtualisation estate "
            "without a primary system.",
            "Two unrelated platforms are named and the workstream is ambiguous.",
            "The request mixes application and infrastructure language without a clear owner.",
        ),
        (
            "Possible targets include AWS and Azure, so the destination is unresolved.",
            "AWS and Azure are both mentioned; no single target is chosen.",
            "Target environment cannot be determined from the conflicting notes.",
        ),
        "unknown",
        "unknown",
        "unknown",
        (),
        ("source_environment", "target_environment", "migration_strategy"),
    ),
)

FAMILY_IDS = tuple(family.family_id for family in FAMILIES)
VARIANTS_PER_FAMILY = 24
RETAIN_FAMILIES = (
    "app-retain-onprem",
    "db-mainframe-retain",
    "data-platform-retain",
)
RETIRE_FROM_VARIANT = 20
RETIRE_CLOSINGS = (
    "Please {strategy} the service; the estate stays {target}.",
    "Requested treatment: {strategy} and leave hosts on {target}.",
    "The decision is to {strategy}; no replacement lands on {target}.",
)


def _phrase(mapping: dict[str, tuple[str, ...]], key: str, index: int) -> str:
    options = mapping[key]
    return options[index % len(options)]


def _risk_sentence(flag: str) -> str:
    sentences = {
        "legacy_runtime": "The runtime is a legacy release.",
        "unsupported_os": "The operating system is unsupported.",
        "data_residency": "Data residency rules apply.",
        "downtime_window": "A downtime window must be agreed.",
        "integration_dependency": "Upstream integration dependencies exist.",
        "identity_cutover": "Identity cutover is in scope.",
        "missing_rollback": "No rollback plan is documented.",
        "license_constraint": "Licence constraints affect the move.",
        "security_boundary": "The change crosses a security boundary.",
    }
    return sentences[flag]


def _missing_sentence(item: str) -> str:
    sentences = {
        "source_environment": "The source environment is not stated.",
        "target_environment": "The target environment is not stated.",
        "migration_strategy": "The migration strategy is not stated.",
        "downtime_window": "The downtime window is not stated.",
        "data_classification": "Data classification is not stated.",
        "rollback_plan": "The rollback plan is not stated.",
        "integration_inventory": "The integration inventory is not stated.",
        "owner_contact": "The owner contact is not stated.",
    }
    return sentences[item]


def variant_strategy(family: FamilySpec, variant: int) -> str:
    """Keep family identity, and emit retire labels on later retain-family variants."""
    if family.family_id in RETAIN_FAMILIES and variant >= RETIRE_FROM_VARIANT:
        return "retire"
    return family.default_strategy


def _build_request(
    family: FamilySpec, variant: int, rng: random.Random
) -> tuple[str, dict[str, str]]:
    opening = family.openings[variant % len(family.openings)]
    strategy = variant_strategy(family, variant)
    if strategy == "retire":
        closing = RETIRE_CLOSINGS[variant % len(RETIRE_CLOSINGS)]
    else:
        closing = family.closings[variant % len(family.closings)]
    quotes: dict[str, str] = {}

    source = family.default_source
    target = family.default_target

    if source != "unknown":
        source_phrase = _phrase(ENVIRONMENT_PHRASES, source, variant)
        quotes["source_environment"] = source_phrase
    else:
        source_phrase = "an unspecified estate"
    if target != "unknown":
        target_phrase = _phrase(ENVIRONMENT_PHRASES, target, variant + 1)
        quotes["target_environment"] = target_phrase
    else:
        target_phrase = "an unspecified destination"
    if strategy != "unknown":
        strategy_phrase = _phrase(STRATEGY_PHRASES, strategy, variant)
        quotes["migration_strategy"] = strategy_phrase
    else:
        strategy_phrase = "an unspecified approach"

    opening_text = opening.format(source=source_phrase)
    closing_text = closing.format(
        strategy=strategy_phrase,
        target=target_phrase,
    )
    quotes["workstream"] = opening_text

    extras: list[str] = []
    for flag in family.default_risks:
        sentence = _risk_sentence(flag)
        extras.append(sentence)
        quotes.setdefault("risk_flags", sentence)
    for item in family.default_missing:
        sentence = _missing_sentence(item)
        extras.append(sentence)
        quotes.setdefault("missing_information", sentence)

    ticket = f"Ticket {family.family_id}-{variant:02d} is synthetic."
    body = " ".join([opening_text, closing_text, *extras, ticket])
    # Tiny unused rng call keeps the API ready for future jitter without changing labels.
    rng.random()
    return body, quotes


def _gold(family: FamilySpec, quotes: dict[str, str], strategy: str) -> MigrationIntake:
    evidence = [
        EvidenceQuote(field=field, quote=quote)
        for field, quote in quotes.items()
        if quote
    ]
    record = MigrationIntake(
        workstream=family.workstream,
        migration_strategy=strategy,
        source_environment=family.default_source,
        target_environment=family.default_target,
        risk_flags=list(family.default_risks),
        missing_information=list(family.default_missing),
        human_review_required=False,
        evidence_quotes=evidence,
    )
    return record.model_copy(update={"human_review_required": human_review_required(record)})


def generate_family_examples(seed: int = SEED) -> list[dict]:
    """Create VARIANTS_PER_FAMILY unique examples for every family."""
    rng = random.Random(seed)
    rows: list[dict] = []
    seen: set[str] = set()
    for family in FAMILIES:
        for variant in range(VARIANTS_PER_FAMILY):
            request, quotes = _build_request(family, variant, rng)
            normalised = " ".join(request.lower().split())
            if normalised in seen:
                raise RuntimeError(f"duplicate request generated for {family.family_id}")
            seen.add(normalised)
            gold = _gold(family, quotes, variant_strategy(family, variant))
            rows.append(
                {
                    "id": f"{family.family_id}-{variant:02d}",
                    "scenario_family_id": family.family_id,
                    "generator_version": GENERATOR_VERSION,
                    "schema_version": SCHEMA_VERSION,
                    "request": request,
                    "gold": gold.model_dump(),
                }
            )
    return rows


def assign_families(seed: int = SEED) -> dict[str, list[str]]:
    """Assign whole families: 20 train, 4 valid, 4 test, with hold-out coverage."""
    rng = random.Random(seed)
    by_workstream: dict[str, list[str]] = {}
    for family in FAMILIES:
        by_workstream.setdefault(family.workstream, []).append(family.family_id)
    for family_ids in by_workstream.values():
        rng.shuffle(family_ids)

    # Force retain/retire families into different splits, then fill fixed quotas.
    assignment = {
        "train": ["db-mainframe-retain"],
        "valid": ["app-retain-onprem"],
        "test": ["data-platform-retain"],
    }
    quotas = {
        "application": {"train": 3, "valid": 0, "test": 0},
        "database": {"train": 2, "valid": 1, "test": 0},
        "infrastructure": {"train": 3, "valid": 1, "test": 0},
        "integration": {"train": 3, "valid": 0, "test": 1},
        "identity_access": {"train": 3, "valid": 0, "test": 1},
        "data_platform": {"train": 3, "valid": 0, "test": 0},
        "security_compliance": {"train": 1, "valid": 1, "test": 0},
        "unclear": {"train": 1, "valid": 0, "test": 1},
    }
    for workstream, quota in quotas.items():
        remaining = [
            family_id
            for family_id in by_workstream[workstream]
            if family_id not in RETAIN_FAMILIES
        ]
        cursor = 0
        for split in ("train", "valid", "test"):
            take = quota[split]
            assignment[split].extend(remaining[cursor : cursor + take])
            cursor += take
        if cursor != len(remaining):
            raise RuntimeError(f"quota mismatch for {workstream}")
    expected = {"train": 20, "valid": 4, "test": 4}
    assigned = assignment["train"] + assignment["valid"] + assignment["test"]
    if sorted(assigned) != sorted(FAMILY_IDS):
        raise RuntimeError("family assignment is not a partition of the 28 families")
    for split, count in expected.items():
        if len(assignment[split]) != count:
            raise RuntimeError(f"{split} family count {len(assignment[split])} is invalid")
        assignment[split] = sorted(assignment[split])
    return assignment


def _take_round_robin(
    family_ids: list[str],
    by_family: dict[str, list[dict]],
    needed: int,
    rng: random.Random,
) -> list[dict]:
    buckets: list[list[dict]] = []
    for family_id in family_ids:
        members = list(by_family[family_id])
        rng.shuffle(members)
        buckets.append(members)
    chosen: list[dict] = []
    index = 0
    while len(chosen) < needed:
        progressed = False
        for bucket in buckets:
            if index < len(bucket):
                chosen.append(bucket[index])
                progressed = True
                if len(chosen) == needed:
                    break
        if not progressed:
            break
        index += 1
    if len(chosen) < needed:
        raise RuntimeError(f"pool has {len(chosen)} rows; need {needed}")
    return chosen


def split_examples(rows: list[dict], seed: int = SEED) -> dict[str, list[dict]]:
    """Fill 420/90/90 from family-assigned pools without leaking families."""
    assignment = assign_families(seed)
    by_family: dict[str, list[dict]] = {family_id: [] for family_id in FAMILY_IDS}
    for row in rows:
        by_family[row["scenario_family_id"]].append(row)

    needed = {"train": TRAIN_N, "valid": VALID_N, "test": TEST_N}
    splits: dict[str, list[dict]] = {"train": [], "valid": [], "test": []}
    rng = random.Random(seed + 1)
    for split, family_ids in assignment.items():
        splits[split] = _take_round_robin(family_ids, by_family, needed[split], rng)
    return splits


def to_chat_row(row: dict) -> dict:
    """MLX-LM chat format. Assistant content is JSON only."""
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt(row["request"])},
            {"role": "assistant", "content": json.dumps(row["gold"], ensure_ascii=False)},
        ]
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def generate_dataset(seed: int = SEED) -> dict[str, list[dict]]:
    """Generate, split, and write the synthetic corpus."""
    rows = generate_family_examples(seed)
    splits = split_examples(rows, seed)
    write_jsonl(DATA_GENERATED / "scenarios.jsonl", rows)
    for name, split_rows in splits.items():
        write_jsonl(DATA_PROCESSED / f"{name}.jsonl", [to_chat_row(row) for row in split_rows])
        write_jsonl(DATA_PROCESSED / f"{name}.gold.jsonl", split_rows)
    assignment = assign_families(seed)
    (DATA_PROCESSED / "family_assignment.json").write_text(
        json.dumps(assignment, indent=2) + "\n", encoding="utf-8"
    )
    return splits
