# QLoRA Model Adaptation Lab

Synthetic Enterprise Migration Intake Assistant. This lab fine-tunes a 4-bit Qwen3-4B checkpoint with MLX QLoRA on Apple Silicon and scores strict JSON extraction.

**Not for production migration decisions. Not clinically validated. Synthetic enterprise text only.** See [SAFETY.md](SAFETY.md).

This workspace is not the AI-XPS Healthcare Intelligence Platform. The lab is isolated here so platform CI stays untouched.

Public repository: [https://github.com/ai-xps/model-adaptation-lab](https://github.com/ai-xps/model-adaptation-lab)

## Aim

Show whether QLoRA on Apple Silicon can make a 4-bit instruction model emit a strict JSON migration-intake record from synthetic enterprise requests, and measure that change against a frozen baseline.

## Objectives

1. Freeze a measurable output contract: schema, vocabularies, quote integrity, and a deterministic human-review rule.
2. Generate a synthetic 28-family corpus with family-level train/validation/test splits and published hashes.
3. Score a frozen baseline with greedy decoding, then score the same held-out set after QLoRA.
4. Keep failed parses in the metric denominator. Do not repair Markdown fences, wrappers, or prose.
5. Report absolute deltas only, from real artefacts, or mark a stage `NOT RUN`.
6. Keep the portable path free of MLX so Linux CI can validate data, schema, and metrics without weights.
7. Keep weights, adapters, and caches out of Git. Do not upload models from this lab.

See [docs/AIMS_AND_OBJECTIVES.md](docs/AIMS_AND_OBJECTIVES.md).

## Problem

Enterprise migration intake often arrives as short, incomplete prose. A useful assistant has to extract a structured record, refuse to invent missing environments, quote evidence from the request, and flag human review when the request is ambiguous or high risk.

This lab turns that task into a frozen, inspectable benchmark.

## Architecture

```mermaid
flowchart TD
  request[SyntheticRequest] --> prompt[FrozenPrompt]
  prompt --> baseline[BaselineMLXGenerate]
  prompt --> train[QLoRATrain]
  train --> adapter[AdapterFiles]
  adapter --> adapted[AdaptedMLXGenerate]
  baseline --> parse[StrictParser]
  adapted --> parse
  parse --> metrics[DeterministicMetrics]
  metrics --> compare[AbsoluteComparison]
  gold[GoldJSON] --> metrics
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Model and licence

- Base identity: `Qwen/Qwen3-4B-Instruct-2507`, Apache-2.0
- Training and inference checkpoint: `mlx-community/Qwen3-4B-Instruct-2507-4bit`
- Cached snapshot used in this run: `50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b`
- `model.safetensors` SHA-256: `2a73c6c248601ab904e035548abd8e6abb65ea27dcb5f342fb0a8910eb44173f`
- Live runtime: Apple Silicon MLX only. There is no CUDA fallback.

## Why QLoRA and why MLX

The checkpoint is already 4-bit. MLX-LM LoRA on a quantised model is the QLoRA path used here. MLX is the supported Apple Silicon runtime. The portable tests never import MLX, so Linux CI can still validate schema, data, and metrics.

QLoRA keys are limited to `self_attn.q_proj` and `self_attn.v_proj`. Training used rank 8, scale 16.0, 8 layers, batch size 1, gradient accumulation 4, and 300 iterations.

## Data method and leakage control

The generator writes structured records first, then labels. No remote LLM is used. Whole families stay in one split.

| Split | Families | Rows |
| --- | --- | --- |
| train | 20 | 420 |
| valid | 4 | 90 |
| test | 4 | 90 |

Test families: `data-platform-retain`, `iam-ad-to-entra`, `integ-missing-inventory`, `unclear-incomplete-request`.

Hashes live in [data/processed/manifest.json](data/processed/manifest.json). See [docs/DATA_CARD.md](docs/DATA_CARD.md).

## Output contract

The model must return one JSON object and nothing else. Extra fields fail. Evidence quotes must be exact substrings of the request. Markdown fences and surrounding wrappers are invalid.

See [docs/OUTPUT_CONTRACT.md](docs/OUTPUT_CONTRACT.md).

### Gold example

Request:

```text
Lakehouse services are hosted on Linux estate. Decision: retain and keep RHEL hosts. Data classification is not stated. Ticket data-platform-retain-04 is synthetic.
```

Gold JSON:

```json
{
  "workstream": "data_platform",
  "migration_strategy": "retain",
  "source_environment": "linux",
  "target_environment": "linux",
  "risk_flags": [],
  "missing_information": ["data_classification"],
  "human_review_required": false,
  "evidence_quotes": [
    {"field": "source_environment", "quote": "Linux estate"},
    {"field": "target_environment", "quote": "RHEL hosts"},
    {"field": "migration_strategy", "quote": "retain"},
    {"field": "workstream", "quote": "Lakehouse services are hosted on Linux estate."},
    {"field": "missing_information", "quote": "Data classification is not stated."}
  ]
}
```

## Commands

Portable path:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m model_adaptation_lab.cli generate
python scripts/validate_data.py
ruff check src tests
pytest -q
```

Live path, Apple Silicon:

```bash
pip install -e ".[mlx]"
python scripts/preflight.py
python -m model_adaptation_lab.cli eval --split test
MALAB_RUN_FULL_TRAIN=1 python -m model_adaptation_lab.cli train
python -m model_adaptation_lab.cli eval --split test --adapted
python -m model_adaptation_lab.cli compare
python -m model_adaptation_lab.cli report
```

If the checkpoint is absent:

```bash
MALAB_ALLOW_DOWNLOAD=1 python -c "from mlx_lm import load; load('mlx-community/Qwen3-4B-Instruct-2507-4bit')"
```

## Metrics

Failed parses stay in the denominator. Comparison reports absolute deltas only.

Held-out test results from the measured artefacts:

| Metric | Baseline | Adapted | Absolute delta |
| --- | ---: | ---: | ---: |
| JSON parse rate | 1.000 | 0.978 | -0.022 |
| Strict schema pass rate | 0.767 | 0.944 | +0.178 |
| Workstream accuracy | 0.767 | 0.944 | +0.178 |
| Workstream macro F1 | 0.371 | 0.431 | +0.061 |
| Migration-strategy accuracy | 0.656 | 0.922 | +0.267 |
| Migration-strategy macro F1 | 0.370 | 0.532 | +0.162 |
| Source-environment accuracy | 0.756 | 0.933 | +0.178 |
| Target-environment accuracy | 0.744 | 0.911 | +0.167 |
| Risk-flag micro F1 | 0.613 | 0.776 | +0.162 |
| Missing-information micro F1 | 0.583 | 0.933 | +0.350 |
| Human-review F1 | 0.171 | 0.524 | +0.353 |
| Evidence-quote validity rate | 0.333 | 0.589 | +0.256 |
| Semantic pass rate | 0.333 | 0.589 | +0.256 |
| Full-record exact match | 0.000 | 0.056 | +0.056 |
| Invalid/malformed output rate | 0.233 | 0.056 | -0.178 |

Macro F1 is pulled down because the test split contains only four of the label vocabularies, while scoring still averages over the full label set. Full figures: [reports/experiment_report.md](reports/experiment_report.md).

## Reproducibility

- Experiment ID: `qlora-qwen3-4b-migration-v1`
- Seed: `42`
- Prompt SHA-256: `feceec7d21b56a291cc760cce976532c9340f943cd59a6572e41d4ea9ad52440`
- Test SHA-256: `45206cbe2dd8ee35606b3bdca7bfcac4f489457d4058cd33ed6b0d09b94c52b6`
- Decoding: greedy, temperature `0`, `max_tokens=512`
- Host for the live run: Darwin arm64, Python 3.12.13, MLX 0.31.2, MLX-LM 0.31.3

See [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md). Weights, adapters, and run dumps stay out of Git.

## Limitations

The corpus is synthetic and small. The test split has 90 rows from four families. Scores do not measure real migration quality. See [docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Review path

Start with [docs/PORTFOLIO_REVIEW.md](docs/PORTFOLIO_REVIEW.md) or [reports/reviewer_guide.md](reports/reviewer_guide.md).
