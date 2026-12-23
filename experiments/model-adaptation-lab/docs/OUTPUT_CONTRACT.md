# Output contract

The intake assistant returns one JSON object and nothing else.

## Fields

| Field | Type | Allowed values |
| --- | --- | --- |
| `workstream` | string | `application`, `database`, `infrastructure`, `integration`, `identity_access`, `data_platform`, `security_compliance`, `unclear` |
| `migration_strategy` | string | `rehost`, `replatform`, `refactor`, `replace`, `retain`, `retire`, `unknown` |
| `source_environment` | string | `on_prem`, `vmware`, `mainframe_zos`, `windows_server`, `linux`, `oracle`, `sql_server`, `postgresql`, `aws`, `azure`, `gcp`, `unknown` |
| `target_environment` | string | same as source |
| `risk_flags` | list of strings | `legacy_runtime`, `unsupported_os`, `data_residency`, `downtime_window`, `integration_dependency`, `identity_cutover`, `missing_rollback`, `license_constraint`, `security_boundary` |
| `missing_information` | list of strings | `source_environment`, `target_environment`, `migration_strategy`, `downtime_window`, `data_classification`, `rollback_plan`, `integration_inventory`, `owner_contact` |
| `human_review_required` | boolean | `true` or `false` |
| `evidence_quotes` | list of objects | `{ "field": ..., "quote": ... }` |

Pydantic validation uses `extra="forbid"`. Extra JSON properties fail.

## Prompt rules

- Return JSON only.
- Do not add Markdown fences or prose.
- Use `unknown` when information is not explicit.
- Never invent source or target environments.
- Do not infer a migration strategy without evidence.
- Include evidence quotes only when the quote is an exact substring of the input.
- Identify missing information explicitly.
- Require human review for the defined risk or ambiguity conditions.
- Never provide a fabricated confidence score.

## Human review rule

`human_review_required` is true only when at least one of these holds:

- `workstream` is `unclear`
- `migration_strategy` is `unknown`
- `source_environment` or `target_environment` is `unknown`
- `risk_flags` contains `data_residency`, `identity_cutover`, `security_boundary`, `missing_rollback`, or `legacy_runtime`
- `missing_information` contains `source_environment`, `target_environment`, `migration_strategy`, or `rollback_plan`

Lower-severity flags such as `downtime_window` or `license_constraint` do not force review by themselves.

## Validation split

1. `validate_schema()` checks types, enums, uniqueness and forbidden extras.
2. `validate_semantics()` checks that every evidence quote is an exact substring of the input and that the review flag matches the rule above.

Failed parses are not repaired. Markdown fences count as invalid JSON.
