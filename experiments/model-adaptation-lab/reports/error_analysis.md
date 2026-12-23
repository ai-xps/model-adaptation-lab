# Error analysis

## workstream confusions

- none

## migration strategy errors

- `retire->retain`: 2

## source environment errors

- `linux->unknown`: 1

## target environment errors

- `linux->unknown`: 3

## missed risk flags

- none

## false positive risk flags

- `missing_rollback`: 7

## missing information errors

- `false:downtime_window`: 8
- `false:rollback_plan`: 6
- `false:source_environment`: 2
- `false:target_environment`: 2

## missed human review cases

19

## invalid json

2

## invented or invalid quotes

10

## Sample correct predictions

### data-platform-retain-08

Data platform owners asked to keep the lakehouse on Linux estate. No relocation; retain on RHEL hosts. Data classification is not stated. Ticket data-platform-retain-08 is synthetic.

Gold:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "Data platform owners asked to keep the lakehouse on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

Prediction:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "Data platform owners asked to keep the lakehouse on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

### data-platform-retain-06

The lakehouse control plane still runs on Linux estate. Please retain the platform on RHEL hosts. Data classification is not stated. Ticket data-platform-retain-06 is synthetic.

Gold:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "The lakehouse control plane still runs on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

Prediction:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "The lakehouse control plane still runs on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

### data-platform-retain-12

The lakehouse control plane still runs on Linux estate. Please retain the platform on RHEL hosts. Data classification is not stated. Ticket data-platform-retain-12 is synthetic.

Gold:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "The lakehouse control plane still runs on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

Prediction:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "The lakehouse control plane still runs on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

## Sample failed predictions

### data-platform-retain-04

Lakehouse services are hosted on Linux estate. Decision: retain and keep RHEL hosts. Data classification is not stated. Ticket data-platform-retain-04 is synthetic.

Gold:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Linux estate"
    },
    {
      "field": "target_environment",
      "quote": "RHEL hosts"
    },
    {
      "field": "migration_strategy",
      "quote": "retain"
    },
    {
      "field": "workstream",
      "quote": "Lakehouse services are hosted on Linux estate."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

Prediction:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": [
    "data_classification"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "workstream",
      "quote": "Lakehouse services are hosted on Linux estate."
    },
    {
      "field": "migration_strategy",
      "quote": "Decision: retain and keep RHEL hosts."
    },
    {
      "field": "missing_information",
      "quote": "Data classification is not stated."
    }
  ]
}
```

### iam-ad-to-entra-15

Workforce identity currently depends on directory services on Windows Server hosts. Please move onto a managed platform identity to Azure. Identity cutover is in scope. Ticket iam-ad-to-entra-15 is synthetic.

Gold:

```json
{
  "workstream": "identity_access",
  "migration_strategy": "replatform",
  "source_environment": "windows_server",
  "target_environment": "azure",
  "risk_flags": [
    "identity_cutover"
  ],
  "missing_information": [],
  "human_review_required": true,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Windows Server hosts"
    },
    {
      "field": "target_environment",
      "quote": "Azure"
    },
    {
      "field": "migration_strategy",
      "quote": "move onto a managed platform"
    },
    {
      "field": "workstream",
      "quote": "Workforce identity currently depends on directory services on Windows Server hosts."
    },
    {
      "field": "risk_flags",
      "quote": "Identity cutover is in scope."
    }
  ]
}
```

Prediction:

```json
{
  "workstream": "identity_access",
  "migration_strategy": "replatform",
  "source_environment": "windows_server",
  "target_environment": "azure",
  "risk_flags": [
    "identity_cutover"
  ],
  "missing_information": [],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Windows Server hosts"
    },
    {
      "field": "target_environment",
      "quote": "Azure"
    },
    {
      "field": "migration_strategy",
      "quote": "move onto a managed platform identity to Azure"
    },
    {
      "field": "risk_flags",
      "quote": "Identity cutover is in scope."
    }
  ]
}
```

### integ-missing-inventory-09

A file-transfer integration currently runs on Windows Server hosts. Please lift and shift it to Azure. The interface inventory is not attached. The integration inventory is not stated. Ticket integ-missing-inventory-09 is synthetic.

Gold:

```json
{
  "workstream": "integration",
  "migration_strategy": "rehost",
  "source_environment": "windows_server",
  "target_environment": "azure",
  "risk_flags": [],
  "missing_information": [
    "integration_inventory"
  ],
  "human_review_required": false,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Windows Server hosts"
    },
    {
      "field": "target_environment",
      "quote": "Azure"
    },
    {
      "field": "migration_strategy",
      "quote": "lift and shift"
    },
    {
      "field": "workstream",
      "quote": "A file-transfer integration currently runs on Windows Server hosts."
    },
    {
      "field": "missing_information",
      "quote": "The integration inventory is not stated."
    }
  ]
}
```

Prediction:

```json
{
  "workstream": "integration",
  "migration_strategy": "rehost",
  "source_environment": "windows_server",
  "target_environment": "azure",
  "risk_flags": [],
  "missing_information": [
    "integration_inventory",
    "downtime_window",
    "rollback_plan"
  ],
  "human_review_required": true,
  "evidence_quotes": [
    {
      "field": "source_environment",
      "quote": "Windows Server hosts"
    },
    {
      "field": "target_environment",
      "quote": "Azure"
    },
    {
      "field": "missing_information",
      "quote": "The integration inventory is not stated."
    }
  ]
}
```
