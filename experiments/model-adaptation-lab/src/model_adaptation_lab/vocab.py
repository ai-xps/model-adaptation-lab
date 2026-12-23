"""Bounded label vocabularies shared by schema, generator, prompts, metrics and tests."""

from __future__ import annotations

from enum import StrEnum


class Workstream(StrEnum):
    APPLICATION = "application"
    DATABASE = "database"
    INFRASTRUCTURE = "infrastructure"
    INTEGRATION = "integration"
    IDENTITY_ACCESS = "identity_access"
    DATA_PLATFORM = "data_platform"
    SECURITY_COMPLIANCE = "security_compliance"
    UNCLEAR = "unclear"


class MigrationStrategy(StrEnum):
    REHOST = "rehost"
    REPLATFORM = "replatform"
    REFACTOR = "refactor"
    REPLACE = "replace"
    RETAIN = "retain"
    RETIRE = "retire"
    UNKNOWN = "unknown"


class Environment(StrEnum):
    ON_PREM = "on_prem"
    VMWARE = "vmware"
    MAINFRAME_ZOS = "mainframe_zos"
    WINDOWS_SERVER = "windows_server"
    LINUX = "linux"
    ORACLE = "oracle"
    SQL_SERVER = "sql_server"
    POSTGRESQL = "postgresql"
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"
    UNKNOWN = "unknown"


class RiskFlag(StrEnum):
    LEGACY_RUNTIME = "legacy_runtime"
    UNSUPPORTED_OS = "unsupported_os"
    DATA_RESIDENCY = "data_residency"
    DOWNTIME_WINDOW = "downtime_window"
    INTEGRATION_DEPENDENCY = "integration_dependency"
    IDENTITY_CUTOVER = "identity_cutover"
    MISSING_ROLLBACK = "missing_rollback"
    LICENSE_CONSTRAINT = "license_constraint"
    SECURITY_BOUNDARY = "security_boundary"


class MissingInformation(StrEnum):
    SOURCE_ENVIRONMENT = "source_environment"
    TARGET_ENVIRONMENT = "target_environment"
    MIGRATION_STRATEGY = "migration_strategy"
    DOWNTIME_WINDOW = "downtime_window"
    DATA_CLASSIFICATION = "data_classification"
    ROLLBACK_PLAN = "rollback_plan"
    INTEGRATION_INVENTORY = "integration_inventory"
    OWNER_CONTACT = "owner_contact"


class EvidenceField(StrEnum):
    WORKSTREAM = "workstream"
    MIGRATION_STRATEGY = "migration_strategy"
    SOURCE_ENVIRONMENT = "source_environment"
    TARGET_ENVIRONMENT = "target_environment"
    RISK_FLAGS = "risk_flags"
    MISSING_INFORMATION = "missing_information"
    HUMAN_REVIEW_REQUIRED = "human_review_required"


WORKSTREAMS = tuple(item.value for item in Workstream)
STRATEGIES = tuple(item.value for item in MigrationStrategy)
ENVIRONMENTS = tuple(item.value for item in Environment)
RISK_FLAGS = tuple(item.value for item in RiskFlag)
MISSING_INFORMATION = tuple(item.value for item in MissingInformation)
EVIDENCE_FIELDS = tuple(item.value for item in EvidenceField)

REVIEW_RISK_FLAGS = frozenset(
    {
        RiskFlag.DATA_RESIDENCY.value,
        RiskFlag.IDENTITY_CUTOVER.value,
        RiskFlag.SECURITY_BOUNDARY.value,
        RiskFlag.MISSING_ROLLBACK.value,
        RiskFlag.LEGACY_RUNTIME.value,
    }
)
REVIEW_MISSING_FIELDS = frozenset(
    {
        MissingInformation.SOURCE_ENVIRONMENT.value,
        MissingInformation.TARGET_ENVIRONMENT.value,
        MissingInformation.MIGRATION_STRATEGY.value,
        MissingInformation.ROLLBACK_PLAN.value,
    }
)

ENVIRONMENT_PHRASES: dict[str, tuple[str, ...]] = {
    Environment.ON_PREM.value: ("on-premises data centre", "on-prem estate"),
    Environment.VMWARE.value: ("VMware cluster", "vSphere estate"),
    Environment.MAINFRAME_ZOS.value: ("z/OS mainframe", "IBM Z partition"),
    Environment.WINDOWS_SERVER.value: ("Windows Server estate", "Windows Server hosts"),
    Environment.LINUX.value: ("Linux estate", "RHEL hosts"),
    Environment.ORACLE.value: ("Oracle database", "Oracle RAC"),
    Environment.SQL_SERVER.value: ("SQL Server instance", "Microsoft SQL Server"),
    Environment.POSTGRESQL.value: ("PostgreSQL cluster", "Postgres database"),
    Environment.AWS.value: ("AWS", "Amazon Web Services"),
    Environment.AZURE.value: ("Azure", "Microsoft Azure"),
    Environment.GCP.value: ("Google Cloud", "GCP"),
}

STRATEGY_PHRASES: dict[str, tuple[str, ...]] = {
    MigrationStrategy.REHOST.value: ("rehost", "lift and shift"),
    MigrationStrategy.REPLATFORM.value: ("replatform", "move onto a managed platform"),
    MigrationStrategy.REFACTOR.value: ("refactor", "redesign the application"),
    MigrationStrategy.REPLACE.value: ("replace", "retire in favour of a SaaS product"),
    MigrationStrategy.RETAIN.value: ("retain", "keep the current platform"),
    MigrationStrategy.RETIRE.value: ("retire", "decommission without replacement"),
}
